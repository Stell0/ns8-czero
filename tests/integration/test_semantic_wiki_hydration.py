# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import os
from uuid import UUID

import pytest
from sqlalchemy import event, text

from czero_core import retrieval
from test_embeddings import access, indexed, search, sources, wiki
from test_sources import execute, upload
from test_spaces import create, spaces
from test_wiki import create_page

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def test_semantic_wiki_hydrates_first_ranked_chunk_per_revision(spaces, indexed, monkeypatch):
    store, (service, wiki, sources), _ = indexed
    space = UUID(create(spaces)['id'])
    service = retrieval.SearchService(service.database, service.access, embedding_client=store.client).in_space(space)
    selected_wiki = (wiki[0].in_space(space), *wiki[1:])
    selected_sources = (sources[0].in_space(space), *sources[1:])
    pages = [
        create_page(selected_wiki, title='Later evidence', body='café λ ' * 580 + 'alpha precise recovery 東京'),
        create_page(selected_wiki, title='Tied chunks', body='alpha heading ' + 'café λ ' * 580 + 'alpha conclusion'),
    ]
    shared = create_page(wiki, body='alpha semanticprobe Shared only')
    source = upload(selected_sources, data=b'alpha source evidence')
    execute(selected_sources, 'source.extract', source['id'])
    originals = {page['content']['id']: page for page in pages}
    with store.database.engine.begin() as connection:
        for _ in range(2):
            store._index_batch(connection)
        nearest = service.embeddings.nearest(connection, [1, 0, 0], kind='all')
        chunks = {row['id']: row for row in connection.execute(text('''
            SELECT id,revision_id,body,start_offset FROM c0_wiki_chunks WHERE space_id=:space'''),
            {'space': space}).mappings()}

    assert len(chunks) == 4
    assert {row['wiki_chunk_id'] for row in nearest if row['wiki_chunk_id'] is not None} == chunks.keys()
    expected, first_chunks = {}, {}
    for row in nearest:
        if row['source_chunk_id'] is not None:
            key = str(row['source_chunk_id'])
        else:
            chunk = chunks[row['wiki_chunk_id']]
            key = str(chunk['revision_id'])
            first_chunks.setdefault(key, chunk)
        expected.setdefault(key, 1. - row['distance'])
    assert first_chunks[pages[0]['content']['id']]['start_offset'] > 0
    assert len({row['distance'] for row in nearest}) > 1

    hydration = []
    def observe(connection, cursor, statement, params, context, executemany):
        if ('SELECT r.*,p.slug FROM c0_wiki_revisions' in statement
                or 'FROM c0_wiki_chunks WHERE space_id' in statement
                or 'WITH ORDINALITY' in statement and 'JOIN c0_wiki_chunks' in statement):
            hydration.append((statement, params))

    wiki_bodies = {page['content']['body'] for page in pages} | {chunk['body'] for chunk in chunks.values()}
    windows = []
    excerpt = retrieval.excerpt
    def observe_excerpt(body, query, *, origin=0):
        if body in wiki_bodies:
            windows.append((body, origin))
        return excerpt(body, query, origin=origin)

    query = '"alpha semanticprobe"'
    monkeypatch.setattr(retrieval, 'excerpt', observe_excerpt)
    event.listen(store.database.engine, 'before_cursor_execute', observe)
    try:
        result = service.search(wiki[1], query, mode='semantic')
        source_only = service.search(wiki[1], query, mode='semantic', kind='source')
    finally:
        event.remove(store.database.engine, 'before_cursor_execute', observe)

    assert result['retrieval_method'] == 'semantic' and not result['fallback_reasons']
    assert source_only['retrieval_method'] == 'semantic'
    assert [hit['resource_id'] for hit in source_only['hits']] == [str(source['source_id'])]
    assert [hit['id'] for hit in result['hits']] == list(expected)
    assert [hit['score'] for hit in result['hits']] == pytest.approx(list(expected.values()))
    assert {hit['resource_id'] for hit in result['hits']} == {
        *(page['id'] for page in pages), str(source['source_id']),
    }
    assert shared['id'] not in {hit['resource_id'] for hit in result['hits']}
    for hit in result['hits']:
        if hit['kind'] != 'wiki_revision':
            continue
        page = originals[hit['id']]
        chunk = first_chunks[hit['id']]
        assert hit['wiki'] == {'page_id': page['id'], 'revision_id': page['content']['id'],
                               'revision': page['revision'], 'slug': page['slug'],
                               'content_hash': page['content']['content_hash']}
        assert {field: hit[field] for field in ('excerpt', 'start_offset', 'end_offset')} == excerpt(
            chunk['body'], query, origin=chunk['start_offset'])
        assert page['content']['body'][hit['start_offset']:hit['end_offset']] == hit['excerpt']

    assert (len(hydration), len(windows)) == (1, 2)
    assert windows == [(chunk['body'], chunk['start_offset']) for chunk in first_chunks.values()]
    statement, params = hydration[0]
    assert 'r.*' not in statement and 'r.body' not in statement
    assert params['space'] == space
    assert params['ids'] == [row['wiki_chunk_id'] for row in nearest if row['wiki_chunk_id'] is not None]
