# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression coverage for directory-bound import recovery."""
import os
import time
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from uuid import UUID, uuid4

import pytest
from sqlalchemy import text

from czero_core.access import AccessService
from czero_core.current_content import ContentSuperseded
from czero_core.database import SCHEMA_REVISION
from czero_core.identity import VerifiedIdentity
from czero_core.jobs import default_registry
from czero_core.migrate import migrate_database
from czero_core.personal_data import (
    PersonalDataConflict,
    PersonalDataService,
    inventory_candidates,
    queue_confirmed_removal,
    record_checkpoint,
)
from czero_core.sources import SourceService, register_source_handlers
from test_personal_core_compatibility import personal, provision, submit


pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def inventory_args(fixture, row, generation=1):
    service, _, _, instance, *_ = fixture
    return dict(service=service, owner_id=row['id'], generation=generation,
                connector='webtop', instance_id=instance)


def age_inventory(service):
    with service.database.engine.begin() as c:
        c.execute(text("UPDATE c0_personal_checkpoints SET last_inventory=now()-interval '6 minutes'"))


@pytest.mark.parametrize('case', ['replay', 'partial', 'generation'])
def test_inventory_needs_independent_complete_observation(personal, case):
    service, owner, provider, instance, *_ = personal
    row = provision(personal)
    target = submit(personal, row)
    previous_scan, next_scan = uuid4(), uuid4()
    args = inventory_args(personal, row)
    if case == 'partial':
        submit(personal, row, scan_id=previous_scan)
    previous_digest, _ = inventory_candidates(**args, scan_id=previous_scan)
    record_checkpoint(**args, cursor={'scan_id': str(previous_scan), 'inventory_hash': previous_digest},
                      status='reconciled', complete=True)
    age_inventory(service)

    if case == 'generation':
        services = {'webtop': str(instance), 'nethvoice': str(uuid4())}
        service.configure(owner, provider_id=provider, enabled=True, services=services, expected_generation=1)
        service.validate_binding(generation=2, provider_id=provider, services=services)
        args['generation'] = 2
    if case == 'replay':
        assert inventory_candidates(**args, scan_id=previous_scan)[1] == []
        record_checkpoint(**args, cursor={'scan_id': str(previous_scan), 'inventory_hash': previous_digest},
                          status='reconciled', complete=True)
        assert [x['source_id'] for x in inventory_candidates(**args, scan_id=next_scan)[1]] == [UUID(target['source_id'])]
        return

    digest, _ = inventory_candidates(**args, scan_id=next_scan)
    record_checkpoint(**args, cursor={'scan_id': str(next_scan), 'inventory_hash': digest}, status='partial')
    assert inventory_candidates(**args, scan_id=next_scan)[1] == []
    record_checkpoint(**args, cursor={'scan_id': str(next_scan), 'inventory_hash': digest},
                      status='reconciled', complete=True)
    last_scan = uuid4()
    assert inventory_candidates(**args, scan_id=last_scan)[1] == []
    age_inventory(service)
    assert [x['source_id'] for x in inventory_candidates(**args, scan_id=last_scan)[1]] == [UUID(target['source_id'])]


def publish(service, registry, staged):
    with service.database.engine.begin() as c:
        return registry.get('source.extract').execute(c, {'version_id': staged['version_id']})


def test_byte_identical_reappearance_after_same_generation_removal(personal):
    service, _, _, _, login, registry = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    first = submit(personal, row)
    assert publish(service, registry, first)['state'] == 'ready'
    queue_confirmed_removal(**inventory_args(personal, row), remote_key='INBOX/42')
    assert service.cleanup() == 1
    assert service.cleanup() == 0

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: submit(personal, row), range(2)))
    assert sorted(result['state'] for result in results) == ['staged', 'unchanged']
    second = next(result for result in results if result['state'] == 'staged')
    assert all(result['source_id'] == second['source_id'] for result in results)
    assert second['source_id'] != first['source_id']
    assert publish(service, registry, second)['state'] == 'ready'
    assert submit(personal, row) == {'state': 'unchanged', 'source_id': second['source_id']}
    selected = service.sources.in_space(row['space_id'])
    with pytest.raises(ContentSuperseded):
        selected.document(actor, first['version_id'])
    selected.delete(actor, second['source_id'], expected_revision=1)
    assert submit(personal, row)['state'] == 'excluded'


@pytest.mark.parametrize('block_before_staging', [True, False])
def test_configured_owner_with_historical_block_can_import(personal, block_before_staging):
    service, admin, _, _, login, _ = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    if not block_before_staging:
        staged = submit(personal, row)
    service.access.set_role(admin, actor.user_id, None)
    with pytest.raises(PersonalDataConflict):
        submit(personal, row)

    key = UUID(row['directory_id'])
    issuer = service.access.issuer
    access = AccessService(service.database, issuer, key)
    owner = access.resolve(VerifiedIdentity(issuer, str(key), str(key), 'owner', 'Owner', time.time()+300))
    registry = default_registry()
    originals = service.sources.originals
    register_source_handlers(registry, service.database, originals, access=access)
    sources = SourceService(service.database, access, registry, originals)
    current = PersonalDataService(service.database, access, sources)
    if block_before_staging:
        staged = submit((current, *personal[1:]), row)
    assert publish(current, registry, staged)['state'] == 'ready'
    assert sources.in_space(row['space_id']).get(owner, staged['source_id'])['current_version_id'] == UUID(staged['version_id'])
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_account_blocks WHERE account_id=:id'),
                         {'id': owner.user_id}).scalar_one() == 1


def test_equivalent_text_import_reuses_evidence_without_requeue(personal):
    service, _, _, instance, _, registry = personal
    row = provision(personal)
    args = dict(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
                remote_key='INBOX/42', kind='message', title='Synthetic mail')
    first = service.submit(**args, content=b'Message\nbody')
    assert publish(service, registry, first)['state'] == 'ready'
    second = service.submit(**args, content=b'Message\r\nbody')
    assert second['state'] == 'staged'
    expected = {'state': 'unchanged', 'current_version_id': first['version_id']}
    with service.database.engine.connect() as c:
        with c.begin() as txn:
            assert registry.get('source.extract').execute(c, {'version_id': second['version_id']}) == expected
            txn.rollback()
        assert c.execute(text('SELECT version_id FROM c0_personal_imports')).scalar_one() == UUID(second['version_id'])
    assert service.submit(**args, content=b'Message\r\nbody') == {'state': 'unchanged', 'source_id': first['source_id']}
    assert publish(service, registry, second) == expected

    def counts():
        with service.database.engine.connect() as c:
            return c.execute(text('''SELECT revision,current_version_id,
                (SELECT count(*) FROM c0_jobs),
                (SELECT count(*) FROM c0_source_versions),
                (SELECT count(*) FROM c0_content_tombstones)
                FROM c0_sources''')).one()

    before = counts()
    assert service.submit(**args, content=b'Message\r\nbody') == {'state': 'unchanged', 'source_id': first['source_id']}
    assert counts() == before
    changed = service.submit(**args, content=b'Changed message')
    assert publish(service, registry, changed)['state'] == 'ready'
    assert counts()[1] == UUID(changed['version_id'])


@pytest.mark.parametrize('fence', [None, 'disable', 'block'])
def test_return_to_current_import_retires_pending_replacement(personal, fence):
    service, owner, provider, instance, login, registry = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    args = dict(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
                remote_key='INBOX/42', kind='message', title='Synthetic mail')
    current = service.submit(**args, content=b'Current message')
    assert publish(service, registry, current)['state'] == 'ready'
    pending = service.submit(**args, content=b'New pending message')
    returned = service.submit(**args, content=b'Current message')
    assert returned['version_id'] == current['version_id']

    if fence == 'disable':
        service.configure(owner, provider_id=provider, enabled=False, services={}, expected_generation=1)
    elif fence == 'block':
        service.access.set_role(owner, actor.user_id, None)
    assert publish(service, registry, pending)['state'] == 'unchanged'
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT current_version_id FROM c0_sources')).scalar_one() == UUID(current['version_id'])
        assert c.execute(text('SELECT version_id FROM c0_personal_imports')).scalar_one() == UUID(current['version_id'])
        assert c.execute(text('SELECT count(*) FROM c0_original_cleanup WHERE version_id=:id'),
                         {'id': UUID(pending['version_id'])}).scalar_one() == 1
    if fence:
        with pytest.raises(PersonalDataConflict):
            service.submit(**args, content=b'Current message')
    else:
        selected = service.sources.in_space(row['space_id'])
        assert selected.document(actor, current['version_id'])['body'] == 'Current message'
        with pytest.raises(ContentSuperseded):
            selected.document(actor, pending['version_id'])


@pytest.mark.parametrize('personal', ['0051_space_automation'], indirect=True)
@pytest.mark.parametrize('case', ['enabled', 'blocked', 'disabled', 'restore', 'local_override',
                                  'same_body_text', 'same_body_binary', 'choose_pending', 'reindex_local',
                                  'legacy_title', 'legacy_title_blocked', 'legacy_title_restore'])
def test_upgraded_import_fences_orphaned_pending_replacement(personal, case):
    service, owner, provider, instance, login, registry = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    selected = service.sources.in_space(row['space_id'])
    args = dict(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
                remote_key='INBOX/42', kind='message', title='Synthetic mail')
    current = service.submit(**args, content=b'Current message')
    assert publish(service, registry, current)['state'] == 'ready'
    pending = service.submit(**args, content=b'New pending message')
    with service.database.engine.begin() as c:
        # A pre-0052 return to the current bytes could repoint the receipt
        # while leaving the second version queued.
        c.execute(text('''UPDATE c0_personal_imports i SET version_id=v.id,content_hash=v.content_hash
            FROM c0_source_versions v WHERE i.source_id=v.source_id AND v.id=:current'''),
            {'current': UUID(current['version_id'])})
        assert c.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0051_space_automation'
        if case.startswith('legacy_title'):
            c.execute(text('''UPDATE c0_sources SET title='Pre-upgrade local title',metadata='{}'::jsonb,
                revision=revision+1,updated_at=now()'''))
            c.execute(text("UPDATE c0_personal_imports SET state='overridden'"))
        if case in ('restore', 'legacy_title_restore'):
            c.execute(text('UPDATE c0_personal_config SET validated=false'))
    if case in ('blocked', 'legacy_title_blocked'):
        service.access.set_role(owner, actor.user_id, None)
    elif case == 'disabled':
        service.configure(owner, provider_id=provider, enabled=False, services={}, expected_generation=1)

    migrate_database(service.database)
    migrate_database(service.database)
    assert service.database.health()['schema_revision'] == SCHEMA_REVISION

    if case == 'local_override':
        edited = selected.ingest_text(actor, idempotency_key='local-after-upgrade',
            title='Local edit', body='Separately authored revision', source_id=current['source_id'],
            expected_revision=selected.get(actor, current['source_id'])['revision'])
        service.fence_native()
        assert publish(service, registry, {'version_id': str(edited['id'])})['state'] == 'ready'
        assert selected.document(actor, edited['id'])['body'] == 'Separately authored revision'
        return
    if case == 'choose_pending':
        # A local user may intentionally choose the same staged bytes and
        # retain both the imported filename and its publication metadata.
        with service.database.engine.connect() as c:
            metadata = c.execute(text('SELECT publication_metadata FROM c0_source_versions WHERE id=:id'),
                                 {'id': UUID(pending['version_id'])}).scalar_one()
        edited = selected.ingest(actor, BytesIO(b'New pending message'), filename='personal-data',
                                 media_type='text/plain', metadata=metadata, title='Locally approved',
                                 source_id=current['source_id'],
                                 expected_revision=selected.get(actor, current['source_id'])['revision'])
        assert str(edited['id']) == pending['version_id']
        service.fence_native()
        assert publish(service, registry, pending)['state'] == 'ready'
        assert selected.get(actor, current['source_id'])['title'] == 'Locally approved'
        assert selected.document(actor, pending['version_id'])['body'] == 'New pending message'
        return
    if case == 'reindex_local':
        edited = selected.ingest(actor, BytesIO(b'Retained local original'), filename='local.txt',
                                 media_type='text/plain', retain_original=True, title='Local edit',
                                 source_id=current['source_id'],
                                 expected_revision=selected.get(actor, current['source_id'])['revision'])
        assert publish(service, registry, {'version_id': str(edited['id'])})['state'] == 'ready'
        reindexed = selected.reindex(actor, current['source_id'], idempotency_key='reindex-local',
                                     expected_revision=selected.get(actor, current['source_id'])['revision'])
        assert reindexed['id'] != str(edited['id'])
        assert publish(service, registry, {'version_id': reindexed['id']})['state'] == 'ready'
        assert selected.document(actor, reindexed['id'])['body'] == 'Retained local original'
        return
    if case in ('same_body_text', 'same_body_binary'):
        changes = dict(title='Locally edited title', source_id=current['source_id'],
                       expected_revision=selected.get(actor, current['source_id'])['revision'])
        if case == 'same_body_text':
            edited = selected.ingest_text(actor, idempotency_key='same-body-title',
                                          body='Current message', **changes)
        else:
            edited = selected.ingest(actor, BytesIO(b'Current message'), filename='edit.txt',
                                     media_type='text/plain', **changes)
        assert str(edited['id']) == current['version_id']
        service.fence_native()
        assert publish(service, registry, pending)['state'] == 'unchanged'
        assert selected.get(actor, current['source_id'])['title'] == 'Locally edited title'
        assert selected.document(actor, current['version_id'])['body'] == 'Current message'
        with pytest.raises(ContentSuperseded):
            selected.document(actor, pending['version_id'])
        return

    with pytest.raises(ContentSuperseded):
        publish(service, registry, pending)
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT current_version_id FROM c0_sources')).scalar_one() == UUID(current['version_id'])
        if case.startswith('legacy_title'):
            assert c.execute(text('SELECT title FROM c0_sources')).scalar_one() == 'Pre-upgrade local title'
        assert c.execute(text('SELECT count(*) FROM c0_documents WHERE version_id=:id'),
                         {'id': UUID(pending['version_id'])}).scalar_one() == 0
