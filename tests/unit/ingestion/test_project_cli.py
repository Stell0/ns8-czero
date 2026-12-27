# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from c0_ingest.errors import C0Error
from c0_ingest.state import read
from c0_projects import cli
from c0_projects.cli import load_scan, save_scan
from c0_projects.model import Batch, Item, sha, source_config
from c0_projects.website_state import prepare_scan, recover_scan, verified_scan


def test_oversized_scan_preserves_latest_checkpoint_across_processes(tmp_path):
    job = tmp_path / 'job'
    job.mkdir(mode=0o700)
    config = job / 'config' / 'project.json'
    config.parent.mkdir(mode=0o700)
    url = 'https://c0.example.invalid/mcp'
    space = '00000000-0000-4000-8000-000000000001'
    dotenv = job / '.env'
    dotenv.write_text(f'C0_URL={url}\nC0_SPACE_ID={space}\nC0_SPACE_NAME=Fixture\n'
                      'C0_ACCOUNT_NAME=synthetic\nC0_CLIENT_ID=synthetic\n')
    dotenv.chmod(0o600)
    config.write_text(json.dumps({'schema_version': 1, 'server_url': url, 'project_space_id': space,
                                  'sources': [{'id': 'legacy', 'adapter': 'wikiplant_export',
                                               'root': 'export', 'max_items': 1000}]}))
    export = job / 'export'
    data = export / 'data'
    data.mkdir(parents=True)
    (export / 'INSTANCE.json').write_text(json.dumps({'instance_id': 'synthetic-legacy'}))
    (data / 'prior.md').write_text('Prior synthetic checkpoint')
    source = Path(__file__).resolve().parents[3] / 'samples' / 'ingestion' / 'src'
    env = {**os.environ, 'PYTHONPATH': str(source), 'PYTHONDONTWRITEBYTECODE': '1'}
    python = [sys.executable, *(['-O'] if sys.flags.optimize else [])]
    command = [*python, '-m', 'c0_projects.cli', 'sources', 'scan', '--config', str(config), '--job', str(job)]

    first = subprocess.run(command, cwd=job, text=True, capture_output=True, timeout=30, env=env)
    assert first.returncode == 0 and json.loads(first.stdout)['items'] == 1
    latest = job / 'data' / 'c0-projects' / 'latest.json'
    prior = latest.read_bytes()
    directory = Path(json.loads(prior)['directory'])
    manifest = load_scan(directory)

    long_directory = data.joinpath(*('répertoire' + 'x' * 160 + str(n) for n in range(8)))
    long_directory.mkdir(parents=True)
    for n in range(850):
        (long_directory / f'entry-{n:03}.md').write_bytes(b'x')
    oversized = subprocess.run(command, cwd=job, text=True, capture_output=True, timeout=45, env=env)

    assert oversized.returncode == 1 and json.loads(oversized.stdout)['status'] == 'BLOCKED'
    assert latest.read_bytes() == prior
    assert load_scan(directory) == manifest
    restarted = subprocess.run([*python, '-c',
        'import json,sys; from pathlib import Path; from c0_projects.cli import load_scan; '
        'latest=json.loads(Path(sys.argv[1]).read_bytes()); '
        'print(json.dumps(load_scan(Path(latest["directory"]))))', str(latest)],
        cwd=job, text=True, capture_output=True, timeout=30, env=env)
    assert restarted.returncode == 0 and json.loads(restarted.stdout) == manifest


def test_invalid_website_scan_is_never_recovered_as_latest(tmp_path, monkeypatch):
    state = tmp_path / 'state'
    selected = source_config({'id': 'manual', 'adapter': 'website', 'website': {
        'seeds': ['https://docs.example.invalid/manual/start'],
        'allowed_roots': ['https://docs.example.invalid/manual/']}})
    first = prepare_scan(state)
    batch = Batch([Item('manual', 'fixture', 'Fixture', b'Original evidence')])
    manifest = cli.save_scan(first, [(selected, batch)], prepared=True)
    recover_scan(state)
    verified_scan(state, first, manifest)
    latest = read(state / 'latest.json')

    candidate = prepare_scan(state)
    atomic = cli.atomic

    def corrupt_payload(path, content):
        if path.parent == candidate and path.suffix == '.bin':
            content = b'Damaged bytes'
        return atomic(path, content)

    monkeypatch.setattr(cli, 'atomic', corrupt_payload)
    with pytest.raises(C0Error, match='scan_content_hash_or_limit_mismatch'):
        cli.save_scan(candidate, [(selected, batch)], prepared=True)
    assert not (candidate / 'manifest.json').exists()

    recover_scan(state)
    assert not candidate.exists()
    assert read(state / 'latest.json') == latest
    assert load_scan(first) == manifest


@pytest.mark.parametrize('interruption', ['incomplete', 'saved', 'selected'])
def test_deferred_replacement_preserves_recovery_anchor(tmp_path, monkeypatch, interruption):
    from c0_projects import website_state

    state = tmp_path / 'state'
    definition = source_config({'id': 'manual', 'adapter': 'website', 'website': {
        'seeds': ['https://docs.example.invalid/manual/'], 'allowed_roots': ['https://docs.example.invalid/manual/'],
    }})
    ledger = state / 'website-owned-scans.json'
    latest = state / 'latest.json'
    previous = prepare_scan(state)
    previous_manifest = save_scan(previous, [(definition, Batch())], prepared=True)
    verified_scan(state, previous, previous_manifest)
    deferred = prepare_scan(state)
    placeholder = Batch(status='partial', errors=['retry_deferred'], attempted=False)
    save_scan(deferred, [(definition, placeholder)], prepared=True)
    recover_scan(state)
    pending = read(latest)
    before = read(ledger)

    replacement = prepare_scan(state, replaces=deferred)
    current = replacement.relative_to(state).as_posix()
    assert read(ledger) == [*before, current] and read(latest) == pending
    with pytest.raises(C0Error, match='website_pending_scans_require_reconciliation'):
        prepare_scan(state)
    if interruption != 'incomplete':
        replacement_manifest = save_scan(replacement, [(definition, Batch())], prepared=True)
        if interruption == 'selected':
            put = website_state.atomic

            def lose_pointer(path, value):
                if path == latest:
                    raise OSError('Synthetic interruption after selecting a recoverable replacement')
                put(path, value)

            with monkeypatch.context() as failed:
                failed.setattr(website_state, 'atomic', lose_pointer)
                with pytest.raises(OSError):
                    website_state.select_scan(state, replacement, replacement_manifest)
            assert read(ledger) == [before[0], current] and read(latest) == pending

    recover_scan(state)

    assert previous.is_dir() and deferred.is_dir()
    if interruption == 'incomplete':
        assert not replacement.exists() and read(ledger) == before and read(latest) == pending
    else:
        assert read(ledger) == [before[0], current]
        assert read(latest) == {'directory': str(replacement), 'manifest_hash': sha(replacement_manifest)}
