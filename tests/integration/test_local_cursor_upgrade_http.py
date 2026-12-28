# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
from datetime import datetime, timedelta, timezone
import json
import os

import pytest

from c0_projects import adapters, cli
from c0_projects.model import Batch, BatchLimit, sha, source_config
from test_auth_http import application
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_mcp_http import transport
from test_project_ingestion_http import setup
from test_spaces_http import space_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.mark.parametrize('limit', ['items', 'bytes'])
def test_cli_upgrade_replays_20d_local_cursor_and_preserves_success_watermark(
        sample_connection, transport, tmp_path, monkeypatch, capsys, limit):
    connection, _ = sample_connection
    definition = source_config({'id': 'local', 'adapter': 'local_files', 'root': 'inputs',
                                'max_items': 1 if limit == 'items' else 5})
    client, definition = setup(connection, definition)
    try:
        job = tmp_path / 'job'
        job.mkdir(mode=0o700)
        (job / '.env').write_text('C0_FIXTURE=synthetic\n')
        (job / '.env').chmod(0o600)
        config = job / 'config' / 'project.json'
        config.parent.mkdir(mode=0o700)
        config.write_text(json.dumps({'schema_version': 1, 'server_url': connection['url'],
                                      'project_space_id': connection['space_id'], 'sources': [definition]}))
        inputs = job / 'inputs'
        inputs.mkdir()
        monkeypatch.setattr(cli, 'connection_settings', lambda _: connection)
        clock = datetime.now(timezone.utc) - timedelta(hours=1)
        monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)

        def sync():
            code = cli.main(['sources', 'sync', '--apply', '--config', str(config), '--job', str(job)])
            return json.loads(capsys.readouterr().out), code

        def coverage():
            row, = client.call('project_records_list', kind='connector_sync_v1')['objects']
            return row['data']

        readable = ['b.md'] if limit == 'items' else ['b.md', 'c.md', 'd.md', 'e.md']
        body = b'Synthetic original'
        (inputs / 'b.md').write_bytes(body)
        first, code = sync()
        assert code == 0 and first['verified'] == 1
        prior_success = coverage()
        assert prior_success['status'] == 'complete' and prior_success['last_success_at']
        (inputs / 'a.md').write_bytes(b'')
        for name in [*readable, 'z.md']:
            (inputs / name).write_bytes(body)
        inventory = ['a.md', *readable, 'z.md']
        legacy = {'inventory_hash': sha(inventory), 'offset': len(inventory) - 1, 'complete': False}

        if limit == 'bytes':
            # Keep the byte-limit handoff real while avoiding large fixture uploads.
            original_add = Batch.add
            ceiling = 4 * len(body)

            def add_to_fixture_batch(batch, item):
                if sum(len(entry.content) for entry in batch.items) + len(item.content) > ceiling:
                    batch.partial('source_batch_limit')
                    raise BatchLimit(batch)
                return original_add(batch, item)

            monkeypatch.setattr(Batch, 'add', add_to_fixture_batch)

        def collect_with_20d_cursor(selected, **kwargs):
            batch = adapters.collect(selected, **kwargs)
            assert batch.errors == ['local_file_unavailable',
                                    'source_item_limit' if limit == 'items' else 'source_batch_limit']
            assert [item.external_id for item in batch.items] == readable
            assert batch.cursor['offset'] == legacy['offset']
            batch.cursor = legacy
            return batch

        with monkeypatch.context() as old:
            old.setattr(cli, 'collect', collect_with_20d_cursor)
            saved, code = sync()
        assert code == 2 and saved['verified'] == len(readable)
        saved_coverage = coverage()
        assert json.loads(saved_coverage['progress_cursor']) == legacy
        clock = datetime.fromisoformat(saved_coverage['retry_after']) + timedelta(seconds=1)

        restarted, code = sync()
        assert code == 2 and restarted['status'] == 'PARTIAL' and restarted['verified'] == len(readable)
        restarted_coverage = coverage()
        progress = json.loads(restarted_coverage['progress_cursor'])
        assert progress['inventory_hash'] != legacy['inventory_hash']
        assert progress['pending_file_error'] == 'local_file_unavailable'
        clock = datetime.fromisoformat(restarted_coverage['retry_after']) + timedelta(seconds=1)

        resumed, code = sync()
        assert code == 2 and resumed['status'] == 'PARTIAL' and resumed['verified'] == 1
        held = coverage()
        assert held['status'] == 'partial' and held['last_error'] == 'local_file_unavailable'
        assert held['remote_cursor'] == prior_success['remote_cursor']
        assert held['last_success_at'] == prior_success['last_success_at']
        assert json.loads(held['progress_cursor']) == {
            'inventory_hash': progress['inventory_hash'], 'offset': 0, 'complete': False}
        snapshots = client.call('project_records_list', kind='source_snapshot_v1')['objects']
        assert {row['data']['external_id'] for row in snapshots} == {*readable, 'z.md'}
    finally:
        client.close()
