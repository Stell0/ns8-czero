# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Contextual coverage proofs use the same committed snapshot as search."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import os
from threading import Barrier
from uuid import UUID

import pytest
from sqlalchemy import event, text

from czero_core.current_content import content_lock
from czero_core.database import Database
from czero_core.embeddings import EmbeddingStore
from czero_core.providers import EmbeddingClient
from czero_core.retrieval import SearchService
from czero_core.spaces import SpaceService
from czero_core.structured import StructuredFilters, StructuredSearchService
from test_embeddings import indexed
from test_retrieval import search, wiki, sources, access
from test_retrieval_evidence_context import contextual
from test_sources import execute, upload
from test_spaces import spaces, create
from test_wiki import create_page

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def publish(sources, label):
    version = upload(sources, data=f'alpha synthetic source {label}'.encode())
    execute(sources, 'source.extract', version['id'])
    return version


def index_all(store, max_batches=5):
    count = 0
    for _ in range(max_batches):
        with store.database.engine.begin() as connection:
            batch = store._index_batch(connection)
        count += batch['indexed']
        if not batch['indexed']:
            return count
    pytest.fail('synthetic corpus did not finish indexing')


def recorded_queries(engine, run):
    statements = []

    def record(_connection, _cursor, statement, _params, _context, _executemany):
        statements.append(statement)

    event.listen(engine, 'before_cursor_execute', record)
    try:
        result = run()
    finally:
        event.remove(engine, 'before_cursor_execute', record)
    return result, statements


def aggregates(statements):
    return sum(' AS source_expected,' in sql or 'SELECT count(*) FROM c0_embeddings e' in sql
               for sql in statements)


def semantic(service, actor, *, expected='semantic', aggregates_expected=None):
    result, sql = recorded_queries(service.database.engine, lambda: service.search(actor, 'alpha', mode='semantic'))
    assert result['retrieval_method'] == expected
    if aggregates_expected is not None:
        assert aggregates(sql) == aggregates_expected
    return result, sql


def epochs(connection):
    return dict(connection.execute(text('SELECT space_id, epoch FROM c0_embedding_coverage_epochs')).all())


def dirty(connection):
    return connection.execute(text('SELECT count(*) FROM c0_embedding_coverage_dirty')).scalar_one()


def delete_vector(connection, version):
    count = connection.execute(text('''DELETE FROM c0_embeddings e USING c0_chunks c,c0_documents d
        WHERE e.source_chunk_id=c.id AND c.document_id=d.id AND d.version_id=:id'''), {'id': version['id']}).rowcount
    assert count == 1


@pytest.mark.parametrize('rows', [1, 4])
def test_warm_query_uses_no_coverage_aggregate(contextual, rows):
    store, (service, wiki, sources), _ = contextual
    for number in range(rows):
        publish(sources, number)
        create_page(wiki, title='Synthetic alpha', body='alpha synthetic wiki')
    assert index_all(store) == rows * 2
    actor = wiki[1]
    service = SearchService(store.database, service.access, embedding_client=store.client)

    first, _ = semantic(service, actor, aggregates_expected=3)
    second, sql = semantic(service, actor, aggregates_expected=0)
    assert first['hits'] == second['hits']
    assert len(second['hits']) == rows * 2
    assert sum('SELECT epoch FROM c0_embedding_coverage_epochs WHERE space_id=' in item for item in sql) == 2

    # A newly constructed filtered service shares only the unfiltered proof.
    structured = StructuredSearchService(store.database, service.access, embedding_client=store.client)
    result, sql = recorded_queries(store.database.engine, lambda: structured.search(
        actor, 'alpha', mode='semantic', filters=StructuredFilters(categories=['wiki'])))
    assert result['retrieval_method'] == 'semantic'
    assert len(result['hits']) == rows
    assert not aggregates(sql)
    assert any('SELECT 1 FROM c0_embeddings e WHERE' in item and 'LIMIT 1' in item for item in sql)

    # A different database owner, and the original owner after disposal, are cold.
    other = Database(os.environ['CZERO_TEST_DATABASE_URL'])
    try:
        fresh = SearchService(other, service.access, embedding_client=store.client)
        semantic(fresh, actor, aggregates_expected=3)
    finally:
        other.close()
    store.database.engine.dispose()
    semantic(service, actor, aggregates_expected=3)


def test_empty_and_partial_readiness_are_cached_until_eligibility_changes(contextual):
    store, (service, wiki, sources), _ = contextual
    actor = wiki[1]
    service = SearchService(store.database, service.access, embedding_client=store.client)
    with store.database.engine.begin() as connection:
        store._profile(connection, create=True)
    for expected in [3, 0]:
        result, _ = semantic(service, actor, expected='text', aggregates_expected=expected)
        assert result['fallback_reason'] == 'embedding_index_not_ready'

    # A missing marker cannot bind a memoized answer to any snapshot.
    with store.database.engine.begin() as connection:
        connection.execute(text('DELETE FROM c0_embedding_coverage_epochs WHERE space_id=:id'),
                           {'id': SpaceService.shared_id(connection)})
    for _ in range(2):
        semantic(service, actor, expected='text', aggregates_expected=3)

    first = publish(sources, 'first')
    second = publish(sources, 'second')
    assert index_all(store) == 2
    semantic(service, actor, aggregates_expected=3)
    with store.database.engine.begin() as connection:
        delete_vector(connection, second)
    for expected in [3, 0]:
        result, _ = semantic(service, actor, expected='text', aggregates_expected=expected)
        assert result['fallback_reason'] == 'embedding_index_not_ready'

    # Removing an uncovered current source can make the remaining coverage complete.
    current = sources[0].get(sources[1], second['source_id'])
    sources[0].delete(sources[1], second['source_id'], expected_revision=current['revision'])
    result, _ = semantic(service, actor, aggregates_expected=3)
    assert {hit['resource_id'] for hit in result['hits']} == {str(first['source_id'])}


def test_publication_and_wiki_archive_change_readiness_without_retaining_old_vectors(contextual):
    store, (service, wiki, sources), _ = contextual
    actor = wiki[1]
    source = publish(sources, 'old')
    page = create_page(wiki, body='alpha previous text')
    assert index_all(store) == 2
    service = SearchService(store.database, service.access, embedding_client=store.client)
    semantic(service, actor, aggregates_expected=3)

    revised = wiki[0].update_page(actor, page['id'], 'Updated', 'alpha revised Wiki body',
        expected_revision=page['revision'], idempotency_key='new-body')
    result, _ = semantic(service, actor, expected='text', aggregates_expected=3)
    assert result['fallback_reason'] == 'embedding_index_not_ready'
    assert index_all(store) == 1
    semantic(service, actor, aggregates_expected=3)
    wiki[0].delete_page(actor, revised['id'], expected_revision=revised['revision'], idempotency_key='archive')
    result, _ = semantic(service, actor, aggregates_expected=3)
    assert {hit['resource_id'] for hit in result['hits']} == {str(source['source_id'])}

    with store.database.engine.connect() as connection:
        assert connection.execute(text('''SELECT count(*) FROM c0_embeddings e JOIN c0_wiki_chunks w ON w.id=e.wiki_chunk_id
            WHERE w.revision_id=:revision'''), {'revision': revised['content']['id']}).scalar_one() == 1
    current = sources[0].get(sources[1], source['source_id'])
    staged = upload(sources, data=b'alpha new source', source_id=source['source_id'], expected_revision=current['revision'])
    result, _ = semantic(service, actor)
    assert result['hits'][0]['citation']['version_id'] == str(source['id'])
    execute(sources, 'source.extract', staged['id'])
    result, _ = semantic(service, actor, expected='text', aggregates_expected=3)
    assert result['fallback_reason'] == 'embedding_index_not_ready'
    assert result['hits'][0]['citation']['version_id'] == str(staged['id'])
    assert index_all(store) == 1
    semantic(service, actor, aggregates_expected=3)


def test_rollbacks_cannot_change_epochs_or_seed_a_search_proof(contextual):
    store, (service, wiki, sources), _ = contextual
    actor = wiki[1]
    version = publish(sources, 'rollback')
    assert index_all(store) == 1
    service = SearchService(store.database, service.access, embedding_client=store.client)
    semantic(service, actor, aggregates_expected=3)
    engine = store.database.engine
    with engine.begin() as writer:
        original = epochs(writer)
        savepoint = writer.begin_nested()
        delete_vector(writer, version)
        assert dirty(writer) == 1
        assert not store._ready(writer, store._profile(writer))
        assert epochs(writer) == original
        semantic(service, actor, aggregates_expected=0)
        savepoint.rollback()
        assert dirty(writer) == 0
    with engine.connect() as writer:
        delete_vector(writer, version)
        assert dirty(writer) == 1
        writer.rollback()
    with engine.connect() as connection:
        assert epochs(connection) == original
        assert dirty(connection) == 0
    semantic(service, actor, aggregates_expected=0)


@pytest.mark.parametrize('mutation', ['reindex', 'delete-vector', 'source-label', 'wiki-label'])
def test_changes_during_provider_call_recheck_readiness(contextual, monkeypatch, mutation):
    store, (service, wiki, sources), _ = contextual
    source = publish(sources, 'change')
    page = create_page(wiki, title='Synthetic Wiki', body='synthetic guide')
    assert index_all(store) == 2
    actor = wiki[1]
    service = SearchService(store.database, service.access, embedding_client=store.client)
    semantic(service, actor, aggregates_expected=3)
    original_embed = store.client.embed

    def change(inputs):
        if mutation == 'source-label':
            current = sources[0].get(sources[1], source['source_id'])
            revised = upload(sources, data=b'alpha synthetic source change', title='New source title',
                             source_id=source['source_id'], expected_revision=current['revision'])
            assert revised['id'] == source['id']
        elif mutation == 'wiki-label':
            revised = wiki[0].update_page(actor, page['id'], 'New Wiki title', 'synthetic guide',
                expected_revision=page['revision'], idempotency_key='same-body-title')
            assert revised['content']['id'] == page['content']['id']
        else:
            with store.database.engine.begin() as connection:
                if mutation == 'reindex':
                    store._reindex(connection, {'profile_id': str(store.profile_id), 'expected_generation': 1})
                else:
                    delete_vector(connection, source)
        return original_embed(inputs)

    monkeypatch.setattr(store.client, 'embed', change)
    result, sql = semantic(service, actor, expected='text', aggregates_expected=0 if mutation == 'reindex' else 3)
    assert result['fallback_reason'] == 'embedding_index_not_ready'
    assert not any('WITH nearest AS MATERIALIZED' in statement for statement in sql)
    with store.database.engine.connect() as connection:
        if mutation == 'reindex':
            assert connection.execute(text('SELECT count(*) FROM c0_embeddings WHERE generation=1')).scalar_one() == 2


def test_pre_provider_wiki_and_legacy_writes_do_not_wait_for_epoch(contextual):
    store, (service, wiki, _), _ = contextual
    create_page(wiki, title='Synthetic alpha', body='alpha synthetic wiki')
    engine = store.database.engine
    legacy = EmbeddingStore(store.database, EmbeddingClient(
        replace(store.client.settings, input_format='legacy'), transport=store.client._transport), service.access)
    with engine.begin() as connection:
        shared = SpaceService.shared_id(connection)
        store._profile(connection, create=True)
        legacy._profile(connection, create=True)
    try:
        with engine.begin() as writer:
            old = epochs(writer)
            writer.execute(text('SELECT epoch FROM c0_embedding_coverage_epochs WHERE space_id=:id FOR UPDATE'),
                           {'id': shared})
            content_lock(writer)
            # Contextual indexing prepares Wiki chunks before provider I/O.
            with engine.begin() as worker:
                result = store._index_batch(worker)
                assert result['status'] == 'busy'
                assert dirty(worker) == 0
                assert worker.execute(text('SELECT count(*) FROM c0_wiki_chunks')).scalar_one() == 1
            with engine.begin() as worker:
                assert legacy._index_batch(worker)['indexed'] == 1
                assert dirty(worker) == 0
            assert epochs(writer) == old
        assert index_all(store) == 1
        with engine.connect() as connection:
            assert epochs(connection)[shared] != old[shared]
    finally:
        with engine.begin() as connection:
            connection.execute(text('DELETE FROM c0_embedding_profiles WHERE id=:id'), {'id': legacy.profile_id})


@pytest.mark.parametrize('observe_between', [False, True])
def test_opposite_order_writers_publish_epochs_at_commit(spaces, contextual, observe_between):
    store, (service, wiki, sources), _ = contextual
    actor = wiki[1]
    private = UUID(create(spaces)['id'])
    protected = (sources[0].in_space(private), *sources[1:])
    shared_versions = [publish(sources, f'shared {n}') for n in range(2)]
    private_versions = [publish(protected, f'private {n}') for n in range(2)]
    assert index_all(store) == 4
    service = SearchService(store.database, service.access, embedding_client=store.client)
    private_service = service.in_space(private)
    engine = store.database.engine
    with engine.connect() as reader:
        original = epochs(reader)
        shared = SpaceService.shared_id(reader)
    first_space_ids = (shared, private)
    semantic(service, actor, aggregates_expected=3)
    semantic(private_service, actor, aggregates_expected=3)

    barrier = Barrier(2, timeout=5)

    def commit(transaction):
        barrier.wait()
        transaction.commit()

    with engine.connect() as writer_a, engine.connect() as writer_b:
        first, second = writer_a.begin(), writer_b.begin()
        for version in (shared_versions[0], private_versions[0]):
            delete_vector(writer_a, version)
        for version in (private_versions[1], shared_versions[1]):
            delete_vector(writer_b, version)
        semantic(service, actor, aggregates_expected=0)
        semantic(private_service, actor, aggregates_expected=0)
        if observe_between:
            first.commit()
            with engine.connect() as reader:
                middle = epochs(reader)
                for space in first_space_ids:
                    assert middle[space] != original[space]
            semantic(service, actor, expected='text', aggregates_expected=3)
            semantic(private_service, actor, expected='text', aggregates_expected=3)
            second.commit()
        else:
            with ThreadPoolExecutor(max_workers=2) as pool:
                tasks = [pool.submit(commit, tx) for tx in (first, second)]
                for task in tasks:
                    task.result(timeout=10)
            middle = original
    with engine.connect() as reader:
        final = epochs(reader)
        for space in first_space_ids:
            assert final[space] != middle[space]
        assert dirty(reader) == 0
    semantic(service, actor, expected='text', aggregates_expected=3)
    semantic(private_service, actor, expected='text', aggregates_expected=3)
