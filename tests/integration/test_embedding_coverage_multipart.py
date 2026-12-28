# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""A complete contextual proof follows the published multipart snapshot."""
import json
import os
from uuid import uuid4

import httpx2
import pytest
from sqlalchemy import text

from c0_projects.model import Item, sha
from c0_projects.publish import parts, save_snapshot, sync_part
from czero_core.embeddings import EmbeddingStore
from czero_core.providers import EmbeddingClient, EmbeddingSettings
from czero_core.retrieval import SearchService
from test_embedding_coverage import index_all, semantic
from test_full_documents import logical, sample_connection, knowledge_http, space_http, transport, application

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def test_multipart_coverage_follows_current_publication(logical):
    client, definition, documents, actor, path = logical

    def embed(request):
        payload = json.loads(request.content)
        return httpx2.Response(200, json={'model': payload['model'], 'data': [
            {'index': n, 'embedding': [1, 0, 0]} for n, _ in enumerate(payload['input'])
        ]})

    provider = EmbeddingClient(EmbeddingSettings('https://embedding.example.test/' + uuid4().hex,
        'fixture', dimensions=3, input_format='context-v1'), transport=httpx2.MockTransport(embed))
    store = EmbeddingStore(documents.database, provider, documents.access)
    service = SearchService(documents.database, documents.access, embedding_client=provider).in_space(client.space_id)
    body = b'alpha old first part. ' * 4 + b'\n\n' + b'alpha old second part. ' * 4
    first = Item('documents', 'coverage.md', 'Synthetic source', body, 'text/markdown')
    shorter = Item('documents', 'coverage.md', 'Synthetic source', b'alpha replacement evidence', 'text/markdown')

    def stage(part):
        return sync_part(client, part, path / 'coverage.json', definition_hash=sha(definition), attempts=4, seconds=0)

    def version_ids(result):
        return {hit['citation']['version_id'] for hit in result['hits']}

    try:
        originals = [stage(part) for part in parts(first, limit=100)]
        assert len(originals) == 2
        expected = {receipt['version_id'] for receipt in originals}
        original = save_snapshot(client, first, originals)
        assert index_all(store) == 2
        result, _ = semantic(service, actor, aggregates_expected=3)
        assert version_ids(result) == expected
        semantic(service, actor, aggregates_expected=0)

        staged = stage(next(parts(shorter)))
        assert staged['version_id'] not in expected
        assert index_all(store) == 0
        result, _ = semantic(service, actor)
        assert version_ids(result) == expected
        semantic(service, actor, aggregates_expected=0)

        replaced = save_snapshot(client, shorter, [staged])
        assert original['id'] == replaced['id']
        assert documents.read_document(actor, replaced['id'])['body'] == shorter.content.decode()
        with documents.database.engine.connect() as connection:
            assert connection.execute(text('SELECT count(*) FROM c0_embeddings WHERE profile_id=:id'),
                                      {'id': store.profile_id}).scalar_one() == 0
        result, _ = semantic(service, actor, expected='text', aggregates_expected=3)
        assert result['fallback_reason'] == 'embedding_index_not_ready'
        assert version_ids(result) == {staged['version_id']}
        assert index_all(store) == 1
        result, _ = semantic(service, actor, aggregates_expected=3)
        assert version_ids(result) == {staged['version_id']}
    finally:
        with store.database.engine.begin() as connection:
            connection.execute(text('DELETE FROM c0_embedding_profiles WHERE id=:id'), {'id': store.profile_id})
