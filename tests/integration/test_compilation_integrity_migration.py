# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Transactional compilation integrity upgrade from an installed Core 0.55.0."""
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import UUID, uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DataError, DBAPIError, IntegrityError

from czero_core.access import AccessService
from czero_core.compilation import CompilationService
from czero_core.database import Database, SCHEMA_REVISION
from czero_core import migrate
from czero_core.migrate import migrate_database
from czero_core.projects import ProjectService
from test_project_evidence import finding, result_data
from test_project_monitoring import begin, call, finish, observe, row, setup
from test_access import identity
from test_compilation import checkpoint


pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL URL required')
RELEASE = 'a85dac044bc4b38e0bb581111cda4a04a104124a'
MONITORING_REVISION = '0049_monitor_receipt_lookup'
OFFSET_CHECK = 'c0_compilation_dependencies_paired_offsets'
COUNTER_CHECK = 'c0_compilation_runs_budget_integer_counters'
COUNTER_LIMITS = {'requests': 1000000, 'charged_tokens': 1000000000000,
                  'observed_tokens': 1000000000000, 'unknown_requests': 1000000}
SET_OFFSETS = text('UPDATE c0_compilation_dependencies SET start_offset=:start, end_offset=:end WHERE id=:id')
SET_BUDGET_DATA = text('UPDATE c0_compilation_runs SET data=CAST(:data AS jsonb) WHERE id=:id')


RELEASED_SEED = '''
from datetime import datetime, timezone
from importlib.metadata import distribution
import json
import os
from pathlib import Path
import time
from uuid import uuid4

from sqlalchemy import text
from czero_core.access import AccessService
from czero_core.compilation import CompilationService
from czero_core.compilation_schema import defaults
from czero_core.database import Database
from czero_core.identity import VerifiedIdentity
from czero_core.jobs import default_registry
from czero_core.migrate import migrate_database
from czero_core.sources import OriginalStore, SourceService, register_source_handlers
from czero_core.spaces import SpaceService
from czero_core.wiki import WikiService

dist = distribution('czero-core')
assert dist.version == '0.55.0'
assert json.loads(dist.read_text('direct_url.json'))['vcs_info']['commit_id'] == os.environ['CZERO_COMPILATION_RELEASE']
db = Database()
migrate_database(db)
assert db.health()['schema_revision'] == '0048_consent_flows'
issuer, key = 'https://upgrade.example.invalid', uuid4()
access = AccessService(db, issuer, key)
owner = access.resolve(VerifiedIdentity(issuer, 'provider-subject', str(key), 'owner', 'Owner', time.time()+300))
space = SpaceService(db, access).create(owner, 'Compilation upgrade', idempotency_key='space')['id']
originals = OriginalStore(Path(os.environ['CZERO_COMPILATION_ORIGINALS']))
registry = default_registry()
register_source_handlers(registry, db, originals)
sources = SourceService(db, access, registry, originals).in_space(space)
original = sources.ingest_text(owner, title='Fixture source', body='Synthetic compilation evidence.', idempotency_key='source')
with db.engine.begin() as connection:
    registry.get('source.extract').execute(connection, {'version_id': original['id']})
chunks = sources.chunks(owner, sources.document(owner, original['id'])['id'])
page = WikiService(db, access).in_space(space).create_page(owner, 'fixture', 'Fixture', 'Retained authored text.', idempotency_key='page')
now = datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc)
compiler = CompilationService(db, access, clock=lambda: now).in_space(space)
compiler.configure(owner, {**defaults(), 'enabled': True, 'daily_model_requests': 2, 'daily_model_tokens': 250},
                   expected_revision=0, authorization_ref='synthetic:operator', idempotency_key='policy')
bindings = compiler.source_bindings(owner, [{'logical_document_id': str(original['source_id']),
    'revision_id': str(original['id']), 'chunk_ids': [str(chunks[0]['id'])]}])['source_bindings']
target = {'kind': 'page', 'id': page['id'], 'revision': page['revision'], 'content_id': page['content']['id'],
          'content_hash': page['content']['content_hash']}
compiler.propose(owner, {'policy_revision': 1, 'origin': 'manual', 'reason': 'incomplete_page',
    'topic_key': 'fixture', 'source_bindings': bindings, 'target': target}, idempotency_key='task')
run = compiler.claim_run(owner, {'kind': 'manual', 'cycle_key': 'upgrade', 'lease_owner': 'fixture',
    'policy_revision': 1}, idempotency_key='run')
call = str(uuid4())
def checkpoint(current, action, **fields):
    return compiler.checkpoint(owner, {'lease': run['lease'], 'expected_revision': current['run']['revision'],
        'action': action, 'request_id': call, **fields}, idempotency_key=action)
task = run['tasks'][0]
reserved = checkpoint(run, 'reserve_model', task_id=task['id'], expected_task_revision=task['revision'], reserved_tokens=100)
started = checkpoint(reserved, 'start_model')
uncertain = checkpoint(started, 'uncertain_model')
print(json.dumps({'issuer': issuer, 'key': str(key), 'space': space, 'now': now.isoformat(), 'call': call,
                  'task_id': task['id'], 'version': str(original['id']), 'chunk': str(chunks[0]['id']),
                  'run': {**uncertain, 'lease': run['lease']}}))
db.close()
'''


@pytest.fixture(scope='module')
def released_core_python(tmp_path_factory):
    supplied = os.getenv('CZERO_TEST_COMPILATION_PREDECESSOR_PYTHON')
    if supplied:
        return Path(supplied).absolute()
    directory = tmp_path_factory.mktemp('released-compilation-core')
    python = directory/'venv/bin/python'
    commands = (['uv', 'venv', '--python', sys.executable, str(directory/'venv')],
                ['uv', 'pip', 'install', '--python', str(python),
                 f'czero-core @ git+https://github.com/Stell0/ns8-czero.git@{RELEASE}#subdirectory=packages/czero-core'])
    for command in commands:
        result = subprocess.run(command, capture_output=True, timeout=240,
                                env={**os.environ, 'UV_CACHE_DIR': str(directory/'cache')})
        (directory/'install.log').write_bytes(result.stdout + result.stderr)
        assert result.returncode == 0, 'Released Core install failed; inspect private install.log'
    return python


@pytest.fixture
def compilation_upgrade_db():
    url = make_url(os.environ['CZERO_TEST_DATABASE_URL'])
    name = 'c0_compilation_integrity_' + uuid4().hex
    admin = create_engine(url, hide_parameters=True)
    with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
        connection.execute(text('CREATE DATABASE ' + name))
    database = Database(url.set(database=name).render_as_string(hide_password=False))
    try:
        yield database
    finally:
        database.close()
        with admin.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
            connection.execute(text('DROP DATABASE ' + name + ' WITH (FORCE)'))
        admin.dispose()


@pytest.fixture
def released_compilation(compilation_upgrade_db, released_core_python, tmp_path):
    result = subprocess.run([str(released_core_python), '-I', '-c', RELEASED_SEED],
        capture_output=True, timeout=60, env={**os.environ,
            'CZERO_DATABASE_URL': compilation_upgrade_db.engine.url.render_as_string(hide_password=False),
            'CZERO_COMPILATION_RELEASE': RELEASE, 'CZERO_COMPILATION_ORIGINALS': str(tmp_path/'originals')})
    (tmp_path/'seed.log').write_bytes(result.stderr)
    assert result.returncode == 0, 'Released Core fixture failed; inspect private seed.log'
    return compilation_upgrade_db, json.loads(result.stdout)


def _validated_checks(connection):
    return dict(connection.execute(text('SELECT conname, convalidated FROM pg_constraint WHERE conname IN (:offset, :counter)'),
                                   {'offset': OFFSET_CHECK, 'counter': COUNTER_CHECK}).all())


def _compilation_rows(connection):
    tables = ('policies', 'runs', 'dependencies', 'tasks', 'sources', 'events')
    return {table: connection.execute(text(f'SELECT to_jsonb(row) FROM c0_compilation_{table} AS row '
                                           'ORDER BY to_jsonb(row)::text')).scalars().all() for table in tables}


def test_fresh_compilation_integrity_migration_can_run_twice(compilation_upgrade_db):
    for _ in range(2):
        migrate_database(compilation_upgrade_db)
        assert compilation_upgrade_db.health()['schema_revision'] == SCHEMA_REVISION
        with compilation_upgrade_db.engine.connect() as connection:
            assert _validated_checks(connection) == {OFFSET_CHECK: True, COUNTER_CHECK: True}


def test_compilation_upgrade_can_retry_after_lock_timeout(released_compilation):
    database, _ = released_compilation
    with database.engine.connect() as connection:
        before = _compilation_rows(connection)
    with database.engine.begin() as competing_connection:
        competing_connection.execute(text('LOCK TABLE c0_compilation_dependencies IN ACCESS SHARE MODE'))
        with pytest.raises(DBAPIError) as interrupted:
            migrate_database(database)
        assert interrupted.value.orig.sqlstate == '57014'
        assert competing_connection.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0048_consent_flows'
        assert _compilation_rows(competing_connection) == before
        assert _validated_checks(competing_connection) == {}

    migrate_database(database)
    assert database.health()['schema_revision'] == SCHEMA_REVISION
    with database.engine.connect() as connection:
        assert _compilation_rows(connection) == before
        assert _validated_checks(connection) == {OFFSET_CHECK: True, COUNTER_CHECK: True}


def test_compilation_upgrade_blocks_invalid_rows_then_preserves_debits_on_retry(released_compilation):
    database, ids = released_compilation
    with database.engine.begin() as connection:
        dependencies = connection.execute(text('SELECT id, start_offset, end_offset FROM c0_compilation_dependencies '
                                               'ORDER BY chunk_id NULLS FIRST')).mappings().all()
        whole_document, chunk = dependencies
        assert (whole_document['start_offset'], whole_document['end_offset']) == (None, None)
        assert chunk['start_offset'] == 0 and chunk['end_offset'] > 0
        for dependency, start, end in [(whole_document, None, chunk['end_offset']), (chunk, 0, None)]:
            connection.execute(SET_OFFSETS, {'id': dependency['id'], 'start': start, 'end': end})
        budget_id, budget = connection.execute(text("SELECT id, data FROM c0_compilation_runs WHERE state='budget'")).one()
        assert {key: budget[key] for key in COUNTER_LIMITS} == {
            'requests': 1, 'charged_tokens': 100, 'observed_tokens': 0, 'unknown_requests': 1}
        integer_budget = {**budget, 'fixture_metadata': {'retained': '00100'}}
        legacy_budget = {**integer_budget, 'requests': '0001', 'charged_tokens': ' +100 ',
                         'observed_tokens': ' -0 ', 'unknown_requests': '+1'}
        connection.execute(SET_BUDGET_DATA, {'id': budget_id, 'data': json.dumps(legacy_budget)})
        connection.execute(text('UPDATE c0_compilation_runs SET data=data || CAST(:extra AS jsonb) WHERE id=:id'),
                           {'id': ids['run']['run']['id'], 'extra': json.dumps({'requests': '0001', 'charged_tokens': None})})
        invalid_ids = {key: str(uuid4()) for key in COUNTER_LIMITS}
        rows_to_insert = {**{identifier: {**integer_budget, key: None} for key, identifier in invalid_ids.items()},
                          str(uuid4()): {**integer_budget, **COUNTER_LIMITS}}
        connection.execute(text('''INSERT INTO c0_compilation_runs(id,space_id,kind,cycle_key,state,policy_revision,
            actor_id,fencing_generation,database_epoch,attempts,started_at,updated_at,window_start,window_end,data)
            SELECT :id,space_id,'budget_week',:cycle,state,policy_revision,actor_id,fencing_generation,database_epoch,
                attempts,started_at,updated_at,window_start-interval '1 week',window_end-interval '1 week',CAST(:data AS jsonb)
            FROM c0_compilation_runs WHERE id=:budget'''),
            [{'id': identifier, 'cycle': identifier, 'data': json.dumps(data), 'budget': budget_id}
             for identifier, data in rows_to_insert.items()])
        before = _compilation_rows(connection)

    with pytest.raises(RuntimeError) as error:
        migrate_database(database)
    assert str(error.value) == 'compilation_integrity_preflight_blocked: invalid_dependency_offsets=2, invalid_budget_rows=4'
    with database.engine.begin() as connection:
        assert connection.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0048_consent_flows'
        assert _compilation_rows(connection) == before
        assert _validated_checks(connection) == {}
        connection.execute(SET_OFFSETS, [{'id': dependency['id'], 'start': dependency['start_offset'],
                                         'end': dependency['end_offset']} for dependency in dependencies])
        connection.execute(SET_BUDGET_DATA, [{'id': identifier, 'data': json.dumps(integer_budget)}
                                             for identifier in invalid_ids.values()])
        expected = _compilation_rows(connection)
        next(row for row in expected['runs'] if row['id'] == str(budget_id))['data'] = integer_budget

    for _ in range(2):
        migrate_database(database)
        assert database.health()['schema_revision'] == SCHEMA_REVISION
        with database.engine.connect() as connection:
            assert _validated_checks(connection) == {OFFSET_CHECK: True, COUNTER_CHECK: True}
            assert _compilation_rows(connection) == expected

    with database.engine.begin() as connection:
        for start, end, constraint in [(None, 1, OFFSET_CHECK), (0, None, OFFSET_CHECK),
                (-1, 1, 'c0_compilation_dependencies_check'), (1, 1, 'c0_compilation_dependencies_check'),
                (2, 1, 'c0_compilation_dependencies_check')]:
            with pytest.raises(IntegrityError) as rejected, connection.begin_nested():
                connection.execute(SET_OFFSETS, {'id': chunk['id'], 'start': start, 'end': end})
            assert rejected.value.orig.diag.constraint_name == constraint
        for key, maximum in COUNTER_LIMITS.items():
            for value, constraint in [(None, COUNTER_CHECK), ('0', COUNTER_CHECK),
                    (-1, 'c0_compilation_runs_check1'), (maximum + 1, 'c0_compilation_runs_check1')]:
                with pytest.raises(IntegrityError) as rejected, connection.begin_nested():
                    connection.execute(SET_BUDGET_DATA,
                        {'id': budget_id, 'data': json.dumps({**integer_budget, key: value})})
                assert rejected.value.orig.diag.constraint_name == constraint
            with pytest.raises(DataError) as fractional, connection.begin_nested():
                connection.execute(SET_BUDGET_DATA,
                    {'id': budget_id, 'data': json.dumps({**integer_budget, key: 0.5})})
            assert fractional.value.orig.sqlstate == '22P02'

    key = UUID(ids['key'])
    access = AccessService(database, ids['issuer'], key)
    owner = access.resolve(identity(access, key))
    now = datetime.fromisoformat(ids['now'])
    service = CompilationService(database, access, clock=lambda: now).in_space(ids['space'])
    compiler = service, owner
    resolved = checkpoint(compiler, ids['run'], 'reconcile_returned', request_id=ids['call'],
                          observed_tokens=140, external_reference_hash='b'*64)
    task = service.get_task(owner, ids['task_id'])
    denied = checkpoint(compiler, resolved, 'reserve_model', task, request_id=str(uuid4()), reserved_tokens=111)
    assert denied['outcome'] == 'deferred_budget' and denied['retryable']
    accepted = checkpoint(compiler, resolved, 'reserve_model', task, request_id=str(uuid4()), reserved_tokens=110)
    assert accepted['outcome'] == 'reserve_model'
    charged = next(row for row in service.status(owner)['budgets'] if row['id'] == str(budget_id))['data']
    assert charged == {**integer_budget, 'requests': 2, 'charged_tokens': 250, 'observed_tokens': 140}


def _seed_monitoring_receipt(database, ids):
    key = UUID(ids['key'])
    access = AccessService(database, ids['issuer'], key)
    owner = access.resolve(identity(access, key))
    now = datetime.fromisoformat(ids['now']).replace(hour=7)
    service = ProjectService(database, access, clock=lambda: now).in_space(ids['space'])
    manifest = {'project_id': ids['space'], 'space_id': ids['space'], 'name': 'Upgrade fixture',
                'purpose': 'Test data preservation', 'scope': 'Synthetic compilation sources'}
    service, owner, lease = setup((service, manifest, owner, None))
    cycle = begin(service, owner, lease)
    query = call(service, owner, lease, cycle)
    reference = 'synthetic:compilation-source'
    observe(service, owner, lease, query, selected_sources=[reference])
    inspection = call(service, owner, lease, cycle, 'source', reference)
    service.monitor_observe(owner, lease, inspection['call_id'], 'started', idempotency_key='inspect')
    service.monitor_observe(owner, lease, inspection['call_id'], 'succeeded', version_id=ids['version'],
                            citation_ids=[ids['chunk']], external_reference=reference,
                            summary='Read the retained source passage.', idempotency_key='observed')
    evidence = result_data(finding({'id': ids['chunk']}, statement='The fixture contains synthetic compilation evidence.'))
    result = row(service.save_result(owner, lease, evidence, cycle_id=cycle['cycle_id'],
                                     idempotency_key='monitor-result'), 'result_v1')
    pending = finish(service, owner, lease, cycle, 'complete', result_reference=result['id'])
    assert pending['outcome'] == 'monitoring_awaiting_merge'
    return pending


def test_compilation_upgrade_retries_from_committed_monitoring_revision(released_compilation, released_core_python):
    database, ids = released_compilation
    config = Config()
    config.set_main_option('script_location', str(Path(migrate.__file__).with_name('migrations')))
    with database.engine.begin() as connection:
        config.attributes['connection'] = connection
        command.upgrade(config, MONITORING_REVISION)

    # Use the installed predecessor for writes while the database is still
    # at 0049. Candidate project operations require the newer space tables.
    seed = """
import json, sys
from czero_core.database import Database, SCHEMA_REVISION
assert SCHEMA_REVISION == '0048_consent_flows'
# Append only after importing the installed Core. The test helpers need pytest.
sys.path.extend(json.loads(sys.argv[1]))
from test_compilation_integrity_migration import _seed_monitoring_receipt
print(json.dumps(_seed_monitoring_receipt(Database(), json.load(sys.stdin))))
"""
    result = subprocess.run([str(released_core_python), '-I', '-c', seed,
        json.dumps([str(Path(__file__).parent), str(Path(pytest.__file__).resolve().parents[1])])],
        input=json.dumps(ids), capture_output=True, text=True, timeout=60, check=True,
        env={**os.environ, 'CZERO_DATABASE_URL': database.engine.url.render_as_string(hide_password=False)})
    pending = json.loads(result.stdout)
    version = text('SELECT version_num FROM alembic_version')
    receipt = text("""SELECT result FROM c0_knowledge_receipts WHERE space_id=:space
                      AND result->>'outcome'='monitoring_awaiting_merge'""")
    index = text("SELECT pg_get_indexdef('c0_knowledge_receipts_monitor_lookup'::regclass)")
    with database.engine.begin() as connection:
        assert connection.execute(version).scalar_one() == MONITORING_REVISION
        assert connection.execute(receipt, {'space': ids['space']}).scalar_one() == pending
        original_index = connection.execute(index).scalar_one()
        assert 'monitoring_awaiting_merge' in original_index
        budget_id, counters = connection.execute(text("SELECT id, data FROM c0_compilation_runs WHERE state='budget'")).one()
        assert counters['charged_tokens'] == 100
        connection.execute(SET_BUDGET_DATA, {'id': budget_id, 'data': json.dumps({**counters, 'charged_tokens': '0100'})})
        dependency, start, end = connection.execute(text('SELECT id, start_offset, end_offset FROM c0_compilation_dependencies '
                                                        'WHERE chunk_id IS NOT NULL')).one()
        connection.execute(SET_OFFSETS, {'id': dependency, 'start': start, 'end': None})
        ambiguous = _compilation_rows(connection)

    with pytest.raises(RuntimeError, match='invalid_dependency_offsets=1, invalid_budget_rows=0'):
        migrate_database(database)
    with database.engine.begin() as connection:
        assert connection.execute(version).scalar_one() == MONITORING_REVISION
        assert _validated_checks(connection) == {} and _compilation_rows(connection) == ambiguous
        assert connection.execute(receipt, {'space': ids['space']}).scalar_one() == pending
        assert connection.execute(index).scalar_one() == original_index
        connection.execute(SET_OFFSETS, {'id': dependency, 'start': start, 'end': end})
        expected = _compilation_rows(connection)
        next(run for run in expected['runs'] if run['id'] == str(budget_id))['data'] = counters

    for _ in range(2):
        migrate_database(database)
        assert database.health()['schema_revision'] == SCHEMA_REVISION
        with database.engine.connect() as connection:
            assert _validated_checks(connection) == {OFFSET_CHECK: True, COUNTER_CHECK: True}
            assert _compilation_rows(connection) == expected
            assert connection.execute(receipt, {'space': ids['space']}).scalar_one() == pending
            assert connection.execute(index).scalar_one() == original_index
