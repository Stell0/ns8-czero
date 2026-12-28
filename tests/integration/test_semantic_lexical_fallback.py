# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import contextmanager
import json
import os
from uuid import uuid4

import httpx2
import pytest
from sqlalchemy import event, text

from czero_core.bm25 import RANKER_VERSION
from czero_core.identity import PermissionDenied, Role
from czero_core.retrieval import SearchService
from test_embeddings import access, indexed, search, sources, wiki
from test_retrieval_evidence_context import contextual
from test_spaces import create, member, spaces
from test_wiki import create_page

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@contextmanager
def observe_lexical(service, events):
    def observe(connection, cursor, statement, params, context, executemany):
        if ('matched_terms AS MATERIALIZED' in statement
                or 'matches ORDER BY rank DESC,kind,id' in statement):
            events.append('lexical')

    engine = service.database.engine
    event.listen(engine, 'before_cursor_execute', observe)
    try:
        yield
    finally:
        event.remove(engine, 'before_cursor_execute', observe)


def embedded(request):
    return httpx2.Response(200, json={'model': json.loads(request.content)['model'],
        'data': [{'index': 0, 'embedding': [1, 0, 0]}], 'usage': {'prompt_tokens': 3}})


@pytest.mark.parametrize(('case', 'mode', 'reasons', 'expected_events'), [
    ('success', 'semantic', [], ['provider']),
    ('no_client', 'semantic', ['embeddings_not_configured'], ['lexical']),
    ('no_profile', 'semantic', ['embedding_index_not_ready'], ['lexical']),
    ('no_neighbors', 'semantic', ['embedding_no_candidates'], ['provider', 'lexical']),
    ('rate_limited', 'semantic', ['embedding_rate_limited'], ['provider', 'lexical']),
    ('readiness_error', 'semantic', ['embedding_storage_unavailable', 'embedding_index_not_ready'], ['lexical']),
    ('selection_error', 'semantic', ['embedding_storage_unavailable'], ['provider', 'lexical']),
    ('success', 'text', [], ['lexical']),
    ('success', 'hybrid', [], ['lexical', 'provider']),
    ('success', 'auto', [], ['lexical', 'provider']),
])
def test_lexical_queries_run_only_when_used(indexed, monkeypatch, case, mode, reasons, expected_events):
    store, (_, wiki, _), _ = indexed
    lexical = create_page(wiki, body='alpha exact evidence')
    semantic = create_page(wiki, body='alpha related finding')
    if case not in ('no_client', 'no_profile'):
        with store.database.engine.begin() as connection:
            store._index_batch(connection)
    service = SearchService(store.database, store.access, embedding_client=None if case == 'no_client' else store.client)
    events = []

    def provider(request):
        assert store.database.engine.pool.checkedout() == 0
        events.append('provider')
        if case == 'rate_limited':
            return httpx2.Response(429)
        if case == 'no_neighbors':
            with store.database.engine.begin() as connection:
                connection.execute(text('DELETE FROM c0_embeddings WHERE profile_id=:profile'), {'profile': store.profile_id})
        return embedded(request)

    def unavailable(connection, *args):
        connection.execute(text('SELECT 1 / 0'))

    if case == 'readiness_error':
        monkeypatch.setattr(service.embeddings, '_ready', unavailable)
    if case == 'selection_error':
        monkeypatch.setattr(service, '_semantic', unavailable)
    store.client._transport = httpx2.MockTransport(provider)
    query = '"alpha exact evidence"'
    with observe_lexical(service, events):
        result = service.search(wiki[1], query, mode=mode, limit=1)

    method = 'text' if reasons else 'hybrid' if mode == 'auto' else mode
    assert result['requested_mode'] == mode and result['retrieval_method'] == method
    assert result['fallback_reasons'] == reasons
    assert result['fallback_reason'] == (reasons[0] if reasons else None)
    assert result['provider_usage'] == ({'embedding': {'prompt_tokens': 3}}
                                        if 'provider' in expected_events and case != 'rate_limited' else {})
    assert result['candidate_count'] == (1 if method == 'text' else 2)
    hit, = result['hits']
    allowed = {lexical['id'], semantic['id']} if method == 'semantic' else {lexical['id']}
    assert hit['resource_id'] in allowed
    assert result['lexical_strategy'] == (None if method == 'semantic' else 'websearch')
    assert result['lexical_ranker_version'] is None
    assert events == expected_events

    if case == 'no_client':
        fallback = service.search(wiki[1], 'exact evidence', mode='semantic')
        assert fallback['lexical_strategy'] == 'bm25'
        assert fallback['lexical_ranker_version'] == RANKER_VERSION


@pytest.mark.parametrize('case', ['provider_failed', 'context_lost', 'access_lost'])
def test_semantic_fallback_reads_current_selected_space_after_provider(spaces, contextual, case):
    store, (_, wiki, _), _ = contextual
    space = create(spaces)['id']
    authority, owner, _ = spaces
    reader = member(spaces, Role.READER)
    grant = authority.set_grant(owner, space, reader.user_id, Role.READER,
                                expected_revision=0, idempotency_key=uuid4().hex)
    selected_wiki = (wiki[0].in_space(space), *wiki[1:])
    published = create_page(selected_wiki, body='alpha exact evidence before provider')
    create_page(wiki, body='alpha exact evidence Shared only')
    with store.database.engine.begin() as connection:
        store._index_batch(connection)
    service = SearchService(store.database, store.access, embedding_client=store.client).in_space(space)
    events, replacement = [], []

    def provider(request):
        assert store.database.engine.pool.checkedout() == 0
        events.append('provider')
        if case == 'access_lost':
            authority.set_grant(owner, space, reader.user_id, None,
                                expected_revision=grant['revision'], idempotency_key=uuid4().hex)
        else:
            replacement.append(selected_wiki[0].update_page(wiki[1], published['id'], published['title'],
                'alpha exact evidence after provider', expected_revision=1, idempotency_key=uuid4().hex))
        return embedded(request) if case == 'context_lost' else httpx2.Response(429)

    store.client._transport = httpx2.MockTransport(provider)
    query = '"alpha exact evidence"'
    with observe_lexical(service, events):
        if case == 'access_lost':
            with pytest.raises(PermissionDenied):
                service.search(reader, query, mode='semantic')
        else:
            result = service.search(reader, query, mode='semantic')
    if case == 'access_lost':
        assert events == ['provider']
    else:
        assert events == ['provider', 'lexical']
        assert result['retrieval_method'] == 'text' and result['lexical_strategy'] == 'websearch'
        assert result['fallback_reasons'] == (['embedding_index_not_ready', 'embedding_no_candidates']
                                               if case == 'context_lost' else ['embedding_rate_limited'])
        hit, = result['hits']
        assert hit['id'] == replacement[0]['content']['id']
        assert hit['resource_id'] == published['id'] and hit['revision'] == 2
        assert hit['excerpt'] == 'alpha exact evidence after provider'
