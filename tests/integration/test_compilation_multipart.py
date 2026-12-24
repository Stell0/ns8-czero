# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
from datetime import datetime, timedelta
from uuid import UUID, uuid4
import pytest
from sqlalchemy import text
from czero_core.compilation import CompilationService, CompilationConflict
from czero_core.compilation_schema import defaults
from czero_core.projects import ProjectService
from test_compilation import after_compiler_receipt, claim, checkpoint, compilation_state, enable, propose
from test_full_documents import (logical, publish, sample_connection, knowledge_http,
    space_http, transport, application)


def test_nonfirst_part_provenance_and_receipt_revision_invalidate_support(logical):
    client, definition, reader, owner, path = logical
    saved, receipts = publish(client, definition, path,
        '# Synthetic original\n\n' + 'Distinct supporting evidence.\n'*6500)
    assert len(receipts) >= 2
    service = CompilationService(reader.database, reader.access).in_space(client.space_id)
    try:
        service.configure(owner, {**defaults(), 'enabled': True}, expected_revision=0,
            authorization_ref='synthetic:multipart', idempotency_key='enable')
        doc = client.call('documents_get', version_id=receipts[-1]['version_id'])
        chunk = client.call('document_chunks_list', document_id=doc['id'], limit=1)['chunks'][0]
        complete = reader.read_document(owner, saved['id'])
        selection = {'logical_document_id': saved['id'], 'revision_id': str(complete['revision_id']), 'chunk_ids': [chunk['id']]}
        bindings = service.source_bindings(owner, [selection])['source_bindings']
        proposal = {'policy_revision': 1, 'origin': 'manual', 'reason': 'distributed_evidence',
            'topic_key': 'multipart', 'source_bindings': bindings}
        service.propose(owner, proposal, idempotency_key='proposal')
        assert service.status(owner)['sources']['stale'] == 0
        with service.database.engine.begin() as c:
            c.execute(text("UPDATE c0_sources SET metadata=metadata||jsonb_build_object('provenance',jsonb_build_object('version','changed')) WHERE id=:id"),
                {'id': receipts[-1]['source_id']})
        assert service.status(owner)['sources']['stale'] == 1
        with pytest.raises(CompilationConflict):
            service.propose(owner, proposal, idempotency_key='stale-replay')
        rebound = service.source_bindings(owner, [selection])['source_bindings']
        assert rebound[0]['metadata_hash'] != bindings[0]['metadata_hash']
        service.propose(owner, {**proposal, 'source_bindings': rebound}, idempotency_key='current-provenance')
        with service.database.engine.begin() as c:
            c.execute(text("UPDATE c0_objects SET revision=revision+1 WHERE id=(SELECT (data->'part_receipt_ids'->>1)::uuid FROM c0_objects WHERE id=:id)"), {'id': saved['id']})
        assert service.status(owner)['sources']['stale'] == 1
    finally:
        with service.database.engine.begin() as c:
            for table in ('events','dependencies','sources'):
                c.execute(text('DELETE FROM c0_compilation_'+table+' WHERE space_id=:space'), {'space': client.space_id})
            c.execute(text('UPDATE c0_compilation_tasks SET predecessor_id=NULL WHERE space_id=:space'), {'space': client.space_id})
            for table in ('tasks','runs','policies'):
                c.execute(text('DELETE FROM c0_compilation_'+table+' WHERE space_id=:space'), {'space': client.space_id})


def test_bootstrap_multipart_shrink_and_project_tracking_scope(logical):
    from datetime import datetime, timezone
    from uuid import uuid4
    from czero_core.projects import ProjectService
    client,definition,reader,owner,path=logical
    initial,receipts=publish(client,definition,path,'# Multipart original\n\n'+'A source-backed procedure.\n'*6500)
    assert len(receipts)>=2
    service=CompilationService(reader.database,reader.access).in_space(client.space_id)
    try:
        service.configure(owner,{**defaults(),'enabled':True},expected_revision=0,
            authorization_ref='synthetic:bootstrap',idempotency_key='enable-maintenance')
        run=service.claim_run(owner,{'kind':'bootstrap','cycle_key':'multipart','lease_owner':'worker','policy_revision':1},idempotency_key='bootstrap')
        discovered=service.discover(owner,{'lease':run['lease'],'expected_revision':run['run']['revision'],'limit':20},idempotency_key='inventory')
        tasks=discovered['tasks']
        assert len(tasks)==1 and tasks[0]['source_bindings'][0]['logical_document_id']==initial['id']
        source=tasks[0]['source_bindings'][0]
        assessed=service.assess(owner,{'lease':run['lease'],'expected_revision':discovered['run']['revision'],
            'task_id':tasks[0]['id'],'expected_task_revision':tasks[0]['revision'],
            'reviewed_source_ids':[initial['id']],'child_task_ids':[],'status':'reviewed','findings':[]},idempotency_key='assess')
        service.checkpoint(owner,{'lease':run['lease'],'expected_revision':assessed['run']['revision'],'action':'finish'},idempotency_key='finish-bootstrap')
        changed,parts=publish(client,definition,path,'# Smaller current original\n\nChanged procedure.\n')
        assert changed['id']==initial['id'] and len(parts)==1
        projects=ProjectService(reader.database,reader.access).in_space(client.space_id)
        host=projects.claim_run(owner,'daily','daily-host',projects.get(owner)['data']['version'],idempotency_key='host')['records'][0]['data']
        host_lease={k:host[k] for k in ('run_id','lease_owner','fencing_generation')}
        run=service.claim_run(owner,{'kind':'daily','cycle_key':datetime.now(timezone.utc).date().isoformat(),
            'lease_owner':'compiler','policy_revision':1,'project_lease':host_lease},idempotency_key='daily')
        # Finish the old pinned sweep, then catch up to the new publication.
        for index in range(3):
            discovered=service.discover(owner,{'lease':run['lease'],'expected_revision':run['run']['revision'],'limit':20},idempotency_key='step-'+str(index))
            run={**discovered,'lease':run['lease']}
            if run['tasks']:break
        assert len(run['tasks'])==1
        replacement=run['tasks'][0]
        assert replacement['source_bindings'][0]['logical_document_id']==initial['id']
        assert replacement['source_bindings'][0]['revision_id']!=source['revision_id']
        assert replacement['source_bindings'][0]['parts_hash']!=source['parts_hash']
        with service.database.engine.connect() as c:
            physical={str(r['source_id']) for r in receipts}
            assessed_ids={str(v) for v in c.execute(text('SELECT logical_document_id FROM c0_compilation_sources WHERE space_id=:space'),{'space':client.space_id}).scalars()}
            assert not assessed_ids & physical
    finally:
        with service.database.engine.begin() as c:
            c.execute(text('DELETE FROM c0_compilation_policies WHERE space_id=:space'),{'space':client.space_id})


@pytest.fixture
def project_queue(logical):
    from c0_ingest.sources import submit_text, verify_document
    client, definition, reader, owner, path = logical
    service = CompilationService(reader.database, reader.access).in_space(client.space_id)
    now = [service.clock()]
    service.clock = lambda: now[0]
    fixture = service, owner, now
    original, receipts = publish(client, definition, path, '# Tracked original\n\nProject evidence.\n')
    def bindings(logical_id, version_id):
        doc = client.call('documents_get', version_id=version_id)
        chunk = client.call('document_chunks_list', document_id=doc['id'], limit=1)['chunks'][0]
        ready = reader.read_document(owner, logical_id)
        return service.source_bindings(owner, [{'logical_document_id': logical_id,
            'revision_id': str(ready['revision_id']), 'chunk_ids': [chunk['id']]}])['source_bindings']

    tracked = bindings(original['id'], receipts[0]['version_id'])
    body = 'Same-space original outside the project connector.'
    version = submit_text(client, body=body, title='Ordinary original', metadata={}, external_key=uuid4().hex)
    verify_document(client, version, body, attempts=4, seconds=0)
    ordinary = bindings(version['source_id'], version['id'])
    projects = ProjectService(reader.database, reader.access, clock=service.clock).in_space(client.space_id)
    try:
        yield fixture, projects, tracked, ordinary
    finally:
        with service.database.engine.begin() as c:
            c.execute(text('DELETE FROM c0_compilation_policies WHERE space_id=:space'), {'space': service._space_id})


def project_claim(fixture, projects):
    _, owner, now, *_ = fixture
    version = projects.get(owner)['data']['version']
    host = projects.claim_run(owner, 'daily', 'host', version, idempotency_key='project-queue-host')['records'][0]['data']
    lease = {k:host[k] for k in ('run_id','lease_owner','fencing_generation')}
    return claim(fixture, kind='daily', cycle_key=now[0].date().isoformat(), project_lease=lease, task_limit=1)


def test_one_task_project_claim_passes_unrelated_and_mixed_queue_head(project_queue):
    fixture, projects, tracked, ordinary = project_queue
    service, owner, now, *_ = fixture
    enable(fixture, concurrency=2)
    excluded = [propose(fixture, ordinary, topic_key='ordinary')['task']]
    now[0] += timedelta(seconds=1)
    excluded.append(propose(fixture, tracked + ordinary, topic_key='mixed')['task'])
    now[0] += timedelta(seconds=1)
    eligible = propose(fixture, tracked, topic_key='tracked')['task']

    run = project_claim(fixture, projects)
    assert [t['id'] for t in run['tasks']] == [eligible['id']]
    for task in excluded:
        unchanged = service.get_task(owner, task['id'])
        assert (unchanged['state'], unchanged['run_id'], unchanged['attempts'], unchanged['revision']) == (
            'queued', None, 0, task['revision'])
    with service.database.engine.connect() as c:
        debits = c.execute(text("""SELECT task_id FROM c0_compilation_events
            WHERE space_id=:space AND kind='task_reserve'"""), {'space': service._space_id}).scalars().all()
    assert [str(i) for i in debits] == [eligible['id']]
    assert [t['id'] for t in claim(fixture, task_limit=1)['tasks']] == [excluded[0]['id']]


@pytest.mark.parametrize('project_first', [True, False], ids=['project-first', 'manual-first'])
def test_project_claim_preserves_shared_space_budget_caps(project_queue, project_first):
    fixture, projects, tracked, ordinary = project_queue
    service, owner, now, *_ = fixture
    project_cap = projects.get(owner)['data']['manifest']['research']['normal_daily_attempts']
    space_cap = project_cap + 1
    enable(fixture, concurrency=2, daily_model_requests=space_cap)
    manual_task = propose(fixture, ordinary, topic_key='manual')['task']
    now[0] += timedelta(seconds=1)
    project_task = propose(fixture, tracked, topic_key='project')['task']
    if project_first:
        project_run = project_claim(fixture, projects)
        manual_run = claim(fixture)
    else:
        manual_run = claim(fixture)
        project_run = project_claim(fixture, projects)

    assert project_run['run']['data']['policy']['daily_model_requests'] == project_cap
    day, = service.status(owner)['budgets']
    assert day['data']['caps']['requests'] == space_cap
    project_selected, = project_run['tasks']
    manual_selected, = manual_run['tasks']
    assert (project_selected['id'], manual_selected['id']) == (project_task['id'], manual_task['id'])
    for _ in range(project_cap):
        request_id = str(uuid4())
        reserved = checkpoint(fixture, project_run, 'reserve_model', project_selected,
            request_id=request_id, reserved_tokens=10)
        assert reserved['outcome'] == 'reserve_model'
        project_run = checkpoint(fixture, reserved, 'fail_model', request_id=request_id)
    assert checkpoint(fixture, project_run, 'reserve_model', project_selected, request_id=str(uuid4()),
        reserved_tokens=10)['outcome'] == 'deferred_budget'
    assert checkpoint(fixture, manual_run, 'reserve_model', manual_selected, request_id=str(uuid4()),
        reserved_tokens=10)['outcome'] == 'reserve_model'

    enable(fixture, concurrency=2, daily_model_requests=space_cap+1, timezone='Europe/Rome')
    assert claim(fixture, cycle_key='new-policy')['run']['day_budget_id'] == day['id']
    current, = service.status(owner)['budgets']
    assert current['id'] == day['id'] and current['window_end'] == day['window_end']
    assert current['data']['caps']['requests'] == current['data']['requests'] == space_cap


def test_project_attempt_cap_does_not_settle_manual_work(project_queue):
    fixture, projects, tracked, _ = project_queue
    _, owner, now = fixture
    stored = projects.get(owner)
    manifest = stored['data']['manifest']
    manifest['research']['max_attempts'] = 1
    projects.configure(owner, manifest, expected_revision=stored['revision'],
        authorization_ref='synthetic:project-retry-cap', idempotency_key='project-retry-cap')
    enable(fixture, max_attempts=2)
    task = propose(fixture, tracked, topic_key='manual-retry')['task']
    assert [t['id'] for t in claim(fixture)['tasks']] == [task['id']]
    now[0] += timedelta(seconds=301)

    restricted = project_claim(fixture, projects)
    assert restricted['run']['data']['policy']['max_attempts'] == 1
    assert restricted['tasks'] == []
    checkpoint(fixture, restricted, 'finish')
    adopted, = claim(fixture, cycle_key='manual-retry')['tasks']
    assert adopted['id'] == task['id'] and adopted['attempts'] == 2


@pytest.mark.parametrize('externally_started', [True, False], ids=['blocked-host-started-call', 'expired-host-reserved-call'])
def test_successor_host_can_reconcile_exhausted_project_compilation(project_queue, externally_started):
    fixture, projects, tracked, _ = project_queue
    service, owner, now = fixture
    stored = projects.get(owner)
    manifest = stored['data']['manifest']
    manifest['research']['max_attempts'] = 1
    projects.configure(owner, manifest, expected_revision=stored['revision'],
        authorization_ref='synthetic:final-attempt', idempotency_key='project-final-attempt')
    version = projects.get(owner)['data']['version']
    enable(fixture, max_attempts=1, max_outstanding_tasks=1)
    original_day = now[0].date().isoformat()
    proposed = propose(fixture, tracked, topic_key='interrupted-project-call')['task']
    original = project_claim(fixture, projects)
    task, = original['tasks']
    assert task['id'] == proposed['id']
    request_id = str(uuid4())
    reserved = checkpoint(fixture, original, 'reserve_model', task, request_id=request_id, reserved_tokens=100)
    interrupted = checkpoint(fixture, reserved, 'start_model', request_id=request_id) if externally_started else reserved
    now[0] += timedelta(days=1, seconds=1)

    if externally_started:
        blocked_host = projects.claim_run(owner, 'daily', 'host', version, local_cycle_date=original_day,
            idempotency_key='exhausted-project-host')
        assert blocked_host['outcome'] == 'workflow_retry_exhausted'
    with pytest.raises(CompilationConflict):
        claim(fixture, kind='daily', cycle_key=original_day,
            project_lease=original['run']['data']['project_lease'])
    next_host = projects.claim_run(owner, 'daily', 'next-host', version, lease_seconds=60,
        idempotency_key='next-project-host')['records'][0]['data']
    next_lease = {k:next_host[k] for k in ('run_id','lease_owner','fencing_generation')}
    recovery_claim = {'kind':'daily', 'cycle_key':original_day, 'policy_revision':1,
        'lease_owner':'compiler-recovery', 'project_lease':next_lease}
    recovered = service.claim_run(owner, recovery_claim, idempotency_key='successor-compiler-claim')
    assert service.claim_run(owner, recovery_claim, idempotency_key='successor-compiler-claim') == recovered
    assert recovered['outcome'] == 'claimed'
    assert recovered['run']['id'] == original['run']['id']
    assert recovered['run']['attempts'] == 1 and recovered['run']['data']['recovery_only']
    assert recovered['run']['data']['calls'][request_id]['state'] == ('uncertain' if externally_started else 'reserved')
    assert recovered['tasks'] == []
    with pytest.raises(CompilationConflict):
        service.discover(owner, {'lease':recovered['lease'], 'expected_revision':recovered['run']['revision'], 'limit':1},
            idempotency_key='recovery-cannot-discover')
    with pytest.raises(CompilationConflict):
        checkpoint(fixture, interrupted, 'fail_model', request_id=request_id)
    with pytest.raises(CompilationConflict):
        checkpoint(fixture, recovered, 'start_model', request_id=request_id)

    action = 'reconcile_returned' if externally_started else 'fail_model'
    usage = {'observed_tokens':25, 'external_reference_hash':'a'*64} if externally_started else {}
    payload = {'lease':recovered['lease'], 'expected_revision':recovered['run']['revision'],
        'action':action, 'request_id':request_id, **usage}
    key = 'settle-exhausted-project-call'
    before = compilation_state(service)
    started = now[0]
    expires = datetime.fromisoformat(next_host['lease_expiry'])
    assert expires < datetime.fromisoformat(recovered['run']['lease_expiry'])
    def expire_host():
        now[0] = expires
    with after_compiler_receipt(service, expire_host), pytest.raises(CompilationConflict):
        service.checkpoint(owner, payload, idempotency_key=key)
    assert now[0] == expires
    assert compilation_state(service) == before

    now[0] = started
    reconciled = service.checkpoint(owner, payload, idempotency_key=key)
    assert reconciled['run']['state'] == 'blocked'
    committed = compilation_state(service)
    assert service.checkpoint(owner, payload, idempotency_key=key) == reconciled
    assert compilation_state(service) == committed
    with pytest.raises(CompilationConflict):
        service.claim_run(owner, recovery_claim, idempotency_key='successor-compiler-claim')
    now[0] = expires
    with pytest.raises(CompilationConflict):
        service.checkpoint(owner, payload, idempotency_key=key)
    assert compilation_state(service) == committed
    now[0] = started
    exhausted = claim(fixture, kind='daily', cycle_key=original_day,
        lease_owner='compiler-recovery', project_lease=next_lease)
    assert exhausted['outcome'] == 'retry_exhausted' and 'lease' not in exhausted
    assert service.get_task(owner, proposed['id'])['state'] == 'failed'
    assert propose(fixture, tracked, topic_key='next-project-work')['outcome'] == 'queued'
    new = claim(fixture, kind='daily', cycle_key=now[0].date().isoformat(), project_lease=next_lease)
    assert new['outcome'] == 'claimed' and len(new['tasks']) == 1
    budgets = {b['id']:b['data'] for b in service.status(owner)['budgets']}
    old_day = budgets[original['run']['day_budget_id']]
    assert (old_day['requests'], old_day['charged_tokens'], old_day['observed_tokens'], old_day['unknown_requests']) == (1, 100, 25 if externally_started else 0, 0)
    assert budgets[new['run']['day_budget_id']]['requests'] == 0



def test_exhausted_project_claim_fences_settlement_and_replay(project_queue):
    fixture, projects, tracked, _ = project_queue
    service, owner, now = fixture
    enable(fixture, max_attempts=1, lease_seconds=60)
    task = propose(fixture, tracked, topic_key='exhausted-project-task')['task']
    original = project_claim(fixture, projects)
    assert original['tasks'][0]['id'] == task['id']
    host_lease = original['run']['data']['project_lease']
    host_expiry = now[0] + timedelta(seconds=300)
    now[0] = datetime.fromisoformat(original['run']['lease_expiry'])
    started = now[0]
    before = compilation_state(service)
    data = {'kind':'daily', 'cycle_key':original['run']['cycle_key'], 'lease_owner':'replacement',
        'project_lease':host_lease, 'policy_revision':1}
    key = 'exhausted-project-without-compiler-lease'

    def expire_host():
        now[0] = host_expiry

    with after_compiler_receipt(service, expire_host), pytest.raises(CompilationConflict):
        service.claim_run(owner, data, idempotency_key=key)
    assert now[0] == host_expiry
    assert compilation_state(service) == before

    now[0] = started
    settled = service.claim_run(owner, data, idempotency_key=key)
    assert settled['outcome'] == 'retry_exhausted' and 'lease' not in settled
    assert settled['run']['state'] == 'blocked'
    assert service.get_task(owner, task['id'])['state'] == 'failed'
    committed = compilation_state(service)
    assert service.claim_run(owner, data, idempotency_key=key) == settled
    with after_compiler_receipt(service, expire_host, replay=True), pytest.raises(CompilationConflict):
        service.claim_run(owner, data, idempotency_key=key)
    assert now[0] == host_expiry
    assert compilation_state(service) == committed


def test_successor_partial_releases_without_completing_prior_assessment(project_queue):
    from test_compilation_maintenance import assess, discover

    fixture, projects, tracked, _ = project_queue
    service, owner, now = fixture
    stored = projects.get(owner)
    manifest = stored['data']['manifest']
    manifest['research']['max_attempts'] = 1
    projects.configure(owner, manifest, expected_revision=stored['revision'],
        authorization_ref='synthetic:no-assessment-recovery', idempotency_key='project-one-attempt')
    version = projects.get(owner)['data']['version']
    enable(fixture, max_attempts=1, concurrency=2)
    original_day = now[0].date().isoformat()
    original = project_claim(fixture, projects)
    selected = discover(fixture, original, limit=10)
    assessment, = selected['tasks']
    assert assessment['purpose'] == 'source_assessment'
    child = propose(fixture, tracked, topic_key='child-needing-review')['task']
    reviewed = assess(fixture, selected, child_task_ids=[child['id']])
    assert reviewed['outcome'] == 'assessment_partial'

    child_run = claim(fixture, cycle_key='child-review')
    child_task, = child_run['tasks']
    assert child_task['id'] == child['id']
    settled_child = checkpoint(fixture, child_run, 'no_change', child_task)
    checkpoint(fixture, settled_child, 'finish')
    before = service.get_task(owner, assessment['id'])
    assert 'completed_input_hash' not in before['assessment']
    assert service.status(owner)['sources']['compiled'] == 0

    interrupted = propose(fixture, tracked, topic_key='interrupted-accounting')['task']
    later_claim = project_claim(fixture, projects)
    interrupted_task, = later_claim['tasks']
    assert interrupted_task['id'] == interrupted['id']
    request_id = str(uuid4())
    checkpoint(fixture, later_claim, 'reserve_model', interrupted_task, request_id=request_id, reserved_tokens=100)
    now[0] += timedelta(days=1, seconds=1)
    successor = projects.claim_run(owner, 'daily', 'successor', version,
        idempotency_key='successor-for-partial')['records'][0]['data']
    lease = {k:successor[k] for k in ('run_id','lease_owner','fencing_generation')}
    recovered = claim(fixture, kind='daily', cycle_key=original_day, lease_owner='compiler-recovery',
        project_lease=lease)

    released = checkpoint(fixture, recovered, 'partial')
    assert released['run']['state'] == 'partial'
    assert released['run']['data']['calls'][request_id]['state'] == 'reserved'
    assert service.get_task(owner, assessment['id']) == before
    assert service.status(owner)['sources']['compiled'] == 0
    resumed = claim(fixture, kind='daily', cycle_key=original_day, lease_owner='compiler-recovery',
        project_lease=lease)
    closed = checkpoint(fixture, resumed, 'fail_model', request_id=request_id)
    assert closed['run']['state'] == 'blocked'
    assert service.get_task(owner, assessment['id']) == before
    assert service.status(owner)['sources']['compiled'] == 0
