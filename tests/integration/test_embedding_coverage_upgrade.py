# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Install coverage epochs without rebuilding contextual evidence or vectors."""
import json
import os
from pathlib import Path
from uuid import uuid4

from alembic import command
from alembic.config import Config
import httpx2
import pytest
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

import czero_core.migrate
from czero_core.access import AccessService
from czero_core.database import Database, SCHEMA_REVISION
from czero_core.embeddings import EmbeddingStore
from czero_core.migrate import migrate_database
from czero_core.providers import EmbeddingClient, EmbeddingSettings
from czero_core.retrieval import SearchService
from czero_core.wiki import WikiService
from test_access import owner_actor

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.fixture
def predecessor():
    url = make_url(os.environ['CZERO_TEST_DATABASE_URL'])
    name = 'c0_coverage_upgrade_' + uuid4().hex
    admin = create_engine(url, isolation_level='AUTOCOMMIT', hide_parameters=True)
    database = Database(url.set(database=name).render_as_string(hide_password=False))
    try:
        with admin.connect() as connection:
            connection.exec_driver_sql(f'CREATE DATABASE {name}')
        config = Config()
        config.set_main_option('script_location', str(Path(czero_core.migrate.__file__).with_name('migrations')))
        with database.engine.begin() as connection:
            config.attributes['connection'] = connection
            command.upgrade(config, '0053_worker_fairness')
        yield database
    finally:
        database.close()
        with admin.connect() as connection:
            connection.exec_driver_sql(f'DROP DATABASE IF EXISTS {name} WITH (FORCE)')
        admin.dispose()


def populate_coverage(database):
    key = uuid4()
    access = AccessService(database, 'https://idp.example.test/coverage', key)
    owner = owner_actor((access, database, key))
    wiki = WikiService(database, access)
    page = wiki.create_page(owner, 'retained-index', 'Retained index', 'alpha synthetic retained body',
                            idempotency_key='retained-index')

    def embed(request):
        payload = json.loads(request.content)
        return httpx2.Response(200, json={'model': payload['model'], 'data': [
            {'index': n, 'embedding': [1, 0, 0]} for n, _ in enumerate(payload['input'])
        ]})

    client = EmbeddingClient(
        EmbeddingSettings('https://embedding.example.test/coverage', 'synthetic', dimensions=3, input_format='context-v1'),
        transport=httpx2.MockTransport(embed))
    store = EmbeddingStore(database, client, access)
    with database.engine.begin() as connection:
        connection.execute(text('UPDATE c0_worker_state SET prefer_embedding=false'))
        assert store._index_batch(connection)['indexed'] == 1
    return access, owner, client, page


def retained_rows(connection):
    return tuple(connection.execute(text(sql)).scalar_one() for sql in (
        'SELECT row_to_json(w)::text FROM c0_wiki_revisions w',
        'SELECT row_to_json(e)::text FROM c0_embeddings e',
        'SELECT row_to_json(p)::text FROM c0_embedding_profiles p',
        'SELECT prefer_embedding FROM c0_worker_state',
    ))


def test_blocked_populated_upgrade_is_atomic_and_retry_preserves_evidence(predecessor):
    database = predecessor
    access, owner, client, page = populate_coverage(database)

    def bounded(connection):
        connection.exec_driver_sql("SET LOCAL statement_timeout='150ms'")

    with database.engine.begin() as blocker:
        before = retained_rows(blocker)
        blocker.exec_driver_sql('LOCK TABLE c0_embeddings IN ROW EXCLUSIVE MODE')
        event.listen(database.engine, 'begin', bounded)
        try:
            with pytest.raises(DBAPIError) as failed:
                migrate_database(database)
            assert failed.value.orig.sqlstate == '57014'
        finally:
            event.remove(database.engine, 'begin', bounded)

    with database.engine.connect() as connection:
        assert connection.execute(text('SELECT version_num FROM alembic_version')).scalar_one() == '0053_worker_fairness'
        assert connection.execute(text("SELECT to_regclass('c0_embedding_coverage_epochs')")).scalar_one() is None
        assert retained_rows(connection) == before

    migrate_database(database)
    migrate_database(database)
    assert database.health()['schema_revision'] == SCHEMA_REVISION
    with database.engine.connect() as connection:
        assert retained_rows(connection) == before
        assert connection.execute(text('SELECT count(*) FROM c0_embedding_coverage_dirty')).scalar_one() == 0
        assert connection.execute(text('SELECT count(*) FROM c0_embedding_coverage_epochs')).scalar_one() == 1
    service = SearchService(database, access, embedding_client=client)
    result = service.search(owner, 'alpha', mode='semantic')
    assert result['retrieval_method'] == 'semantic'
    assert result['hits'][0]['id'] == page['content']['id']
    assert service.search(owner, 'alpha', mode='semantic')['hits'] == result['hits']

    # Reclassifying one stored identity could hide a concurrent legacy insert
    # from contextual invalidation. All supported format changes use a new profile.
    with pytest.raises(DBAPIError) as immutable:
        with database.engine.begin() as connection:
            connection.execute(text("UPDATE c0_embedding_profiles SET input_format='legacy'"))
    assert immutable.value.orig.sqlstate == '23514'
    with database.engine.connect() as connection:
        assert retained_rows(connection) == before
