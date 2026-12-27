# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import base64
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
import os
from urllib.parse import urlsplit
from uuid import uuid4

import pytest

from c0_ingest.client import C0
from c0_ingest.sources import submit_text, verify_document
from c0_projects import cli
from c0_projects.model import source_config
from github_vault import github_client
from test_auth_http import application
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_mcp_http import transport
from test_project_ingestion_http import setup
from test_spaces_http import space_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def source_job(job, connection, definition, monkeypatch, capsys):
    job.mkdir(mode=0o700)
    (job / '.env').write_text('C0_FIXTURE=synthetic\n')
    (job / '.env').chmod(0o600)
    (job / 'config').mkdir(mode=0o700)
    path = job / 'config' / 'project.json'
    path.write_text(json.dumps({'schema_version': 1, 'server_url': connection['url'],
                                'project_space_id': connection['space_id'], 'sources': [definition]}))
    monkeypatch.setattr(cli, 'connection_settings', lambda _: connection)

    def sync():
        code = cli.main(['sources', 'sync', '--apply', '--config', str(path), '--job', str(job)])
        return json.loads(capsys.readouterr().out), code

    return sync


def connector_coverage(client):
    row, = client.call('project_records_list', kind='connector_sync_v1')['objects']
    return row['data']


@pytest.mark.parametrize('phase', ['wiki', 'sources'])
@pytest.mark.parametrize('archive_prior', [False, True], ids=['stable', 'prior-archived'])
def test_cli_c0_space_keeps_success_watermark_when_utf8_body_exceeds_limit(
        sample_connection, transport, space_http, tmp_path, monkeypatch, capsys, phase, archive_prior):
    connection, _ = sample_connection
    target, _ = setup(connection)
    source = C0(connection, bootstrap=True)
    try:
        selected = target.call('spaces_create', data={'name': 'Synthetic byte-boundary upstream',
                                                     'idempotency_key': uuid4().hex})
        space_http[1].append(selected['id'])
        source.select_space(selected['id'])
        definition = source_config({'id': 'subscription', 'adapter': 'c0_space', 'source_space_id': selected['id'],
                                    'authorization_ref': 'synthetic explicit subscription', 'include': [phase],
                                    'max_bytes': 20})
        cli.bootstrap(target, {'sources': [definition]}, 'synthetic source approval')
        sync = source_job(tmp_path / 'job', connection, definition, monkeypatch, capsys)
        clock = datetime.now(timezone.utc) - timedelta(minutes=5)
        monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)

        def publish(label, body):
            if phase == 'wiki':
                return source.call('wiki_pages_create', data={'slug': label, 'title': label, 'body': body,
                                                              'idempotency_key': label})
            version = submit_text(source, body=body, title=label, metadata={'external_key': label}, external_key=label)
            verify_document(source, version, body, attempts=4, seconds=0)
            return source.call('sources_get', source_id=version['source_id'])

        publish('fits', 'é' * 10)
        first, code = sync()
        assert code == 0 and first['verified'] == 1
        previous = connector_coverage(target)
        assert previous['status'] == 'complete' and previous['last_success_at']
        pending = publish('oversized', 'é' * 11)
        prior = publish('prior', 'é' * 9) if archive_prior else None
        list_operation = 'wiki_pages_list' if phase == 'wiki' else 'sources_list'
        rows_key = 'pages' if phase == 'wiki' else 'sources'
        expected = [prior['id'], pending['id']] if archive_prior else [pending['id']]
        assert [row['id'] for row in source.call(list_operation, limit=len(expected))[rows_key]] == expected

        partial, code = sync()
        assert code == 2 and partial['status'] == 'PARTIAL' and partial['verified'] == int(archive_prior)
        coverage = connector_coverage(target)
        assert coverage['status'] == 'partial' and coverage['last_error'] == 'source_content_too_large'
        assert coverage['last_success_at'] == previous['last_success_at']
        assert coverage['remote_cursor'] == previous['remote_cursor']
        progress = json.loads(coverage['progress_cursor'])
        assert progress['after'] == json.loads(previous['remote_cursor'])['after']
        assert progress['complete'] is False
        retry = datetime.fromisoformat(coverage['retry_after'])
        assert retry < datetime.now(timezone.utc)
        clock = retry + timedelta(seconds=1)
        if archive_prior:
            if phase == 'wiki':
                source.call('wiki_pages_archive', page_id=prior['id'], data={
                    'expected_revision': prior['revision'], 'idempotency_key': uuid4().hex,
                })
            else:
                source.call('sources_archive', source_id=prior['id'], expected_revision=prior['revision'])
            assert source.call(list_operation, limit=1)[rows_key][0]['id'] == pending['id']

        retried, code = sync()
        assert code == 2 and retried['status'] == 'PARTIAL' and retried['verified'] == 0
        after = connector_coverage(target)
        retry_progress = json.loads(after['progress_cursor'])
        assert retry_progress['offset'] == 0 and retry_progress['boundary'] == progress['boundary']
        assert retry_progress['after'] == progress['after']
        if not archive_prior:
            assert retry_progress == progress
        assert after['status'] == 'partial' and after['last_error'] == 'source_content_too_large'
        assert after['last_success_at'] == previous['last_success_at']
        assert after['remote_cursor'] == previous['remote_cursor']
        assert len(target.call('project_records_list', kind='source_snapshot_v1')['objects']) == 1 + int(archive_prior)
    finally:
        source.close()
        target.close()


@pytest.mark.parametrize('stream', ['docs', 'issues'])
def test_cli_github_persisted_frontier_stays_partial_while_omission_remains(
        sample_connection, transport, tmp_path, monkeypatch, capsys, stream):
    connection, _ = sample_connection
    target, _ = setup(connection)
    base = '/repos/synthetic/repository'
    problem = False
    oversized = {'id': 2, 'title': 'Oversized issue', 'body': 'x' * 128}
    compact = lambda value: json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()
    max_bytes = len(compact([oversized])) if stream == 'issues' else 1024
    requests = []

    def open_fixture(request, *, timeout):
        url = urlsplit(request.full_url)
        assert url.netloc == 'api.github.com'
        requests.append(request.full_url)
        path = url.path
        following = None
        if path == base:
            data = {'id': 17, 'private': False}
        elif path == base + '/contents/docs':
            data = [{'type': 'file', 'path': 'docs/visible.md'}]
            if problem:
                data.append({'type': 'dir', 'path': 'docs/nested'})
        elif path == base + '/contents/docs/nested':
            data = [{'type': 'dir', 'path': 'docs/nested/deeper'}]
        elif path == base + '/contents/docs/visible.md':
            data = {'path': 'docs/visible.md', 'sha': 'synthetic',
                    'content': base64.b64encode(b'Original documentation').decode()}
        elif path == base + '/issues' and url.query == 'per_page=100':
            data = [{'id': 1, 'title': 'Readable issue'}]
            if problem:
                following = 'https://api.github.com' + base + '/issues?page=2'
        elif path == base + '/issues' and url.query == 'page=2':
            data = [oversized]
        else:
            raise AssertionError(request.full_url)
        response = BytesIO(compact(data))
        response.headers = {'Link': f'<{following}>; rel="next"'} if following else {}
        return response

    monkeypatch.setattr(github_client, 'open_url', open_fixture)
    definition = source_config({'id': 'public', 'adapter': 'github', 'repository': 'synthetic/repository',
                                'include': [stream], 'max_depth': 1, 'max_bytes': max_bytes})
    cli.bootstrap(target, {'sources': [definition]}, 'synthetic public repository approval')
    sync = source_job(tmp_path / 'job', connection, definition, monkeypatch, capsys)
    clock = datetime.now(timezone.utc) - timedelta(minutes=5)
    monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)
    try:
        first, code = sync()
        assert code == 0 and first['verified'] == 1
        previous = connector_coverage(target)
        problem = True
        partial, code = sync()
        assert code == 2 and partial['status'] == 'PARTIAL' and partial['verified'] == 1
        coverage = connector_coverage(target)
        reason = 'github_document_depth_limit' if stream == 'docs' else 'source_content_too_large'
        assert coverage['last_error'] == reason and coverage['remote_cursor'] == previous['remote_cursor']
        progress = json.loads(coverage['progress_cursor'])
        retry = datetime.fromisoformat(coverage['retry_after'])
        assert retry < datetime.now(timezone.utc)
        clock = retry + timedelta(seconds=1)
        previously_requested = list(requests)

        still_partial, code = sync()
        assert code == 2 and still_partial['status'] == 'PARTIAL' and still_partial['verified'] == 0
        after = connector_coverage(target)
        assert after['status'] == 'partial' and after['last_error'] == reason
        assert after['last_success_at'] == previous['last_success_at']
        assert after['remote_cursor'] == previous['remote_cursor']
        assert json.loads(after['progress_cursor']) == progress and requests == previously_requested
        assert len(target.call('project_records_list', kind='source_snapshot_v1')['objects']) == 1
    finally:
        target.close()
