# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shlex
import subprocess
import sys
from types import SimpleNamespace

import pytest
from robot.api.parsing import get_model

OLD = 'a' * 64
NEW = 'b' * 64
OTHER = 'c' * 64
ROBOT = Path(__file__).resolve().parents[1] / 'czero.robot'


@pytest.fixture
def snapshot_probe(monkeypatch):
    import CzeroBackup

    scenario = SimpleNamespace(inventories=[], preference=True, calls=[], log_level='TRACE')

    def run_restic(connection, repository, path, podman_args, args, **kwargs):
        assert (repository, path) == ('synthetic-repository', 'czero/synthetic-path')
        assert kwargs['stderr'] == subprocess.DEVNULL and kwargs['check']
        scenario.calls.append((podman_args, args))
        if args == ['snapshots', '--json']:
            inventory = scenario.inventories.pop(0)
            if isinstance(inventory, int):
                raise subprocess.CalledProcessError(inventory, args)
            rows = ([{'id': value, 'hostname': 'synthetic-private-host'} for value in inventory]
                if isinstance(inventory, list) else inventory)
            stdout = json.dumps(rows)
        else:
            stdout = ('CZERO_LETS_ENCRYPT=true\n' if scenario.preference else 'CZERO_LETS_ENCRYPT=false\n')
            stdout += 'SYNTHETIC_SECRET=hidden\n'
        return subprocess.CompletedProcess(args, 0, stdout)

    def execute_command(command, **kwargs):
        assert scenario.log_level == 'NONE'
        parts = shlex.split(command)
        assert parts[:-1] == ['runagent', '-m', 'czero7', 'python3', '-c']
        assert kwargs['return_stderr'] and kwargs['return_rc']
        with redirect_stdout(StringIO()) as output:
            try:
                exec(parts[-1], {})
            except SystemExit as exc:
                status = exc.code
            except subprocess.CalledProcessError as exc:
                status = exc.returncode
            else:
                status = 0
        assert 'synthetic-private-host' not in output.getvalue()
        assert 'SYNTHETIC_SECRET' not in output.getvalue()
        return output.getvalue(), '', status

    def set_log_level(level):
        previous = scenario.log_level
        scenario.log_level = level
        return previous

    monkeypatch.setitem(sys.modules, 'agent',
        SimpleNamespace(redis_connect=lambda **kwargs: object(), run_restic=run_restic))
    monkeypatch.setattr(CzeroBackup, 'BuiltIn', lambda: SimpleNamespace(
        get_library_instance=lambda name: SimpleNamespace(execute_command=execute_command),
        set_log_level=set_log_level))
    return CzeroBackup.CzeroBackup(), scenario, ('czero7', 'synthetic-repository', 'czero/synthetic-path')


@pytest.mark.parametrize('after', [[OLD], [], [OLD, NEW, OTHER], [OLD, NEW], [NEW]])
def test_snapshot_freshness_uses_pre_run_inventory(snapshot_probe, after):
    backup, scenario, args = snapshot_probe
    scenario.inventories = [[OLD], after]
    before = backup.list_disposable_snapshot_ids(*args)
    if after in ([OLD, NEW], [NEW]):
        assert backup.verify_disposable_snapshot(*args, before) == NEW
    else:
        with pytest.raises(AssertionError, match='exactly one new'):
            backup.verify_disposable_snapshot(*args, before)
    assert len(scenario.calls) == 2 and scenario.log_level == 'TRACE'


@pytest.mark.parametrize('preference', [False, True])
def test_fresh_repository_certificate_check_uses_exact_new_snapshot(snapshot_probe, preference):
    backup, scenario, args = snapshot_probe
    scenario.inventories = [[NEW]]
    scenario.preference = preference
    if preference:
        assert backup.verify_disposable_snapshot(*args, [], require_lets_encrypt=True) == NEW
    else:
        with pytest.raises(AssertionError, match='certificate preference'):
            backup.verify_disposable_snapshot(*args, [], require_lets_encrypt=True)
    assert scenario.calls[-1] == (['--workdir=/srv'], ['dump', NEW, 'state/environment'])
    assert scenario.log_level == 'TRACE'


@pytest.mark.parametrize('inventory', [[OLD, OLD], [OLD[:8]], [None], {}, None, 10])
def test_snapshot_inventory_errors_are_not_empty_history(snapshot_probe, inventory):
    backup, scenario, args = snapshot_probe
    scenario.inventories = [inventory]
    with pytest.raises(AssertionError, match='inventory could not be verified'):
        backup.list_disposable_snapshot_ids(*args)
    assert scenario.log_level == 'TRACE'


def test_invalid_pre_backup_inventory_is_refused_before_readback(snapshot_probe):
    backup, scenario, args = snapshot_probe
    with pytest.raises(AssertionError, match='Invalid pre-backup snapshot inventory'):
        backup.verify_disposable_snapshot(*args, OLD)
    assert not scenario.calls


def test_robot_verifies_snapshot_before_removal_and_pins_restore_and_replay():
    cases = [case for section in get_model(ROBOT).sections for case in section.body
             if any(getattr(step, 'keyword', None) == 'Verify Disposable Snapshot'
                    for step in getattr(case, 'body', ()))]
    assert len(cases) == 2
    restore_count = 0
    inventories = 0
    for case in cases:
        calls = [step for step in case.body if getattr(step, 'keyword', None)]
        names = [step.keyword for step in calls]
        verify = names.index('Verify Disposable Snapshot')
        remove = names.index('Remove disposable module')
        assert verify < remove
        assert calls[verify].assign == ('${snapshot_id} =',)
        if 'List Disposable Snapshot Ids' in names:
            inventory = names.index('List Disposable Snapshot Ids')
            run = next(i for i, step in enumerate(calls) if any('api-cli run run-backup' in arg for arg in step.args))
            assert inventory < run < verify
            assert calls[inventory].args == calls[verify].args[:3]
            assert calls[inventory].assign == ('${previous_snapshots} =',)
            inventories += 1
        assert calls[verify].args[3] == '${previous_snapshots}'
        for i, step in enumerate(calls):
            for arg in step.args:
                if 'restore-module --data' in arg:
                    assert i > remove and '"snapshot":"${snapshot_id}"' in arg
                    restore_count += 1
    assert restore_count == 3 and inventories == 1
