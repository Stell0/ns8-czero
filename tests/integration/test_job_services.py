# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from datetime import datetime, timedelta, timezone
import os
from uuid import uuid4

import pytest
from sqlalchemy import text

from sqlalchemy.exc import IntegrityError

from czero_core.jobs import Handler, JobConflict, JobService, default_registry, health_handler, maintenance_handler
from czero_core.identity import Actor, PermissionDenied, Role
from czero_core.worker import Worker
from test_access import access, identity, owner_actor, record_unadmitted, account_named

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='isolated PostgreSQL required')


@pytest.fixture
def service(access):
    access_service,database,_=access
    owner=owner_actor(access)
    queue=JobService(database,default_registry(),access_service)
    with database.engine.begin() as c:
        schedules=[dict(r) for r in c.execute(text('SELECT id,enabled,next_run_at FROM c0_scheduled_tasks')).mappings()]
        c.execute(text('UPDATE c0_scheduled_tasks SET enabled=false'))
    yield queue,owner
    with database.engine.begin() as c:
        c.execute(text("DELETE FROM c0_jobs WHERE idempotency_key LIKE :prefix"),{'prefix':'request:'+str(owner.user_id)+':%'})
        tasks=c.execute(text("SELECT id FROM c0_scheduled_tasks WHERE name LIKE 'test-%'")).scalars().all()
        for task in tasks:
            c.execute(text('DELETE FROM c0_jobs WHERE id IN (SELECT job_id FROM c0_task_runs WHERE schedule_id=:id)'),{'id':task})
            c.execute(text('DELETE FROM c0_scheduled_tasks WHERE id=:id'),{'id':task})
        for row in schedules:
            c.execute(text('UPDATE c0_scheduled_tasks SET enabled=:enabled,next_run_at=:next WHERE id=:id'),
                      {'id':row['id'],'enabled':row['enabled'],'next':row['next_run_at']})


def test_enqueue_is_idempotent_and_conflicting_request_is_atomic(service):
    queue,owner=service
    previous = {job['id'] for job in queue.list_jobs(owner)}
    first=queue.enqueue(owner,'health',{},'one')
    assert first['state']=='queued' and first['attempts']==0
    assert queue.enqueue(owner,'health',{},'one')['id']==first['id']
    with pytest.raises(JobConflict):queue.enqueue(owner,'maintenance',{},'one')
    assert {job['id'] for job in queue.list_jobs(owner)} == previous | {first['id']}
    assert queue.job_runs(owner,first['id'])==[]


def test_health_handler_reports_aggregate_counts_without_profiles(service):
    queue,owner=service
    queue.enqueue(owner,'health',{},'counted')
    with queue.database.engine.begin() as connection:
        result=health_handler(connection,{})
    assert set(result)=={'accounts','active_sessions','queued_jobs'}
    assert result['accounts']>=1 and result['queued_jobs']==1
    assert all(type(value) is int for value in result.values())


@pytest.mark.parametrize('role',[Role.READER,Role.EDITOR,Role.ADMIN])
def test_queue_rights_use_current_membership_not_actor_claims(service,role):
    queue,owner=service
    access=queue.access;key=uuid4()
    record_unadmitted(access,key,'member')
    target=account_named(access,owner,'member')['id'];access.set_role(owner,target,role)
    actor=access.resolve(identity(access,key,'member'))
    forged=Actor(actor.user_id,Role.ADMIN,True)
    if role!=Role.ADMIN:
        for current in (actor,forged):
            with pytest.raises(PermissionDenied):queue.enqueue(current,'health',{},'forged')
            with pytest.raises(PermissionDenied):queue.list_schedules(current)
    else:
        assert queue.list_schedules(actor)
        access.set_role(owner,target,None)
        with pytest.raises(PermissionDenied):queue.list_jobs(actor)


def test_schedule_due_once_and_missed_intervals_coalesce(service):
    queue,owner=service
    task=queue.create_schedule(owner,name='test-'+uuid4().hex,handler='health',payload={},interval_seconds=60)
    due=datetime.now(timezone.utc)-timedelta(minutes=4)
    with queue.database.engine.begin() as c:
        c.execute(text('UPDATE c0_scheduled_tasks SET next_run_at=:due WHERE id=:id'),{'due':due,'id':task['id']})
        now=due+timedelta(minutes=4,seconds=5)
        assert queue._enqueue_due(c,now)==1
        assert queue._enqueue_due(c,now)==0
    runs=queue.task_runs(owner,task['id'])
    assert len(runs)==1 and runs[0]['due_at']==due and runs[0]['state']=='queued'
    current=next(s for s in queue.list_schedules(owner) if s['id']==task['id'])
    assert current['next_run_at']==due+timedelta(minutes=5)
    changed=queue.update_schedule(owner,task['id'],enabled=False,interval_seconds=120)
    assert changed['enabled'] is False and changed['interval_seconds']==120


def mark_interrupted_attempt(connection, job_id, started_at):
    connection.execute(text("UPDATE c0_jobs SET state='running', attempts=1 WHERE id=:id"), {'id': job_id})
    connection.execute(text("""INSERT INTO c0_job_runs(id,job_id,attempt,state,started_at)
        VALUES (:id,:job,1,'running',:started)"""), {'id': uuid4(), 'job': job_id, 'started': started_at})


@pytest.mark.parametrize('drift', ['removed', 'payload_changed'])
def test_stale_schedule_does_not_block_dispatch_or_recovery(service, caplog, drift):
    queue, owner = service
    queue.registry.register(Handler('legacy', health_handler, lambda payload: payload))
    stale = queue.create_schedule(owner, name='test-stale', handler='legacy',
                                  payload={'old_field': 'synthetic'}, interval_seconds=60)
    healthy = queue.create_schedule(owner, name='test-healthy', handler='health', payload={}, interval_seconds=60)
    ready = queue.enqueue(owner, 'health', {}, 'ready')
    interrupted = queue.enqueue(owner, 'health', {}, 'interrupted')
    due = datetime.now(timezone.utc) - timedelta(seconds=5)
    with queue.database.engine.begin() as connection:
        connection.execute(text("UPDATE c0_scheduled_tasks SET next_run_at=:due WHERE id=:id"),
                           [{'due': due, 'id': stale['id']},
                            {'due': due + timedelta(seconds=1), 'id': healthy['id']}])
        mark_interrupted_attempt(connection, interrupted['id'], due)

    def reject_legacy_payload(payload):
        raise ValueError('private legacy payload detail')

    registry = default_registry()
    if drift == 'payload_changed':
        registry.register(Handler('legacy', health_handler, reject_legacy_payload))
    worker = Worker(queue.database, registry)

    assert worker.tick(max_jobs=2) == 2
    assert queue.get_job(owner, interrupted['id'])['state'] == 'queued'
    attempts = queue.job_runs(owner, interrupted['id'])
    assert [(attempt['state'], attempt['error_code']) for attempt in attempts] == [('failed', 'interrupted')]
    with queue.database.engine.begin() as connection:
        connection.execute(text('UPDATE c0_jobs SET available_at=now() WHERE id=:id'), {'id': interrupted['id']})
    assert worker.tick() == 1
    schedules = {row['id']: row for row in queue.list_schedules(owner)}
    assert schedules[stale['id']]['enabled'] is False
    assert schedules[stale['id']]['next_run_at'] == due
    assert queue.task_runs(owner, stale['id']) == []
    runs = queue.task_runs(owner, healthy['id'])
    assert len(runs) == 1 and runs[0]['state'] == 'succeeded'
    assert queue.get_job(owner, ready['id'])['state'] == 'succeeded'
    assert queue.get_job(owner, interrupted['id'])['state'] == 'succeeded'
    assert str(stale['id']) in caplog.text
    assert 'private legacy payload detail' not in caplog.text


@pytest.mark.parametrize(('failure', 'expected_error'), [
    ('storage', IntegrityError), ('ownership', PermissionDenied),
    ('fingerprint_conflict', JobConflict), ('space_conflict', JobConflict),
])
def test_due_batch_rolls_back_on_fatal_dispatch_failure(service, failure, expected_error):
    queue, owner = service
    queue.registry.register(Handler('legacy', health_handler))
    queue.registry.register(Handler('blocked', health_handler))
    stale = queue.create_schedule(owner, name='test-stale', handler='legacy', payload={}, interval_seconds=60)
    healthy = queue.create_schedule(owner, name='test-healthy', handler='health', payload={}, interval_seconds=60)
    faulty = queue.create_schedule(owner, name='test-faulty', handler='blocked', payload={}, interval_seconds=60)
    interrupted = queue.enqueue(owner, 'health', {}, 'rollback-interrupted')
    due = datetime.now(timezone.utc) - timedelta(seconds=5)
    faulty_due = due + timedelta(seconds=2)
    registry = default_registry()

    def reject_ownership(payload):
        raise PermissionDenied()

    blocked = Handler('blocked', health_handler)
    if failure == 'ownership':
        blocked = Handler('blocked', health_handler, reject_ownership)
    elif failure == 'fingerprint_conflict':
        blocked = Handler('blocked', health_handler, lambda payload: {'format': 'current'})
    registry.register(blocked)
    with queue.database.engine.begin() as connection:
        if expected_error is JobConflict:
            # Persist one occurrence with the original handler before replaying its due time.
            connection.execute(text('UPDATE c0_scheduled_tasks SET next_run_at=:due WHERE id=:id'),
                               {'due': faulty_due, 'id': faulty['id']})
            assert queue._enqueue_due(connection, faulty_due) == 1
            if failure == 'space_conflict':
                connection.execute(text("""UPDATE c0_jobs SET space_id=(SELECT id FROM c0_spaces WHERE shared)
                    WHERE id=(SELECT job_id FROM c0_task_runs WHERE schedule_id=:id)"""), {'id': faulty['id']})
        connection.execute(text("UPDATE c0_scheduled_tasks SET next_run_at=:due WHERE id=:id"),
                           [{'due': due + timedelta(seconds=index), 'id': task['id']}
                            for index, task in enumerate((stale, healthy, faulty))])
        mark_interrupted_attempt(connection, interrupted['id'], due)
        if failure == 'storage':
            connection.execute(text("ALTER TABLE c0_jobs ADD CONSTRAINT test_dispatch_failure CHECK (handler <> 'blocked')"))
    try:
        original_jobs = queue.list_jobs(owner)
        original_attempts = queue.job_runs(owner, interrupted['id'])
        original_occurrences = queue.task_runs(owner, faulty['id'])
        with pytest.raises(expected_error):
            Worker(queue.database, registry).tick()
        schedules = {row['id']: row for row in queue.list_schedules(owner)}
        for index, task in enumerate((stale, healthy, faulty)):
            assert schedules[task['id']]['enabled'] is True
            assert schedules[task['id']]['next_run_at'] == due + timedelta(seconds=index)
            assert queue.task_runs(owner, task['id']) == (original_occurrences if task == faulty else [])
        assert queue.list_jobs(owner) == original_jobs
        assert queue.job_runs(owner, interrupted['id']) == original_attempts
    finally:
        if failure == 'storage':
            with queue.database.engine.begin() as connection:
                connection.execute(text('ALTER TABLE c0_jobs DROP CONSTRAINT test_dispatch_failure'))


def test_registered_payloads_intervals_and_unknown_ids_fail_without_writes(service):
    queue,owner=service
    previous = queue.list_jobs(owner)
    for handler,payload in [('os.system',{}),('health',{'command':'DROP TABLE c0_jobs'})]:
        with pytest.raises(ValueError):queue.enqueue(owner,handler,payload,'bad')
    for interval in (True,0,59,2678401):
        with pytest.raises(ValueError):queue.create_schedule(owner,name='test-invalid',handler='health',payload={},interval_seconds=interval)
    with pytest.raises(ValueError,match='schedule_not_found'):
        queue.update_schedule(owner,uuid4(),enabled=True,interval_seconds=60)
    assert queue.list_jobs(owner) == previous


def test_schedule_name_conflict_and_repeat_migration_preserve_config(service):
    from czero_core.migrate import migrate_database
    queue,owner=service;name='test-'+uuid4().hex
    task=queue.create_schedule(owner,name=name,handler='maintenance',payload={},interval_seconds=604800)
    with pytest.raises(JobConflict):queue.create_schedule(owner,name=name,handler='health',payload={},interval_seconds=60)
    queue.update_schedule(owner,task['id'],enabled=False,interval_seconds=86400)
    migrate_database(queue.database)
    current=next(s for s in queue.list_schedules(owner) if s['id']==task['id'])
    assert not current['enabled'] and current['interval_seconds']==86400


@pytest.mark.parametrize('planner', ['default', 'nested'])
def test_maintenance_bounds_expired_session_work_and_preserves_accounts(service, planner):
    queue,owner=service
    from czero_core.sessions import SessionService, SessionRejected
    access=queue.access
    sessions=SessionService(access,'test-client')
    cookie=sessions.create(identity(access,access.owner_account_key))
    with queue.database.engine.begin() as c:
        if planner == 'nested':
            for setting in ('enable_hashjoin', 'enable_mergejoin', 'enable_material'):
                c.execute(text('SET LOCAL ' + setting + '=off'))
        c.execute(text("UPDATE c0_sessions SET expires_at=now()-interval '1 hour' WHERE account_id=:id"),{'id':owner.user_id})
        before=c.execute(text('SELECT count(*) FROM c0_sessions WHERE expires_at<=now()')).scalar_one()
        c.execute(text("""INSERT INTO c0_sessions(token_hash,account_id,csrf_token,issuer,client_id,expires_at)
            SELECT md5(:seed || n::text) || md5(n::text || :seed), :account, 'fixture-only',
            :issuer, 'test-client', now()-interval '1 hour' FROM generate_series(1,1005) n"""),
            {'seed':str(uuid4()),'account':owner.user_id,'issuer':access.issuer})
        result=maintenance_handler(c,{})
        assert result['sessions_removed']==1000
        assert c.execute(text('SELECT count(*) FROM c0_sessions WHERE expires_at<=now()')).scalar_one()==before+5
    with pytest.raises(SessionRejected):sessions.get(cookie)
    assert access.profile(owner)['is_owner']
