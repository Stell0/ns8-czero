# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only native backup-window observer, for disposable QEMU only."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


# Match the app, services and timers stopped by czero-dump-database.
BACKUP_UNITS = (
    'czero.service',
    'czero-worker.service',
    'czero-worker.timer',
    'czero-extraction.service',
    'czero-extraction.timer',
)


COPY_PROBE_SECONDS = 3
UNIT_SWEEP_SECONDS = 7


def paths(token):
    if not re.fullmatch('[0-9a-f]{32}', token):
        raise ValueError('invalid_observer_id')
    return Path('/tmp/czero-backup-observer-' + token + '.json'), Path('/tmp/czero-backup-observer-' + token + '.stop')


def publish_result(output, result):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=output.parent,
                                         prefix='.' + output.name + '-', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(result, stream)
        # The verifier can now see the complete, closed file in one rename.
        temporary.replace(output)
    except BaseException:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        raise


def copying(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None
    try:
        result = subprocess.run(['podman', 'ps', '--format', '{{.Names}}'],
            capture_output=True, text=True, timeout=min(COPY_PROBE_SECONDS, remaining), check=True)
    except (OSError, subprocess.SubprocessError):
        return None
    if time.monotonic() >= deadline:
        return None
    return any(name.startswith('restic-') for name in result.stdout.splitlines())


def unit_activity(unit, timeout):
    try:
        result = subprocess.run(
            ['systemctl', '--user', 'is-active', unit],
            capture_output=True, text=True, timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    status = result.stdout.strip()
    if result.returncode == 0 and status in {'active', 'reloading', 'refreshing'}:
        return True
    if result.returncode == 3:
        if status == 'inactive':
            return False
        # A transitioning unit can still write, or be resuming after copy.
        if status in {'activating', 'deactivating'}:
            return True
    return None


def observe(token):
    output, stop = paths(token)
    state = Path(os.environ['AGENT_STATE_DIR'])
    samples = violations = 0
    indeterminate_unit = None
    copy_error = False
    deadline = time.monotonic() + 180
    while not stop.exists() and time.monotonic() < deadline:
        if not (state / 'backup-metadata.json').exists() or not (state / 'backup-worker-state.json').exists():
            time.sleep(0.05)
            continue
        # Leave time for both copy probes and the entire unit sweep.
        if deadline - time.monotonic() < 2 * COPY_PROBE_SECONDS + UNIT_SWEEP_SECONDS:
            break
        in_progress = copying(deadline)
        if in_progress is None:
            copy_error = True
            break
        if in_progress:
            # Reserve six seconds for both Podman probes and leave time to
            # publish the report before the verifier's 15-second deadline.
            unit_deadline = min(deadline, time.monotonic() + UNIT_SWEEP_SECONDS)
            for unit in BACKUP_UNITS:
                remaining = unit_deadline - time.monotonic()
                active = unit_activity(unit, min(3, remaining)) if remaining > 0 else None
                if active is not False:
                    break
            # A failed query cannot prove quiescence, even if the copy ends.
            if active is None:
                indeterminate_unit = unit
                break
            # Recheck immediately. Cleanup may legitimately resume a unit
            # once Restic has exited.
            confirmed = copying(deadline)
            if confirmed is None:
                copy_error = True
                break
            if confirmed:
                if active:
                    violations += 1
                else:
                    samples += 1
        time.sleep(0.05)
    publish_result(output, {
        'samples': samples, 'violations': violations, 'indeterminate_unit': indeterminate_unit,
        'copy_error': copy_error,
    })


def verify(token):
    output, stop = paths(token)
    stop.touch()
    deadline = time.monotonic() + 15
    while not output.exists() and time.monotonic() < deadline:
        time.sleep(0.1)
    if not output.exists():
        raise AssertionError('Native backup observation did not finish in time')
    result = json.loads(output.read_text())
    if result['violations']:
        raise AssertionError('Native backup allowed an active file writer during copy')
    if result.get('copy_error'):
        raise AssertionError('Could not confirm native backup copy')
    if unit := result.get('indeterminate_unit'):
        raise AssertionError(f'Could not confirm backup unit state: {unit}')
    if result['samples'] <= 0:
        raise AssertionError('Native backup copy window was not observed')
    output.unlink(); stop.unlink()
    print('Observed quiescent native backup copy samples:', result['samples'])


if __name__ == '__main__':
    try:
        if sys.argv[1] == 'observe': observe(sys.argv[2])
        elif sys.argv[1] == 'verify': verify(sys.argv[2])
        else: raise ValueError('invalid_observer_operation')
    except Exception as error:
        print(str(error) if isinstance(error, AssertionError) else type(error).__name__, file=sys.stderr)
        sys.exit(1)
