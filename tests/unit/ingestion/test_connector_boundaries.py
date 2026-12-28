# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import base64
import json
import os
import stat
from types import SimpleNamespace

import pytest

from c0_ingest.errors import C0Error
from c0_projects import adapters
from c0_projects.model import source_config


@pytest.mark.parametrize('phase', ['wiki', 'sources'])
@pytest.mark.parametrize('drift', ['stable', 'archived-before', 'legacy-archived-before'])
def test_c0_space_preserves_oversized_utf8_body_at_pending_offset(tmp_path, phase, drift):
    class Source:
        space_id = '00000000-0000-4000-8000-000000000001'
        bodies = {'fits': 'éé', 'pending': 'ééé'}
        feed_reads = []

        def call(self, operation, **arguments):
            if operation == 'knowledge_changes':
                self.feed_reads.append(arguments['after'])
                return {'changes': [{'id': 7}]}
            if operation in ('wiki_pages_list', 'sources_list'):
                rows = [{'id': key, 'revision': 1, 'title': key, 'deleted': False} for key in self.bodies]
                offset = arguments['offset']
                return {'pages' if phase == 'wiki' else 'sources': rows[offset:offset + arguments['limit']]}
            if operation == 'source_versions_list':
                key = arguments['source_id']
                return {'versions': [{'id': key, 'state': 'ready', 'content_hash': 'synthetic'}]}
            if operation == 'wiki_pages_get':
                key = arguments['page_id']
                return {'content': {'body': self.bodies[key], 'title': key, 'number': 1, 'content_hash': 'synthetic'}}
            if operation == 'documents_get':
                key = arguments['version_id']
                return {'id': key, 'body': self.bodies[key]}
            raise AssertionError(operation)

    source = Source()
    definition = source_config({'id': 'subscription', 'adapter': 'c0_space', 'source_space_id': source.space_id,
                                'authorization_ref': 'synthetic explicit subscription', 'include': [phase],
                                'max_bytes': 4})
    first = adapters.collect(definition, root=tmp_path, source_client=source, cursor={'complete': True, 'after': 4})
    assert first.status == 'partial' and first.errors == ['source_content_too_large']
    assert [item.content for item in first.items] == ['éé'.encode()]
    assert first.cursor['after'] == 4 and first.cursor['boundary'] == 7
    assert first.cursor['offset'] == 1 and first.cursor['complete'] is False
    cursor = dict(first.cursor)
    if drift != 'stable':
        del source.bodies['fits']
        if drift == 'legacy-archived-before':
            cursor.pop('anchor', None)
    still_partial = adapters.collect(definition, root=tmp_path, source_client=source, cursor=cursor)
    assert still_partial.status == 'partial' and still_partial.errors == ['source_content_too_large']
    assert not still_partial.items and still_partial.cursor['after'] == first.cursor['after']
    assert still_partial.cursor['boundary'] == first.cursor['boundary']
    assert still_partial.cursor['offset'] == (1 if drift == 'stable' else 0)
    source.bodies['pending'] = 'é'
    recovered = adapters.collect(definition, root=tmp_path, source_client=source, cursor=still_partial.cursor)
    assert recovered.status == 'complete' and recovered.cursor['after'] == 7 and recovered.cursor['complete'] is True
    assert [item.content for item in recovered.items] == ['é'.encode()]
    assert source.feed_reads == [4]


def test_c0_space_resumes_after_last_read_when_request_budget_expires(tmp_path):
    identifier = '00000000-0000-4000-8000-000000000001'
    rows = [{'id': key, 'revision': 1} for key in ('first', 'second', 'last')]
    list_reads = []

    def call(operation, **arguments):
        if operation == 'knowledge_changes':
            return {'changes': [{'id': 7}]}
        if operation == 'wiki_pages_list':
            offset, limit = arguments['offset'], arguments['limit']
            list_reads.append((offset, limit))
            return {'pages': rows[offset:offset + limit]}
        if operation == 'wiki_pages_get':
            key = arguments['page_id']
            return {'content': {'body': key, 'title': key, 'number': 1, 'content_hash': 'synthetic'}}
        raise AssertionError(operation)

    client = SimpleNamespace(space_id=identifier, call=call)
    definition = source_config({'id': 'subscription', 'adapter': 'c0_space', 'source_space_id': identifier,
                                'authorization_ref': 'synthetic explicit subscription', 'include': ['wiki'],
                                'max_items': 2, 'max_requests': 4})

    prior = adapters.collect(definition, root=tmp_path, source_client=client)
    assert prior.status == 'partial'
    assert [item.external_id for item in prior.items] == ['wiki:first', 'wiki:second']
    assert prior.cursor['anchor'] == {'id': 'second', 'offset': 1} and prior.cursor['offset'] == 2

    final = adapters.collect(definition, root=tmp_path, source_client=client, cursor=prior.cursor)
    assert final.status == 'complete' and final.cursor['after'] == 7
    assert [item.external_id for item in final.items] == ['wiki:last']
    assert list_reads == [(0, 2), (1, 3)]


REPOSITORY = '/repos/synthetic/repository'


def github_document(path):
    return {'path': path, 'sha': 'synthetic', 'content': base64.b64encode(b'Original documentation').decode()}


def test_github_docs_cutoff_stays_pending_and_changed_inventory_restarts(tmp_path):
    class GitHub:
        recovered = False

        def get(self, path):
            if path == REPOSITORY:
                return {'id': 17, 'private': False}, None
            if path == REPOSITORY + '/contents/docs':
                rows = [{'path': 'docs/visible.md', 'type': 'file'}]
                if self.recovered:
                    rows.append({'path': 'docs/earlier.md', 'type': 'file'})
                else:
                    rows.append({'path': 'docs/nested', 'type': 'dir'})
                return rows, None
            if path == REPOSITORY + '/contents/docs/nested':
                return [{'path': 'docs/nested/deeper', 'type': 'dir'}], None
            if path.endswith('.md'):
                return github_document(path.split('/contents/')[1]), None
            if path == REPOSITORY + '/issues?per_page=100':
                return [{'id': 1, 'title': 'First issue'}], None
            raise AssertionError(path)

    github = GitHub()
    definition = source_config({'id': 'public', 'adapter': 'github', 'repository': 'synthetic/repository',
                                'include': ['docs', 'issues'], 'max_depth': 1, 'max_items': 1})
    first = adapters.collect(definition, root=tmp_path, github=github)
    assert first.status == 'partial' and 'github_document_depth_limit' in first.errors
    assert [item.external_id for item in first.items] == ['17:document:docs/visible.md']
    second = adapters.collect(definition, root=tmp_path, github=github, cursor=first.cursor)
    assert second.status == 'partial' and second.errors == ['github_document_depth_limit']
    assert [item.external_id for item in second.items] == ['17:issues:1']
    third = adapters.collect(definition, root=tmp_path, github=github, cursor=second.cursor)
    assert third.status == 'partial' and not third.items and third.cursor['complete'] is False
    github.recovered = True
    recovered = adapters.collect(definition, root=tmp_path, github=github, cursor=third.cursor)
    assert [item.external_id for item in recovered.items] == ['17:document:docs/earlier.md']
    final = adapters.collect(definition, root=tmp_path, github=github, cursor=recovered.cursor)
    assert final.status == 'complete' and [item.external_id for item in final.items] == ['17:document:docs/visible.md']


def test_github_oversized_issue_keeps_page_and_index_pending(tmp_path):
    class GitHub:
        large = {'id': 3, 'title': 'Large', 'body': 'x' * 128}

        def get(self, path):
            if path == REPOSITORY:
                return {'id': 17, 'private': False}, None
            if path == REPOSITORY + '/issues?per_page=100':
                return [{'id': 1}], REPOSITORY + '/issues?page=2'
            if path == REPOSITORY + '/issues?page=2':
                return [{'id': 2}, self.large, {'id': 4}], None
            raise AssertionError(path)

    github = GitHub()
    max_bytes = len(json.dumps(github.large, indent=2).encode()) - 1
    definition = source_config({'id': 'public', 'adapter': 'github', 'repository': 'synthetic/repository',
                                'include': ['issues'], 'max_bytes': max_bytes, 'max_pages': 1})
    first = adapters.collect(definition, root=tmp_path, github=github)
    assert first.status == 'partial' and first.errors == ['github_pagination_incomplete']
    assert [item.external_id for item in first.items] == ['17:issues:1']
    second = adapters.collect(definition, root=tmp_path, github=github, cursor=first.cursor)
    assert second.status == 'partial' and second.errors == ['source_content_too_large']
    assert [item.external_id for item in second.items] == ['17:issues:2']
    assert second.cursor['streams']['issues'] == {'url': REPOSITORY + '/issues?page=2', 'index': 1}
    third = adapters.collect(definition, root=tmp_path, github=github, cursor=second.cursor)
    assert third.status == 'partial' and not third.items and third.cursor == second.cursor
    github.large = {'id': 3, 'title': 'Ready', 'body': 'shorter'}
    final = adapters.collect(definition, root=tmp_path, github=github, cursor=third.cursor)
    assert final.status == 'complete'
    assert [item.external_id for item in final.items] == ['17:issues:3', '17:issues:4']


def test_github_rechecks_legacy_incomplete_cursor_without_trusting_exhausted_streams(tmp_path):
    class GitHub:
        def get(self, path):
            if path == REPOSITORY:
                return {'id': 17, 'private': False}, None
            if path == REPOSITORY + '/issues?per_page=100':
                return [{'id': 1, 'body': 'x' * 128}], None
            raise AssertionError(path)

    definition = source_config({'id': 'public', 'adapter': 'github', 'repository': 'synthetic/repository',
                                'include': ['issues'], 'max_bytes': 64})
    legacy = {'repository_id': '17', 'streams': {'issues': None}, 'complete': False}
    batch = adapters.collect(definition, root=tmp_path, github=GitHub(), cursor=legacy)
    assert batch.status == 'partial' and batch.errors == ['source_content_too_large']
    assert batch.cursor['complete'] is False and batch.cursor['streams']['issues']['index'] == 0


def test_local_read_opens_only_leaf_nonblocking_and_rejects_nonregular_descriptor(tmp_path, monkeypatch):
    opened, closed, checked = [], [], []

    def open_entry(path, flags, *, dir_fd=None):
        opened.append((path, flags, dir_fd))
        return len(opened)

    def fstat(fd):
        checked.append(fd)
        return SimpleNamespace(st_mode=stat.S_IFIFO, st_size=0)

    def unexpected_read(*_):
        raise AssertionError('The nonregular descriptor must be rejected before read')

    normal = tmp_path / 'normal.md'
    normal.write_bytes(b'Original')
    assert adapters.safe_read(tmp_path, 'normal.md', 8) == b'Original'
    monkeypatch.setattr(adapters, 'os', SimpleNamespace(open=open_entry, close=closed.append, fstat=fstat,
        read=unexpected_read, O_RDONLY=os.O_RDONLY, O_DIRECTORY=os.O_DIRECTORY, O_NOFOLLOW=os.O_NOFOLLOW,
        O_NONBLOCK=os.O_NONBLOCK))
    with pytest.raises(C0Error, match='local_file_type_or_size_denied'):
        adapters.safe_read(tmp_path, 'nested/unavailable.md', 8)
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    assert checked == [3] and closed == [3, 2, 1]
    assert opened == [(tmp_path, directory_flags, None), ('nested', directory_flags, 1),
                      ('unavailable.md', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 2)]
