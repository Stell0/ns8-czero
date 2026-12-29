# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import runpy
import subprocess
from types import SimpleNamespace

import pytest


OBSERVER = Path(__file__).resolve().parents[1] / 'backup_observer.py'
UNITS = (
    'czero.service',
    'czero-worker.service',
    'czero-worker.timer',
    'czero-extraction.service',
    'czero-extraction.timer',
)


@pytest.fixture
def observer(tmp_path, monkeypatch):
    module = runpy.run_path(str(OBSERVER))
    scope = module['observe'].__globals__
    output, stop = tmp_path / 'result.json', tmp_path / 'stop'
    (tmp_path / 'backup-metadata.json').touch()
    (tmp_path / 'backup-worker-state.json').touch()
    monkeypatch.setitem(scope, 'paths', lambda _: (output, stop))
    monkeypatch.setitem(scope, 'os', SimpleNamespace(
        environ={'AGENT_STATE_DIR': str(tmp_path)}, umask=lambda _: None,
    ))

    def observe(*, statuses=None, copies=(True, True), windows=1, probe_seconds=0, step=None):
        events = []
        copy_probes = iter(copies)
        statuses = iter(statuses or ({},) * windows)
        now = 0
        current = {}

        def sleep(_):
            nonlocal now
            now += step if step is not None else 180 / windows

        def run(command, **options):
            nonlocal current, now
            now += probe_seconds
            if command == ['podman', 'ps', '--format', '{{.Names}}']:
                events.append('copy')
                copying = next(copy_probes)
                if copying is None or options['timeout'] < probe_seconds:
                    raise subprocess.TimeoutExpired(command, options['timeout'])
                return SimpleNamespace(stdout='restic-fixture\n' if copying else 'other\n')
            assert command[:3] == ['systemctl', '--user', 'is-active']
            unit = command[-1]
            if unit == UNITS[0]:
                current = next(statuses)
            events.append(unit)
            if options['timeout'] < probe_seconds:
                raise subprocess.TimeoutExpired(command, options['timeout'])
            status = current.get(unit, (3, 'inactive'))
            if status is None:
                raise subprocess.TimeoutExpired(command, 3)
            code, state = status
            if '--quiet' in command:
                return SimpleNamespace(returncode=code, stdout='')
            assert options['capture_output'] and options['text']
            return SimpleNamespace(returncode=code, stdout=state + '\n')

        monkeypatch.setitem(scope, 'subprocess', SimpleNamespace(
            run=run, SubprocessError=subprocess.SubprocessError,
        ))
        monkeypatch.setitem(scope, 'time', SimpleNamespace(monotonic=lambda: now, sleep=sleep))
        module['observe']('fixture')
        return events, json.loads(output.read_text())

    return observe, lambda: module['verify']('fixture')


@pytest.mark.parametrize('unit', UNITS)
def test_active_unit_fails_copy_window(observer, unit):
    observe, verify = observer
    _, report = observe(statuses=[{unit: (0, 'active')}])
    with pytest.raises(AssertionError, match='active file writer'):
        verify()
    assert report['samples'] == 0
    assert report['violations'] == 1


@pytest.mark.parametrize('status', [(4, 'inactive'), (3, 'failed'), (3, ''), (1, ''), (0, ''), None])
def test_indeterminate_unit_fails_even_after_valid_sample(observer, status):
    observe, verify = observer
    events, report = observe(
        statuses=[{}, {'czero-worker.service': status}], copies=(True,) * 4, windows=2,
    )
    with pytest.raises(AssertionError, match='Could not confirm backup unit state: czero-worker.service'):
        verify()
    assert report['samples'] == 1
    assert events.count('copy') == 3


@pytest.mark.parametrize('copies', [(False,), (True, False)])
def test_verified_sample_requires_copy_at_both_probes(observer, copies):
    observe, verify = observer
    events, report = observe(copies=copies)
    with pytest.raises(AssertionError, match='copy window was not observed'):
        verify()
    assert report['samples'] == 0
    assert events.count('copy') == len(copies)


def test_verified_sample_requires_all_five_inactive_units(observer):
    observe, verify = observer
    events, report = observe()
    verify()
    assert report['samples'] == 1
    assert report['violations'] == 0
    assert events == ['copy', *UNITS, 'copy']


def test_unit_can_resume_as_copy_exits(observer):
    observe, verify = observer
    _, report = observe(
        statuses=[{}, {'czero.service': (0, 'active')}],
        copies=(True, True, True, False), windows=2,
    )
    verify()
    assert report['samples'] == 1
    assert report['violations'] == 0


def test_active_writer_rechecks_copy_immediately_after_clean_sample(observer):
    observe, verify = observer
    events, report = observe(
        statuses=[{}, {'czero.service': (0, 'active')}],
        copies=(True,) * 4, windows=2,
    )
    assert events[-3:] == ['copy', 'czero.service', 'copy']
    assert report['samples'] == report['violations'] == 1
    with pytest.raises(AssertionError, match='active file writer'):
        verify()


def test_slow_queries_share_a_single_budget(observer):
    observe, verify = observer
    events, report = observe(probe_seconds=2.8)
    assert events == ['copy', *UNITS[:3]]
    assert report['samples'] == 0
    with pytest.raises(AssertionError, match='Could not confirm backup unit state: czero-worker.timer'):
        verify()


def test_confirmed_writer_is_reported_even_if_next_query_times_out(observer):
    observe, verify = observer
    _, report = observe(
        statuses=[{'czero.service': (0, 'active')}, {'czero.service': None}],
        copies=(True,) * 4, windows=2,
    )
    assert report['violations'] == 1
    assert report['indeterminate_unit'] == 'czero.service'
    with pytest.raises(AssertionError, match='active file writer'):
        verify()


def test_probe_timeout_is_not_a_post_copy_restart(observer):
    observe, verify = observer
    _, report = observe(
        statuses=[{}, {'czero.service': None}],
        copies=(True, True, True, False), windows=2,
    )
    assert report['samples'] == 1
    with pytest.raises(AssertionError, match='Could not confirm backup unit state: czero.service'):
        verify()


@pytest.mark.parametrize('state', ['activating', 'deactivating'])
@pytest.mark.parametrize('still_copying', [True, False])
def test_transition_is_only_a_violation_during_copy(observer, state, still_copying):
    observe, verify = observer
    events, report = observe(
        statuses=[{}, {'czero.service': (3, state)}],
        copies=(True, True, True, still_copying), windows=2,
    )
    assert events[-3:] == ['copy', 'czero.service', 'copy']
    assert report['samples'] == 1
    assert report['violations'] == int(still_copying)
    if still_copying:
        with pytest.raises(AssertionError, match='active file writer'):
            verify()
    else:
        verify()


@pytest.mark.parametrize('copies', [(None,), (True, None)])
def test_podman_timeout_publishes_failure(observer, copies):
    observe, verify = observer
    _, report = observe(copies=copies)
    assert report['samples'] == 0
    with pytest.raises(AssertionError, match='Could not confirm native backup copy'):
        verify()


def test_timeout_after_violation_preserves_evidence(observer):
    observe, verify = observer
    _, report = observe(statuses=[{'czero.service': (0, 'active')}],
                        copies=(True, True, None), windows=2)
    assert report['violations'] == 1
    with pytest.raises(AssertionError, match='active file writer'):
        verify()


def test_late_copy_probe_cannot_count_a_sample_after_deadline(observer):
    observe, verify = observer
    events, report = observe(copies=(False, True, True), probe_seconds=1, step=172.5)
    assert events == ['copy']
    assert report['samples'] == 0
    with pytest.raises(AssertionError, match='copy window was not observed'):
        verify()


def test_no_shortened_initial_probe_after_valid_sample(observer):
    observe, verify = observer
    events, report = observe(copies=(True, True, False), probe_seconds=1, step=172.5)
    assert events == ['copy', *UNITS, 'copy']
    assert report['samples'] == 1
    verify()


def test_full_sweep_budget_is_reserved_after_clean_sample(observer):
    observe, verify = observer
    events, report = observe(copies=(True,) * 4, probe_seconds=1, step=160.5)
    assert events == ['copy', *UNITS, 'copy']
    assert report['samples'] == 1
    verify()
