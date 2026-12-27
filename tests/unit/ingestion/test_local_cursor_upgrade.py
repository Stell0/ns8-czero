# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import json

import pytest

from c0_projects.adapters import collect
from c0_projects.model import sha, source_config


@pytest.mark.parametrize('limit', ['items', 'bytes'])
def test_legacy_local_cursor_revisits_earlier_file_error_after_upgrade(tmp_path, limit):
    root = tmp_path / 'inputs'
    root.mkdir()
    (root / 'a.md').write_bytes(b'')
    readable = ['b.md'] if limit == 'items' else ['b.md', 'c.md', 'd.md', 'e.md']
    content = b'b' if limit == 'items' else b'b' * (8 * 1024 * 1024)
    for name in readable:
        (root / name).write_bytes(content)
    (root / 'z.md').write_bytes(b'z')
    inventory = ['a.md', *readable, 'z.md']
    definition = source_config({'id': 'local', 'adapter': 'local_files', 'root': 'inputs',
                                'max_items': 1 if limit == 'items' else 5})
    # 20d saved this offset after collecting the readable entries and skipping a.md.
    legacy = json.loads(json.dumps({'inventory_hash': sha(inventory), 'offset': len(inventory) - 1,
                                    'complete': False}))

    restarted = collect(definition, root=tmp_path, cursor=legacy)
    assert restarted.status == 'partial'
    assert restarted.errors == ['local_file_unavailable',
                                'source_item_limit' if limit == 'items' else 'source_batch_limit']
    assert [item.external_id for item in restarted.items] == readable
    assert restarted.cursor['inventory_hash'] != legacy['inventory_hash']
    assert restarted.cursor['pending_file_error'] == 'local_file_unavailable'

    remaining = collect(definition, root=tmp_path, cursor=restarted.cursor)
    assert [item.external_id for item in remaining.items] == ['z.md']
    assert remaining.status == 'partial' and remaining.errors == ['local_file_unavailable']
    assert remaining.cursor['offset'] == 0 and remaining.cursor['complete'] is False

    (root / 'a.md').write_bytes(b'Recovered original')
    visible = []
    cursor = remaining.cursor
    for _ in range(3):
        repaired = collect(definition, root=tmp_path, cursor=cursor)
        visible.extend(item.external_id for item in repaired.items)
        cursor = repaired.cursor
        if repaired.status == 'complete':
            break
    assert repaired.status == 'complete' and repaired.errors == []
    assert visible == inventory


def test_versioned_plain_inventory_keeps_existing_wikiplant_continuation(tmp_path):
    root = tmp_path / 'export'
    (root / 'data').mkdir(parents=True)
    identity = 'synthetic-legacy'
    (root / 'INSTANCE.json').write_text(json.dumps({'instance_id': identity}))
    paths = ['data/a.md', 'data/b.md']
    for path in paths:
        (root / path).write_bytes(b'Synthetic original')
    definition = source_config({'id': 'legacy', 'adapter': 'wikiplant_export', 'root': 'export', 'max_items': 1})
    prior = {'inventory_hash': sha([identity, paths]), 'offset': 1, 'complete': False}

    resumed = collect(definition, root=tmp_path, cursor=prior)
    assert resumed.status == 'complete' and resumed.cursor == {**prior, 'offset': 2, 'complete': True}
    item, = resumed.items
    assert item.external_id == f'{identity}:data/b.md'
    assert item.provenance['legacy_path'] == 'data/b.md'
