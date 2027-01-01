# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import runpy
from threading import Event
from types import SimpleNamespace

import pytest


@pytest.fixture
def observer(tmp_path, monkeypatch):
    module = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'backup_observer.py'))
    scope = module['observe'].__globals__
    output, stop = tmp_path / 'result.json', tmp_path / 'stop'
    (tmp_path / 'backup-metadata.json').touch()
    (tmp_path / 'backup-worker-state.json').touch()
    monkeypatch.setitem(scope, 'paths', lambda _: (output, stop))
    monkeypatch.setitem(scope, 'os', SimpleNamespace(
        environ={'AGENT_STATE_DIR': str(tmp_path)}, umask=lambda _: None,
    ))
    monkeypatch.setitem(scope, 'time', SimpleNamespace(monotonic=lambda: 0, sleep=lambda _: stop.touch()))

    def run(command, **options):
        if command[0] == 'podman':
            return SimpleNamespace(stdout='restic-fixture\n')
        assert command[:3] == ['systemctl', '--user', 'is-active']
        return SimpleNamespace(returncode=3, stdout='inactive\n')

    monkeypatch.setitem(scope, 'subprocess', SimpleNamespace(run=run))
    return module, output, stop


def test_observer_result_is_not_visible_until_complete(observer, monkeypatch, capsys):
    module, output, stop = observer
    ready = Event()
    resume = Event()
    opened = Path.open
    replace = Path.replace
    staging = []

    def pause():
        ready.set()
        if not resume.wait(5):
            raise RuntimeError('observer publication gate timed out')

    # On the original implementation the final file exists as soon as it is opened.
    def open_path(path, mode='r', *args, **kwargs):
        stream = opened(path, mode, *args, **kwargs)
        if path == output and 'w' in mode:
            try:
                pause()
            except BaseException:
                stream.close()
                raise
        return stream

    def publish(path, destination):
        if destination == output:
            staging.append(path)
            pause()
        return replace(path, destination)

    monkeypatch.setattr(Path, 'open', open_path)
    monkeypatch.setattr(Path, 'replace', publish)
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(module['observe'], 'fixture')
        try:
            assert ready.wait(5)
            assert not output.exists()
            staged, = staging
            assert staged.parent == output.parent
            assert staged.stat().st_mode & 0o777 == 0o600
            sample = json.loads(staged.read_text())
            assert sample['samples'] == 1 and sample['violations'] == 0
        finally:
            resume.set()
        future.result(timeout=5)

    assert output.stat().st_mode & 0o777 == 0o600
    assert json.loads(output.read_text()) == sample
    assert not staged.exists()
    module['verify']('fixture')
    assert not output.exists() and not stop.exists()
    assert 'Observed quiescent native backup copy samples: 1' in capsys.readouterr().out


@pytest.mark.parametrize('previous', [False, True])
def test_failed_observer_publication_removes_staging(observer, monkeypatch, previous):
    module, output, stop = observer
    if previous:
        output.write_text('{"samples": 5, "violations": 0}')
    original = output.read_bytes() if previous else None
    before = set(output.parent.iterdir())
    replace = Path.replace

    def reject(path, destination):
        if destination == output:
            raise OSError('synthetic publication failure')
        return replace(path, destination)

    monkeypatch.setattr(Path, 'replace', reject)
    with pytest.raises(OSError, match='synthetic publication failure'):
        module['observe']('fixture')

    assert set(output.parent.iterdir()) == before | {stop}
    if previous:
        assert output.read_bytes() == original
    else:
        assert not output.exists()


def test_observer_discards_partial_json_if_serialization_fails(observer, monkeypatch):
    module, output, stop = observer
    before = set(output.parent.iterdir())

    def interrupted_dump(result, stream):
        stream.write('{"samples":')
        raise OSError('synthetic write failure')

    monkeypatch.setitem(module['observe'].__globals__, 'json', SimpleNamespace(dump=interrupted_dump))
    with pytest.raises(OSError, match='synthetic write failure'):
        module['observe']('fixture')

    assert not output.exists()
    assert set(output.parent.iterdir()) == before | {stop}


def test_verifier_waits_fifteen_seconds_for_publication(observer, monkeypatch):
    module, output, stop = observer
    elapsed = 0

    def sleep(seconds):
        nonlocal elapsed
        elapsed += seconds

    monkeypatch.setitem(module['verify'].__globals__, 'time',
                        SimpleNamespace(monotonic=lambda: elapsed, sleep=sleep))
    with pytest.raises(AssertionError, match='did not finish in time'):
        module['verify']('fixture')
    assert stop.exists() and not output.exists()
    assert 15 <= elapsed < 15.2
