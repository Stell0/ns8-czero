# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import os
from uuid import UUID, uuid4
import pytest
from sqlalchemy import text
from czero_core.automatic_sources import AutomaticSourceService, UpdateConflict
from czero_core.identity import Actor, Role, PermissionDenied
from czero_core.source_updates import SourceUpdater
from czero_core.worker import Worker
from test_access import access, owner_actor, record_unadmitted, account_named, identity
from test_sources import sources
from test_personal_core_compatibility import personal, provision

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='isolated PostgreSQL required')


@pytest.fixture
def automatic(sources):
    source_service,owner,registry,created=sources
    service=AutomaticSourceService(source_service.database,source_service.access)
    yield service,source_service,owner,registry
    if hasattr(source_service,'_test_retained'): created.append(source_service._test_retained)
    with source_service.database.engine.begin() as c:
        ids=c.execute(text('SELECT id FROM c0_automatic_sources WHERE owner_id IN (SELECT id FROM c0_accounts WHERE issuer=:issuer)'),{'issuer':source_service.access.issuer}).scalars().all()
        for source_id in c.execute(text('SELECT source_id FROM c0_automatic_source_items WHERE definition_id=ANY(CAST(:ids AS uuid[]))'),{'ids':ids}).scalars():
            if source_id not in created:created.append(source_id)
        c.execute(text('DELETE FROM c0_automatic_sources WHERE id=ANY(CAST(:ids AS uuid[]))'),{'ids':ids})


def definition(automatic,**kwargs):
    service,_,owner,_=automatic
    args=dict(name='Public docs',kind='github',config={'repositories':['synthetic/example']},enabled=True,interval_seconds=3600,idempotency_key=str(uuid4()))
    args.update(kwargs)
    return service.save(owner,**args)


def plain_definition(automatic, kind='github'):
    config = ({'repositories': ['synthetic/example']} if kind == 'github' else
              {'website': {'seeds': ['https://example.org/docs'], 'allowed_roots': ['https://example.org/docs']}})
    return definition(automatic, kind=kind, config=config, interval_seconds=None)


def collector(body=b'# Verified\n\nComplete original evidence.'):
    def collect(*args,**kwargs):
        return [{'key':'f'*64,'title':'Evidence','body':body,'media_type':'text/markdown','metadata':{'original_url':'https://example.org/docs'}}],{},True
    return collect


def test_definition_replay_revision_pause_and_retention(automatic):
    service,sources,owner,registry=automatic
    key=str(uuid4());saved=definition(automatic,idempotency_key=key)
    assert definition(automatic,idempotency_key=key)==saved
    with pytest.raises(UpdateConflict):definition(automatic,name='changed',idempotency_key=key)
    row=service.list(owner)[0]
    assert row['revision']==1
    updater=SourceUpdater(service,sources,collector=collector())
    updater.tick();assert service.runs(owner,saved['id'])[0]['state']=='pending'
    Worker(sources.database,registry).tick()
    updater.tick();assert service.runs(owner,saved['id'])[0]['state']=='complete'
    assert service.list(owner)[0]['last_success_at'] is not None
    stored=sources.list(owner,external_key='f'*64)[0]
    assert stored['metadata']['automatic_source_id']==saved['id']
    automatic[1]._test_retained = stored['id']
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='remove')
    assert sources.get(owner,stored['id'])['title']=='Evidence'


def test_pause_during_fetch_prevents_publication(automatic):
    service,sources,owner,_=automatic;saved=definition(automatic)
    def paused(*args):
        service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='pause')
        return collector()()
    SourceUpdater(service,sources,collector=paused).tick()
    assert service.runs(owner,saved['id'])[0]['state']=='cancelled'
    assert not any(row['metadata'].get('automatic_source_id')==saved['id'] for row in sources.list(owner,external_key='f'*64))


def test_unchanged_update_reuses_source_and_version(automatic):
    service,sources,owner,registry=automatic;saved=definition(automatic)
    updater=SourceUpdater(service,sources,collector=collector());updater.tick()
    Worker(sources.database,registry).tick();updater.tick()
    before=sources.list(owner,external_key='f'*64)[0]
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    updater.tick();updater.tick()
    after=sources.list(owner,external_key='f'*64)[0]
    assert before==after


def test_manual_and_scheduled_claims_do_not_overlap(automatic):
    service,_,owner,_=automatic;saved=definition(automatic)
    first=service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    second=service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    assert first==second
    claimed=service.claim();assert claimed
    assert service.claim() is None
    with service.database.engine.begin() as c:
        c.execute(text("UPDATE c0_source_update_runs SET lease_until=now()-interval '1 second' WHERE id=:id"),{'id':claimed['run_id']})
    resumed=service.claim();assert resumed['run_id']==claimed['run_id'] and resumed['lease']!=claimed['lease']
    with service.database.engine.begin() as c:
        with pytest.raises(UpdateConflict):service.fenced(c,claimed)


def test_reader_and_other_space_denied(automatic):
    from czero_core.spaces import SpaceService
    service,source_service,owner,_=automatic
    acl=source_service.access;key=uuid4();record_unadmitted(acl,key,'reader')
    account=account_named(acl,owner,'reader');acl.set_role(owner,account['id'],Role.READER)
    reader=acl.resolve(identity(acl,key,'reader'))
    assert service.list(reader)==[]
    with pytest.raises(PermissionDenied):service.save(reader,name='denied',kind='github',config={'repositories':['a/b']},enabled=True,interval_seconds=300,idempotency_key=str(uuid4()))
    space=SpaceService(service.database,acl).create(owner,'Isolated',idempotency_key=str(uuid4()))
    try:
        with pytest.raises(PermissionDenied):service.in_space(space['id']).list(reader)
    finally:
        with service.database.engine.begin() as c:c.execute(text('DELETE FROM c0_spaces WHERE id=:id'),{'id':space['id']})


def test_space_grant_revision_change_blocks_captured_authority(automatic):
    from czero_core.spaces import SpaceService
    service,sources,owner,_=automatic
    spaces=SpaceService(service.database,service.access)
    space=spaces.create(owner,'Source authority '+uuid4().hex[:8],idempotency_key=str(uuid4()))
    selected=service.in_space(space['id'])
    saved=selected.save(owner,name='Scoped',kind='github',config={'repositories':['a/b']},enabled=True,interval_seconds=3600,idempotency_key=str(uuid4()))
    try:
        claim=service.claim()
        spaces.set_grant(owner,space['id'],owner.user_id,Role.EDITOR,expected_revision=0,idempotency_key=str(uuid4()))
        with service.database.engine.begin() as c:
            with pytest.raises(PermissionDenied):selected.fenced(c,claim)
    finally:
        with service.database.engine.begin() as c:
            c.execute(text('DELETE FROM c0_automatic_sources WHERE id=:id'),{'id':saved['id']})
            c.execute(text('DELETE FROM c0_knowledge_receipts WHERE space_id=:id'),{'id':space['id']})
            c.execute(text('DELETE FROM c0_spaces WHERE id=:id'),{'id':space['id']})


def test_manual_replacement_blocks_automatic_completion(automatic):
    from io import BytesIO
    service,sources,owner,registry=automatic;saved=definition(automatic)
    updater=SourceUpdater(service,sources,collector=collector());updater.tick()
    Worker(sources.database,registry).tick()
    stored=next(v for v in sources.list(owner,external_key='f'*64) if v['metadata'].get('automatic_source_id')==saved['id'])
    sources.ingest(owner,BytesIO(b'Manually replaced content'),title='Manual',filename='manual.txt',media_type='text/plain',source_id=stored['id'],expected_revision=stored['revision'])
    Worker(sources.database,registry).tick();updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='blocked'
    assert sources.get(owner,stored['id'])['title']=='Manual'


def test_partial_run_retains_durable_cursor_and_backs_off(automatic):
    from czero_core.source_http import CollectionError
    service,sources,owner,registry=automatic;saved=definition(automatic)
    def first(*args):
        items,_,_=collector()();return items,{'page':2},False
    SourceUpdater(service,sources,collector=first).tick();Worker(sources.database,registry).tick()
    def unavailable(*args):raise CollectionError('source_http_429')
    SourceUpdater(service,sources,collector=unavailable).tick()
    assert service.runs(owner,saved['id'])[0]['state']=='partial'
    with service.database.engine.begin() as c:
        delay=c.execute(text('SELECT extract(epoch FROM next_run_at-now()) FROM c0_automatic_sources WHERE id=:id'),{'id':saved['id']}).scalar_one()
        assert 0<delay<=30
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    assert service.claim()['cursor']['page']==2


def test_changed_document_replaces_current_generation_atomically(automatic):
    service,sources,owner,registry=automatic;saved=definition(automatic)
    SourceUpdater(service,sources,collector=collector()).tick()
    Worker(sources.database,registry).tick()
    SourceUpdater(service,sources,collector=collector()).tick()
    old=next(v for v in sources.list(owner,external_key='f'*64) if v['metadata'].get('automatic_source_id')==saved['id'])
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    SourceUpdater(service,sources,collector=collector(b'# Changed\n\nNew complete evidence.')).tick()
    assert sources.get(owner,old['id'])['current_version_id']==old['current_version_id']
    Worker(sources.database,registry).tick()
    SourceUpdater(service,sources,collector=collector()).tick()
    fresh=sources.get(owner,old['id'])
    assert fresh['current_version_id']!=old['current_version_id']
    with pytest.raises(ValueError,match='content_superseded'):sources.document(owner,old['current_version_id'])


def test_structured_search_rejects_source_replaced_before_finalization(automatic, monkeypatch):
    from czero_core.current_content import ContentSuperseded
    from czero_core.retrieval_filters import StructuredFilters
    from czero_core.structured import StructuredSearchService

    service, sources, owner, registry = automatic
    saved = plain_definition(automatic)
    run = (service, sources, owner, registry, saved['id'])
    assert published_run(*run, collector(b'Checkpoint search evidence before publication'))['state'] == 'complete'
    original = sources.list(owner, external_key='f'*64)[0]
    service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))
    replacement = collector(b'Checkpoint search evidence after publication')
    SourceUpdater(service, sources, collector=replacement).tick()

    search = StructuredSearchService(service.database, service.access)
    filters = StructuredFilters(categories=('source', 'entity'))
    query = 'checkpoint search evidence'
    before = search.search(owner, query, filters=filters, mode='text')['hits']
    assert before[0]['citation']['version_id'] == str(original['current_version_id'])

    structured = search._structured

    def publish_during_search(*args):
        Worker(sources.database, registry).tick()
        assert sources.get(owner, original['id'])['current_version_id'] != original['current_version_id']
        return structured(*args)

    with monkeypatch.context() as patch:
        patch.setattr(search, '_structured', publish_during_search)
        with pytest.raises(ContentSuperseded):
            search.search(owner, query, filters=filters, mode='text')

    assert published_run(*run, replacement)['state'] == 'complete'
    current = sources.get(owner, original['id'])['current_version_id']
    after = search.search(owner, query, filters=filters, mode='text')['hits']
    assert after[0]['citation']['version_id'] == str(current)
    assert after[0]['citation']['body'] == 'Checkpoint search evidence after publication'


@pytest.mark.parametrize('kind', ['github', 'website'])
@pytest.mark.parametrize('cleanup_stage', [False, True])
def test_fresh_collection_recovers_failed_plain_stage(automatic, kind, cleanup_stage):
    service, sources, owner, registry = automatic
    saved = plain_definition(automatic, kind)
    run = (service, sources, owner, registry, saved['id'])

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    assert published_run(*run, collector())['state'] == 'complete'
    source = sources.list(owner, external_key='f'*64)[0]
    original = sources.document(owner, source['current_version_id'])
    old_chunk = sources.chunks(owner, original['id'])[0]
    previous_success = service.list(owner)[0]['last_success_at']
    enqueue()
    failed = published_run(*run, collector(b' \n\t'))
    assert (failed['state'], failed['error_code']) == ('blocked', 'source_extraction_failed')
    assert service.list(owner)[0]['last_success_at'] == previous_success
    stage = sources.versions(owner, source['id'])[0]
    assert stage['state'] == 'failed' and stage['error_code'] == 'no_text'
    if cleanup_stage:
        with service.database.engine.begin() as writer:
            writer.execute(text("UPDATE c0_source_versions SET created_at=now()-interval '25 hours' WHERE id=:id"),
                           {'id': stage['id']})
        Worker(service.database, registry).tick()
        assert stage['id'] not in {version['id'] for version in sources.versions(owner, source['id'])}

    def corrected(*args):
        fixed, _, _ = collector(b'Corrected original evidence')()
        return [*fixed, {**fixed[0], 'key': 'e'*64, 'body': b'Another selected item'}], {}, True

    assert enqueue()['id'] != str(failed['id'])
    SourceUpdater(service, sources, collector=corrected).tick()
    assert service.runs(owner, saved['id'])[0]['state'] == 'pending'
    assert sources.citation(owner, old_chunk['id'])['body'] == old_chunk['body']
    assert published_run(*run, corrected)['state'] == 'complete'
    current = sources.get(owner, source['id'])
    assert sources.document(owner, current['current_version_id'])['body'] == 'Corrected original evidence'
    sibling = sources.list(owner, external_key='e'*64)[0]
    assert sources.document(owner, sibling['current_version_id'])['body'] == 'Another selected item'
    assert service.list(owner)[0]['last_success_at'] > previous_success


@pytest.mark.parametrize('kind', ['github', 'website'])
@pytest.mark.parametrize('legacy_cursor', [False, True])
def test_plain_collection_exits_pending_after_terminal_extraction_job(automatic, kind, legacy_cursor):
    from datetime import datetime, timezone
    from czero_core.jobs import default_registry

    service, sources, owner, registry = automatic
    saved = plain_definition(automatic, kind)
    run = (service, sources, owner, registry, saved['id'])

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    assert published_run(*run, collector())['state'] == 'complete'
    source = sources.list(owner, external_key='f'*64)[0]
    previous_success = service.list(owner)[0]['last_success_at']
    update = enqueue()
    fetch = collector(b'Complete replacement after worker recovery')
    updater = SourceUpdater(service, sources, collector=fetch)
    updater.tick()
    updater.tick()
    stage = sources.versions(owner, source['id'])[0]
    assert stage['state'] == 'queued' and stage['job_state'] == 'queued'
    assert service.runs(owner, saved['id'])[0]['state'] == 'pending'

    # Pause the worker between its claim and execution to observe a running job.
    worker = Worker(service.database, default_registry())
    with service.database.engine.connect() as connection:
        with connection.begin():
            if legacy_cursor:
                connection.execute(text("UPDATE c0_source_update_runs SET cursor=cursor-'awaiting_publication' WHERE id=:id"),
                                   {'id': update['id']})
            job = worker._claim(connection, datetime.now(timezone.utc))
        assert job['id'] == stage['job_id']
        updater.tick()
        assert service.runs(owner, saved['id'])[0]['state'] == 'pending'
        # Without the extraction handler, only the job terminates.
        worker._execute(connection, job)
    stage = sources.versions(owner, source['id'])[0]
    assert stage['state'] == 'queued' and stage['job_state'] == 'failed'
    updater.tick()
    blocked = service.runs(owner, saved['id'])[0]
    assert str(blocked['id']) == update['id']
    assert (blocked['state'], blocked['error_code']) == ('blocked', 'source_extraction_failed')
    assert service.list(owner)[0]['last_success_at'] == previous_success
    assert sources.get(owner, source['id'])['current_version_id'] == source['current_version_id']

    assert enqueue()['id'] != str(blocked['id'])
    assert published_run(*run, fetch)['state'] == 'complete'
    current = sources.get(owner, source['id'])
    assert current['current_version_id'] != stage['id']
    assert sources.document(owner, current['current_version_id'])['body'] == 'Complete replacement after worker recovery'


@pytest.mark.parametrize('parallel', [False, True])
def test_plain_collection_keeps_manual_extraction_retry_started_during_fetch(automatic, parallel):
    from czero_core.extraction_queue import ExtractionQueue, ExtractionWorker
    from czero_core.jobs import default_registry

    service, sources, owner, registry = automatic
    saved = plain_definition(automatic)
    run = (service, sources, owner, registry, saved['id'])

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    assert published_run(*run, collector())['state'] == 'complete'
    source = sources.list(owner, external_key='f'*64)[0]
    enqueue()
    updater = SourceUpdater(service, sources, collector=collector(b'Pending original'))
    updater.tick()
    Worker(service.database, default_registry()).tick()
    updater.tick()
    assert service.runs(owner, saved['id'])[0]['state'] == 'blocked'
    stage = sources.versions(owner, source['id'])[0]
    enqueue()

    fetch = collector(b'Newer remote content')
    queue = ExtractionQueue(service.database, sources.access, sources.originals, enabled=True)
    extractions = []

    def retried(*args):
        attempt = sources.retry(owner, stage['id'], expected_generation=stage['generation'])
        if parallel:
            extractions.append(queue.enqueue(owner, attempt['id'], expected_generation=attempt['generation']))
        return fetch()

    SourceUpdater(service, sources, collector=retried).tick()
    versions = sources.versions(owner, source['id'])
    assert versions[0]['id'] == stage['id']
    assert versions[0]['job_state'] == ('succeeded' if parallel else 'queued')
    assert sources.get(owner, source['id'])['current_version_id'] == source['current_version_id']
    if parallel:
        assert queue.status(owner, extractions[0]['id'])['state'] == 'extracting'
        ExtractionWorker(queue).tick()
    else:
        Worker(service.database, registry).tick()
    assert sources.get(owner, source['id'])['current_version_id'] == stage['id']
    assert published_run(*run, fetch)['state'] == 'complete'
    current = sources.get(owner, source['id'])
    assert sources.document(owner, current['current_version_id'])['body'] == 'Newer remote content'


@pytest.mark.parametrize('legacy_cursor', [False, True])
def test_plain_collection_restarts_failed_frontier_with_terminal_stage(automatic, legacy_cursor):
    from czero_core.jobs import default_registry

    service, sources, owner, registry = automatic
    saved = plain_definition(automatic)
    run = (service, sources, owner, registry, saved['id'])
    assert published_run(*run, collector())['state'] == 'complete'
    source = sources.list(owner, external_key='f'*64)[0]
    action = {'expected_revision': 1, 'action': 'run'}
    failed = service.command(owner, saved['id'], **action, idempotency_key=str(uuid4()))
    SourceUpdater(service, sources, collector=collector(b'Pending original')).tick()
    Worker(service.database, default_registry()).tick()
    stage = sources.versions(owner, source['id'])[0]
    assert stage['state'] == 'queued' and stage['job_state'] == 'failed'
    with service.database.engine.begin() as writer:
        writer.execute(text('''UPDATE c0_source_update_runs SET state='failed',error_code='source_update_failed',
            finished_at=now(), cursor=CASE WHEN :legacy THEN cursor-'awaiting_publication'
                ELSE (cursor-'collection_complete') ||
                    jsonb_build_object('awaiting_publication', jsonb_build_object(CAST(:stage AS text), 'html')) END
            WHERE id=:id'''), {'id': failed['id'], 'legacy': legacy_cursor, 'stage': str(stage['id'])})

    successor = service.command(owner, saved['id'], **action, idempotency_key=str(uuid4()))
    assert successor != failed
    checkpoints = []

    def corrected(kind, config, cursor):
        checkpoints.append(dict(cursor))
        return collector(b'Recovered by restarting the traversal')()

    assert published_run(*run, corrected)['state'] == 'complete'
    assert checkpoints == [{}]
    current = sources.get(owner, source['id'])
    assert sources.document(owner, current['current_version_id'])['body'] == 'Recovered by restarting the traversal'


def test_plain_collection_requires_retirement_proof_for_missing_version(automatic):
    service, sources, owner, registry = automatic
    saved = plain_definition(automatic)
    assert published_run(service, sources, owner, registry, saved['id'], collector())['state'] == 'complete'
    with service.database.engine.begin() as writer:
        writer.execute(text('UPDATE c0_automatic_source_items SET version_id=:version WHERE definition_id=:id'),
                       {'id': saved['id'], 'version': uuid4()})
    service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    def unexpected(*args):
        pytest.fail('A missing version without a matching tombstone should block collection')

    SourceUpdater(service, sources, collector=unexpected).tick()
    blocked = service.runs(owner, saved['id'])[0]
    assert (blocked['state'], blocked['error_code']) == ('blocked', 'source_changed')


@pytest.mark.parametrize('phase', ['reconciliation', 'publication'])
def test_collection_checks_revocation_after_taking_content_mutex(automatic, monkeypatch, phase):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from czero_core import source_updates
    from czero_core.current_content import CONTENT_LOCK, content_lock

    service, sources, owner, registry = automatic
    access = sources.access
    key = uuid4()
    record_unadmitted(access, key, 'collection-editor')
    account = account_named(access, owner, 'collection-editor')
    access.set_role(owner, account['id'], Role.EDITOR)
    editor = access.resolve(identity(access, key, 'collection-editor'))
    saved = service.save(editor, name='Editor collection', kind='github',
        config={'repositories': ['synthetic/example']}, enabled=True, interval_seconds=None,
        idempotency_key=str(uuid4()))
    assert published_run(service, sources, owner, registry, saved['id'], collector())['state'] == 'complete'
    original = sources.list(owner, external_key='f'*64)[0]
    service.command(editor, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    authority_keys = {49372, 49378, 49379, 49382}
    before_content = []
    during_authorization = []
    waiting, collecting, allow_fetch = Event(), Event(), Event()
    expected_calls = 1 if phase == 'reconciliation' else 2

    def locks(connection):
        return set(connection.execute(text('''SELECT objid FROM pg_locks WHERE locktype='advisory'
            AND pid=pg_backend_pid() AND granted''')).scalars())

    def observe_lock(connection):
        before_content.append(locks(connection) & authority_keys)
        if len(before_content) == expected_calls:
            waiting.set()
        content_lock(connection)

    background_actor = service._background_actor

    def observe_authority(connection, row):
        held = locks(connection)
        if CONTENT_LOCK in held:
            during_authorization.append(held & authority_keys)
        return background_actor(connection, row)

    def changed(*args):
        if phase == 'publication':
            collecting.set()
            assert allow_fetch.wait(10)
        return collector(b'Unpublished content after revoked access')()

    monkeypatch.setattr(source_updates, 'content_lock', observe_lock)
    monkeypatch.setattr(service, '_background_actor', observe_authority)
    updater = SourceUpdater(service, sources, collector=changed)
    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            if phase == 'publication':
                updating = pool.submit(updater.tick)
                assert collecting.wait(10)
            with service.database.engine.begin() as blocker:
                content_lock(blocker)
                if phase == 'reconciliation':
                    updating = pool.submit(updater.tick)
                allow_fetch.set()
                assert waiting.wait(10)
                assert before_content == [set()] * expected_calls
                access.set_role(owner, editor.user_id, None)
            assert updating.result(timeout=10) == 1
        finally:
            allow_fetch.set()

    assert during_authorization == [authority_keys] * expected_calls
    blocked = service.runs(owner, saved['id'])[0]
    assert (blocked['state'], blocked['error_code']) == ('blocked', 'authority_changed')
    assert sources.get(owner, original['id'])['current_version_id'] == original['current_version_id']
    assert len(sources.versions(owner, original['id'])) == 1


def test_remote_retry_after_is_honored_without_installing_another_schedule(automatic):
    from datetime import datetime,timedelta,timezone
    from czero_core.source_http import FetchError
    service,sources,owner,_=automatic;saved=definition(automatic)
    retry_at=datetime.now(timezone.utc)+timedelta(hours=1)
    def limited(*args):raise FetchError('source_http_429',retry_at.isoformat())
    SourceUpdater(service,sources,collector=limited).tick()
    row=service.list(owner)[0]
    assert row['next_run_at']>=retry_at
    assert service.runs(owner,saved['id'])[0]['error_code']=='source_http_429'


def test_permanent_collection_denial_blocks_automatic_retries(automatic):
    from czero_core.source_http import CollectionError
    service,sources,owner,_=automatic;saved=definition(automatic)
    def denied(*args):raise CollectionError('source_private_destination_denied')
    updater=SourceUpdater(service,sources,collector=denied)
    updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='blocked'
    assert service.list(owner)[0]['next_run_at'] is None
    assert updater.tick()==0


def test_transient_retries_are_bounded_per_scheduled_occurrence(automatic):
    from czero_core.source_http import FetchError
    service,sources,owner,_=automatic;saved=definition(automatic)
    def unavailable(*args):raise FetchError('source_http_503')
    updater=SourceUpdater(service,sources,collector=unavailable)
    for attempt in range(5):
        if attempt:
            with service.database.engine.begin() as c:
                c.execute(text('UPDATE c0_automatic_sources SET next_run_at=now() WHERE id=:id'),{'id':saved['id']})
        updater.tick()
    with service.database.engine.connect() as c:
        delay=c.execute(text('SELECT extract(epoch FROM next_run_at-now()) FROM c0_automatic_sources WHERE id=:id'),{'id':saved['id']}).scalar_one()
        assert 3500<delay<=3600
    assert len(service.runs(owner,saved['id']))==5


def test_concurrent_workers_claim_one_source_run(automatic):
    from concurrent.futures import ThreadPoolExecutor
    service,_,owner,_=automatic;definition(automatic)
    with ThreadPoolExecutor(max_workers=2) as pool:
        claims=list(pool.map(lambda _:service.claim(),range(2)))
    assert sum(row is not None for row in claims)==1


def test_regranting_editor_does_not_revive_old_background_authority(automatic):
    service,sources,owner,_=automatic;acl=sources.access;key=uuid4()
    record_unadmitted(acl,key,'source-editor')
    account=account_named(acl,owner,'source-editor')
    acl.set_role(owner,account['id'],Role.EDITOR)
    editor=acl.resolve(identity(acl,key,'source-editor'))
    saved=service.save(editor,name='Owned public source',kind='github',config={'repositories':['synthetic/example']},enabled=True,interval_seconds=3600,idempotency_key=str(uuid4()))
    claimed=service.claim()
    acl.set_role(owner,account['id'],Role.READER)
    acl.set_role(owner,account['id'],Role.EDITOR)
    with service.database.engine.begin() as c:
        with pytest.raises(PermissionDenied):service.fenced(c,claimed)
    assert str(claimed['id'])==saved['id']


def test_expired_collection_cannot_publish_or_block_the_recovering_run(automatic):
    service,sources,owner,_=automatic;saved=definition(automatic);leases=[]
    def expired(*args):
        with service.database.engine.begin() as c:
            leases.append(c.execute(text("UPDATE c0_source_update_runs SET lease_until=clock_timestamp()-interval '1 second' WHERE definition_id=:id AND state='running' RETURNING lease"),{'id':saved['id']}).scalar_one())
        return collector()()
    SourceUpdater(service,sources,collector=expired).tick()
    resumed=service.claim()
    assert resumed and resumed['lease']!=leases[0]
    assert service.documents(owner,saved['id'])==[]


def test_run_order_and_resume_do_not_depend_on_wall_clock(automatic):
    service,sources,owner,_=automatic;saved=definition(automatic)
    def partial(*args):return [],{'page':2},False
    SourceUpdater(service,sources,collector=partial).tick()
    with service.database.engine.begin() as c:
        first=c.execute(text("UPDATE c0_source_update_runs SET state='partial',created_at=now()+interval '1 day' WHERE definition_id=:id RETURNING id"),{'id':saved['id']}).scalar_one()
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    def complete(*args):return [],{},True
    updater=SourceUpdater(service,sources,collector=complete);updater.tick();updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='complete'
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    assert service.claim()['cursor']=={}
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT cursor FROM c0_source_update_runs WHERE id=:id'),{'id':first}).scalar_one()=={}


def test_checkpoints_are_moved_and_old_run_metadata_is_bounded(automatic):
    service,sources,owner,_=automatic;saved=definition(automatic)
    def partial(*args):return [],{'page':2},False
    SourceUpdater(service,sources,collector=partial).tick()
    with service.database.engine.begin() as c:
        first=c.execute(text("UPDATE c0_source_update_runs SET state='partial',created_at=now()-interval '40 days' WHERE definition_id=:id RETURNING id"),{'id':saved['id']}).scalar_one()
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    with service.database.engine.connect() as c:
        assert c.execute(text("SELECT count(*) FROM c0_source_update_runs WHERE definition_id=:id AND cursor<>'{}'"),{'id':saved['id']}).scalar_one()==1
    service._prune_runs()
    assert len(service.runs(owner,saved['id']))==1
    with service.database.engine.begin() as c:
        c.execute(text("UPDATE c0_source_update_runs SET state='complete',cursor='{}',created_at=now()-interval '40 days' WHERE definition_id=:id"),{'id':saved['id']})
    service._prune_runs()
    assert len(service.runs(owner,saved['id']))==1


def test_personal_editor_background_authority_stays_in_its_owned_space(personal):
    native,admin,provider,_,login,_=personal
    owner=provision(personal)
    actor=login(owner['directory_id'])
    service=AutomaticSourceService(native.database,native.access)
    selected=service.in_space(owner['space_id'])
    args=dict(name='Public original',kind='github',config={'repositories':['synthetic/example']},
              enabled=True,interval_seconds=3600,idempotency_key=str(uuid4()))
    with pytest.raises(PermissionDenied):service.save(actor,**args)
    saved=selected.save(actor,**args)
    claimed=service.claim()
    with service.database.engine.begin() as c:
        assert selected.fenced(c,claimed).role is Role.EDITOR
    native.reconcile_directory(provider_id=provider,entries=[],complete=True)
    with service.database.engine.begin() as c:
        with pytest.raises(PermissionDenied):selected.fenced(c,claimed)
    assert selected.runs(admin,saved['id'])[0]['state']=='running'


@pytest.mark.parametrize('existing',[False,True])
@pytest.mark.parametrize('stop',['pause','revoke','remove'])
def test_staged_publication_is_fenced_and_explicit_resume_keeps_source_id(automatic,existing,stop):
    service,sources,owner,registry=automatic
    acl=sources.access;key=uuid4();record_unadmitted(acl,key,'publication-editor')
    account=account_named(acl,owner,'publication-editor');acl.set_role(owner,account['id'],Role.EDITOR)
    editor=acl.resolve(identity(acl,key,'publication-editor'))
    args=dict(name='Fenced public original',kind='github',config={'repositories':['synthetic/example']},
              enabled=True,interval_seconds=3600)
    saved=service.save(editor,**args,idempotency_key=str(uuid4()))
    if existing:
        updater=SourceUpdater(service,sources,collector=collector());updater.tick()
        Worker(service.database,registry).tick();updater.tick()
        service.command(editor,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    SourceUpdater(service,sources,collector=collector(b'# Replacement\n\nComplete replacement.')).tick()
    with service.database.engine.connect() as c:
        staged=dict(c.execute(text('SELECT * FROM c0_automatic_source_items WHERE definition_id=:id'),{'id':saved['id']}).mappings().one())
        previous=c.execute(text('SELECT current_version_id FROM c0_sources WHERE id=:id'),{'id':staged['source_id']}).scalar_one()
    if stop in ('pause','remove'):service.command(editor,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action=stop)
    else:acl.set_role(owner,account['id'],Role.READER)
    for _ in range(2):Worker(service.database,registry).tick()
    assert sources.get(owner,staged['source_id'])['current_version_id']==previous
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT 1 FROM c0_source_versions WHERE id=:id'),{'id':staged['version_id']}).scalar_one_or_none() is None
    assert not sources.originals.path(staged['version_id']).exists()
    if stop=='remove':
        sources._test_retained=staged['source_id']
        return
    acl.set_role(owner,account['id'],Role.EDITOR)
    editor=acl.resolve(identity(acl,key,'publication-editor'))
    service.save(editor,**args,identifier=saved['id'],expected_revision=2 if stop=='pause' else 1,idempotency_key=str(uuid4()))
    updater=SourceUpdater(service,sources,collector=collector(b'# Resumed\n\nFresh authorized content.'))
    updater.tick();Worker(service.database,registry).tick();updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='complete'
    result=service.documents(owner,saved['id'])
    assert len(result)==1 and result[0]['id']==staged['source_id']
    assert '_automatic_source_revision' not in sources.get(owner,staged['source_id'])['metadata']


def test_forged_stage_metadata_cannot_cancel_another_definition(automatic):
    from czero_core.automatic_sources import guard_publication
    service,sources,owner,registry=automatic;saved=definition(automatic)
    SourceUpdater(service,sources,collector=collector()).tick()
    forged=sources.ingest_text(owner,title='Unmanaged fake marker',body='Manually submitted text.',
        metadata={'automatic_source_id':saved['id'],'_automatic_source_revision':1},idempotency_key=str(uuid4()))
    automatic[1]._test_retained=UUID(forged['source_id'])
    with service.database.engine.begin() as c:
        version=c.execute(text('SELECT * FROM c0_source_versions WHERE id=:id'),{'id':forged['id']}).mappings().one()
        assert guard_publication(c,version,service.access) is None
        assert c.execute(text('SELECT publication_metadata FROM c0_source_versions WHERE id=:id'),{'id':forged['id']}).scalar_one()==version['publication_metadata']
        assert c.execute(text('SELECT state FROM c0_source_versions WHERE id=(SELECT version_id FROM c0_automatic_source_items WHERE definition_id=:id)'),{'id':saved['id']}).scalar_one()=='queued'
    assert service.runs(owner,saved['id'])[0]['state']=='pending'
    with service.database.engine.begin() as c:
        registry.get('source.extract').execute(c,{'version_id':forged['id']})
    assert sources.get(owner,forged['source_id'])['metadata']['_automatic_source_revision']==1


@pytest.mark.parametrize('revoke',[False,True])
def test_parallel_extraction_rechecks_native_authority_before_publication(automatic,revoke):
    from czero_core.extraction import extract_isolated
    from czero_core.extraction_queue import ExtractionQueue
    service,sources,owner,_=automatic
    acl=sources.access;key=uuid4();record_unadmitted(acl,key,'pool-editor')
    account=account_named(acl,owner,'pool-editor');acl.set_role(owner,account['id'],Role.EDITOR)
    editor=acl.resolve(identity(acl,key,'pool-editor'))
    saved=service.save(editor,name='Pool original',kind='github',config={'repositories':['synthetic/example']},
        enabled=True,interval_seconds=3600,idempotency_key=str(uuid4()))
    updater=SourceUpdater(service,sources,collector=collector());updater.tick()
    with service.database.engine.connect() as c:
        item=dict(c.execute(text('SELECT * FROM c0_automatic_source_items WHERE definition_id=:id'),{'id':saved['id']}).mappings().one())
    queue=ExtractionQueue(service.database,acl,sources.originals,enabled=True)
    run=queue.enqueue(owner,item['version_id'],expected_generation=1)
    updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='pending'
    claim=queue.claim()
    result=extract_isolated(sources.originals.check(claim.original),claim.original['media_type'])
    assert queue.complete(claim,result)
    updater.tick()
    assert service.runs(owner,saved['id'])[0]['state']=='pending'
    if revoke:acl.set_role(owner,account['id'],Role.READER)
    assert queue.publish(run['id']) is (not revoke)
    current=sources.get(owner,item['source_id'])['current_version_id']
    if revoke:
        assert current is None
        with service.database.engine.connect() as c:
            assert c.execute(text('SELECT count(*) FROM c0_extraction_units WHERE run_id=:id'),{'id':run['id']}).scalar_one()==0
        assert service.runs(owner,saved['id'])[0]['state']=='blocked'
    else:
        assert current==item['version_id']
        updater.tick()
        assert service.runs(owner,saved['id'])[0]['state']=='complete'


def test_manual_metadata_edit_before_extraction_cannot_be_overwritten(automatic):
    service,sources,owner,registry=automatic;saved=definition(automatic)
    updater=SourceUpdater(service,sources,collector=collector());updater.tick()
    Worker(service.database,registry).tick();updater.tick()
    stored=service.documents(owner,saved['id'])[0]
    previous=sources.get(owner,stored['id'])
    service.command(owner,saved['id'],expected_revision=1,idempotency_key=str(uuid4()),action='run')
    SourceUpdater(service,sources,collector=collector(b'Automatic replacement waiting for extraction.')).tick()
    current=sources.get(owner,stored['id'])
    sources.ingest_text(owner,title='Manually retitled',body=collector()()[0][0]['body'].decode(),
        media_type='text/markdown',source_id=stored['id'],expected_revision=current['revision'],idempotency_key=str(uuid4()))
    Worker(service.database,registry).tick()
    assert sources.get(owner,stored['id'])['title']=='Manually retitled'
    assert sources.get(owner,stored['id'])['current_version_id']==previous['current_version_id']
    assert service.runs(owner,saved['id'])[0]['state']=='blocked'


@pytest.fixture
def website_pdf(tmp_path, request):
    listing_tag = getattr(request, 'param', 'article')
    from pathlib import Path
    from runpy import run_path
    from czero_core.source_collectors import collect

    origin = 'https://publisher.example.org'
    listing = origin + '/notices'
    notice = origin + '/files/notice.pdf'
    second = origin + '/files/other.pdf'
    generate = run_path(str(Path(__file__).resolve().parents[1] / 'fixtures/evidence/pipeline/generate.py'))['pdf']
    files = {}
    etags = {}
    requests = []

    def update(label, pages, *, url=notice, etag=None):
        path = tmp_path / label
        generate(path, pages)
        files[url] = path.read_bytes()
        if etag:
            etags[url] = etag
        else:
            etags.pop(url, None)
        return files[url]

    class Fetch:
        requests = 0
        downloaded = 0

        def response(self, url, *, validate_url=None, **options):
            if validate_url:
                validate_url(url)
            self.requests += 1
            requests.append(url)
            if url == origin + '/robots.txt':
                body, media = b'User-agent: *\nAllow: /', 'text/plain'
            elif url == listing:
                links = ''.join(f'<a href="{target}">Notice</a>' for target in [notice, '/files/notice.pdf#featured', *[target for target in files if target != notice]])
                body, media = f'<{listing_tag}><h1>Notices</h1>{links}</{listing_tag}>'.encode(), 'text/html'
            else:
                body, media = files[url], 'application/pdf'
                validator = (options.get('first_request_headers') or {}).get('If-None-Match')
                if validator and validator == etags.get(url):
                    return b'', url, '', {'status': 304, 'etag': validator}
            self.downloaded += len(body)
            return body, url, media, {'status': 200, 'etag': etags.get(url)}

        def close(self):
            pass

    def collector(kind, config, cursor, **options):
        return collect(kind, config, cursor, fetcher=Fetch(), **options)

    config = {'website': {'seeds': [listing], 'allowed_roots': [listing]}, 'max_items': 1,
              'attachments': {'allowed_roots': [origin + '/files']}}
    return config, collector, update, notice, second, requests


def published_run(service, sources, owner, registry, definition_id, collect_pdf, *, queue=None):
    from czero_core.extraction_queue import ExtractionWorker

    # Recreate the updater between ticks to exercise persisted continuation.
    for _ in range(14):
        SourceUpdater(service, sources, collector=collect_pdf, extraction_queue=queue).tick()
        Worker(sources.database, registry).tick()
        if queue:
            ExtractionWorker(queue).tick(max_units=4)
        result = service.runs(owner, definition_id)[0]
        if result['state'] not in ('queued', 'running', 'pending'):
            return result
    pytest.fail('Automatic publication failed to reach a terminal state')


def test_website_pdf_continuation_readback_and_failed_replacement(automatic, website_pdf, monkeypatch):
    import hashlib
    from czero_core.current_content import ContentSuperseded
    from czero_core.extraction_queue import ExtractionQueue
    from czero_core.extraction_status import reconciliation

    service, sources, owner, registry = automatic
    config, collect_pdf, update, notice, second, requests = website_pdf
    first = update('first.pdf', ['Synthetic notice original'], etag='"synthetic-v1"')
    update('other.pdf', ['Independent synthetic act'], url=second)
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    params = (service, sources, owner, registry, saved['id'], collect_pdf)
    run = published_run(*params)
    assert run['state'] == 'complete'
    assert run['diagnostics']['pdf'] == {'new': 2, 'fetched': 2, 'published': 2, 'selected': 2}
    assert requests.count(notice) == 1
    assert len(service.documents(owner, saved['id'])) == 3
    doc = next(row for row in service.documents(owner, saved['id']) if row['title'] == 'notice.pdf')
    before = sources.get(owner, doc['id'])
    current = before['current_version_id']
    path, version = sources.original(owner, current)
    assert path.read_bytes() == first and version['content_hash'] == hashlib.sha256(first).hexdigest()
    evidence = sources.document(owner, current)
    assert 'Synthetic notice original' in evidence['body']
    citation = sources.citation(owner, sources.chunks(owner, evidence['id'])[0]['id'])
    assert citation['version_id'] == current and citation['locations'][0]['index'] == 1

    def run_again():
        service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))
        return published_run(*params)

    assert run_again()['diagnostics']['pdf'] == {'fetched': 1, 'not_modified': 1, 'unchanged': 2, 'selected': 2}
    assert sources.get(owner, doc['id']) == before
    check_original = sources.originals.check
    missing = False

    def lose_after_first_check(row):
        nonlocal missing
        original = check_original(row)
        if not missing and row['id'] == current:
            original.unlink()
            missing = True
        return original

    with monkeypatch.context() as patch:
        patch.setattr(sources.originals, 'check', lose_after_first_check)
        assert run_again()['error_code'] == 'website_retained_original_missing'
    assert run_again()['diagnostics']['pdf']['restored_original'] == 1
    assert sources.get(owner, doc['id']) == before
    assert sources.original(owner, current)[0].read_bytes() == first

    update('mixed.pdf', ['Synthetic unpublished marker', 'SCAN'])
    failed = run_again()
    assert failed['state'] == 'partial'
    assert failed['diagnostics']['reasons']['unsupported_scan'] == 1
    assert sources.get(owner, doc['id'])['current_version_id'] == current
    assert not any('unpublished marker' in hit['body'] for hit in sources.search(owner, 'Synthetic unpublished marker'))
    queue = ExtractionQueue(sources.database, sources.access, sources.originals)
    diagnostic = next(row for row in reconciliation(queue, owner) if row['source_id'] == UUID(str(doc['id'])))
    assert diagnostic['state'] == 'failed' and diagnostic['current_available']
    assert diagnostic['next_step'] == 'reacquire_original'
    assert run_again()['state'] == 'partial'

    before_repair = sources.get(owner, doc['id'])
    sources.originals.path(current).unlink()
    assert update('first.pdf', ['Synthetic notice original']) == first
    restored = run_again()
    assert restored['state'] == 'complete'
    assert restored['diagnostics']['pdf']['restored_original'] == 1
    assert sources.get(owner, doc['id']) == before_repair
    assert sources.original(owner, current)[0].read_bytes() == first

    updated = update('replacement.pdf', ['Synthetic replacement evidence'])
    assert run_again()['state'] == 'complete'
    new_version = sources.get(owner, doc['id'])['current_version_id']
    assert new_version != current
    assert sources.original(owner, new_version)[0].read_bytes() == updated
    with pytest.raises(ContentSuperseded):
        sources.citation(owner, citation['chunk_id'])


@pytest.mark.parametrize('remote', ['changed', 'reverted'])
@pytest.mark.parametrize('legacy_checkpoint', [False, True])
@pytest.mark.parametrize('retry_completed', [False, True])
def test_website_collection_rechecks_attachment_retry_after_fetch(
        automatic, website_pdf, remote, legacy_checkpoint, retry_completed):
    import json
    from czero_core.jobs import default_registry
    from czero_core.source_collectors import attachment_key

    service, sources, owner, registry = automatic
    config, fetch, update, notice, _, _ = website_pdf
    old_bytes = update('original.pdf', ['Previously published attachment'])
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    params = (service, sources, owner, registry, saved['id'])
    assert published_run(*params, fetch)['state'] == 'complete'
    source = sources.list(owner, external_key=attachment_key(notice))[0]
    original = source['current_version_id']
    update('retry.pdf', ['Attachment awaiting extraction retry'])

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    failed = enqueue()
    updater = SourceUpdater(service, sources, collector=fetch)
    for _ in range(10):
        updater.tick()
        stage = sources.versions(owner, source['id'])[0]
        if stage['id'] != original and stage['state'] == 'queued':
            break
    else:
        pytest.fail('Attachment did not reach extraction')
    with service.database.engine.connect() as connection:
        old_cursor = connection.execute(text('''SELECT cursor-'attachment_progress_checkpoint'-'awaiting_publication'
            FROM c0_source_update_runs WHERE id=:id'''), {'id': failed['id']}).scalar_one()
    Worker(service.database, default_registry()).tick()
    assert published_run(*params, fetch)['state'] == 'partial'

    run = enqueue()
    if legacy_checkpoint:
        with service.database.engine.begin() as writer:
            writer.execute(text('UPDATE c0_source_update_runs SET cursor=CAST(:cursor AS jsonb) WHERE id=:id'),
                           {'id': run['id'], 'cursor': json.dumps(old_cursor)})
    if remote == 'reverted':
        assert update('original.pdf', ['Previously published attachment']) == old_bytes
        expected = old_bytes
    else:
        expected = update('changed.pdf', ['New remote attachment'])

    retries = []

    def fetch_and_retry(kind, config, cursor, **options):
        items, following, complete = fetch(kind, config, cursor, **options)
        if any(item['key'] == attachment_key(notice) for item in items) and not retries:
            retries.append(sources.retry(owner, stage['id'], expected_generation=stage['generation']))
            if retry_completed:
                Worker(service.database, registry).tick()
                assert sources.get(owner, source['id'])['current_version_id'] == stage['id']
        return items, following, complete

    updater = SourceUpdater(service, sources, collector=fetch_and_retry)
    for _ in range(10):
        updater.tick()
        if retries:
            break
    assert len(retries) == 1
    current_stage = sources.versions(owner, source['id'])[0]
    assert current_stage['id'] == stage['id']
    assert current_stage['generation'] == retries[0]['generation']
    assert service.runs(owner, saved['id'])[0]['state'] == 'pending'
    current = sources.get(owner, source['id'])['current_version_id']
    assert current == (stage['id'] if retry_completed else original)
    if not retry_completed:
        assert current_stage['job_state'] == 'queued'
        Worker(service.database, registry).tick()
        assert sources.get(owner, source['id'])['current_version_id'] == stage['id']

    assert published_run(*params, fetch)['state'] == 'complete'
    final = sources.get(owner, source['id'])['current_version_id']
    assert sources.original(owner, final)[0].read_bytes() == expected


@pytest.mark.parametrize('legacy_successor', [False, True])
def test_website_interrupted_continuation_keeps_reconciled_pdf_failure(automatic, website_pdf, legacy_successor):
    from czero_core.source_http import CollectionError

    service, sources, owner, registry = automatic
    config, collect_pdf, update, notice, second, _ = website_pdf
    update('notice.pdf', ['Synthetic notice'])
    update('original.pdf', ['Previously published attachment'], url=second)
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    params = (service, sources, owner, registry, saved['id'])

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    def interrupted(kind, config, cursor, **options):
        if second in cursor.get('attachment_seen', ()) and notice in cursor['attachment_pending']:
            raise CollectionError('website_collection_budget_stalled')
        return collect_pdf(kind, config, cursor, **options)

    assert published_run(*params, collect_pdf)['state'] == 'complete'
    previous_success = service.list(owner)[0]['last_success_at']
    assert previous_success is not None

    update('failed.pdf', ['Synthetic replacement', 'SCAN'], url=second)
    enqueue()
    first = published_run(*params, interrupted)
    assert first['state'] == 'partial' and first['error_code'] == 'website_collection_budget_stalled'
    assert first['diagnostics']['reasons'] == {'unsupported_scan': 1}
    enqueue()
    assert published_run(*params, interrupted)['error_code'] == 'website_collection_budget_stalled'

    successor = enqueue()
    if legacy_successor:
        with service.database.engine.begin() as writer:
            assert writer.execute(text('''UPDATE c0_source_update_runs SET diagnostics='{}',
                cursor=cursor-'attachment_progress_checkpoint' WHERE id=:id AND cursor<>'{}' RETURNING id'''),
                {'id': successor['id']}).scalar_one()
    continued = published_run(*params, collect_pdf)
    assert continued['state'] == 'partial'
    assert continued['error_code'] == 'website_collection_incomplete'
    assert continued['diagnostics']['reasons'] == {'unsupported_scan': 1}
    assert continued['diagnostics']['pdf']['failed'] == 1
    assert service.list(owner)[0]['last_success_at'] == previous_success

    update('recovered.pdf', ['Recovered attachment'], url=second)
    enqueue()
    recovered = published_run(*params, collect_pdf)
    assert recovered['state'] == 'complete'
    assert recovered['diagnostics']['reasons'] == {}
    assert service.list(owner)[0]['last_success_at'] > previous_success


def test_website_reconciliation_commit_failure_keeps_awaiting_stage(automatic, website_pdf):
    from sqlalchemy import event
    from czero_core.source_collectors import attachment_key

    service, sources, owner, registry = automatic
    config, fetch, update, _, second, _ = website_pdf
    update('notice.pdf', ['Synthetic notice'])
    update('original.pdf', ['Previously published attachment'], url=second)
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    params = (service, sources, owner, registry, saved['id'])
    assert published_run(*params, fetch)['state'] == 'complete'
    previous_success = service.list(owner)[0]['last_success_at']
    update('failed.pdf', ['Synthetic replacement', 'SCAN'], url=second)

    def enqueue():
        return service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    run = enqueue()
    updater = SourceUpdater(service, sources, collector=fetch)
    engine = service.database.engine

    def checkpoint():
        with engine.connect() as connection:
            return connection.execute(text('SELECT cursor,diagnostics FROM c0_source_update_runs WHERE id=:id'),
                                      {'id': run['id']}).one()

    for _ in range(10):
        updater.tick()
        Worker(service.database, registry).tick()
        with engine.connect() as connection:
            failed = connection.execute(text('''SELECT v.id FROM c0_automatic_source_items i
                JOIN c0_source_versions v ON v.id=i.version_id
                WHERE i.definition_id=:id AND i.external_key=:key AND v.state='failed' '''),
                {'id': saved['id'], 'key': attachment_key(second)}).scalar_one_or_none()
        if failed:
            break
    else:
        pytest.fail('Attachment did not reach a failed stage before reconciliation')

    before = checkpoint()
    assert str(failed) in before.cursor['awaiting_publication']
    saving = []
    rejected = []

    def capture(connection, cursor, statement, params, context, many):
        if 'UPDATE c0_source_update_runs SET diagnostics=' in statement:
            saving.append(connection)

    def reject_commit(connection):
        if saving and connection is saving[0] and not rejected:
            rejected.append(True)
            raise RuntimeError('Injected reconciliation commit failure')

    event.listen(engine, 'after_cursor_execute', capture)
    event.listen(engine, 'commit', reject_commit)
    try:
        updater.tick()
    finally:
        event.remove(engine, 'commit', reject_commit)
        event.remove(engine, 'after_cursor_execute', capture)
    assert rejected == [True]
    assert service.runs(owner, saved['id'])[0]['state'] == 'failed'
    assert checkpoint() == before

    enqueue()
    continued = published_run(*params, fetch)
    assert continued['state'] == 'partial'
    assert continued['diagnostics']['reasons'] == {'unsupported_scan': 1}
    assert service.list(owner)[0]['last_success_at'] == previous_success


def test_native_worker_hands_off_opted_in_website_pdf(automatic, website_pdf, monkeypatch, sources):
    from datetime import timedelta
    from pathlib import Path
    from runpy import run_module

    from czero_app.extraction_worker import main as extract
    from czero_core import source_collectors
    from czero_core.extraction_queue import ExtractionQueue
    from test_sources import upload

    service, source_service, owner, _ = automatic
    config, collect_pdf, update, *_ = website_pdf
    config['attachments']['page_queue'] = True
    original = update('first.pdf', ['Original page one', 'Original page two'])
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    unit = Path(__file__).resolve().parents[2] / 'imageroot/systemd/user/czero-worker.service'
    start = unit.read_text().split('ExecStart=', 1)[1].split('ExecStop=', 1)[0].split()

    def collect_from_fixture(kind, config, cursor, *, github_token, **options):
        return collect_pdf(kind, config, cursor, **options)

    monkeypatch.setattr(source_collectors, 'collect', collect_from_fixture)
    for name, value in {
        'CZERO_DATABASE_URL': os.environ['CZERO_TEST_DATABASE_URL'],
        'CZERO_SOURCE_DIR': str(source_service.originals.root),
        'CZERO_OIDC_ISSUER': source_service.access.issuer,
        'CZERO_OWNER_LDAP_UUID': str(source_service.access.owner_account_key),
        'CZERO_AUTH_PUBLIC_ORIGIN': '',
        'CZERO_RETRIEVAL_CONFIG_B64': '',
    }.items():
        monkeypatch.setenv(name, value)
    for name in tuple(os.environ):
        if name.startswith('CZERO_EXTRACTION_'):
            monkeypatch.delenv(name)

    def tick():
        with pytest.raises(SystemExit) as status:
            run_module(start[-1], run_name='__main__')
        assert status.value.code == 0
        return service.runs(owner, saved['id'])[0]

    def tick_until_terminal(*, consume=False):
        for _ in range(14):
            result = tick()
            if result['state'] not in ('queued', 'running', 'pending'):
                return result
            if consume:
                assert extract() == 0
        pytest.fail(f'Native source worker did not reach a terminal state: {result}')

    def configure(enabled):
        for name, value in {'CZERO_EXTRACTION_UNITS': enabled, 'CZERO_EXTRACTION_MAX_QUEUED_UNITS': '200'}.items():
            if '--env=' + name in start:
                monkeypatch.setenv(name, value)

    def replace_pdf(label):
        update('replacement.pdf', [label])
        service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))

    configure('1')
    result = tick_until_terminal(consume=True)
    assert result['state'] == 'complete', result
    document = next(row for row in service.documents(owner, saved['id']) if row['title'] == 'notice.pdf')
    current = source_service.get(owner, document['id'])['current_version_id']
    assert [item['index'] for item in source_service.document(owner, current)['locations']] == [1, 2]
    with source_service.database.engine.connect() as connection:
        assert connection.execute(text('SELECT expected_units FROM c0_extraction_runs WHERE version_id=:id'),
                                  {'id': current}).scalar_one() == 2

    configure('0')
    replace_pdf('Disabled replacement')
    result = tick_until_terminal()
    assert result['state'] == 'partial', (result['error_code'], result['diagnostics'])
    assert result['diagnostics']['reasons'] == {'extraction_units_disabled': 1}
    assert source_service.get(owner, document['id'])['current_version_id'] == current
    assert source_service.original(owner, current)[0].read_bytes() == original

    # Fill the configured 200 slots with another owned document.
    filler = upload(sources, update('filler.pdf', ['Queued filler'] * 200), filename='filler.pdf',
                    media_type='application/pdf', retain_original=True)
    queue = ExtractionQueue(source_service.database, source_service.access, source_service.originals, enabled=True)
    queued = queue.enqueue(owner, filler['id'], expected_generation=1)
    assert queued['expected_units'] == 200
    configure('1')
    replace_pdf('Capacity-limited replacement')
    for _ in range(8):
        result = tick()
        with source_service.database.engine.connect() as connection:
            now = connection.execute(text('SELECT clock_timestamp()')).scalar_one()
        if result['state'] == 'pending' and now < result['available_at'] <= now + timedelta(seconds=30):
            break
    else:
        pytest.fail(f'Full queue did not defer the PDF handoff: {result}')

    with source_service.database.engine.connect() as connection:
        staged = connection.execute(text('''
            SELECT v.id, v.state, EXISTS (
                SELECT 1 FROM c0_extraction_runs r WHERE r.version_id=v.id
            ) AS admitted
            FROM c0_automatic_source_items i JOIN c0_source_versions v ON v.id=i.version_id
            WHERE i.definition_id=:definition AND i.source_id=:source
        '''), {'definition': saved['id'], 'source': document['id']}).one()
    assert staged.id != current and staged.state == 'queued' and not staged.admitted
    assert source_service.get(owner, document['id'])['current_version_id'] == current
    assert source_service.original(owner, current)[0].read_bytes() == original


@pytest.mark.parametrize('pause', [False, True])
def test_website_pdf_page_queue_handoff_and_pause(automatic, website_pdf, pause):
    from czero_core.extraction_queue import ExtractionQueue, ExtractionWorker
    from czero_core.extraction_status import reconciliation

    service, sources, owner, registry = automatic
    config, collect_pdf, update, *_ = website_pdf
    config['attachments']['page_queue'] = True
    update('first.pdf', ['Native page one', 'Native page two'])
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    queue = ExtractionQueue(sources.database, sources.access, sources.originals, enabled=True)
    params = (service, sources, owner, registry, saved['id'], collect_pdf)
    updater = SourceUpdater(service, sources, collector=collect_pdf, extraction_queue=queue)
    updater.tick()  # Commit the listing.
    Worker(sources.database, registry).tick()
    updater.tick()  # Commit a queue-only PDF version.
    doc = next(row for row in service.documents(owner, saved['id']) if row['title'] == 'notice.pdf')
    assert sources.get(owner, doc['id'])['current_version_id'] is None
    Worker(sources.database, registry).tick()
    assert sources.get(owner, doc['id'])['current_version_id'] is None
    updater.tick()  # Resume and hand off the staged original.
    def diagnostic_state():
        return next(row['state'] for row in reconciliation(queue, owner)
                    if row['source_id'] == UUID(str(doc['id'])))

    assert diagnostic_state() == 'queued'
    claim = queue.claim()
    assert claim is not None
    assert diagnostic_state() == 'running'
    if pause:
        service.command(owner, saved['id'], expected_revision=1, action='pause', idempotency_key=str(uuid4()))
        assert not queue.fail(claim, 'parser_failed')
        assert service.runs(owner, saved['id'])[0]['state'] == 'cancelled'
        assert sources.get(owner, doc['id'])['current_version_id'] is None
    else:
        from czero_core.pdf_units import extract_page_isolated
        assert queue.complete(claim, extract_page_isolated(sources.originals.path(claim.version_id), claim.ordinal))
        ExtractionWorker(queue).tick(max_units=2)
        assert published_run(*params, queue=queue)['state'] == 'complete'
        current = sources.get(owner, doc['id'])['current_version_id']
        evidence = sources.document(owner, current)
        assert [location['index'] for location in evidence['locations']] == [1, 2]


@pytest.mark.parametrize('website_pdf', ['body'], indirect=True)
@pytest.mark.parametrize('attachment_include', [[], ['*']], ids=['suffix', 'glob'])
def test_website_pdf_publishes_from_listing_without_article(automatic, website_pdf, attachment_include):
    service, sources, owner, registry = automatic
    config, collect_pdf, update, *_ = website_pdf
    config['attachments']['include'] = attachment_include
    original = update('first.pdf', ['Selected PDF from plain listing'])
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    result = published_run(service, sources, owner, registry, saved['id'], collect_pdf)
    assert result['state'] == 'partial'
    assert result['diagnostics']['reasons'] == {'website_article_missing_or_javascript_only': 1}
    document, = service.documents(owner, saved['id'])
    current = sources.get(owner, document['id'])['current_version_id']
    assert sources.original(owner, current)[0].read_bytes() == original


def test_website_pdf_retries_after_page_queue_is_enabled(automatic, website_pdf):
    from czero_core.extraction_queue import ExtractionQueue

    service, sources, owner, registry = automatic
    config, collect_pdf, update, *_ = website_pdf
    config['attachments']['page_queue'] = True
    original = update('first.pdf', ['Native page one', 'Native page two'])
    saved = definition(automatic, kind='website', config=config, interval_seconds=None)
    params = (service, sources, owner, registry, saved['id'], collect_pdf)
    failed = published_run(*params)
    assert failed['state'] == 'partial'
    assert failed['diagnostics']['reasons'] == {'extraction_units_disabled': 1}
    doc = next(row for row in service.documents(owner, saved['id']) if row['title'] == 'notice.pdf')

    service.command(owner, saved['id'], expected_revision=1, action='run', idempotency_key=str(uuid4()))
    queue = ExtractionQueue(sources.database, sources.access, sources.originals, enabled=True)
    assert published_run(*params, queue=queue)['state'] == 'complete'
    current = sources.get(owner, doc['id'])['current_version_id']
    assert sources.original(owner, current)[0].read_bytes() == original
