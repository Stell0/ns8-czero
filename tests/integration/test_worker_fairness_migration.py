# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Upgrade a populated worker queue without changing its saved identities."""
import os
from pathlib import Path
import time
from uuid import uuid4

from alembic import command
from alembic.config import Config
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

import czero_core.migrate
from czero_core.access import AccessService
from czero_core.database import Database, SCHEMA_REVISION
from czero_core.identity import VerifiedIdentity
from czero_core.jobs import Handler, JobService, default_registry
from czero_core.migrate import migrate_database
from czero_core.worker import Worker

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.fixture
def predecessor():
    url = make_url(os.environ['CZERO_TEST_DATABASE_URL'])
    name = 'c0_worker_upgrade_' + uuid4().hex
    admin = create_engine(url, isolation_level='AUTOCOMMIT', hide_parameters=True)
    database = Database(url.set(database=name).render_as_string(hide_password=False))
    try:
        with admin.connect() as connection:
            connection.exec_driver_sql(f'CREATE DATABASE {name}')
        config = Config()
        config.set_main_option('script_location', str(Path(czero_core.migrate.__file__).with_name('migrations')))
        with database.engine.begin() as connection:
            config.attributes['connection'] = connection
            command.upgrade(config, '0052_personal_inventory')
            connection.execute(text('UPDATE c0_scheduled_tasks SET enabled=false'))
        yield database
    finally:
        database.close()
        with admin.connect() as connection:
            connection.exec_driver_sql(f'DROP DATABASE IF EXISTS {name} WITH (FORCE)')
        admin.dispose()


def test_upgrade_preserves_jobs_and_rerun_preserves_the_next_turn(predecessor):
    database = predecessor
    issuer, key = 'https://idp.example.test', uuid4()
    access = AccessService(database, issuer, key)
    owner = access.resolve(VerifiedIdentity(issuer, 'owner', str(key), 'owner', 'Owner', time.time() + 300))
    registry = default_registry()
    registry.register(Handler('embedding.index', lambda c, p: {'indexed': 0}))
    queue = JobService(database, registry, access)
    ordinary = queue.enqueue(owner, 'health', {}, 'predecessor-health')
    embeddings = [queue.enqueue(owner, 'embedding.index', {}, f'predecessor-embedding-{i}') for i in range(2)]
    with database.engine.connect() as connection:
        shared = connection.execute(text('SELECT knowledge_space_id FROM instance_metadata')).scalar_one()

    migrate_database(database)

    assert database.health()['schema_revision'] == SCHEMA_REVISION
    with database.engine.connect() as connection:
        assert connection.execute(text('SELECT knowledge_space_id FROM instance_metadata')).scalar_one() == shared
    for job in [ordinary, *embeddings]:
        assert queue.get_job(owner, job['id']) == job
    assert Worker(database, registry).tick(max_jobs=1) == 1
    assert queue.get_job(owner, embeddings[0]['id'])['state'] == 'succeeded'

    migrate_database(database)

    assert Worker(database, registry).tick(max_jobs=1) == 1
    assert queue.get_job(owner, ordinary['id'])['state'] == 'succeeded'
    assert queue.get_job(owner, embeddings[1]['id'])['state'] == 'queued'
    assert len(queue.job_runs(owner, embeddings[0]['id'])) == 1
