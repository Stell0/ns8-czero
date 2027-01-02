# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Published Core 0.50 compatibility tests from immutable source 280ca066.

Retain library-only cases; native application collectors belong to their own PR.
"""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import os
import time
from uuid import UUID, uuid4

import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url

from czero_core.access import AccessService
from czero_core.current_content import CONTENT_LOCK, content_lock
from czero_core.database import Database
from czero_core.identity import PermissionDenied, Role, VerifiedIdentity
from czero_core.jobs import default_registry
from czero_core.migrate import migrate_database
from czero_core.personal_data import PersonalDataConflict, PersonalDataService, require_consent_role
from czero_core.sources import OriginalStore, SourceConflict, SourceService, register_source_handlers
from czero_core.spaces import SpaceService

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.fixture
def personal(tmp_path, request):
    base = make_url(os.environ['CZERO_TEST_DATABASE_URL'])
    name = 'c0_personal_' + uuid4().hex
    admin = create_engine(base.set(database='postgres'), isolation_level='AUTOCOMMIT')
    with admin.connect() as c:
        c.exec_driver_sql(f'CREATE DATABASE {name}')
    db = Database(base.set(database=name).render_as_string(hide_password=False))
    try:
        if revision := getattr(request, 'param', None):
            from pathlib import Path
            from alembic import command
            from alembic.config import Config
            from czero_core import migrate

            migration_config = Config()
            migration_config.set_main_option('script_location', str(Path(migrate.__file__).with_name('migrations')))
            with db.engine.begin() as c:
                migration_config.attributes['connection'] = c
                command.upgrade(migration_config, revision)
        else:
            migrate_database(db)
            migrate_database(db)
        issuer = 'https://idp.example.test/realms/test'
        access = AccessService(db, issuer, uuid4(), admit_readers=True)
        def login(key, username='person'):
            return access.resolve(VerifiedIdentity(issuer, str(key), str(key), username, username, time.time()+300))
        owner = login(access.owner_account_key, 'owner')
        registry = default_registry()
        originals = OriginalStore(tmp_path/'originals')
        register_source_handlers(registry, db, originals)
        sources = SourceService(db, access, registry, originals)
        service = PersonalDataService(db, access, sources)
        provider, instance = uuid4(), uuid4()
        config = service.configure(owner, provider_id=provider, enabled=True, services={'webtop':str(instance)}, expected_generation=0)
        service.validate_binding(generation=config['generation'], provider_id=provider, services={'webtop':str(instance)})
        yield service, owner, provider, instance, login, registry
    finally:
        db.close()
        with admin.connect() as c:
            c.exec_driver_sql(f'DROP DATABASE {name} WITH (FORCE)')
        admin.dispose()


def provision(f, key=None, username='person', active=True):
    service, _, provider, *_ = f
    key = key or uuid4()
    rows = service.reconcile_directory(provider_id=provider, entries=[{'directory_id':str(key),'username':username,'active':active}])
    return next(row for row in rows if row['directory_id']==str(key))


def submit(f, row, **changes):
    service, _, _, instance, *_ = f
    return service.submit(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
        remote_key='INBOX/42', kind='message', title='Synthetic mail', content=b'Original message body', **changes)


def test_provision_before_login_rename_and_username_reuse(personal):
    service, _, _, _, login, _ = personal
    row = provision(personal)
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_accounts')).scalar_one()==1
    actor = login(row['directory_id'])
    spaces = SpaceService(service.database, service.access)
    assert spaces.get(actor,row['space_id'])['role']=='editor'
    assert service.access.profile(actor)['role']=='reader'
    renamed = provision(personal, row['directory_id'], 'renamed')
    assert renamed['space_id']==row['space_id']
    replacement = provision(personal, username='person')
    other = login(replacement['directory_id'])
    assert spaces.get(other,replacement['space_id'])['role']=='editor'
    with pytest.raises(PermissionDenied): spaces.get(other,row['space_id'])
    assert len([s for s in spaces.list(actor)['spaces'] if s['personal']])==1
    assert spaces.get(actor,row['space_id'])['name']==spaces.get(other,replacement['space_id'])['name']=='Personal Data'


def test_reader_personal_editor_never_global_admin_or_shared_editor(personal):
    service, owner, *_ = personal
    row = provision(personal)
    actor = personal[4](row['directory_id'])
    spaces = SpaceService(service.database, service.access)
    with service.database.engine.connect() as c:
        assert spaces.authorize(c,actor,Role.EDITOR,space_id=row['space_id']).role is Role.EDITOR
        assert spaces.authorize_many(c,actor,[row['space_id']],Role.EDITOR)[UUID(row['space_id'])].role is Role.EDITOR
        for selected in (None, row['space_id']):
            with pytest.raises(PermissionDenied): spaces.authorize(c,actor,Role.ADMIN,space_id=selected)
        with pytest.raises(PermissionDenied): spaces.authorize(c,actor,Role.EDITOR)
    for actor_arg in (actor,owner):
        with pytest.raises((ValueError,PermissionDenied)):
            spaces.set_access(actor_arg,row['space_id'],readable_by_all=True,expected_revision=1,idempotency_key=uuid4().hex)
        with pytest.raises((ValueError,PermissionDenied)):
            spaces.set_grant(actor_arg,row['space_id'],actor.user_id,Role.READER,expected_revision=0,idempotency_key=uuid4().hex)
    require_consent_role(service.access.authorize(actor,Role.READER),Role.EDITOR)
    with pytest.raises(PermissionDenied): require_consent_role(actor,Role.ADMIN)


def test_directory_loss_incomplete_inventory_and_persistent_block(personal):
    service, owner, provider, _, login, _ = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    spaces = SpaceService(service.database, service.access)
    service.reconcile_directory(provider_id=provider,entries=[],complete=False)
    assert spaces.get(actor,row['space_id'])
    service.access.set_role(owner,actor.user_id,None)
    with pytest.raises(PermissionDenied): spaces.get(actor,row['space_id'])
    with pytest.raises(PermissionDenied): login(row['directory_id'])
    service.access.set_role(owner,actor.user_id,Role.READER)
    service.reconcile_directory(provider_id=provider,entries=[],complete=True)
    with pytest.raises(PermissionDenied): spaces.get(actor,row['space_id'])
    assert spaces.get(owner,row['space_id'])['role']=='admin'


@pytest.mark.parametrize('enabled', [True, False], ids=['unchanged', 'changed'])
def test_configure_requires_identity_before_accessing_configuration(personal, enabled):
    service, owner, provider, instance, _, _ = personal
    config = dict(provider_id=provider, services={'webtop': str(instance)}, expected_generation=1)

    def forbid_config_access(connection, cursor, statement, parameters, context, executemany):
        if 'c0_personal_config' in statement.lower():
            pytest.fail('Missing identity reached configuration storage')

    # Guard storage even when this regression is run against the original Core.
    engine = service.database.engine
    event.listen(engine, 'before_cursor_execute', forbid_config_access)
    try:
        with pytest.raises(PermissionDenied):
            service.configure(None, enabled=enabled, **config)
    finally:
        event.remove(engine, 'before_cursor_execute', forbid_config_access)

    stored = service.configure(owner, enabled=True, **config)
    assert (stored['enabled'], stored['validated'], stored['generation']) == (True, True, 1)


def test_unchanged_configuration_requires_current_admin_and_admin_scope(personal):
    from czero_core.api_keys import ApiKeyService
    from czero_core.operations import ScopeDenied

    service, owner, provider, instance, login, _ = personal
    config = dict(provider_id=provider, enabled=True, services={'webtop': str(instance)}, expected_generation=1)
    member = login(uuid4())
    service.access.set_role(owner, member.user_id, Role.ADMIN)
    admin = service.access.authorize(member, Role.ADMIN)
    assert service.configure(admin, **config)['generation'] == 1

    with service.database.engine.connect() as c:
        shared = SpaceService.shared_id(c)
    resource = 'https://c0.example.test/mcp'
    keys = ApiKeyService(service.access, client_id='native-test', client_secret='synthetic-secret', resource=resource)
    key = keys.create(admin, name='Read-only key', scopes={'c0:read'}, space_ids=[shared])
    delegated = keys.verify(key['key'], resource=resource).actor
    with pytest.raises(ScopeDenied) as denied:
        service.configure(delegated, **config)
    assert denied.value.scope == 'c0:admin'

    service.access.set_role(owner, admin.user_id, Role.READER)
    with pytest.raises(PermissionDenied):
        service.configure(admin, **config)


def test_configure_native_preserves_generation_fence(personal):
    service, owner, provider, instance, _, _ = personal
    config = dict(provider_id=provider, enabled=False, services={'webtop': str(instance)})
    with pytest.raises(PersonalDataConflict):
        service.configure_native(expected_generation=0, **config)

    native = service.configure_native(expected_generation=1, **config)
    assert (native['enabled'], native['validated'], native['generation']) == (False, False, 2)
    assert service.configure(owner, expected_generation=2, **config) == native


def test_disable_fences_staging_and_preserves_space(personal):
    service, owner, provider, instance, login, registry = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    staged = submit(personal,row)
    config = service.configure(owner,provider_id=provider,enabled=False,services={'webtop':str(instance)},expected_generation=1)
    assert config['generation']==2
    with pytest.raises(PersonalDataConflict): submit(personal,row)
    with service.database.engine.begin() as c:
        from czero_core.current_content import ContentSuperseded
        from czero_core.personal_data import guard_publication
        with pytest.raises(ContentSuperseded): guard_publication(c,UUID(staged['source_id']))
    assert service.cleanup()==1 and service.cleanup()==0
    assert SpaceService(service.database,service.access).get(actor,row['space_id'])['role']=='editor'
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_source_versions')).scalar_one()==0
        assert c.execute(text('SELECT count(*) FROM c0_documents')).scalar_one()==0
        assert c.execute(text('SELECT count(*) FROM c0_personal_imports WHERE content_hash IS NOT NULL')).scalar_one()==0


def test_local_delete_exclusion_survives_disable(personal):
    service,owner,provider,instance,login,_ = personal
    row=provision(personal); actor=login(row['directory_id'])
    first=submit(personal,row)
    selected=service.sources.in_space(row['space_id'])
    selected.delete(actor,first['source_id'],expected_revision=1)
    assert submit(personal,row)['state']=='excluded'
    service.configure(owner,provider_id=provider,enabled=False,services={'webtop':str(instance)},expected_generation=1)
    assert service.cleanup()==1  # payload is removed; the exclusion remains
    service.configure(owner,provider_id=provider,enabled=True,services={'webtop':str(instance)},expected_generation=2)
    service.validate_binding(generation=3,provider_id=provider,services={'webtop':str(instance)})
    assert service.submit(owner_id=row['id'],generation=3,connector='webtop',instance_id=instance,
        remote_key='INBOX/42',kind='message',title='Should stay excluded',content=b'new body')['state']=='excluded'


def test_wrong_provider_wrong_owner_and_ambiguous_directory_fail(personal):
    service,owner,provider,instance,_,_=personal
    row=provision(personal)
    with pytest.raises(PersonalDataConflict):
        service.reconcile_directory(provider_id=uuid4(),entries=[])
    with pytest.raises(ValueError):
        service.configure(owner,provider_id=uuid4(),enabled=True,services={'webtop':str(instance)},expected_generation=1)
    with pytest.raises(PersonalDataConflict):
        service.submit(owner_id=uuid4(),generation=1,connector='webtop',instance_id=instance,
            remote_key='x',kind='message',title='Wrong owner',content=b'should never publish')
    with pytest.raises(ValueError):
        service.reconcile_directory(provider_id=provider,entries=[{'directory_id':str(uuid4()),'username':'same','active':True},
            {'directory_id':str(uuid4()),'username':'same','active':True}])


def test_local_edit_can_publish_while_managed_pending_generation_is_fenced(personal):
    from czero_core.personal_data import guard_publication
    from czero_core.current_content import ContentSuperseded
    service,_,_,_,login,_=personal
    row=provision(personal);actor=login(row['directory_id']);first=submit(personal,row)
    edited=service.sources.in_space(row['space_id']).ingest_text(actor,idempotency_key=uuid4().hex,
        title='Locally edited',body='My own edited content',source_id=first['source_id'],expected_revision=1)
    with service.database.engine.begin() as c:
        guard_publication(c,UUID(first['source_id']),edited['id'])
        with pytest.raises(ContentSuperseded):guard_publication(c,UUID(first['source_id']),UUID(first['version_id']))
    assert submit(personal,row)['state']=='overridden'


def wait_for_blocked_transaction(connection):
    deadline = time.monotonic() + 3
    while time.monotonic() < deadline:
        if connection.execute(text("""SELECT EXISTS (
            SELECT 1 FROM pg_locks WHERE NOT granted
            AND pg_backend_pid()=ANY(pg_blocking_pids(pid)))""")).scalar_one():
            return
        time.sleep(0.01)
    pytest.fail('The second transaction did not wait for the first')


@pytest.mark.parametrize('collector_first', [True, False], ids=['collector-first', 'upload-first'])
def test_binary_upload_and_import_refresh_serialize(personal, collector_first):
    service, _, _, instance, login, _ = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    first = submit(personal, row)
    selected = service.sources.in_space(row['space_id'])
    scan_id = uuid4()

    def upload():
        return selected.ingest(actor, BytesIO(b'Locally edited evidence'), title='Local edit',
            filename='local.txt', media_type='text/plain', source_id=first['source_id'], expected_revision=1)

    def refresh():
        return service.submit(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
            remote_key='INBOX/42', kind='message', title='Synthetic mail', content=b'Refreshed message',
            scan_id=scan_id)

    lead, follow = (refresh, upload) if collector_first else (upload, refresh)
    engine = service.database.engine
    pending = None
    with ThreadPoolExecutor(max_workers=1) as pool:
        def overlap(connection, cursor, statement, parameters, context, executemany):
            nonlocal pending
            if pending is not None:
                return
            if collector_first:
                ready = statement.startswith('SELECT pg_advisory_xact_lock(') and parameters['key'] == CONTENT_LOCK
            else:
                ready = statement.startswith('UPDATE c0_personal_imports SET state=')
            if ready:
                # Pause the leading writer until PostgreSQL proves the other writer is waiting.
                pending = pool.submit(follow)
                wait_for_blocked_transaction(connection)

        event.listen(engine, 'after_cursor_execute', overlap)
        try:
            winner = lead()
        finally:
            event.remove(engine, 'after_cursor_execute', overlap)
        assert pending is not None
        if collector_first:
            assert winner['state'] == 'staged'
            with pytest.raises(SourceConflict):
                pending.result(timeout=5)
            winner_version = UUID(winner['version_id'])
            assert winner['source_id'] == first['source_id']
        else:
            assert pending.result(timeout=5) == {'state': 'overridden', 'source_id': first['source_id']}
            assert str(winner['source_id']) == first['source_id']
            winner_version = winner['id']

    assert selected.get(actor, first['source_id'])['revision'] == 2
    versions = selected.versions(actor, first['source_id'])
    assert [(version['id'], version['number']) for version in versions] == [(winner_version, 2)]
    with engine.connect() as connection:
        receipt = connection.execute(text('SELECT * FROM c0_personal_imports')).mappings().one()
    assert receipt['source_id'] == UUID(first['source_id'])
    assert receipt['last_seen_scan'] == scan_id
    if collector_first:
        # The losing upload must roll back its receipt update along with the revision conflict.
        assert receipt['state'] == 'managed'
        assert receipt['source_revision'] == 2
        assert receipt['version_id'] == winner_version
        assert receipt['content_hash'] == versions[0]['content_hash']
    else:
        assert receipt['state'] == 'overridden'
        assert receipt['source_revision'] == 1
        assert receipt['version_id'] == UUID(first['version_id'])


@pytest.mark.parametrize('isolation_level', [None, 'REPEATABLE READ'], ids=['default', 'repeatable-read'])
def test_binary_upload_rechecks_delegated_authority_after_content_wait(personal, monkeypatch, isolation_level):
    from czero_core.api_keys import ApiKeyService
    from czero_core.operations import ScopeDenied

    service, _, _, _, login, _ = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    first = submit(personal, row)
    selected = service.sources.in_space(row['space_id'])
    keys = ApiKeyService(service.access, client_id='native-test', client_secret='synthetic-secret',
        resource='https://c0.example.test/mcp')
    writable = keys.create(actor, name='Personal write', scopes={'c0:read', 'c0:write'}, space_ids=[row['space_id']])
    writer = keys.verify(writable['key'], resource=keys.resource).actor
    readonly = keys.create(actor, name='Personal read', scopes={'c0:read'}, space_ids=[row['space_id']])
    reader = keys.verify(readonly['key'], resource=keys.resource).actor

    def upload(delegated_actor):
        return selected.ingest(delegated_actor, BytesIO(b'Locally edited evidence'), title='Local edit',
            filename='local.txt', media_type='text/plain', source_id=first['source_id'], expected_revision=1)

    engine = service.database.engine
    if isolation_level is not None:
        engine = engine.execution_options(isolation_level=isolation_level)
        monkeypatch.setattr(service.database, 'engine', engine)
    with pytest.raises(ScopeDenied):
        upload(reader)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with engine.begin() as connection:
            content_lock(connection)
            pending = pool.submit(upload, writer)
            wait_for_blocked_transaction(connection)
            keys.revoke(actor, writable['id'])
        with pytest.raises(PermissionDenied):
            pending.result(timeout=5)

    assert selected.get(actor, first['source_id'])['revision'] == 1
    assert len(selected.versions(actor, first['source_id'])) == 1
    assert submit(personal, row)['state'] == 'unchanged'


def test_disable_reenable_reimports_without_turning_cleanup_into_user_exclusion(personal):
    service,owner,provider,instance,_,_=personal
    row=provision(personal);first=submit(personal,row)
    service.configure(owner,provider_id=provider,enabled=False,services={'webtop':str(instance)},expected_generation=1)
    assert service.cleanup()==1
    service.configure(owner,provider_id=provider,enabled=True,services={'webtop':str(instance)},expected_generation=2)
    service.validate_binding(generation=3,provider_id=provider,services={'webtop':str(instance)})
    second=service.submit(owner_id=row['id'],generation=3,connector='webtop',instance_id=instance,
        remote_key='INBOX/42',kind='message',title='Synthetic mail',content=b'Original message body')
    assert second['state']=='staged' and second['source_id']!=first['source_id']


def test_personal_api_key_write_ceiling_and_read_scope(personal):
    from czero_core.api_keys import ApiKeyService
    from czero_core.operations import ScopeDenied
    service,_,_,_,login,_=personal
    row=provision(personal);actor=login(row['directory_id'])
    keys=ApiKeyService(service.access,client_id='native-test',client_secret='synthetic-secret',resource='https://c0.example.test/mcp')
    writable=keys.create(actor,name='own personal data',scopes={'c0:read','c0:write'},space_ids=[row['space_id']])
    writer=keys.verify(writable['key'],resource='https://c0.example.test/mcp').actor
    source=service.sources.in_space(row['space_id'])
    assert source.ingest_text(writer,idempotency_key=uuid4().hex,title='My authored evidence',body='Separately authored personal evidence')
    with pytest.raises(PermissionDenied):service.sources.ingest_text(writer,idempotency_key=uuid4().hex,title='No Shared access',body='Forbidden')
    readonly=keys.create(actor,name='personal read',scopes={'c0:read'},space_ids=[row['space_id']])
    reader=keys.verify(readonly['key'],resource='https://c0.example.test/mcp').actor
    with pytest.raises(ScopeDenied):source.ingest_text(reader,idempotency_key=uuid4().hex,title='No write scope',body='Forbidden')
    with service.database.engine.connect() as c:shared=SpaceService.shared_id(c)
    shared_key=keys.create(actor,name='Shared only',scopes={'c0:read'},space_ids=[shared])
    shared_actor=keys.verify(shared_key['key'],resource='https://c0.example.test/mcp').actor
    assert not service.access.authorize(shared_actor,Role.READER).personal_editor


def test_operation_discovery_and_selected_personal_write(personal):
    from czero_core.operations import Operation,OperationRegistry,ScopeDenied
    service,_,_,_,login,_=personal
    row=provision(personal);actor=login(row['directory_id'])
    spaces=SpaceService(service.database,service.access)
    registry=OperationRegistry(service.access.authorize)
    def select(current,args):
        with service.database.engine.connect() as c:
            return spaces.authorize(c,current,Role.EDITOR,space_id=args['space_id'],check_scopes=False)
    registry.register(Operation('write_personal','Write selected personal content',Role.EDITOR,'c0:write',{}, {},
        lambda current,args:current.role.value,False,preauthorize=select))
    assert registry.describe(actor,scopes={'c0:read'})==[]
    assert len(registry.describe(actor,scopes={'c0:write'}))==1
    assert registry.execute('write_personal',actor,{'space_id':row['space_id']},scopes={'c0:write'})=='editor'
    with pytest.raises(ScopeDenied):registry.execute('write_personal',actor,{'space_id':row['space_id']},scopes={'c0:read'})
    with pytest.raises(PermissionDenied):registry.execute('write_personal',actor,{'space_id':None},scopes={'c0:write'})


def test_partial_inventory_cannot_supply_removal_candidates(personal):
    from czero_core.personal_data import inventory_candidates,record_checkpoint,queue_confirmed_removal
    service,owner,provider,instance,_,_=personal
    row=provision(personal);first=submit(personal,row)
    scan=uuid4()
    # No prior complete inventory: an absent receipt is retained.
    digest,missing=inventory_candidates(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,scan_id=scan)
    assert missing==[]
    record_checkpoint(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,
        cursor={'inventory_hash':digest},status='partial',complete=False)
    _,missing=inventory_candidates(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,scan_id=scan)
    assert missing==[]
    # Even a distinct traversal cannot supply candidates before the stability interval.
    record_checkpoint(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,
        cursor={'inventory_hash':digest},status='reconciled',complete=True,complete_scan_id=scan)
    next_scan=uuid4()
    _,missing=inventory_candidates(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,scan_id=next_scan)
    assert missing==[]
    with service.database.engine.begin() as c:
        c.execute(text("UPDATE c0_personal_checkpoints SET last_inventory=now()-interval '6 minutes' WHERE owner_id=:owner"),{'owner':UUID(row['id'])})
    _,missing=inventory_candidates(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,scan_id=next_scan)
    assert len(missing)==1 and str(missing[0]['source_id'])==first['source_id']
    # Candidates themselves did not delete anything; only a separately confirmed read can queue retirement.
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT deleted FROM c0_sources WHERE id=:id'),{'id':UUID(first['source_id'])}).scalar_one() is False
    queue_confirmed_removal(service,owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,remote_key='INBOX/42')
    assert service.cleanup()==1


def test_confirmed_removal_survives_local_override_retry(personal):
    from czero_core.personal_data import inventory_candidates, record_checkpoint, queue_confirmed_removal
    from czero_core.wiki import WikiService

    service, _, _, instance, login, _ = personal
    row = provision(personal)
    actor = login(row['directory_id'])
    selected = service.sources.in_space(row['space_id'])
    first = submit(personal, row)
    authored = WikiService(service.database, service.access).in_space(row['space_id'])
    page = authored.create_page(actor, 'kept-notes', 'Kept notes', 'Authored material', idempotency_key='kept-notes')
    scan = uuid4()
    managed = service.submit(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
        remote_key='INBOX/43', kind='message', title='Still present', content=b'Managed body', scan_id=scan)
    selected.ingest_text(actor, idempotency_key='local-edit', title='Locally edited', body='Local source revision',
        source_id=first['source_id'], expected_revision=1)

    digest, missing = inventory_candidates(service, owner_id=row['id'], generation=1, connector='webtop',
        instance_id=instance, scan_id=scan)
    assert missing == []
    record_checkpoint(service, owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
        cursor={'inventory_hash': digest}, status='partial', complete=False)
    assert inventory_candidates(service, owner_id=row['id'], generation=1, connector='webtop',
        instance_id=instance, scan_id=scan)[1] == []
    record_checkpoint(service, owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
        cursor={'inventory_hash': digest}, status='reconciled', complete=True, complete_scan_id=scan)
    assert inventory_candidates(service, owner_id=row['id'], generation=1, connector='webtop',
        instance_id=instance, scan_id=scan)[1] == []
    assert service.cleanup() == 0
    with service.database.engine.begin() as c:
        c.execute(text("UPDATE c0_personal_checkpoints SET last_inventory=now()-interval '6 minutes' WHERE owner_id=:owner"),
            {'owner': UUID(row['id'])})
    next_scan = uuid4()
    service.submit(owner_id=row['id'], generation=1, connector='webtop', instance_id=instance,
        remote_key='INBOX/43', kind='message', title='Still present', content=b'Managed body', scan_id=next_scan)
    _, missing = inventory_candidates(service, owner_id=row['id'], generation=1, connector='webtop',
        instance_id=instance, scan_id=next_scan)
    assert [(item['remote_key'], str(item['source_id'])) for item in missing] == [('INBOX/42', first['source_id'])]

    queue_confirmed_removal(service, owner_id=row['id'], generation=1, connector='webtop',
        instance_id=instance, remote_key='INBOX/42', kind='message')
    assert submit(personal, row, scan_id=scan)['state'] == 'cleanup'
    assert service.cleanup() == 1
    assert service.cleanup() == 0
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT deleted FROM c0_sources WHERE id=:id'),
            {'id': UUID(first['source_id'])}).scalar_one() is True
        assert c.execute(text('SELECT count(*) FROM c0_source_versions WHERE source_id=:id'),
            {'id': UUID(first['source_id'])}).scalar_one() == 0
        assert c.execute(text('SELECT deleted FROM c0_sources WHERE id=:id'),
            {'id': UUID(managed['source_id'])}).scalar_one() is False
        assert c.execute(text('SELECT count(*) FROM c0_source_versions WHERE source_id=:id'),
            {'id': UUID(managed['source_id'])}).scalar_one() == 1
    assert authored.get_page(actor, page['id'])['content']['body'] == 'Authored material'


def test_missing_message_id_local_exclusion_covers_ambiguous_uid_reuse(personal):
    service,_,_,instance,login,_=personal
    row=provision(personal);actor=login(row['directory_id'])
    args=dict(owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,kind='message',title='Missing Message-ID',
        metadata={'personal_import_slot':'["INBOX",42]','personal_identity_kind':'content_hash'})
    first=service.submit(**args,remote_key='["INBOX",42,"first"]',content=b'First body')
    service.sources.in_space(row['space_id']).delete(actor,first['source_id'],expected_revision=1)
    service.cleanup()
    changed=service.submit(**args,remote_key='["INBOX",42,"different"]',content=b'Changed or reused UID; ambiguous')
    assert changed['state']=='excluded' and changed['source_id'] is None


def test_account_block_fences_already_staged_import(personal):
    from czero_core.personal_data import guard_publication
    from czero_core.current_content import ContentSuperseded
    service,owner,_,_,login,_=personal
    row=provision(personal);actor=login(row['directory_id'])
    staged=submit(personal,row)
    service.access.set_role(owner,actor.user_id,None)
    with service.database.engine.begin() as c:
        with pytest.raises(ContentSuperseded):
            guard_publication(c,UUID(staged['source_id']),UUID(staged['version_id']))


def test_attachment_observations_persist_without_payloads_and_clear_after_retry(personal):
    from czero_core.personal_data import record_attachment_issues
    service,_,_,instance,_,_=personal
    row=provision(personal)
    values=dict(owner_id=row['id'],generation=1,instance_id=instance,remote_key='message-slot')
    record_attachment_issues(service,**values,issues=[{'attachment_id':'part-1','code':'too_large'}])
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT attachment_id,code FROM c0_personal_issues')).one()==('part-1','too_large')
    record_attachment_issues(service,**values,issues=[])
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_personal_issues')).scalar_one()==0


def test_local_message_deletion_excludes_attachments_and_future_parts(personal):
    service,_,_,instance,login,_=personal
    row=provision(personal);actor=login(row['directory_id']);parent=submit(personal,row)
    def attachment(part):
        return service.submit(owner_id=row['id'],generation=1,connector='webtop',instance_id=instance,
            remote_key='INBOX/42/attachment/'+part,kind='attachment',title='Synthetic attachment',content=b'Attachment body',
            metadata={'parent_import_key':'INBOX/42'})
    child=attachment('one')
    service.sources.in_space(row['space_id']).delete(actor,parent['source_id'],expected_revision=1)
    assert attachment('one')['state']=='excluded' and attachment('two')['state']=='excluded'
    service.cleanup()
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_source_versions')).scalar_one()==0
        assert set(c.execute(text('SELECT state FROM c0_personal_imports')).scalars())=={'excluded'}


def test_unchanged_pending_content_requires_fresh_read_after_config_generation(personal):
    from czero_core.personal_data import guard_publication
    from czero_core.current_content import ContentSuperseded
    service,owner,provider,instance,login,registry=personal
    row=provision(personal);first=submit(personal,row)
    services={'webtop':str(instance),'nethvoice':str(uuid4())}
    service.configure(owner,provider_id=provider,enabled=True,services=services,expected_generation=1)
    service.validate_binding(generation=2,provider_id=provider,services=services)
    with service.database.engine.begin() as c:
        with pytest.raises(ContentSuperseded):guard_publication(c,UUID(first['source_id']),UUID(first['version_id']))
    refreshed=service.submit(owner_id=row['id'],generation=2,connector='webtop',instance_id=instance,
        remote_key='INBOX/42',kind='message',title='Synthetic mail',content=b'Original message body')
    assert refreshed['state']=='staged' and refreshed['source_id']==first['source_id']
    with service.database.engine.begin() as c:
        registry.get('source.extract').execute(c,{'version_id':refreshed['version_id']})
    versions=service.sources.in_space(row['space_id']).versions(login(row['directory_id']),first['source_id'])
    assert len(versions)==1 and versions[0]['state']=='ready'


def test_provider_directory_registry_is_unique_and_cannot_follow_new_issuer(personal):
    service,_,provider,instance,_,_=personal
    row=provision(personal)
    issuer='https://other-idp.example.test/realm';key=uuid4()
    access=AccessService(service.database,issuer,key,admit_readers=True)
    other_owner=access.resolve(VerifiedIdentity(issuer,str(key),str(key),'owner','Owner',time.time()+300))
    other=PersonalDataService(service.database,access,service.sources)
    other.configure(other_owner,provider_id=provider,enabled=True,services={'webtop':str(instance)},expected_generation=0)
    with pytest.raises(PersonalDataConflict):
        other.reconcile_directory(provider_id=provider,entries=[{'directory_id':row['directory_id'],'username':'person','active':True}])
    with service.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_personal_owners')).scalar_one()==1


def test_native_early_fence_precedes_worker_and_identity_changes(personal):
    from czero_core.personal_data import guard_publication
    from czero_core.current_content import ContentSuperseded
    service,_,_,_,login,_=personal
    row=provision(personal);first=submit(personal,row)
    assert service.fence_native(disabled=True)=={'status':'unverified','pending_cleanup':1}
    with service.database.engine.begin() as c:
        with pytest.raises(ContentSuperseded):guard_publication(c,UUID(first['source_id']),UUID(first['version_id']))
    assert SpaceService(service.database,service.access).get(login(row['directory_id']),row['space_id'])['role']=='editor'
    assert service.cleanup()==1


def test_disconnect_intent_fences_and_queues_only_the_replaced_connection(personal):
    from czero_core.personal_data import guard_publication
    from czero_core.current_content import ContentSuperseded
    service,admin,provider,instance,login,_=personal
    row=provision(personal);first=submit(personal,row)
    voice=str(uuid4());services={'webtop':str(instance),'nethvoice':voice}
    service.configure(admin,provider_id=provider,enabled=True,services=services,expected_generation=1)
    service.validate_binding(generation=2,provider_id=provider,services=services)
    kept=service.submit(owner_id=row['id'],generation=2,connector='nethvoice',instance_id=voice,
        remote_key='42',kind='transcript',title='Kept call',content=b'Synthetic kept call',metadata={'uniqueid':'kept-call'})
    replacement=str(uuid4())
    value=service.fence_native(services={'webtop':replacement,'nethvoice':voice})
    assert value['pending_cleanup']==1
    with service.database.engine.connect() as c:
        config=c.execute(text('SELECT services,validated,generation FROM c0_personal_config WHERE issuer=:issuer'),{'issuer':service.access.issuer}).mappings().one()
        assert config['services']==services and not config['validated'] and config['generation']==3
        with pytest.raises(ContentSuperseded):guard_publication(c,UUID(first['source_id']))
    service.cleanup()
    sources=service.sources.in_space(row['space_id']);actor=login(row['directory_id'])
    assert sources.get(actor,first['source_id'])['deleted']
    assert not sources.get(actor,kept['source_id'])['deleted']
    assert sources.get(actor,kept['source_id'])['managed_import']['state']=='managed'
    assert sources.originals.path(kept['version_id']).exists()


def test_administrator_can_identify_own_personal_space_without_matching_names(personal):
    service,admin,_,_,_,_=personal
    mine=provision(personal,key=service.access.owner_account_key,username='owner')
    other=provision(personal,username='other')
    spaces=SpaceService(service.database,service.access)
    visible=spaces.list(admin)['spaces']
    owned=[row for row in visible if row['personal_owner']]
    assert len(owned)==1 and owned[0]['id']==mine['space_id'] and owned[0]['name']=='Personal Data'
    assert not spaces.get(admin,other['space_id'])['personal_owner']
    assert spaces.get(admin,mine['space_id'])['personal_owner']
    assert service.access.profile(admin)['role']=='admin'


def test_late_provenance_updates_preserve_body_and_local_overrides(personal):
    service,_,_,_,login,registry=personal
    owner=provision(personal)
    first=submit(personal,owner,metadata={'related_import_key':'101'})
    with service.database.engine.begin() as c:
        registry.get('source.extract').execute(c,{'version_id':first['version_id']})
    selected=service.sources.in_space(owner['space_id']);actor=login(owner['directory_id'])
    body=selected.document(actor,first['version_id'])['body']
    assert body=='Original message body'
    linked={'related_import_key':'101','transcript_source_id':str(uuid4())}
    updated=submit(personal,owner,metadata=linked)
    assert updated['source_id']==first['source_id']
    assert submit(personal,owner,metadata=linked)['state']=='unchanged'
    source=selected.get(actor,first['source_id'])
    assert source['metadata']['transcript_source_id']==linked['transcript_source_id']
    assert selected.document(actor,source['current_version_id'])['body']==body
    # An authored metadata edit retains priority over subsequent remote provenance.
    selected.ingest_text(actor,idempotency_key='local-metadata',source_id=source['id'],title=source['title'],body=body,metadata={'authored':'kept'},expected_revision=source['revision'])
    assert submit(personal,owner,metadata=linked)['state']=='overridden'
    assert selected.get(actor,source['id'])['metadata']=={'authored':'kept'}
