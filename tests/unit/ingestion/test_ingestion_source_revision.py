# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
from types import SimpleNamespace

import pytest

from c0_ingest.errors import C0Error
from c0_ingest.sources import submit_text
from c0_ingest.state import digest, read
from c0_projects.model import Item, sha
from c0_projects.publish import parts, sync_part


def test_prepared_text_replacement_conflicts_with_later_source_revision(tmp_path):
    part = next(parts(Item('documents', 'article.md', 'Original', b'Prepared replacement.')))
    external_key = sha([part.item.connector_id, part.external_id])
    source = {'id': 'source', 'revision': 7, 'deleted': False, 'title': 'Original',
              'metadata': {'external_key': external_key}}
    journal = tmp_path / 'publication.json'
    writes = []

    def call(name, **arguments):
        if name == 'objects_list':
            return {'objects': []}
        if name == 'sources_list':
            return {'sources': [source.copy()]}
        if name == 'sources_get':
            return source.copy()
        if name == 'source_versions_list':
            # Another writer commits after the source observation.
            source['revision'] += 1
            return {'versions': []}
        if name == 'sources_ingest_text':
            request = arguments['data']
            writes.append(request)
            if request['expected_revision'] != source['revision']:
                raise C0Error('source_conflict', code='source_conflict')
            return {'id': 'replacement', 'source_id': source['id'], 'state': 'queued'}
        if name == 'project_source_status_set':
            return {'id': 'receipt'}
        pytest.fail(f'Unexpected operation {name}')

    client = SimpleNamespace(space_id='selected', call=call)
    with pytest.raises(C0Error, match='source_conflict'):
        sync_part(client, part, journal, definition_hash='definition', stage_only=True)

    [request] = writes
    assert request['expected_revision'] == 7
    assert request['idempotency_key'] == digest([
        client.space_id, external_key, digest(part.content), source['id'], 7,
        part.item.title, request['metadata'],
    ])
    [entry] = read(journal).values()
    assert entry['state'] == 'prepared'
    assert entry['intent']['source_revision'] == 7


@pytest.mark.parametrize('source', [
    {}, {'id': 'source'}, {'id': 'source', 'revision': None}, {'id': 'source', 'revision': True},
    {'id': 'source', 'revision': '7'}, {'id': 'source', 'revision': 0},
])
def test_text_replacement_needs_observed_revision_before_calling_c0(source):
    def call(*args, **kwargs):
        pytest.fail('Replacement without an observed revision must not reach C0')

    client = SimpleNamespace(space_id='selected', call=call)
    with pytest.raises(C0Error, match='observed revision'):
        submit_text(client, body='Replacement', title='Fixture', metadata={}, external_key='doc', source=source)
