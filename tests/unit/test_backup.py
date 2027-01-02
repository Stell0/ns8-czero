# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import contextmanager
from hashlib import sha256
from io import StringIO
import json
from math import isfinite
import os
import runpy
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
RESTORE = ROOT / 'imageroot/actions/restore-module'
BIN = ROOT / 'imageroot/bin'
APP, DB, POD = 'czero.service', 'czero-postgres.service', 'czero-pod.service'
WRITERS = ('czero-worker.service', 'czero-extraction.service')
TIMERS = tuple(unit.replace('.service', '.timer') for unit in WRITERS)
BACKUP_FILES = ('backup-worker-state.json', 'czero.pg_dump', 'backup-metadata.json')


def agent_fixture(monkeypatch):
    @contextmanager
    def safe_open(path, mode='w'):
        with open(path,mode) as f:
            yield f
    monkeypatch.setitem(sys.modules,'agent',SimpleNamespace(safe_open=safe_open, unset_env=lambda key: None,
        resolve_agent_id={'traefik@node': 'traefik1'}.__getitem__,
        tasks=SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': []})))


@pytest.fixture
def restore_settings(monkeypatch, tmp_path):
    agent_fixture(monkeypatch)
    agent = sys.modules['agent']
    destination = {'CZERO_HOST': 'destination.test', 'CZERO_CIMD_ENABLED': 'true', 'TCP_PORT': '22222'}
    agent.read_envfile = lambda _: destination.copy()
    agent.mset_env = destination.update
    agent.unset_env = lambda key: destination.pop(key, None)
    monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('MODULE_ID', 'czero9')
    monkeypatch.setenv('TCP_PORT', '22222')
    (tmp_path / 'backup-metadata.json').write_text(json.dumps({'format': 1, 'app_active': False, 'app_enabled': True}))
    (tmp_path / 'passwords.env').touch(mode=0o600)
    (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')

    def run(step, **settings):
        environment = {'CZERO_HOST': 'Restored.Test', **settings}
        monkeypatch.setattr(sys, 'stdin', StringIO(json.dumps({'environment': environment})))
        runpy.run_path(str(RESTORE / step))

    return agent, destination, run


@pytest.mark.parametrize('invalid', ['metadata', 'dump', 'credentials', 'pdf-key', 'policy'])
@pytest.mark.parametrize('previous_host', [None, 'first-destination.test'])
def test_restore_prevalidation_preserves_destination(restore_settings, tmp_path, invalid, previous_host):
    _, destination, run = restore_settings
    marker = tmp_path / 'restore-previous-host'
    if previous_host is not None:
        marker.write_text(previous_host)
    settings = {}
    if invalid == 'metadata':
        (tmp_path / 'backup-metadata.json').write_text('{"format": 2}')
    elif invalid == 'dump':
        (tmp_path / 'czero.pg_dump').write_bytes(b'invalid archive')
    elif invalid == 'credentials':
        (tmp_path / 'passwords.env').unlink()
    elif invalid == 'pdf-key':
        metadata = tmp_path / 'backup-metadata.json'
        metadata.write_text(json.dumps({**json.loads(metadata.read_text()), 'pdf_unlock_key': True}))
        (tmp_path / 'pdf-unlock.key').touch(mode=0o600)
    else:
        settings['CZERO_SESSION_ABSOLUTE_SECONDS'] = 'invalid'

    before = destination.copy()
    with pytest.raises((SystemExit, ValueError)):
        for path in sorted(RESTORE.iterdir()):
            if path.name[:2].isdigit() and '20' <= path.name[:2] < '35':
                run(path.name, **settings)
    assert destination == before
    assert (marker.read_text() if marker.exists() else None) == previous_host


@pytest.mark.parametrize('previous_host', ['', 'destination.test'])
def test_settings_retry_keeps_first_destination_hostname(restore_settings, tmp_path, previous_host):
    _, destination, run = restore_settings
    destination['CZERO_HOST'] = previous_host
    run('20persist-settings')
    run('20persist-settings')
    assert destination['CZERO_HOST'] == 'restored.test'
    assert (tmp_path / 'restore-previous-host').read_text() == previous_host


@pytest.mark.parametrize('existing_instance,existing_url,existing_path,receipt_module,owned', [
    ('czero9', 'http://127.0.0.1:22222', None, 'czero9', True),
    ('czero9', 'http://127.0.0.1:33333', None, 'czero9', False),
    ('foreign1', 'http://127.0.0.1:22222', None, 'czero9', False),
    ('czero9', 'http://127.0.0.1:22222', None, 'czero8', False),
    ('czero9', 'http://127.0.0.1:22222', '/other', 'czero9', False),
])
def test_named_restore_replay_checks_own_route(
    restore_settings, tmp_path, existing_instance, existing_url, existing_path, receipt_module, owned,
):
    agent, _, run = restore_settings
    (tmp_path / 'restore-previous-host').write_text('')
    receipt = tmp_path / 'restore-receipt.json'
    receipt.write_text(json.dumps({'format': 1, 'module_id': receipt_module, 'host': 'restored.test'}))
    published = []
    agent.set_route = published.append
    # A configured foreign backend may return HTTP 404 on HEAD /.
    agent.http_route_in_use = lambda **_: False

    def list_routes(*, agent_id, action, data, extra):
        assert (agent_id, action, data) == ('traefik1', 'list-routes', {'expand_list': True})
        return {'exit_code': 0, 'output': [{'instance': existing_instance, 'host': 'restored.test',
                                           'url': existing_url, 'path': existing_path, 'lets_encrypt': True}]}

    agent.tasks = SimpleNamespace(run=list_routes)
    if owned:
        run('50configure-route')
        assert [(route['instance'], route['host'], route['url']) for route in published] == [
            ('czero9', 'restored.test', 'http://127.0.0.1:22222')]
        assert published[0]['lets_encrypt_cleanup'] is False
    else:
        original_receipt = receipt.read_bytes()
        with pytest.raises(SystemExit, match='1'):
            run('50configure-route')
        assert not published
        assert receipt.read_bytes() == original_receipt


@pytest.mark.parametrize('previous_host', ['', 'destination.test'])
def test_restore_retry_retains_staged_inputs_until_recovery_timer_starts(
    restore_settings, tmp_path, monkeypatch, previous_host,
):
    agent, destination, run = restore_settings
    destination['CZERO_HOST'] = previous_host
    timer_exit = 0

    def systemctl(command, **kwargs):
        assert command[:2] == ['systemctl', '--user']
        if '--now' in command:
            assert command[2:] == ['enable', '--now', 'czero-custom-app-recovery.timer',
                                  'czero-custom-app-updates.timer']
            return subprocess.CompletedProcess(command, timer_exit)
        assert command[2] in {'enable', 'stop'}
        result = subprocess.CompletedProcess(command, 0)
        if kwargs.get('check'):
            result.check_returncode()
        return result

    monkeypatch.setattr(subprocess, 'run', systemctl)
    published = []
    agent.set_route = published.append
    live_route = {'instance': 'czero9', 'host': 'restored.test', 'url': 'http://127.0.0.1:33333'}

    def list_routes(*, agent_id, action, data, extra):
        assert (agent_id, action, data) == ('traefik1', 'list-routes', {'expand_list': True})
        return {'exit_code': 0, 'output': [live_route.copy()] if published else []}

    agent.tasks = SimpleNamespace(run=list_routes)
    run('20persist-settings')
    staged = {
        name: (tmp_path / name).read_bytes()
        for name in ('restore-previous-host', 'czero.pg_dump', 'backup-metadata.json')
    }
    run('50configure-route')
    run('80start-services')
    timer_exit = 17
    with pytest.raises(SystemExit) as failed:
        run('85custom-app-recovery')
    assert failed.value.code == 17
    assert all((tmp_path / name).read_bytes() == content for name, content in staged.items())

    run('20persist-settings')
    assert (tmp_path / 'restore-previous-host').read_text() == previous_host
    with pytest.raises(SystemExit, match='1'):
        run('50configure-route')
    assert len(published) == 1
    live_route['url'] = 'http://127.0.0.1:22222'
    run('50configure-route')
    assert len(published) == 2
    run('80start-services')
    timer_exit = 0
    run('85custom-app-recovery')
    assert not any((tmp_path / name).exists() for name in staged)
    assert (tmp_path / 'passwords.env').is_file()
    assert (tmp_path / 'restore-receipt.json').is_file()


class BackupServices:
    """Model the unit state, service result and pending job separately."""

    def __init__(self):
        self.active = dict.fromkeys((APP, DB, POD, *TIMERS), 'active')
        self.active.update(dict.fromkeys(WRITERS, 'inactive'))
        self.result = dict.fromkeys(self.active, 'success')
        self.enabled = {APP, *TIMERS}
        self.app_invocation = 1
        self.jobs = {}
        self.finishing = set()
        self.late_job = None
        self.deferred_timer_starts = set()
        self.hosted_wants = {}
        self.restarts = {}
        self.now = 0.0
        self.calls = []
        self.events = []
        self.final_checks = set()
        self.probed = set()
        self.dump = None
        self.fail_dump = False

    def queue(self, unit, job, *, finishes=False):
        self.jobs[unit] = job
        if job == 'running':
            self.active[unit] = 'activating'
        if finishes:
            self.finishing.add(unit)

    def sleep(self, seconds):
        self.now += max(seconds, 0.001)
        assert self.now <= 600, 'backup exceeded the synthetic clock budget'
        for unit in WRITERS:
            if unit not in self.jobs or unit not in self.finishing:
                continue
            if any(self.active[timer] != 'inactive' for timer in TIMERS):
                self.events.append(('drain with timer active', unit))
            if self.now >= 1 and self.jobs[unit] == 'waiting':
                self.queue(unit, 'running')
                self.events.append(('begin', unit))
            if self.now >= 2:
                assert self.active[APP] == self.active[DB] == 'active'
                del self.jobs[unit]
                self.active[unit] = 'inactive'
                self.events.append(('finish', unit))

    def stop_targets(self, units):
        affected = dict.fromkeys(units)
        if POD in affected:
            affected.update(dict.fromkeys((APP, DB)))
        if APP in affected:
            affected.update(dict.fromkeys((*TIMERS, *WRITERS)))
        return affected

    def stop(self, units):
        # A successful stop job can cancel a waiting start or kill a
        # foreground Type=oneshot while it is still activating.
        interrupted = {}
        for unit in self.stop_targets(units):
            job = self.jobs.pop(unit, None)
            if job == 'running':
                self.active[unit] = 'failed'
                self.result[unit] = 'signal'
                interrupted[unit] = 'Result=signal'
            elif self.active[unit] not in {'failed', 'unknown'}:
                self.active[unit] = 'inactive'
                if job == 'waiting':
                    interrupted[unit] = 'queued start cancelled'
        self.events.append(('stop', tuple(units), 'returncode=0', interrupted))
        if APP in units and self.late_job:
            self.queue(self.late_job, 'waiting')
            self.events.append(('late start queued', self.late_job))
            self.late_job = None

    def systemctl(self, operation, units, properties, options):
        if operation == 'stop':
            if '--job-mode=fail' in options and self.jobs.keys() & self.stop_targets(units).keys():
                return 1, ''
            self.stop(units)
        elif operation == 'start':
            dependencies = dict.fromkeys(self.hosted_wants[unit] for unit in units if unit in self.hosted_wants)
            units = list(dict.fromkeys((*dependencies, *units)))
            if '--job-mode=fail' in options and any(self.jobs.get(unit) == 'stop' for unit in units):
                return 1, ''
            # Requisite and After allow the timers to start only with an active app.
            if set(units).intersection(TIMERS) and APP not in units and self.active[APP] != 'active':
                return 1, ''
            if APP in units or DB in units:
                self.active[POD] = 'active'
            if APP in units:
                self.active[DB] = 'active'
            for unit in units:
                if unit == APP:
                    if self.active[APP] != 'active':
                        self.app_invocation += 1
                    for timer in self.enabled.intersection(TIMERS):
                        if timer in self.jobs or self.active[timer] == 'active':
                            continue
                        if timer in self.deferred_timer_starts:
                            self.queue(timer, 'waiting')
                        else:
                            self.active[timer] = 'active'
                assert unit not in WRITERS, 'backup must not launch a replacement one-shot'
                self.active[unit] = 'active'
        elif operation == 'enable':
            self.enabled.update(units)
        elif operation == 'disable':
            self.enabled.difference_update(units)
        elif operation == 'daemon-reload':
            assert not units
        elif operation == 'list-jobs':
            rows = []
            for unit, job in self.jobs.items():
                if not units or unit in units:
                    job_type, job_state = {
                        'stop': ('stop', 'running'),
                        'queued-stop': ('stop', 'waiting'),
                        'restart': ('restart', 'waiting'),
                        'reload': ('reload', 'running'),
                    }.get(job, ('start', job))
                    rows.append(f'{self.job_id(unit)} {unit} {job_type} {job_state}\n')
            return 0, ''.join(rows)
        elif operation in {'show', 'is-active', 'is-enabled', 'is-failed'}:
            output, status = [], []
            for unit in units:
                active = self.active[unit]
                if operation == 'is-enabled':
                    status.append(0 if unit in self.enabled else 1)
                    continue
                self.probed.add(unit)
                if active == 'unknown':
                    return 4, ''
                if ((operation == 'show' and (not properties or 'ActiveState' in properties))
                        or (operation == 'is-active' and '--quiet' not in options and '-q' not in options)):
                    if self.active[APP] == active == 'inactive' and unit not in self.jobs:
                        self.final_checks.add(unit)
                if operation == 'show':
                    fields = {'ActiveState': active, 'Result': self.result[unit],
                              'LoadState': 'loaded', 'Job': self.job_id(unit) or '',
                              'NRestarts': self.restarts.get(unit, 0),
                              'InvocationID': f'{self.app_invocation:032x}' if unit == APP and active == 'active' else '',
                              'UnitFileState': 'enabled' if unit in self.enabled else 'disabled',
                              'SubState': {'activating': 'start', 'deactivating': 'stop', 'inactive': 'dead',
                                           'failed': 'failed', 'active': 'running'}[active]}
                    for field in properties or fields:
                        value = fields[field]
                        if value == '' and '--all' not in options:
                            continue
                        output.append(str(value) if '--value' in options else f'{field}={value}')
                else:
                    status.append(0 if active == ('failed' if operation == 'is-failed' else 'active') else 3)
                    output.append(active)
            quiet = '-q' in options or '--quiet' in options
            return min(status, default=0), '' if quiet else ''.join(line + '\n' for line in output)
        else:
            pytest.fail(f'Unexpected systemctl operation: {operation}')
        return 0, ''

    def job_id(self, unit):
        return tuple(self.active).index(unit) + 1 if unit in self.jobs else 0

    def called(self, operation, unit):
        return any(is_unit_operation(command, operation, unit) for command in self.calls)

    def run(self, command, **kwargs):
        command = list(command)
        self.calls.append(command)
        assert len(self.calls) <= 20000, 'backup exceeded the synthetic command budget'
        if command[:4] == ['podman', 'exec', 'czero-postgres', 'pg_dump']:
            self.dump = {unit: self.active[unit] for unit in (*WRITERS, *TIMERS, APP, DB)}
            self.events.append(('pg_dump', self.dump, self.jobs.copy(), self.final_checks.copy()))
            assert self.active[DB] == 'active'
            code, output = int(self.fail_dump), ''
            if not code:
                kwargs['stdout'].write(b'PGDMP fixture')
        else:
            assert command[:2] == ['systemctl', '--user'], command
            args = iter(command[2:])
            words, properties, options = [], [], set()
            for arg in args:
                if arg in {'-p', '--property'}:
                    properties.extend(next(args).split(','))
                elif arg.startswith('--property='):
                    properties.extend(arg.split('=', 1)[1].split(','))
                elif arg.startswith('-'):
                    options.add(arg)
                else:
                    words.append(arg)
            operation, *units = words
            code, output = self.systemctl(operation, units, properties, options)
        if not (kwargs.get('text') or kwargs.get('universal_newlines') or kwargs.get('encoding')):
            output = output.encode()
        completed = subprocess.CompletedProcess(command, code, output)
        if kwargs.get('check'):
            completed.check_returncode()
        return completed


def is_unit_operation(command, operation, unit):
    return command[:3] == ['systemctl', '--user', operation] and unit in command[3:]


@pytest.fixture
def backup_services(monkeypatch, tmp_path):
    services = BackupServices()
    agent_fixture(monkeypatch)
    monkeypatch.syspath_prepend(str(BIN))
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_EXTRACTION_UNITS', '1')

    def run(script):
        with monkeypatch.context() as patch:
            patch.setattr(subprocess, 'run', services.run)
            patch.setattr(subprocess, 'Popen', lambda *args, **kwargs: pytest.fail('Unexpected real subprocess'))
            patch.setattr(time, 'monotonic', lambda: services.now)
            patch.setattr(time, 'sleep', services.sleep)
            runpy.run_path(str(BIN / script), run_name='__main__')

    return services, run


@pytest.fixture
def restore_before_backup(backup_services, restore_settings, monkeypatch, tmp_path):
    services, run_backup = backup_services
    agent, _, run_restore = restore_settings
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    (tmp_path / 'backup-metadata.json').write_text(json.dumps({
        'format': 1, 'app_active': True, 'app_enabled': True,
        'scheduler_active': True, 'extraction_active': True,
    }))
    inventory = tmp_path / 'custom-app-backup/inventory.json'
    inventory.parent.mkdir()
    inventory.write_text(json.dumps({'version': 1, 'applications': []}))
    agent.set_route = lambda route: None
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    monkeypatch.setenv('TCP_PORTS_RANGE', '22222-22254')

    def restore_database(command, **kwargs):
        if command[:2] == ['podman', 'run']:
            # Simulate the fresh volume probe and then consume the logical archive.
            if '--entrypoint=sh' in command:
                return subprocess.CompletedProcess(command, 0, b'fresh\n')
            assert '--interactive' in command
            assert kwargs['stdin'].read() == b'PGDMP fixture'
            return subprocess.CompletedProcess(command, 0)
        return services.run(command, **kwargs)

    run_restore('20persist-settings')
    with monkeypatch.context() as patch:
        patch.setattr(subprocess, 'run', restore_database)
        run_restore('40restore-database')
    with monkeypatch.context() as patch:
        patch.setattr(sys, 'argv', [str(BIN / 'czero-custom-app'), 'restore'])
        run_backup('czero-custom-app')
    run_restore('50configure-route')
    run_backup(RESTORE / '80start-services')
    assert services.active[APP] == 'active'
    return services, run_backup, inventory


def test_module_backup_immediately_after_completed_restore(restore_before_backup, tmp_path):
    services, run, inventory = restore_before_backup
    run(RESTORE / '85custom-app-recovery')
    assert not inventory.parent.exists()

    run('module-dump-state')
    assert services.dump is not None
    assert (tmp_path / 'czero.pg_dump').read_bytes() == b'PGDMP fixture'
    run('module-cleanup-state')
    assert services.active[APP] == 'active'


@pytest.mark.parametrize('case', ['empty', 'verified', 'missing-receipt', 'bad-archive', 'extra-file',
                                  'retry-cleanup', 'finish-restore'])
def test_module_backup_after_prior_restore_retained_inventory(backup_services, monkeypatch, tmp_path, case):
    services, run = backup_services
    monkeypatch.setenv('MODULE_ID', 'czero9')
    # A prior release completed the restore but left its export inventory.
    inventory = tmp_path / 'custom-app-backup/inventory.json'
    inventory.parent.mkdir()
    items = []
    if case != 'empty':
        archive = inventory.parent / 'example.tar'
        content = b'exported fixture'
        archive.write_bytes(content if case != 'bad-archive' else b'other contents')
        items.append({'id': 'example', 'generation': 'b' * 32, 'sha256': sha256(content).hexdigest(),
                      'image': 'registry.test/example@sha256:' + 'c' * 64})
        if case != 'missing-receipt':
            (tmp_path / 'custom-app-restored-example.json').write_text(json.dumps(items[0]))
        if case == 'extra-file':
            (inventory.parent / 'user.tar').write_bytes(b'keep this file')
    if case in {'verified', 'retry-cleanup', 'finish-restore'}:
        service_run = services.run

        def run_with_live_volume(command, **kwargs):
            if command == ['podman', 'volume', 'exists', 'c0app-example-data']:
                return subprocess.CompletedProcess(command, 0)
            return service_run(command, **kwargs)

        monkeypatch.setattr(services, 'run', run_with_live_volume)
    inventory.write_text(json.dumps({'version': 1, 'applications': items}))
    receipt = tmp_path / 'restore-receipt.json'
    proof = {
        'format': 1, 'dump_sha256': sha256(b'PGDMP fixture').hexdigest(),
        'module_id': 'czero9', 'host': 'restored.test',
    }
    if case != 'empty':
        proof['nonce'] = 'a' * 32
    receipt.write_text(json.dumps(proof))

    if case in {'missing-receipt', 'bad-archive', 'extra-file'}:
        staged = {path: path.read_bytes() for path in inventory.parent.iterdir()}
        with pytest.raises(RuntimeError, match='staging is occupied'):
            run('module-dump-state')
        assert {path: path.read_bytes() for path in inventory.parent.iterdir()} == staged
        assert not services.calls
        return

    if case == 'retry-cleanup':
        rmdir = Path.rmdir

        def interrupt_retirement(path):
            if path == inventory.parent:
                raise InterruptedError('retirement interrupted after removing the archive')
            rmdir(path)

        with monkeypatch.context() as patch:
            patch.setattr(Path, 'rmdir', interrupt_retirement)
            with pytest.raises(RuntimeError, match='staging is occupied'):
                run('module-dump-state')
        assert not services.calls

    if case == 'finish-restore':
        monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
        (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')
        (tmp_path / 'backup-metadata.json').write_text('{"format": 1}')
        (tmp_path / 'restore-previous-host').write_text('previous.test')
        run(RESTORE / '85custom-app-recovery')
        assert not inventory.parent.exists()

    run('module-dump-state')
    assert services.dump is not None
    run('module-cleanup-state')
    assert services.active[APP] == 'active'
    assert not inventory.parent.exists()
    assert not (tmp_path / 'custom-app-restore-cleanup.json').exists()
    assert json.loads(receipt.read_text()) == proof


@pytest.fixture
def retained_restore_volume(backup_services, monkeypatch, tmp_path):
    from czero_custom_apps import Host

    monkeypatch.setenv('MODULE_ID', 'czero9')
    host = Host(tmp_path)
    manifest = json.loads((ROOT / 'examples/custom-app/manifest.json').read_text())
    manifest.update(id='example', image='registry.test/example@sha256:' + 'c' * 64)
    generation = 'b' * 32
    # A removed registration retains its volume and is included in each backup.
    host.write({'id': 'example', 'generation': generation, 'status': 'removed',
                'enabled': False, 'port': 22223})
    deployment = host.root / 'example' / generation
    deployment.mkdir()
    (deployment / 'manifest.json').write_text(json.dumps(manifest))

    host.exports.mkdir()
    archive = host.exports / 'example.tar'
    archive.write_bytes(b'prior restore archive')
    inventory = host.exports / 'inventory.json'
    item = {'id': 'example', 'generation': generation, 'image': manifest['image'],
            'sha256': sha256(archive.read_bytes()).hexdigest()}
    inventory.write_text(json.dumps({'version': 1, 'applications': [item]}))
    volume_receipt = tmp_path / 'custom-app-restored-example.json'
    volume_receipt.write_text(json.dumps(item))
    restore_receipt = tmp_path / 'restore-receipt.json'
    restore_receipt.write_text(json.dumps({
        'format': 1, 'module_id': 'czero9', 'host': 'restored.test',
        'dump_sha256': sha256(b'PGDMP fixture').hexdigest(), 'nonce': 'a' * 32,
    }))
    return host, archive, inventory, item, volume_receipt, restore_receipt


@pytest.mark.parametrize('volume_status', [
    pytest.param(1, id='missing-volume'),
    pytest.param(125, id='unavailable-volume'),
    pytest.param(0, id='live-volume'),
])
def test_module_backup_checks_restore_destination_before_retiring_archive(
    backup_services, retained_restore_volume, monkeypatch, volume_status,
):
    from czero_custom_apps import HostingError

    services, run = backup_services
    host, archive, inventory, item, volume_receipt, restore_receipt = retained_restore_volume
    staged = {path: path.read_bytes() for path in (archive, inventory, volume_receipt, restore_receipt)}

    service_run = services.run
    volume_calls = []

    def run_with_volume(command, **kwargs):
        if command == ['podman', 'volume', 'exists', 'c0app-example-data']:
            volume_calls.append('exists')
            return subprocess.CompletedProcess(command, volume_status)
        if command == ['podman', 'volume', 'export', 'c0app-example-data']:
            volume_calls.append('export')
            if volume_status == 0:
                kwargs['stdout'].write(b'new volume archive')
            return subprocess.CompletedProcess(command, 125 if volume_status else 0)
        return service_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', run_with_volume)
    if volume_status:
        with pytest.raises(RuntimeError, match='C0 backup staging is occupied: custom-app-backup') as failure:
            run('module-dump-state')
        assert isinstance(failure.value.__cause__, HostingError)
        assert str(failure.value.__cause__) == 'registered_volume_unavailable'
        run('module-cleanup-state')
        for path, content in staged.items():
            assert path.is_file(), f'Backup discarded {path.name} after losing access to its destination volume'
            assert path.read_bytes() == content
        assert volume_calls and set(volume_calls) == {'exists'}
        assert services.dump is None
        return

    run('module-dump-state')
    assert services.dump is not None and volume_calls.count('export') == 1
    assert archive.read_bytes() == b'new volume archive'
    assert json.loads(inventory.read_text()) == {
        'version': 1, 'applications': [{**item, 'sha256': sha256(archive.read_bytes()).hexdigest()}],
    }
    run('module-cleanup-state')
    assert not host.exports.exists()
    assert volume_receipt.read_bytes() == staged[volume_receipt]
    assert restore_receipt.read_bytes() == staged[restore_receipt]


@pytest.mark.parametrize(('final_status', 'diagnostic'), [
    pytest.param(1, 'restore_volume_recovery_required', id='missing-volume'),
    pytest.param(125, 'registered_volume_unavailable', id='lookup-error'),
])
def test_restore_finalization_rechecks_admitted_destination(
    backup_services, retained_restore_volume, monkeypatch, tmp_path, final_status, diagnostic,
):
    from czero_custom_apps import HostingError

    services, run = backup_services
    _, archive, inventory, _, volume_receipt, restore_receipt = retained_restore_volume
    monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
    monkeypatch.setenv('TCP_PORT', '22222')
    monkeypatch.setenv('TCP_PORTS_RANGE', '22222-22254')
    services.active['c0app-example.service'] = 'inactive'
    restore_inputs = {
        tmp_path / 'czero.pg_dump': b'PGDMP fixture',
        tmp_path / 'backup-metadata.json': b'{"format": 1}',
        tmp_path / 'restore-previous-host': b'previous.test',
    }
    for path, content in restore_inputs.items():
        path.write_bytes(content)
    staged = {path: path.read_bytes() for path in (archive, inventory, volume_receipt, restore_receipt)}
    service_run = services.run
    volume_status = 0
    probes = []

    def run_with_volume(command, **kwargs):
        if command == ['podman', 'volume', 'exists', 'c0app-example-data']:
            probes.append(volume_status)
            return subprocess.CompletedProcess(command, volume_status)
        return service_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', run_with_volume)
    monkeypatch.setattr(sys, 'argv', [str(BIN / 'czero-custom-app'), 'restore'])
    run('czero-custom-app')  # Step 45 execs this command.
    assert probes and all(status == 0 for status in probes)
    probes.clear()
    volume_status = final_status

    with pytest.raises(HostingError) as failure:
        run(RESTORE / '85custom-app-recovery')

    assert probes == [final_status]
    assert {path: path.read_bytes() for path in staged} == staged
    assert {path: path.read_bytes() for path in restore_inputs} == restore_inputs
    assert not (tmp_path / 'custom-app-restore-cleanup.json').exists()
    assert str(failure.value) == diagnostic


@pytest.mark.parametrize('operation', ['backup', 'backup-retirement-retry', 'restore-admission', 'restore-finalization'])
def test_restore_inventory_volume_probe_handles_timeout(
    backup_services, retained_restore_volume, monkeypatch, tmp_path, operation,
):
    from czero_custom_apps import Host, HostingError

    services, run = backup_services
    _, _, inventory, _, _, _ = retained_restore_volume
    script = 'module-dump-state'
    expected_error = RuntimeError
    if operation == 'backup-retirement-retry':
        inventory.rename(tmp_path / 'custom-app-restore-cleanup.json')
    if operation.startswith('restore-'):
        monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
        (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')
        (tmp_path / 'backup-metadata.json').write_text('{"format": 1}')
        (tmp_path / 'restore-previous-host').write_text('previous.test')
        if operation == 'restore-admission':
            services.active['c0app-example.service'] = 'inactive'
            script = 'czero-custom-app'  # 45custom-apps execs this command.
            monkeypatch.setattr(sys, 'argv', [str(BIN / script), 'restore'])
            expected_error = SystemExit
        else:
            script = RESTORE / '85custom-app-recovery'
            expected_error = HostingError

    def staged_files():
        return {path: path.read_bytes() for path in tmp_path.rglob('*')
                if path.is_file() and path.name != 'custom-apps.lock'}

    before = staged_files()
    before_active = services.active.copy()
    service_run = services.run
    timeouts = []

    def stall_volume_probe(command, **kwargs):
        if command == ['podman', 'volume', 'exists', 'c0app-example-data']:
            with pytest.raises(BlockingIOError), Host(tmp_path).locked(recovery=True):
                pytest.fail('Volume probe ran outside the maintenance lock')
            timeout = kwargs.get('timeout')
            timeouts.append(timeout)
            # Inject the error even without a budget to verify handling independently.
            raise subprocess.TimeoutExpired(command, timeout if timeout is not None else 1)
        return service_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', stall_volume_probe)
    error = None
    try:
        run(script)
    except (expected_error, subprocess.TimeoutExpired) as failure:
        error = failure

    assert services.active == before_active and services.dump is None
    with Host(tmp_path).locked():
        assert staged_files() == before
    assert timeouts, 'Expected a destination volume probe'
    handled = isinstance(error, expected_error)
    if isinstance(error, SystemExit):
        handled = error.code == 1
    assert {
        'finite timeout': all(timeout is not None and isfinite(timeout) and timeout > 0 for timeout in timeouts),
        'handled timeout': handled,
    } == {'finite timeout': True, 'handled timeout': True}


def test_module_backup_preserves_interrupted_restore_staging(restore_before_backup, monkeypatch, tmp_path):
    services, run, inventory = restore_before_backup
    staged = {path: path.read_bytes() for path in (
        inventory, tmp_path / 'czero.pg_dump', tmp_path / 'backup-metadata.json',
        tmp_path / 'restore-previous-host',
    )}
    with monkeypatch.context() as patch:
        patch.setattr(services, 'run', lambda command, **_: subprocess.CompletedProcess(command, 17))
        with pytest.raises(SystemExit) as failed:
            run(RESTORE / '85custom-app-recovery')
        assert failed.value.code == 17

    with pytest.raises(RuntimeError):
        run('module-dump-state')
    run('module-cleanup-state')

    assert {path: path.read_bytes() for path in staged} == staged
    assert services.dump is None
    assert services.active[APP] == 'active'


@pytest.mark.parametrize('unit', WRITERS, ids=['worker', 'extraction'])
@pytest.mark.parametrize('job', ['running', 'waiting'])
def test_dump_drains_oneshot_before_stopping_app(backup_services, tmp_path, unit, job):
    services, run = backup_services
    services.queue(unit, job, finishes=True)
    run('czero-dump-database')
    events = services.events
    assert ('finish', unit) in events, '\n'.join(map(str, events))
    finish = events.index(('finish', unit))
    stops = [event[1] for event in events[:finish] if event[0] == 'stop']
    stopped = {name for units in stops for name in units}
    assert set(TIMERS) <= stopped and not {APP, DB, POD} & stopped, events
    assert ('drain with timer active', unit) not in events, events
    dump_index, (_, states, jobs, checked) = next(
        (index, event) for index, event in enumerate(events) if event[0] == 'pg_dump'
    )
    assert finish < dump_index and not jobs, events
    assert states == {**dict.fromkeys((*WRITERS, *TIMERS, APP), 'inactive'), DB: 'active'}, events
    assert {APP, *WRITERS, *TIMERS} <= checked, events
    assert (tmp_path / 'czero.pg_dump').read_bytes() == b'PGDMP fixture'


@pytest.mark.parametrize(('unit', 'unsafe'), [
    *((unit, unsafe) for unit in WRITERS
      for unsafe in ('failed', 'unknown', 'stalled', 'queued', 'late-queued')),
    (TIMERS[0], 'late-queued'),
])
def test_dump_refuses_unconfirmed_quiescence_and_recovers(backup_services, tmp_path, unit, unsafe):
    services, run = backup_services
    # Keep one enabled timer paused. On app restart systemd can activate it.
    other_timer = TIMERS[0] if unit == WRITERS[1] else TIMERS[1]
    services.active[other_timer] = 'inactive'
    prior = {name: services.active[name] for name in (APP, DB, POD, *TIMERS)}
    if unsafe == 'failed':
        services.active[unit], services.result[unit] = 'failed', 'exit-code'
    elif unsafe == 'unknown':
        services.active[unit] = 'unknown'
    elif unsafe == 'late-queued':
        services.late_job = unit
    else:
        services.queue(unit, 'running' if unsafe == 'stalled' else 'waiting')

    failure = None
    try:
        run('czero-dump-database')
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError, SystemExit) as error:
        failure = error
    assert services.dump is None, '\n'.join(map(str, services.events))
    assert failure is not None and not (isinstance(failure, SystemExit) and not failure.code)
    assert unit in services.probed
    stopped = {name for event in services.events if event[0] == 'stop' for name in event[1]}
    assert DB not in stopped and POD not in stopped
    if unsafe == 'late-queued':
        assert ('late start queued', unit) in services.events
    else:
        assert APP not in stopped
    if unsafe in {'stalled', 'queued'}:
        assert unit in services.jobs
    assert {name: services.active[name] for name in prior} == prior
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('unit', [POD, WRITERS[0]])
def test_early_dump_probe_error_preserves_app_and_database(backup_services, tmp_path, unit):
    services, run = backup_services
    services.active[unit] = 'unknown'

    with pytest.raises(subprocess.CalledProcessError):
        run('module-dump-state')

    assert services.dump is None
    assert not any({APP, DB, POD}.intersection(command[3:]) for command in services.calls
                   if command[2] in {'start', 'stop'})
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('name', [*BACKUP_FILES[1:], 'restore-previous-host', 'restore-database-attempt.json',
                                 'custom-app-backup'])
def test_module_dump_rejects_staged_restore_inputs(backup_services, monkeypatch, tmp_path, name):
    from czero_custom_apps import Host

    services, run = backup_services
    staged = tmp_path / name
    if name == 'custom-app-backup':
        staged.mkdir()
        staged /= 'inventory.json'
    staged.write_bytes(b'restore fixture')
    monkeypatch.setattr(Host, 'quiesce', lambda *_: pytest.fail('Custom apps quiesced with staged inputs'))

    with pytest.raises(RuntimeError, match='staging is occupied'):
        run('module-dump-state')

    assert staged.read_bytes() == b'restore fixture'
    assert not (tmp_path / BACKUP_FILES[0]).exists()
    assert not any(command[2] in {'start', 'stop'} for command in services.calls)
    assert services.dump is None


def test_module_dump_preserves_existing_backup_recovery(backup_services, tmp_path):
    services, run = backup_services
    # A legacy database backup can leave its own record without a custom-app journal.
    services.active.update(dict.fromkeys((APP, *TIMERS), 'inactive'))
    staged = {
        'backup-worker-state.json': b'{"app_active": true, "scheduler_active": true}',
        'czero.pg_dump': b'PGDMP prior backup',
        'backup-metadata.json': b'{"format": 1, "app_active": true, "app_enabled": true}',
    }
    for name, content in staged.items():
        (tmp_path / name).write_bytes(content)
    prior = services.active.copy()

    with pytest.raises((RuntimeError, subprocess.SubprocessError)):
        run('module-dump-state')

    assert all((tmp_path / name).is_file() for name in staged), 'failed invocation consumed recovery evidence'
    assert {name: (tmp_path / name).read_bytes() for name in staged} == staged
    assert services.active == prior
    assert not any(command[2] in {'start', 'stop'} for command in services.calls)
    assert services.dump is None


@pytest.mark.parametrize('script', ['module-cleanup-state', 'czero-cleanup-database'])
@pytest.mark.parametrize('pending', ['custom-app-recovery.json', 'restore-previous-host'])
def test_cleanup_preserves_unrelated_recovery(backup_services, tmp_path, script, pending):
    services, run = backup_services
    files = {
        pending: b'{"kind": "update", "running": []}' if pending.startswith('custom') else b'old.test',
        BACKUP_FILES[0]: b'{"app_active": true, "scheduler_active": true}',
        'czero.pg_dump': b'PGDMP fixture',
    }
    for name, content in files.items():
        (tmp_path / name).write_bytes(content)

    with pytest.raises(RuntimeError, match='another operation|restore state'):
        run(script)

    assert {name: (tmp_path / name).read_bytes() for name in files} == files
    assert not services.calls


def test_module_hooks_hold_the_lock_during_export_failure_recovery(backup_services, monkeypatch, tmp_path):
    from czero_custom_apps import Host

    services, run = backup_services
    resume = Host.resume
    recovered = []

    def require_lock(host):
        with pytest.raises(BlockingIOError), Host(host.state).locked(recovery=True):
            pytest.fail('Backup hook released maintenance lock')

    def fail_export(host):
        require_lock(host)
        raise OSError('synthetic export failure')

    def resume_locked(host, **options):
        require_lock(host)
        resume(host, **options)
        recovered.append(True)

    monkeypatch.setattr(Host, 'resume', resume_locked)
    with monkeypatch.context() as patch:
        patch.setattr(Host, 'export', fail_export)
        with pytest.raises(OSError, match='synthetic export failure'):
            run('module-dump-state')
    assert services.active[APP] == 'active'
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)

    run('module-dump-state')
    run('module-cleanup-state')
    assert recovered == [True, True]
    assert not (tmp_path / 'custom-app-recovery.json').exists()


def test_app_stop_preserves_a_conflicting_worker_start(backup_services, monkeypatch, tmp_path):
    services, run = backup_services
    worker, timer = WRITERS[0], TIMERS[0]
    services.active[timer] = 'inactive'
    original_run = services.run

    def race_with_app_stop(command, **kwargs):
        if command[2] == 'stop' and APP in command:
            services.queue(worker, 'waiting')
            services.queue(timer, 'waiting')
            if '--job-mode=fail' in command:
                raise subprocess.CalledProcessError(1, command)
        return original_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', race_with_app_stop)
    with pytest.raises(subprocess.CalledProcessError):
        run('czero-dump-database')

    assert services.jobs == {worker: 'waiting', timer: 'waiting'}
    assert services.dump is None and services.active[APP] == 'active'
    assert not (tmp_path / BACKUP_FILES[0]).exists()


def test_final_check_rejects_a_new_failed_worker_result(backup_services, monkeypatch):
    services, run = backup_services
    original_stop = services.stop

    def stop(units):
        original_stop(units)
        if APP in units:
            services.result[WRITERS[0]] = 'signal'

    monkeypatch.setattr(services, 'stop', stop)
    with pytest.raises(RuntimeError, match='failed after draining'):
        run('czero-dump-database')

    assert services.dump is None and services.active[APP] == 'active'
    assert services.result[WRITERS[0]] == 'signal'


@pytest.mark.parametrize('initial_result,later_result', [
    pytest.param('success', 'signal', id='new-failure'),
    pytest.param('unrecognized-result', 'unrecognized-result', id='unknown-result'),
    pytest.param('exit-code', 'exit-code', id='unchanged-historical-failure'),
])
def test_module_dump_checks_worker_result_across_drain_polls(
    backup_services, monkeypatch, initial_result, later_result,
):
    services, run = backup_services
    busy, other = WRITERS
    services.queue(busy, 'running', finishes=True)
    services.result[other] = initial_result
    sleep = services.sleep

    def advance(seconds):
        sleep(seconds)
        if initial_result != later_result:
            # A separate start failed and was stopped between polls, retaining its result.
            services.result[other] = later_result

    monkeypatch.setattr(services, 'sleep', advance)
    if later_result == 'exit-code':
        run('module-dump-state')
        assert services.dump is not None
        run('module-cleanup-state')
    else:
        with pytest.raises((RuntimeError, subprocess.SubprocessError)):
            run('module-dump-state')
        assert services.dump is None
    assert services.active[APP] == 'active'
    assert all(services.active[timer] == 'active' for timer in TIMERS)


def test_drain_deadline_includes_state_query_time(backup_services, monkeypatch):
    services, run = backup_services
    services.queue(WRITERS[0], 'running')
    original_run = services.run
    query_timeouts = []

    def slow_queries(command, **kwargs):
        if command[2] == 'show':
            timeout = kwargs['timeout']
            query_timeouts.append(timeout)
            services.now += min(2, timeout)
        return original_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', slow_queries)
    with pytest.raises(TimeoutError):
        run('czero-dump-database')

    assert services.dump is None and services.active[APP] == 'active'
    assert 0 < min(query_timeouts) < max(query_timeouts) <= 3
    assert services.now < 150


def test_cleanup_retries_after_timer_recovery_error(backup_services, monkeypatch, tmp_path):
    services, run = backup_services
    services.active[WRITERS[0]] = 'failed'
    original_run = services.run


    def fail_resume(command, **kwargs):
        if is_unit_operation(command, 'start', TIMERS[0]):
            raise subprocess.CalledProcessError(1, command)
        return original_run(command, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'run', fail_resume)
        with pytest.raises(subprocess.CalledProcessError):
            run('module-dump-state')

    assert services.active[APP] == 'active'
    assert (tmp_path / BACKUP_FILES[0]).exists()
    run('module-cleanup-state')
    assert services.active[WRITERS[0]] == 'failed'
    assert services.active[TIMERS[0]] == 'active'
    assert not (tmp_path / BACKUP_FILES[0]).exists()


@pytest.mark.parametrize('start_timeout', [False, True])
def test_module_cleanup_preserves_paused_timer_after_app_stop_timeout(backup_services, monkeypatch, tmp_path, start_timeout):
    services, run = backup_services
    timer = TIMERS[1]
    services.active[timer] = 'inactive'
    original_run = services.run

    def time_out_app_stop(command, **kwargs):
        if is_unit_operation(command, 'stop', APP):
            timeout = kwargs['timeout']
            services.now += timeout
            # Only the systemctl client times out. The submitted job remains
            # pending in systemd and conflicts with immediate recovery.
            services.active[APP] = 'deactivating'
            services.jobs[APP] = 'stop'
            raise subprocess.TimeoutExpired(command, timeout)
        return original_run(command, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'run', time_out_app_stop)
        with pytest.raises((subprocess.SubprocessError, TimeoutError, RuntimeError)):
            run('module-dump-state')
    assert services.dump is None
    assert services.jobs[APP] == 'stop'
    assert 'pause_on_resume' not in json.loads((tmp_path / BACKUP_FILES[0]).read_text())
    services.stop([APP])  # The outstanding job completes before retry.

    if start_timeout:
        def time_out_app_start(command, **kwargs):
            result = original_run(command, **kwargs)
            if is_unit_operation(command, 'start', APP):
                services.jobs[APP] = 'running'
                raise subprocess.TimeoutExpired(command, kwargs['timeout'])
            return result

        with monkeypatch.context() as patch:
            patch.setattr(services, 'run', time_out_app_start)
            with pytest.raises(subprocess.TimeoutExpired):
                run('module-cleanup-state')
        assert services.active[timer] == 'active'
        with pytest.raises(RuntimeError, match='still transitioning'):
            run('module-cleanup-state')
        assert (tmp_path / BACKUP_FILES[0]).exists()
        del services.jobs[APP]

    run('module-cleanup-state')

    assert services.active[APP] == 'active'
    assert services.active[TIMERS[0]] == 'active'
    assert timer in services.enabled
    assert services.active[timer] == 'inactive'


@pytest.mark.parametrize('queued', [False, True], ids=['timer-active', 'timer-queued'])
def test_backup_recovery_restores_paused_timer_after_manager_restart(backup_services, monkeypatch, tmp_path, queued):
    services, run = backup_services
    timer = TIMERS[1]
    services.active[timer] = 'inactive'
    prior_active, prior_enabled = services.active.copy(), services.enabled.copy()
    attempt = tmp_path / 'attempt'
    attempt.mkdir()
    monkeypatch.setenv('AGENT_STATE_DIR', str(attempt))
    abandoned = tmp_path / 'abandoned'
    systemctl = services.systemctl
    boot_id = '00000000-0000-4000-8000-000000000001'
    read_text = Path.read_text

    def read_at_boot(path, *args, **kwargs):
        if path == Path('/proc/sys/kernel/random/boot_id'):
            return boot_id + '\n'
        return read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, 'read_text', read_at_boot)

    def snapshot_after_app_stop(operation, units, properties, options):
        result = systemctl(operation, units, properties, options)
        if operation == 'stop' and APP in units:
            assert result[0] == 0 and services.active[APP] == 'inactive'
            shutil.copytree(attempt, abandoned)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(services, 'systemctl', snapshot_after_app_stop)
        run('czero-dump-database')

    marker = abandoned / BACKUP_FILES[0]
    assert marker.is_file()
    assert not any((abandoned / name).exists() for name in BACKUP_FILES[1:])
    monkeypatch.setenv('AGENT_STATE_DIR', str(abandoned))
    boot_id = '00000000-0000-4000-8000-000000000002'
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    services.jobs.clear()
    services.now = 0
    if queued:
        services.deferred_timer_starts.add(timer)
    # default.target starts the enabled app, which Wants both enabled timers.
    assert APP in services.enabled and timer in services.enabled
    assert systemctl('start', [APP], (), set())[0] == 0
    assert services.active[APP] == 'active'
    assert services.active[timer] == ('inactive' if queued else 'active')
    assert services.jobs.get(timer) == ('waiting' if queued else None)

    try:
        run('czero-cleanup-database')
    except (RuntimeError, TimeoutError, subprocess.SubprocessError):
        if not queued:
            raise
        assert marker.is_file(), 'Recovery lost the pause needed for retry'
        if services.jobs.get(timer) == 'waiting':
            del services.jobs[timer]
            services.active[timer] = 'active'
        run('czero-cleanup-database')
    else:
        assert timer not in services.jobs, 'Recovery reported success with a dependent timer start still queued'

    assert services.active[timer] == 'inactive', 'Recovery left the previously paused extraction timer running'
    assert services.active == prior_active
    assert services.enabled == prior_enabled
    assert not services.jobs and not marker.exists()


@pytest.mark.parametrize('restart', [
    'reboot', 'reboot-app-started', 'same-boot-timer-started', 'same-boot-manager-replaced',
])
def test_automatic_backup_recovery_for_disabled_app_during_drain(
    backup_services, monkeypatch, tmp_path, restart,
):
    services, run = backup_services
    scheduler, extraction = TIMERS
    services.enabled.remove(APP)
    services.active[extraction] = 'inactive'
    prior_active, prior_enabled = services.active.copy(), services.enabled.copy()
    services.queue(WRITERS[0], 'running', finishes=True)
    attempt = tmp_path / 'attempt'
    attempt.mkdir()
    abandoned = tmp_path / 'abandoned'
    monkeypatch.setenv('AGENT_STATE_DIR', str(attempt))

    boot_id = '00000000-0000-4000-8000-000000000001'
    owner = os.getppid()
    owner_start = 1
    read_text = Path.read_text

    def read_process_identity(path, *args, **kwargs):
        if path == Path('/proc/sys/kernel/random/boot_id'):
            return boot_id + '\n'
        if path == Path(f'/proc/{owner}/stat'):
            return f'{owner} (synthetic-owner) S ' + '0 ' * 18 + str(owner_start)
        return read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, 'read_text', read_process_identity)
    sleep = services.sleep

    def snapshot_during_drain(seconds):
        if not abandoned.exists():
            assert services.active[WRITERS[0]] == 'activating'
            assert services.active[APP] == 'active'
            assert all(services.active[timer] == 'inactive' for timer in TIMERS)
            shutil.copytree(attempt, abandoned)
        sleep(seconds)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'sleep', snapshot_during_drain)
        run('module-dump-state')

    marker = abandoned / BACKUP_FILES[0]
    journal = abandoned / 'custom-app-recovery.json'
    assert json.loads(marker.read_text())['phase'] == 'timers'
    assert journal.is_file()
    assert not any((abandoned / name).exists() for name in BACKUP_FILES[1:])
    monkeypatch.setenv('AGENT_STATE_DIR', str(abandoned))

    services.jobs.clear()
    services.now = 0
    if restart == 'same-boot-timer-started':
        # A new owner PID incarnation on the same boot, with the C0 app still running.
        owner_start += 1
        services.active = {**prior_active, scheduler: 'inactive'}
        assert services.systemctl('start', [extraction], (), set())[0] == 0
        prior_active[extraction] = 'active'
    else:
        if restart == 'same-boot-manager-replaced':
            # The backup owner is gone, but replacing the user manager leaves the boot ID intact.
            owner_start += 1
        else:
            boot_id = '00000000-0000-4000-8000-000000000002'
        services.active.update(dict.fromkeys(services.active, 'inactive'))
        assert APP not in services.enabled
        if restart == 'reboot-app-started':
            assert services.systemctl('start', [APP], (), set())[0] == 0
    app_already_active = services.active[APP] == 'active'
    services.calls.clear()
    service_run = services.run

    def run_recovery_command(command, **kwargs):
        if command == ['czero-cleanup-database']:
            # Run the real child entry point with the same synthetic subprocess boundary.
            try:
                run('czero-cleanup-database')
            except (RuntimeError, subprocess.SubprocessError):
                return subprocess.CompletedProcess(command, 1)
            return subprocess.CompletedProcess(command, 0)
        return service_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', run_recovery_command)
    monkeypatch.setattr(sys, 'argv', [str(BIN / 'czero-custom-app'), 'recover', '--automatic'])
    run('czero-custom-app')

    assert services.called('start', APP) == (not app_already_active)
    assert not services.called('stop', APP)
    assert services.active == prior_active
    assert services.enabled == prior_enabled
    assert not services.jobs and not marker.exists() and not journal.exists()


@pytest.mark.parametrize('entrypoint', ['cleanup', 'recover'])
@pytest.mark.parametrize('paused', [(), (TIMERS[1],), TIMERS], ids=['both-active', 'one-paused', 'both-paused'])
def test_standalone_backup_recovers_after_same_boot_manager_replacement(
    backup_services, monkeypatch, tmp_path, entrypoint, paused,
):
    services, run = backup_services
    services.enabled.remove(APP)
    for timer in paused:
        services.active[timer] = 'inactive'
    prior_active, prior_enabled = services.active.copy(), services.enabled.copy()
    services.queue(WRITERS[0], 'running', finishes=True)
    attempt = tmp_path / 'attempt'
    attempt.mkdir()
    abandoned = tmp_path / 'abandoned'
    monkeypatch.setenv('AGENT_STATE_DIR', str(attempt))
    sleep = services.sleep
    read_text = Path.read_text

    def read_at_same_boot(path, *args, **kwargs):
        if path == Path('/proc/sys/kernel/random/boot_id'):
            return '00000000-0000-4000-8000-000000000001\n'
        return read_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, 'read_text', read_at_same_boot)

    def snapshot_during_drain(seconds):
        if not abandoned.exists():
            assert services.active[WRITERS[0]] == 'activating'
            assert services.active[APP] == 'active'
            assert all(services.active[timer] == 'inactive' for timer in TIMERS)
            shutil.copytree(attempt, abandoned)
        sleep(seconds)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'sleep', snapshot_during_drain)
        run('czero-dump-database')
    run('czero-cleanup-database')
    assert services.active == prior_active and services.enabled == prior_enabled
    assert not any((attempt / name).exists() for name in BACKUP_FILES)

    marker = abandoned / BACKUP_FILES[0]
    assert json.loads(marker.read_text())['phase'] == 'timers'
    assert not (abandoned / 'custom-app-recovery.json').exists()
    assert not any((abandoned / name).exists() for name in BACKUP_FILES[1:])
    monkeypatch.setenv('AGENT_STATE_DIR', str(abandoned))
    # Replace the manager without changing the boot ID. The disabled app is
    # absent until explicitly started, even though its timers remain enabled.
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    services.calls.clear()
    monkeypatch.setattr(sys, 'argv', [str(BIN / 'czero-custom-app'), 'recover', '--automatic'])
    run('czero-custom-app')
    assert marker.is_file() and not services.calls

    if entrypoint == 'cleanup':
        run('czero-cleanup-database')
    else:
        monkeypatch.setattr(sys, 'argv', [str(BIN / 'czero-custom-app'), 'recover'])
        run('czero-custom-app')

    assert services.called('start', APP)
    assert services.active == prior_active and services.enabled == prior_enabled
    assert not services.jobs and not marker.exists()


def test_failed_standalone_dump_keeps_recovery_when_app_disappears(backup_services, monkeypatch, tmp_path):
    services, run = backup_services
    services.enabled.remove(APP)
    services.active.update(dict.fromkeys(TIMERS, 'inactive'))
    services.queue(WRITERS[0], 'running')
    sleep = services.sleep

    def lose_app_during_drain(seconds):
        services.active.update(dict.fromkeys((APP, DB, POD), 'inactive'))
        services.active[WRITERS[0]], services.result[WRITERS[0]] = 'failed', 'exit-code'
        del services.jobs[WRITERS[0]]
        sleep(seconds)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'sleep', lose_app_during_drain)
        with pytest.raises(RuntimeError) as failure:
            run('czero-dump-database')

    dump_error = failure.value.__context__ or failure.value
    assert str(dump_error) == f'{WRITERS[0]} failed during backup preparation'
    marker = tmp_path / BACKUP_FILES[0]
    assert services.dump is None and not services.called('start', APP)
    assert json.loads(marker.read_text())['phase'] == 'timers'
    run('czero-cleanup-database')
    assert services.active[APP] == 'active' and APP not in services.enabled
    assert all(services.active[timer] == 'inactive' for timer in TIMERS)
    assert services.active[WRITERS[0]] == 'failed' and services.result[WRITERS[0]] == 'exit-code'
    assert not marker.exists()


@pytest.mark.parametrize('before_app_start', [True, False])
def test_cleanup_preserves_independently_queued_timer_start(backup_services, monkeypatch, tmp_path, before_app_start):
    services, run = backup_services
    timer = TIMERS[0]
    services.active[timer] = 'inactive'
    run('module-dump-state')
    systemctl = services.systemctl

    def queue_during_pause(operation, units, properties, options):
        if operation == 'stop' and timer in units:
            services.queue(timer, 'waiting')
        return systemctl(operation, units, properties, options)

    if before_app_start:
        services.queue(timer, 'waiting')
    else:
        monkeypatch.setattr(services, 'systemctl', queue_during_pause)

    run('module-cleanup-state')
    assert services.jobs[timer] == 'waiting'
    assert services.active[APP] == 'active'
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.fixture
def hosted_backup(backup_services, monkeypatch, tmp_path):
    import czero_custom_apps as hosting

    services, _ = backup_services
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setattr(hosting, 'process_identity', lambda pid: 'backup-owner')
    host = hosting.Host()
    return host, *add_hosted_backup_app(host, services, monkeypatch, 'example', 22223)


def add_hosted_backup_app(host, services, monkeypatch, app, port):
    import czero_custom_apps as hosting

    hosted = host.unit(app)
    generation = 'b' * 32
    record = {'id': app, 'generation': generation, 'status': 'running', 'port': port, 'enabled': True}
    host.write(record)
    manifest = json.loads((ROOT / 'examples/custom-app/manifest.json').read_text())
    hosting.save(host.root / app / generation / 'manifest.json', {**manifest, 'id': app})
    host.generate(record)
    unit = (host.units / hosted).read_text().splitlines()
    assert f'After={APP}' in unit and f'Wants={APP}' in unit
    services.hosted_wants[hosted] = APP
    services.active[hosted] = 'active'
    services.result[hosted] = 'success'
    services.enabled.add(hosted)
    service_run = services.run

    def export_volume(command, **kwargs):
        if command == ['podman', 'volume', 'export', host.name(app) + '-data']:
            kwargs['stdout'].write(b'synthetic archive')
            return subprocess.CompletedProcess(command, 0)
        return service_run(command, **kwargs)

    monkeypatch.setattr(services, 'run', export_volume)
    return hosted, record


@pytest.mark.parametrize(('intent', 'state', 'job', 'resumes'), [
    ('stopping', 'deactivating', 'stop', None),
    ('stopping', 'inactive', None, None),
    ('stopping', 'active', None, None),
    ('stopped', 'active', None, None),
    ('restored_stopped', 'inactive', 'waiting', None),
    ('running', 'active', 'queued-stop', None),
    ('running', 'deactivating', 'stop', None),
    ('running', 'deactivating', None, None),
    ('running', 'inactive', 'unconfirmed', None),
    ('stopped', 'inactive', None, False),
    ('running', 'inactive', None, False),
    ('running', 'active', None, True),
    ('running', 'inactive', 'waiting', True),
    ('running', 'activating', 'restart', True),
    ('running', 'active', 'reload', True),
])
def test_hosted_backup_distinguishes_stop_intent_and_jobs(
    backup_services, hosted_backup, monkeypatch, tmp_path, intent, state, job, resumes,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, record = hosted_backup
    record.update(status=intent, enabled=intent == 'running')
    host.write(record)
    if not record['enabled']:
        services.enabled.remove(hosted)
    services.active[hosted] = state
    if job:
        services.jobs[hosted] = job
    if job == 'unconfirmed':
        systemctl = services.systemctl

        def missing_job(operation, units, properties, options):
            if operation == 'list-jobs':
                return 0, ''
            return systemctl(operation, units, properties, options)

        monkeypatch.setattr(services, 'systemctl', missing_job)
    monkeypatch.setattr(hosting.Host, 'ready', lambda *_args, **_kwargs: True)
    prior = services.active.copy(), services.jobs.copy(), services.enabled.copy()

    if resumes is None:
        with pytest.raises(RuntimeError, match='Cannot save activation state'):
            run('module-dump-state')
        assert services.dump is None
        assert not any(command[2] in {'start', 'stop'} for command in services.calls)
        assert (services.active, services.jobs, services.enabled) == prior
    else:
        run('module-dump-state')
        assert hosting.read_json(host.recovery)['running'] == (['example'] if resumes else [])
        run('module-cleanup-state')
        assert services.dump is not None
        assert services.called('start', hosted) == resumes
        assert services.active[hosted] == ('active' if resumes else 'inactive')
        assert services.enabled == prior[2]
    assert host.record('example') == record
    assert not host.recovery.exists() and not host.exports.exists()
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('scenario', [
    'failed-stop', 'unconfirmed-job', 'restart-before-dump', 'job-before-export', 'idle',
])
def test_hosted_backup_requires_stopped_services_to_be_idle(
    backup_services, hosted_backup, monkeypatch, tmp_path, scenario,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, first, _ = hosted_backup
    second, _ = add_hosted_backup_app(host, services, monkeypatch, 'second', 22224)
    earlier_failure, _ = add_hosted_backup_app(host, services, monkeypatch, 'earlier-failure', 22225)
    services.active[earlier_failure] = 'failed'
    services.result[earlier_failure] = 'exit-code'
    services.active[TIMERS[1]] = 'inactive'
    prior = services.active.copy(), services.enabled.copy()
    marker = tmp_path / BACKUP_FILES[0]
    successful_stops = []
    exports = []
    service_run = services.run

    def observe_command(command, **kwargs):
        result = service_run(command, **kwargs)
        if is_unit_operation(command, 'stop', second):
            assert marker.is_file() and host.recovery.is_file()
            successful_stops.append(result.returncode)
            if scenario == 'failed-stop':
                services.active[second], services.result[second] = 'failed', 'exit-code'
            elif scenario == 'unconfirmed-job':
                services.queue(second, 'unconfirmed')
        if scenario == 'restart-before-dump' and is_unit_operation(command, 'stop', APP):
            services.active[second] = 'active'
        if scenario == 'job-before-export' and command[:4] == ['podman', 'exec', 'czero-postgres', 'pg_dump']:
            services.queue(second, 'waiting')
        if command[:3] == ['podman', 'volume', 'export']:
            exports.append(command[-1])
        return result

    monkeypatch.setattr(services, 'run', observe_command)
    monkeypatch.setattr(hosting.Host, 'ready', lambda *_args, **_kwargs: True)

    if scenario == 'idle':
        run('module-dump-state')
        assert services.active[first] == services.active[second] == 'inactive'
        assert services.dump is not None and len(exports) == 3
    else:
        with pytest.raises(RuntimeError):
            run('module-dump-state')
        assert not exports and not host.exports.exists()
        assert (services.dump is not None) == (scenario == 'job-before-export')
        assert not services.called('start', first) and not services.called('start', second)
    assert successful_stops == [0] and services.called('stop', first)
    assert hosting.read_json(host.recovery)['running'] == ['example', 'second']
    assert hosting.read_json(marker)['hosted_pending'] is True
    assert not services.called('stop', earlier_failure)

    if scenario != 'idle':
        services.jobs.pop(second, None)
        monkeypatch.setattr(hosting, 'process_identity', lambda pid: None)
        monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
        run('czero-custom-app')
    else:
        run('module-cleanup-state')

    assert (services.active, services.enabled) == prior and not services.jobs
    assert not services.called('start', earlier_failure) and services.result[earlier_failure] == 'exit-code'
    assert not host.recovery.exists() and not host.exports.exists()
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('scenario', [
    'paused', 'independent-active', 'independent-queued', 'start-timeout',
    'lost-start-reply', 'manager-replaced', 'manager-replaced-during-start',
])
def test_hosted_backup_reconciles_each_start_before_readiness(
    backup_services, hosted_backup, monkeypatch, tmp_path, scenario,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, first, _ = hosted_backup
    second, _ = add_hosted_backup_app(host, services, monkeypatch, 'second', 22224)
    timer = TIMERS[1]
    services.active[timer] = 'inactive'
    assert 'OnActiveSec=1min' in (ROOT / 'imageroot/systemd/user' / timer).read_text()
    run('module-dump-state')
    services.calls.clear()
    owner = hosting.read_json(host.recovery)
    marker = tmp_path / BACKUP_FILES[0]
    independent = scenario in {'independent-active', 'independent-queued'}
    systemctl = services.systemctl
    ready = []
    wakes = []
    starts = []
    attempt = 1
    activated_at = None
    injected = False

    def replace_manager():
        services.stop([APP, first, second])
        assert systemctl('start', [APP], (), set())[0] == 0

    def track_activation(operation, units, properties, options):
        nonlocal activated_at
        was_active = services.active[timer] == 'active'
        if operation == 'start' and first in units and scenario == 'manager-replaced-during-start' and attempt == 1:
            replace_manager()
        result = systemctl(operation, units, properties, options)
        if result[0] == 0 and operation == 'start':
            for hosted in (first, second):
                if hosted in units:
                    starts.append(hosted)
        if services.active[timer] != 'active':
            activated_at = None
        elif not was_active:
            activated_at = services.now
        return result

    service_run = services.run

    def run_command(command, **kwargs):
        nonlocal injected
        if (attempt == 1 and scenario == 'lost-start-reply' and starts
                and is_unit_operation(command, 'show', APP)):
            raise OSError('synthetic manager connection loss after start')
        result = service_run(command, **kwargs)
        if attempt == 1 and scenario in {'start-timeout', 'lost-start-reply'} and is_unit_operation(command, 'start', first):
            raise subprocess.TimeoutExpired(command, kwargs['timeout'])
        if (independent and not injected and is_unit_operation(command, 'show', timer)
                and services.called('stop', timer)):
            # Inject after the settled state in the C0 restart check was sampled.
            injected = True
            if scenario == 'independent-queued':
                services.queue(timer, 'waiting')
            else:
                services.active[timer] = 'active'
        return result

    def check_readiness(self, record, seconds=60, *, reconcile=None):
        if seconds:
            ready.append((record['id'], services.active[timer], services.jobs.get(timer)))
            services.sleep(40)
            if activated_at is not None and services.now >= activated_at + 60:
                wakes.append(record['id'])
            if scenario == 'manager-replaced' and record['id'] == 'example' and attempt == 1:
                replace_manager()
                return True  # The response was sampled just before replacement.
        return services.active[host.unit(record['id'])] == 'active'

    monkeypatch.setattr(services, 'systemctl', track_activation)
    monkeypatch.setattr(services, 'run', run_command)
    monkeypatch.setattr(hosting.Host, 'ready', check_readiness)
    if scenario == 'lost-start-reply':
        with pytest.raises(OSError, match='synthetic manager connection loss'):
            run('module-cleanup-state')
        assert hosting.read_json(marker)['resume_timers'] == [timer]
        assert services.active[timer] == 'active'
    elif scenario == 'start-timeout':
        with pytest.raises(subprocess.TimeoutExpired):
            run('module-cleanup-state')
        assert services.active[timer] == 'inactive'
    elif scenario == 'manager-replaced':
        with pytest.raises((RuntimeError, hosting.HostingError)):
            run('module-cleanup-state')
        assert starts == [first], 'started another app after losing the earlier recovery invocation'
        assert services.active[timer] == 'inactive'
    if scenario in {'start-timeout', 'lost-start-reply', 'manager-replaced'}:
        assert marker.is_file() and host.exports.is_dir()
        journal = hosting.read_json(host.recovery)
        assert journal == {**owner, 'resuming': True}
        monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
        calls = len(services.calls)
        run('czero-custom-app')
        assert len(services.calls) == calls and marker.is_file()
        monkeypatch.setattr(hosting, 'process_identity', lambda pid: 'replacement-owner')
        attempt = 2
        run('czero-custom-app')
    else:
        run('module-cleanup-state')

    assert [app for app, *_ in ready[-2:]] == ['example', 'second']
    if not independent:
        assert services.active[timer] == 'inactive' and not wakes
        assert all(state == 'inactive' and job is None for _, state, job in ready)
    else:
        expected = ('active', None) if scenario == 'independent-active' else ('inactive', 'waiting')
        assert all((state, job) == expected for _, state, job in ready)
        assert (services.active[timer], services.jobs.get(timer)) == expected
    assert services.active[first] == services.active[second] == 'active'
    assert timer in services.enabled
    assert not marker.exists() and not host.recovery.exists() and not host.exports.exists()


@pytest.mark.parametrize('scenario', [
    'normal', 'automatic-restart', 'restart-before-timeout', 'restart-during-second-app',
    'earlier-app-unready', 'independent-active', 'independent-queued', 'independent-finishes', 'queued-restart',
    'interrupted-restart', 'interrupted-independent', 'retry-manager-change', 'manager-change-during-start',
    'restart-during-final-check',
    'restart-before-second-app', 'queued-auto-restart-during-second-app',
    'restart-pending-after-second-app', 'restart-pending-without-paused-timer',
    'queued-job-after-second-app', 'queued-auto-restart-after-second-app',
    'restart-pending-during-other-final-check', 'restart-completes-during-other-final-check',
])
def test_hosted_backup_reconciles_automatic_restarts_during_readiness(
    backup_services, hosted_backup, monkeypatch, tmp_path, scenario,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, record = hosted_backup
    units = [hosted]
    pending_after_second = scenario in {
        'restart-pending-after-second-app', 'restart-pending-without-paused-timer',
        'queued-job-after-second-app', 'queued-auto-restart-after-second-app',
    }
    during_other_final_check = scenario.endswith('-during-other-final-check')
    multiple_apps = (pending_after_second or during_other_final_check
                     or scenario in {'restart-before-second-app', 'restart-during-second-app',
                                     'queued-auto-restart-during-second-app', 'earlier-app-unready'})
    if multiple_apps:
        second, _ = add_hosted_backup_app(host, services, monkeypatch, 'second', 22224)
        units.append(second)
    unit_definition = (host.units / hosted).read_text().splitlines()
    assert {'Type=simple', 'Restart=on-failure', 'RestartSec=10'} <= set(unit_definition)
    timer = TIMERS[1]
    paused = scenario != 'restart-pending-without-paused-timer'
    if paused:
        services.active[timer] = 'inactive'
    run('module-dump-state')
    marker = tmp_path / BACKUP_FILES[0]
    archives = {path.name: path.read_bytes() for path in host.exports.iterdir()}
    services.calls.clear()
    systemctl = services.systemctl
    original_sleep = services.sleep
    due = None
    attempt = 1
    interrupted = False
    replacement = False
    ready_at = {}
    responses = dict.fromkeys(units, 0)
    starting = []
    independent = scenario in {'independent-active', 'independent-queued', 'interrupted-independent'}
    initial_restart = not multiple_apps and scenario not in {'normal', 'interrupted-independent'}
    stopped_before_readiness = []

    def fail_launcher():
        nonlocal due
        ready_at.pop(hosted, None)
        # An automatic restart delay can remain activating with no queued job.
        services.active[hosted] = 'activating'
        due = services.now + 10

    def explicitly_start(operation, targets, properties, options):
        if operation == 'start':
            for unit in targets:
                if unit in units:
                    starting.append((unit, services.active[unit], services.jobs.get(unit)))
            if scenario == 'restart-before-second-app' and second in targets:
                assert responses[hosted] == 1
                fail_launcher()
                advance(10)
        if scenario == 'manager-change-during-start' and operation == 'start' and hosted in targets:
            services.stop([APP])
        result = systemctl(operation, targets, properties, options)
        if operation != 'start' or result[0]:
            return result
        for unit in set(targets).intersection(units):
            ready_at[unit] = services.now + 2
            if attempt == 1 and unit == hosted and initial_restart:
                fail_launcher()
            elif attempt == 1 and unit != hosted:
                ready_at[unit] = services.now + 20
        return result

    def advance(seconds):
        nonlocal due
        original_sleep(seconds)
        if (multiple_apps and not pending_after_second and attempt == 1 and len(ready_at) == 2
                and not services.restarts.get(hosted) and due is None):
            fail_launcher()
        if due is None:
            return
        if services.now < due:
            if scenario == 'queued-auto-restart-during-second-app' and services.now >= due - 2:
                # The restart has been enqueued, but its dependency has yet to pull in the timer.
                services.queue(hosted, 'restart')
                services.restarts[hosted] = 1
            elif scenario == 'independent-active':
                assert systemctl('start', [timer], (), set())[0] == 0
            elif scenario == 'independent-queued' and timer not in services.jobs:
                services.queue(timer, 'waiting')
            elif scenario == 'independent-finishes':
                if services.now == 1:
                    assert systemctl('start', [timer], (), set())[0] == 0
                elif services.now == 4:
                    assert systemctl('stop', [timer], (), set())[0] == 0
            return
        due = None
        if not scenario.startswith('queued-auto-restart-'):
            services.restarts[hosted] = services.restarts.get(hosted, 0) + 1
        services.jobs.pop(hosted, None)
        if scenario == 'queued-restart' and attempt == 1:
            services.deferred_timer_starts.add(timer)
        invocation = services.app_invocation
        assert systemctl('start', [hosted], (), set())[0] == 0
        assert services.app_invocation == invocation, 'restart must use the same C0 invocation'
        if during_other_final_check and attempt == 1 and services.restarts[hosted] == 1:
            services.restarts[second] = 1
            assert systemctl('start', [second], (), set())[0] == 0
        if scenario not in {'restart-before-timeout', 'earlier-app-unready'}:
            ready_at[hosted] = services.now + 2

    @contextmanager
    def open_readiness(url, timeout):
        nonlocal interrupted, replacement, due
        unit = units[int(':22224/' in url)]
        if attempt == 1 and scenario.startswith(('interrupted-', 'retry-manager-')) and not interrupted:
            interrupted = True
            raise KeyboardInterrupt('synthetic interruption during readiness')
        if scenario == 'retry-manager-change' and attempt == 2 and not replacement:
            assert services.active[timer] == 'inactive', 'retry must reconcile the previous hosted restart first'
            replacement = True
            services.stop([APP, hosted])
            services.restarts.clear()
            assert systemctl('start', [APP], (), set())[0] == 0
            # Simulate the last successful response from the old invocation.
            yield SimpleNamespace(status=200)
            return
        if services.now < ready_at.get(unit, float('inf')) or services.active[unit] != 'active':
            raise OSError('synthetic launcher still unavailable')
        responses[unit] += 1
        stopped_before_readiness.append((services.active[timer], services.jobs.get(timer)))
        if scenario == 'restart-during-final-check' and attempt == 1 and len(stopped_before_readiness) == 2:
            # The response was sampled before the restart and received after it.
            fail_launcher()
            advance(10)
        if (pending_after_second and attempt == 1 and unit == second and responses[unit] == 1):
            assert responses[hosted] == 1
            if scenario.startswith('queued-'):
                services.queue(hosted, 'restart')
                due = services.now + 10
                if scenario == 'queued-auto-restart-after-second-app':
                    services.restarts[hosted] = 1
            else:
                fail_launcher()
        if during_other_final_check and attempt == 1 and unit == second and responses[unit] == 2:
            assert responses[hosted] == 2, 'the earlier app already passed its final readiness probe'
            fail_launcher()
            if scenario.startswith('restart-completes'):
                advance(10)
        yield SimpleNamespace(status=200)

    def assert_pending():
        assert marker.is_file() and host.recovery.is_file()
        assert {path.name: path.read_bytes() for path in host.exports.iterdir()} == archives

    def recover():
        monkeypatch.setattr(hosting, 'process_identity', lambda pid: 'replacement-owner')
        monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
        run('czero-custom-app')

    monkeypatch.setattr(services, 'systemctl', explicitly_start)
    monkeypatch.setattr(services, 'sleep', advance)
    monkeypatch.setattr(hosting.urllib.request, 'build_opener', lambda *_: SimpleNamespace(open=open_readiness))

    if scenario.startswith(('interrupted-', 'retry-manager-')):
        with pytest.raises(KeyboardInterrupt, match='synthetic interruption'):
            run('module-cleanup-state')
        assert_pending()
        assert services.active[timer] == 'inactive'
        if independent:
            assert systemctl('start', [timer], (), set())[0] == 0
        else:
            advance(10)
            assert services.active[timer] == 'active'
        attempt = 2
        if scenario == 'retry-manager-change':
            with pytest.raises(SystemExit, match='1'):
                recover()
            assert replacement and services.active[timer] == 'inactive'
            assert_pending()
            attempt = 3
        recover()
    elif scenario == 'queued-restart':
        with pytest.raises(RuntimeError, match='still transitioning'):
            run('module-cleanup-state')
        assert_pending()
        assert services.jobs.pop(timer) == 'waiting'
        services.active[timer] = 'active'
        services.deferred_timer_starts.remove(timer)
        attempt = 2
        recover()
    elif pending_after_second or during_other_final_check:
        with pytest.raises(hosting.HostingError, match='application_not_ready'):
            run('module-cleanup-state')
        assert_pending()
        assert services.active[timer] == ('inactive' if paused else 'active')
        if not scenario.startswith('restart-completes'):
            assert due is not None, 'the first app still has a restart pending'
        starting.clear()
        attempt = 2
        if scenario.startswith('queued-'):
            with pytest.raises(SystemExit, match='1'):
                recover()
            assert_pending()
            assert due is not None, 'a successful HTTP probe did not settle the queued job'
            advance(10)
        recover()
        assert not starting, 'retry resubmitted a start for an active or restarting service'
    elif scenario in {'restart-before-timeout', 'earlier-app-unready', 'restart-during-final-check'}:
        with pytest.raises(hosting.HostingError, match='application_not_ready'):
            run('module-cleanup-state')
        assert_pending()
        assert services.active[timer] == 'inactive'
        attempt = 2
        # The restarted app's readiness endpoint has recovered by the next attempt.
        ready_at[hosted] = services.now
        recover()
    else:
        run('module-cleanup-state')

    expected = ('inactive', 'waiting') if scenario == 'independent-queued' else ('active' if independent or not paused else 'inactive', None)
    assert stopped_before_readiness and all(status == expected for status in stopped_before_readiness)
    assert (services.active[timer], services.jobs.get(timer)) == expected
    assert services.active[TIMERS[0]] == 'active' and timer in services.enabled
    assert services.active[hosted] == 'active' and host.record('example') == record
    assert all(services.active[unit] == 'active' and unit not in services.jobs for unit in units)
    assert not marker.exists() and not host.recovery.exists() and not host.exports.exists()


@pytest.mark.parametrize('pending', [False, True], ids=['settled', 'pending'])
def test_hosted_backup_without_worker_marker_checks_every_resumed_unit(
    backup_services, hosted_backup, monkeypatch, pending,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, first, _ = hosted_backup
    second, _ = add_hosted_backup_app(host, services, monkeypatch, 'second', 22224)
    services.stop([first, second])
    hosting.save(host.recovery, {
        'kind': 'backup', 'owner': os.getppid(), 'identity': 'exited-owner', 'running': ['example', 'second'],
    })
    host.exports.mkdir()
    archive = host.exports / 'example.tar'
    archive.write_bytes(b'synthetic archive')

    def readiness(_host, record, **_):
        if record['id'] == 'second' and pending:
            services.active[first] = 'activating'
        return True

    monkeypatch.setattr(hosting.Host, 'ready', readiness)
    monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
    if pending:
        with pytest.raises(SystemExit, match='1'):
            run('czero-custom-app')
        assert host.recovery.is_file() and archive.read_bytes() == b'synthetic archive'
        pending = False
        assert services.systemctl('start', [first], (), set())[0] == 0
    run('czero-custom-app')
    assert services.active[first] == services.active[second] == 'active'
    assert not host.recovery.exists() and not host.exports.exists()


@pytest.mark.parametrize('stopping', [False, True])
@pytest.mark.parametrize('legacy_marker', [False, True])
def test_hosted_backup_legacy_recovery_honors_stopped_registration(
    backup_services, hosted_backup, monkeypatch, tmp_path, stopping, legacy_marker,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, first, record = hosted_backup
    second, _ = add_hosted_backup_app(host, services, monkeypatch, 'second', 22224)
    record.update(status='stopping' if stopping else 'stopped', enabled=False)
    host.write(record)
    services.enabled.remove(first)
    services.active[first] = services.active[second] = 'inactive'
    hosting.save(host.recovery, {
        'kind': 'backup', 'owner': os.getppid(), 'identity': 'exited-owner', 'running': ['example', 'second'],
    })
    if legacy_marker:
        hosting.save(tmp_path / BACKUP_FILES[0], {
            'app_active': True, 'scheduler_active': True, 'extraction_active': False,
        })
    monkeypatch.setattr(hosting.Host, 'ready', lambda _host, current, seconds=60, **_: current['id'] == 'second')
    monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])

    run('czero-custom-app')

    assert not services.called('start', first) and services.active[first] == 'inactive'
    assert services.active[second] == 'active' and host.record('example') == record
    assert not host.recovery.exists() and not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('scenario', ['ready', 'interrupted', 'stopped', 'current-marker'])
def test_hosted_backup_recovers_legacy_marker_with_inactive_czero(
    backup_services, hosted_backup, monkeypatch, tmp_path, scenario,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, record = hosted_backup
    services.stop([APP, hosted])
    marker = tmp_path / BACKUP_FILES[0]
    saved = {'app_active': False, 'scheduler_active': False, 'extraction_active': False}
    if scenario == 'current-marker':
        saved.update(phase='app', hosted_pending=True)
    if scenario == 'stopped':
        host.write({**record, 'enabled': False, 'status': 'stopped'})
    hosting.save(marker, saved)
    hosting.save(host.recovery, {
        'kind': 'backup', 'owner': os.getppid(), 'identity': 'exited-owner', 'running': ['example'],
    })
    host.exports.mkdir()
    archive = host.exports / 'example.tar'
    archive.write_bytes(b'synthetic archive')
    ready = []

    def readiness(_host, _record, **_):
        ready.append((services.active[APP], *(services.active[timer] for timer in TIMERS)))
        if scenario == 'interrupted' and len(ready) == 1:
            raise KeyboardInterrupt('synthetic interruption during readiness')
        return True

    monkeypatch.setattr(hosting.Host, 'ready', readiness)
    if scenario != 'stopped':
        for job in (None, 'waiting'):
            if job:
                services.queue(APP, job)
            with pytest.raises(RuntimeError):
                run('module-cleanup-state')
            assert marker.is_file() and host.recovery.is_file() and archive.is_file()
            assert not any(command[2] in {'start', 'stop'} for command in services.calls)
        services.jobs.pop(APP)
        # Only the operator's start is allowed to activate C0 in this recovery.
        services.systemctl('start', [APP], (), set())
        services.queue(TIMERS[0], 'waiting')
        services.stop([TIMERS[1]])

    if scenario == 'current-marker':
        with pytest.raises(RuntimeError):
            run('module-cleanup-state')
        assert marker.is_file() and host.recovery.is_file() and archive.is_file()
        assert not any(command[2] in {'start', 'stop'} for command in services.calls)
        return
    if scenario == 'interrupted':
        with pytest.raises(KeyboardInterrupt, match='synthetic interruption'):
            run('module-cleanup-state')
        assert marker.is_file() and host.recovery.is_file() and archive.is_file()
        monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
        run('czero-custom-app')
    else:
        run('module-cleanup-state')

    controls = [command[2:] for command in services.calls if command[2] in {'start', 'stop'}]
    if scenario == 'stopped':
        assert not controls and not ready and services.active[hosted] == 'inactive'
    else:
        assert [(command[0], command[-1]) for command in controls] == [('start', hosted), ('stop', TIMERS[1])]
        assert ready == [('active', 'active', 'inactive')] * (2 if scenario == 'interrupted' else 1)
        assert services.active[hosted] == 'active' and services.jobs == {TIMERS[0]: 'waiting'}
    assert not marker.exists() and not host.recovery.exists() and not host.exports.exists()


@pytest.mark.parametrize('hosted_state', ['active', 'queued', 'activating', 'stopped'])
def test_hosted_backup_with_inactive_czero(backup_services, hosted_backup, tmp_path, hosted_state):
    services, run = backup_services
    host, hosted, _ = hosted_backup
    services.stop([APP])
    assert services.active[hosted] == 'active', 'Wants does not propagate stops'
    if hosted_state in {'queued', 'stopped'}:
        services.active[hosted] = 'inactive'
    if hosted_state in {'queued', 'activating'}:
        services.queue(hosted, 'waiting' if hosted_state == 'queued' else 'running')
    prior = services.active.copy(), services.jobs.copy()
    services.calls.clear()

    if hosted_state == 'stopped':
        run('module-dump-state')
        run('module-cleanup-state')
        assert services.dump is not None
    else:
        with pytest.raises(RuntimeError, match='C0 is inactive'):
            run('module-dump-state')
        assert services.dump is None
        assert not any(command[2] in {'start', 'stop'} for command in services.calls)
    assert (services.active, services.jobs) == prior
    assert not host.recovery.exists() and not host.exports.exists()
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('replacement', ['during-capture', 'during-hosted-stop'])
def test_hosted_backup_rejects_changed_czero_capture(
    backup_services, hosted_backup, monkeypatch, tmp_path, replacement,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, _ = hosted_backup
    timer = TIMERS[1]
    services.active[timer] = 'inactive'
    prior = services.active.copy()
    systemctl = services.systemctl
    replaced = False
    expected_operation = 'show' if replacement == 'during-capture' else 'stop'

    def run_with_replacement(operation, units, properties, options):
        nonlocal replaced
        result = systemctl(operation, units, properties, options)
        if not replaced and operation == expected_operation and hosted in units:
            replaced = True
            if replacement == 'during-hosted-stop':
                assert host.recovery.is_file() and (tmp_path / BACKUP_FILES[0]).is_file()
            services.stop([APP])
            assert systemctl('start', [APP], (), set())[0] == 0
        return result

    monkeypatch.setattr(services, 'systemctl', run_with_replacement)
    monkeypatch.setattr(hosting.Host, 'ready', lambda *_args, **_kwargs: True)
    with pytest.raises(RuntimeError, match='changed during backup preparation'):
        run('module-dump-state')
    assert replaced and services.dump is None
    if replacement == 'during-capture':
        assert not any(command[2] in {'start', 'stop'} for command in services.calls)
        prior[timer] = 'active'  # The operation never owned the manager's activation.
    assert services.active == prior
    assert not host.recovery.exists()
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('scenario', [
    'success', 'failed-start', 'failed-readiness', 'independent-active', 'independent-queued',
    'journal-removed', 'manager-replaced-during-success',
    'final-probe-explicit-retry', 'final-activation-automatic-retry',
    'export-retirement-interrupted', 'exports-removed', 'worker-retirement-interrupted',
    'manager-replaced-after-readiness', 'legacy-overlapping-update', 'hosted-start-timeout',
    'hosted-dependency-queued', 'manager-replaced-before-hosted-start', 'prior-hosted-start-queued',
])
def test_hosted_backup_recovery_preserves_timer_pause(backup_services, hosted_backup, monkeypatch, tmp_path, capsys, scenario):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, record = hosted_backup
    timer = TIMERS[1]
    services.active[timer] = 'inactive'
    prior_active, prior_enabled = services.active.copy(), services.enabled.copy()

    def replace_manager():
        services.active.update(dict.fromkeys(services.active, 'inactive'))
        services.jobs.clear()
        assert services.systemctl('start', [APP], (), set())[0] == 0
        assert services.active[timer] == 'active'

    fail_start = scenario == 'failed-start'
    fail_readiness = scenario in {'failed-readiness', 'independent-active', 'independent-queued'}
    replace_on_ready = scenario in {'manager-replaced-during-success', 'export-retirement-interrupted', 'exports-removed'}
    late_failure = {'final-probe-explicit-retry': 'show', 'final-activation-automatic-retry': 'stop'}.get(scenario)
    replaced_after_readiness = scenario == 'manager-replaced-after-readiness'
    hosted_ready = False
    timeout_start = scenario == 'hosted-start-timeout'
    faults = []
    service_run = services.run

    def run_command(command, **kwargs):
        if command[0] == 'czero-cleanup-database':
            with monkeypatch.context() as patch:
                patch.setattr(sys, 'argv', command)
                run(command[0])
            return subprocess.CompletedProcess(command, 0)
        if is_unit_operation(command, 'start', hosted) and fail_start:
            return subprocess.CompletedProcess(command, 1)
        unit = APP if late_failure == 'show' else timer
        if hosted_ready and late_failure and is_unit_operation(command, late_failure, unit):
            faults.append(late_failure)
            raise subprocess.TimeoutExpired(command, kwargs['timeout'])
        result = service_run(command, **kwargs)
        if (scenario == 'manager-replaced-before-hosted-start' and not faults
                and command == ['systemctl', '--user', 'daemon-reload']):
            faults.append('manager-replaced')
            replace_manager()
        if timeout_start and is_unit_operation(command, 'start', hosted):
            raise subprocess.TimeoutExpired(command, kwargs['timeout'])
        if (replaced_after_readiness and hosted_ready and not faults
                and is_unit_operation(command, 'show', APP)):
            faults.append('manager-replaced')
            replace_manager()
        return result

    def ready(self, current, seconds=60, *, reconcile=None):
        nonlocal hosted_ready
        if seconds and (replace_on_ready or (late_failure and not hosted_ready)):
            replace_manager()
            assert services.systemctl('start', [hosted], (), set())[0] == 0
        result = not fail_readiness and services.active[hosted] == 'active'
        if seconds:
            hosted_ready = result
        return result

    def cli(*options):
        with monkeypatch.context() as patch:
            patch.setattr(sys, 'argv', ['czero-custom-app', *options])
            run('czero-custom-app')

    def recover(*options):
        cli('recover', *options)

    def assert_recovery_blocks_operations():
        capsys.readouterr()
        cli('inspect', 'example')
        assert json.loads(capsys.readouterr().out)['recovery_required'] is True
        calls = len(services.calls)
        for options in (('pin', 'example'), ('maintenance-begin',)):
            with pytest.raises(SystemExit, match='1'):
                cli(*options)
            assert capsys.readouterr().err == 'maintenance_recovery_required\n'
        with pytest.raises(SystemExit, match='1'):
            cli('maintenance-end')
        assert capsys.readouterr().err
        for update_command in ('check-updates', 'apply-updates'):
            cli(update_command)
            assert json.loads(capsys.readouterr().out) == {
                'outcome': 'deferred', 'reason': 'maintenance_recovery_required', 'applications': [],
            }
        assert len(services.calls) == calls
        assert host.record('example') == record

    monkeypatch.setattr(services, 'run', run_command)
    monkeypatch.setattr(hosting.Host, 'ready', ready)
    if scenario == 'prior-hosted-start-queued':
        services.active[hosted] = 'inactive'
        services.queue(hosted, 'waiting')
    run('module-dump-state')
    monkeypatch.setattr(hosting, 'process_identity', lambda pid: None)
    marker = tmp_path / BACKUP_FILES[0]
    if scenario in {'success', 'manager-replaced-during-success', 'prior-hosted-start-queued'}:
        run('module-cleanup-state')
    elif scenario == 'manager-replaced-before-hosted-start':
        with pytest.raises(SystemExit, match='1'):
            recover('--automatic')
        assert faults == ['manager-replaced'] and services.active[hosted] == 'inactive'
        assert host.recovery.is_file() and marker.is_file()
        recover('--automatic')
    elif scenario in {'hosted-start-timeout', 'hosted-dependency-queued'}:
        if scenario == 'hosted-dependency-queued':
            # Defer the dependent timer only once C0 is in its recovery invocation.
            def defer_after_czero_start(operation, units, properties, options):
                result = systemctl(operation, units, properties, options)
                if operation == 'start' and APP in units:
                    services.deferred_timer_starts.add(timer)
                return result

            systemctl = services.systemctl
            monkeypatch.setattr(services, 'systemctl', defer_after_czero_start)
            with pytest.raises(RuntimeError, match='still transitioning'):
                run('module-cleanup-state')
            assert services.jobs.pop(timer) == 'waiting'
            services.active[timer] = 'active'
            services.deferred_timer_starts.remove(timer)
            monkeypatch.setattr(services, 'systemctl', systemctl)
        else:
            with pytest.raises(subprocess.TimeoutExpired):
                run('module-cleanup-state')
            assert services.active[timer] == 'inactive'
            timeout_start = False
        assert host.recovery.is_file() and marker.is_file()
        recover('--automatic')
    elif late_failure or scenario == 'manager-replaced-after-readiness':
        archives = {path: path.read_bytes() for path in host.exports.iterdir()}
        if scenario == 'final-activation-automatic-retry':
            with pytest.raises(SystemExit, match='1'):
                recover('--automatic')
        else:
            with pytest.raises((RuntimeError, subprocess.TimeoutExpired, hosting.HostingError)):
                run('module-cleanup-state')
        assert hosted_ready and faults == [late_failure or 'manager-replaced']
        assert marker.is_file() and host.recovery.is_file()
        assert {path: path.read_bytes() for path in host.exports.iterdir()} == archives
        assert_recovery_blocks_operations()
        late_failure = None
        replace_manager()
        recover(*(() if scenario == 'final-probe-explicit-retry' else ('--automatic',)))
    elif scenario in {'journal-removed', 'worker-retirement-interrupted', 'export-retirement-interrupted',
                      'exports-removed', 'legacy-overlapping-update'}:
        unlink = Path.unlink

        def interrupt_retirement(path, *args, **kwargs):
            if scenario == 'worker-retirement-interrupted' and path == marker:
                raise OSError('synthetic interruption before removing the worker marker')
            if scenario == 'exports-removed' and path == host.recovery:
                assert services.active[timer] == 'inactive' and not host.exports.exists()
                raise OSError('synthetic interruption before removing the hosted journal')
            unlink(path, *args, **kwargs)
            if scenario in {'journal-removed', 'legacy-overlapping-update'} and path == host.recovery:
                raise OSError('synthetic interruption after removing the hosted journal')

        rmtree = shutil.rmtree

        def interrupt_exports(path, *args, **kwargs):
            if path == host.exports:
                assert services.active[timer] == 'inactive', 'exports retired before final activation reconciliation'
                (path / 'example.tar').unlink()
                raise OSError('synthetic interruption during export retirement')
            rmtree(path, *args, **kwargs)

        with monkeypatch.context() as patch:
            patch.setattr(Path, 'unlink', interrupt_retirement)
            if scenario == 'export-retirement-interrupted':
                patch.setattr(shutil, 'rmtree', interrupt_exports)
            with pytest.raises(OSError, match='synthetic interruption'):
                run('module-cleanup-state')
        assert services.active[hosted] == 'active'
        assert marker.is_file()
        assert host.recovery.is_file() == (scenario in {'export-retirement-interrupted', 'exports-removed'})
        if scenario == 'legacy-overlapping-update':
            # V8 could admit an update after unlinking the backup journal with the marker still present.
            hosting.save(host.recovery, {'kind': 'update', 'owner': os.getppid(), 'identity': 'old', 'running': ['example']})
            services.stop([hosted])
        assert_recovery_blocks_operations()
        replace_manager()
        if not host.recovery.exists():
            assert services.systemctl('start', [hosted], (), set())[0] == 0
        recover('--automatic')
    else:
        if scenario == 'failed-readiness':
            with pytest.raises(SystemExit, match='1'):
                recover('--automatic')
        else:
            reason = 'command_failed_systemctl' if fail_start else 'application_not_ready'
            with pytest.raises(hosting.HostingError, match=reason):
                run('module-cleanup-state')
        assert host.recovery.is_file() and host.exports.is_dir()
        assert services.active[APP] == 'active' and services.active[timer] == 'inactive'

        replace_manager()
        if scenario in {'independent-queued', 'independent-active'}:
            with pytest.raises(SystemExit, match='1'):
                recover('--automatic')
            assert services.active[APP] == 'active' and services.active[timer] == 'inactive'
        fail_start = fail_readiness = False
        if scenario == 'independent-queued':
            services.queue(timer, 'waiting')
        elif scenario == 'independent-active':
            services.systemctl('start', [timer], (), set())
            prior_active[timer] = 'active'
        if scenario == 'failed-start':
            fail_readiness = replace_on_ready = True
            with pytest.raises(SystemExit, match='1'):
                recover('--automatic')
            assert host.recovery.is_file() and host.exports.is_dir()
            fail_readiness = replace_on_ready = False
        recover(*(() if scenario == 'failed-readiness' else ('--automatic',)))

    assert services.active == prior_active
    assert services.enabled == prior_enabled
    assert services.jobs == ({timer: 'waiting'} if scenario == 'independent-queued' else {})
    assert host.record('example') == record
    assert not host.recovery.exists() and not host.exports.exists()
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('fail',[False,True])
def test_dump_failure_and_cold_database_leave_service_state_intact(backup_services, tmp_path, capsys, fail):
    services, run = backup_services
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    services.enabled.clear()
    services.fail_dump = fail
    if fail:
        with pytest.raises(subprocess.CalledProcessError):
            run('module-dump-state')
        assert not (tmp_path / 'czero.pg_dump').exists()
        assert not (tmp_path / 'backup-metadata.json').exists()
    else:
        run('module-dump-state')
        assert (tmp_path / 'czero.pg_dump').read_bytes().startswith(b'PGDMP')
        assert json.loads((tmp_path / 'backup-metadata.json').read_text()) == {
            'format': 1, 'app_active': False, 'app_enabled': False,
            'scheduler_active': False, 'extraction_active': False,
        }
    assert services.called('start', DB)
    assert services.called('stop', POD)
    assert services.active[DB] == services.active[POD] == 'inactive'
    assert not services.called('start', APP)
    assert capsys.readouterr().out == ''


@pytest.mark.parametrize('race', ['database-start', 'pod-stop'])
def test_cold_dump_preserves_late_app_and_worker_starts(backup_services, monkeypatch, tmp_path, race):
    services, run = backup_services
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    systemctl = services.systemctl

    def queue_concurrent_starts(operation, units, properties, options):
        if (race == 'database-start' and operation == 'start' and DB in units
                or race == 'pod-stop' and operation == 'stop' and POD in units):
            # The app can queue behind PostgreSQL and the one-shots behind the app.
            for unit in (APP, *WRITERS):
                services.queue(unit, 'waiting')
        return systemctl(operation, units, properties, options)

    monkeypatch.setattr(services, 'systemctl', queue_concurrent_starts)
    with pytest.raises((RuntimeError, subprocess.SubprocessError)):
        run('module-dump-state')

    if race == 'database-start':
        assert services.dump is None
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES[1:])
    assert (tmp_path / BACKUP_FILES[0]).exists()
    assert services.jobs == dict.fromkeys((APP, *WRITERS), 'waiting')
    assert services.active[DB] == services.active[POD] == 'active'

    # When the concurrent app start completes, it owns the now-running database.
    del services.jobs[APP]
    services.active[APP] = 'active'
    run('module-cleanup-state')
    assert services.jobs == dict.fromkeys(WRITERS, 'waiting')
    assert services.active[APP] == services.active[DB] == services.active[POD] == 'active'
    assert not (tmp_path / BACKUP_FILES[0]).exists()


@pytest.mark.parametrize('pod_before', ['inactive', 'active'], ids=['cold-pod', 'running-pod'])
def test_module_cleanup_recovers_abandoned_cold_start(backup_services, monkeypatch, tmp_path, pod_before):
    services, run = backup_services
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    services.active[POD] = pod_before
    original_state = services.active.copy()
    attempt = tmp_path / 'attempt'
    attempt.mkdir()
    abandoned = tmp_path / 'abandoned'
    monkeypatch.setenv('AGENT_STATE_DIR', str(attempt))
    systemctl = services.systemctl
    interrupted_state = {}

    def snapshot_after_database_start(operation, units, properties, options):
        result = systemctl(operation, units, properties, options)
        if operation == 'start' and DB in units:
            # Preserve the state visible to a new cleanup invocation if the backup
            # process disappears immediately after systemd starts the database.
            shutil.copytree(attempt, abandoned)
            interrupted_state.update(services.active)
        return result

    with monkeypatch.context() as patch:
        patch.setattr(services, 'systemctl', snapshot_after_database_start)
        run('module-dump-state')

    assert interrupted_state[DB] == interrupted_state[POD] == 'active'
    monkeypatch.setenv('AGENT_STATE_DIR', str(abandoned))
    services.active.update(interrupted_state)
    run('module-cleanup-state')

    assert services.active == original_state
    assert not any((abandoned / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('unit,pod_before', [
    pytest.param(DB, 'active', id='database-stop-fails'),
    pytest.param(POD, 'inactive', id='pod-stop-fails'),
])
def test_module_cleanup_retries_failed_cold_teardown(backup_services, monkeypatch, tmp_path, unit, pod_before):
    services, run = backup_services
    services.active.update(dict.fromkeys(services.active, 'inactive'))
    services.active[POD] = pod_before
    original_state = services.active.copy()
    systemctl = services.systemctl

    def fail_stop(operation, units, properties, options):
        if operation == 'stop' and unit in services.stop_targets(units):
            return 1, ''
        return systemctl(operation, units, properties, options)

    with monkeypatch.context() as patch:
        patch.setattr(services, 'systemctl', fail_stop)
        with pytest.raises((RuntimeError, subprocess.SubprocessError)):
            run('module-dump-state')

    assert services.active[unit] == 'active'
    recovery_saved = (tmp_path / BACKUP_FILES[0]).is_file()
    run('module-cleanup-state')

    assert services.active == original_state
    assert recovery_saved
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


@pytest.mark.parametrize('target,unit,outcome', [
    pytest.param(DB, DB, 'failed', id='database-exec-stop-fails'),
    pytest.param(POD, POD, 'failed', id='pod-exec-stop-fails'),
    pytest.param(POD, DB, 'failed', id='propagated-exec-stop-fails'),
    pytest.param(POD, DB, 'pending', id='propagated-stop-pending-then-fails'),
    pytest.param(POD, DB, 'interrupted', id='interrupted-propagated-stop-fails'),
    pytest.param(POD, DB, 'untouched', id='propagated-database-already-failed'),
    pytest.param(POD, DB, 'inactive', id='shutdown-confirmed'),
])
def test_module_cleanup_requires_confirmed_cold_teardown(
    backup_services, hosted_backup, monkeypatch, tmp_path, target, unit, outcome,
):
    import czero_custom_apps as hosting

    services, run = backup_services
    host, hosted, _ = hosted_backup
    services.stop([APP, hosted])
    if outcome == 'untouched':
        services.active[unit] = 'failed'
    marker = tmp_path / BACKUP_FILES[0]
    hosting.save(marker, {
        'app_active': True, 'phase': 'dump', 'hosted_pending': True,
        'scheduler_active': True, 'extraction_active': True, 'temporary_unit': target,
    })
    hosting.save(host.recovery, {
        'kind': 'backup', 'owner': os.getppid(), 'identity': 'exited-owner', 'running': ['example'],
    })
    host.exports.mkdir()
    archive = host.exports / 'example.tar'
    archive.write_bytes(b'synthetic archive')
    monkeypatch.setattr(hosting.Host, 'ready', lambda *_args, **_kwargs: True)
    systemctl = services.systemctl
    stops = []

    def stop_with_result(operation, units, properties, options):
        result = systemctl(operation, units, properties, options)
        if operation == 'stop' and target in units:
            assert result[0] == 0
            stops.append(target)
            if outcome in {'failed', 'interrupted'}:
                services.active[unit] = 'failed'
            elif outcome == 'pending':
                services.queue(unit, 'stop')
            if outcome == 'interrupted':
                raise KeyboardInterrupt('synthetic interruption after stop submission')
        return result

    monkeypatch.setattr(services, 'systemctl', stop_with_result)
    if outcome not in {'untouched', 'inactive'}:
        error = KeyboardInterrupt if outcome == 'interrupted' else RuntimeError
        with pytest.raises(error):
            run('module-cleanup-state')
        if outcome == 'pending':
            services.jobs.pop(unit)
            services.active[unit] = 'failed'
        with pytest.raises(RuntimeError):
            run('module-cleanup-state')
        assert marker.is_file() and host.recovery.is_file() and archive.read_bytes() == b'synthetic archive'
        assert not services.called('start', APP) and not services.called('start', hosted)
        # The operator has confirmed the failed unit really did stop.
        services.active[unit] = 'inactive'

    run('module-cleanup-state')
    assert stops == [target] and services.active[APP] == services.active[hosted] == 'active'
    assert not marker.exists() and not host.recovery.exists() and not host.exports.exists()


@pytest.mark.parametrize('fail',[False,True])
def test_backup_pauses_worker_until_cleanup_and_resumes_after_failure(backup_services, tmp_path, fail):
    services, run = backup_services
    services.fail_dump = fail
    if fail:
        with pytest.raises(subprocess.CalledProcessError):
            run('module-dump-state')
        assert services.called('start', TIMERS[0])
        assert not (tmp_path / 'backup-worker-state.json').exists()
    else:
        run('module-dump-state')
        assert not services.called('start', TIMERS[0])
        assert (tmp_path / 'backup-worker-state.json').stat().st_mode & 0o777 == 0o600
        assert services.dump == {**dict.fromkeys((*TIMERS, *WRITERS, APP), 'inactive'), DB: 'active'}
        assert not services.called('start', APP)
        run('module-cleanup-state')
        assert services.called('start', TIMERS[0])
        assert services.called('start', APP)
        assert not (tmp_path / 'backup-worker-state.json').exists()
        assert not (tmp_path / 'czero.pg_dump').exists()


@pytest.mark.parametrize('app_active,timer_active', [(True, False), (True, True), (False, False)])
@pytest.mark.parametrize('failed', [False, True])
def test_backup_quiesces_app_through_copy_and_preserves_prior_states(backup_services, app_active, timer_active, failed):
    services, run = backup_services
    services.active[APP] = 'active' if app_active else 'inactive'
    services.active[TIMERS[0]] = 'active' if timer_active else 'inactive'
    services.active[TIMERS[1]] = 'inactive'
    services.fail_dump = failed
    prior = {unit: services.active[unit] for unit in (APP, *TIMERS)}
    if failed:
        with pytest.raises(subprocess.CalledProcessError):
            run('module-dump-state')
    else:
        run('module-dump-state')
        assert not services.called('start', APP)
        assert not services.called('start', TIMERS[0])
        run('module-cleanup-state')
    assert (services.called('start', APP)) == app_active
    assert {unit: services.active[unit] for unit in prior} == prior


def test_backup_cleanup_accepts_old_timer_state(backup_services, tmp_path):
    services, run = backup_services
    services.active.update(dict.fromkeys((APP, *TIMERS), 'inactive'))
    (tmp_path / 'backup-worker-state.json').write_text(json.dumps({
        'scheduler_active': True, 'app_active': True,
    }))
    for name in BACKUP_FILES[1:]:
        (tmp_path / name).touch()
    run('czero-cleanup-database')
    assert [services.active[unit] for unit in (APP, *TIMERS)] == ['active', 'active', 'inactive']
    assert not any((tmp_path / name).exists() for name in BACKUP_FILES)


def test_backup_accepts_disabled_extraction(backup_services, monkeypatch, tmp_path):
    services, run = backup_services
    # The extraction ExecCondition skips work while its timer is still enabled.
    monkeypatch.setenv('CZERO_EXTRACTION_UNITS', '0')
    services.result[WRITERS[1]] = 'exec-condition'
    # An inactive worker can retain its last failed result.
    services.result[WRITERS[0]] = 'exit-code'
    run('czero-dump-database')
    assert services.dump[WRITERS[1]] == services.dump[TIMERS[1]] == 'inactive'
    assert (tmp_path / 'czero.pg_dump').read_bytes() == b'PGDMP fixture'
    run('czero-cleanup-database')
    assert services.result[WRITERS[0]] == 'exit-code'
    assert services.active[WRITERS[1]] == 'inactive'
    assert services.active[TIMERS[1]] == 'active'


@pytest.mark.parametrize('metadata,expected',[
    ({'format':1,'app_active':True,'app_enabled':True},'start'),
    ({'format':1,'app_active':True,'app_enabled':True,'scheduler_active':False},'stop'),
    ({'format':1,'app_active':False,'app_enabled':False,'scheduler_active':False},'stop'),
])
def test_restore_respects_timer_state_and_older_archive(monkeypatch,tmp_path,metadata,expected):
    import subprocess
    (tmp_path/'backup-metadata.json').write_text(json.dumps(metadata))
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    calls=[]
    monkeypatch.setattr(subprocess,'run',lambda command,**kw:calls.append(command))
    runpy.run_path(str(ROOT/'imageroot/actions/restore-module/80start-services'))
    assert ['systemctl','--user',expected,'czero-worker.timer'] in calls
    assert (['systemctl','--user','start','czero.service'] in calls)==metadata['app_active']


def test_non_boolean_backup_timer_state_is_rejected(restore_settings, tmp_path):
    _, _, run = restore_settings
    (tmp_path/'backup-metadata.json').write_text(json.dumps({'format':1,'app_active':True,'app_enabled':True,'scheduler_active':'true'}))
    with pytest.raises(SystemExit, match='1'):
        run('20persist-settings')


@pytest.mark.parametrize('active',[True,False])
def test_restore_preserves_extraction_timer_activation(monkeypatch,tmp_path,active):
    import subprocess
    metadata={'format':1,'app_active':True,'app_enabled':True,'scheduler_active':True,'extraction_active':active}
    (tmp_path/'backup-metadata.json').write_text(json.dumps(metadata))
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path)); calls=[]
    monkeypatch.setattr(subprocess,'run',lambda command,**kw:calls.append(command))
    runpy.run_path(str(ROOT/'imageroot/actions/restore-module/80start-services'))
    assert ['systemctl','--user','start' if active else 'stop','czero-extraction.timer'] in calls


@pytest.mark.parametrize('metadata,archive',[(None,b'PGDMP'),([],b'PGDMP'),({'format':2,'app_active':True,'app_enabled':True},b'PGDMP'),({'format':True,'app_active':True,'app_enabled':True},b'PGDMP'),({'format':1,'app_active':True,'app_enabled':True},b'not an archive')])
def test_invalid_backup_stops_before_database_restore(restore_settings, tmp_path, capsys, metadata, archive):
    _, _, run = restore_settings
    if metadata is None:
        (tmp_path/'backup-metadata.json').unlink()
    else:
        (tmp_path/'backup-metadata.json').write_text(json.dumps(metadata))
    (tmp_path/'czero.pg_dump').write_bytes(archive)
    with pytest.raises(SystemExit) as error:
        run('20persist-settings')
    assert error.value.code == 1
    assert capsys.readouterr().out == ''


def test_backup_inputs_include_logical_dump_not_live_database():
    lines=set((ROOT/'imageroot/etc/state-include.conf').read_text().splitlines())
    assert {'state/czero.pg_dump','state/passwords.env','state/backup-metadata.json','volumes/czero-sources'} <= lines
    assert 'state/pdf-unlock.key' in lines
    assert 'volumes/czero-db-data' not in lines


def test_restore_requires_saved_pdf_key_when_archive_declares_it(restore_settings, tmp_path):
    _, _, run = restore_settings
    (tmp_path/'backup-metadata.json').write_text(json.dumps(
        {'format':1,'app_active':True,'app_enabled':True,'pdf_unlock_key':True}))
    with pytest.raises(SystemExit, match='1'):
        run('20persist-settings')
    key = tmp_path/'pdf-unlock.key'
    key.touch(mode=0o600)
    key.write_bytes(b'k' * 32)
    run('20persist-settings')
    assert key.read_bytes() == b'k' * 32


def test_backup_destination_helper_sanitizes_generated_password(monkeypatch):
    from robot.libraries.BuiltIn import BuiltIn
    calls=[]
    levels=[]
    variables={}
    outputs=[('10.5.4.1',0),(json.dumps({'id':'destination-id','password':'synthetic-generated-value'}),0),('czero/space-id',0),('3',0)]
    def execute(command,**kwargs):
        calls.append(command)
        assert levels[-1] == 'NONE'
        return outputs.pop(0)
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:SimpleNamespace(execute_command=execute))
    def set_level(self,level):
        previous=levels[-1] if levels else 'INFO'
        levels.append(level)
        return previous
    monkeypatch.setattr(BuiltIn,'set_log_level',set_level)
    monkeypatch.setattr(BuiltIn,'set_global_variable',lambda self,name,value:variables.update({name:value}))
    library=runpy.run_path(str(ROOT/'tests/CzeroBackup.py'))['CzeroBackup']()
    result=library.create_disposable_backup('czero1')
    assert result == {'repository':'destination-id','backup_id':3,'path':'czero/space-id'}
    assert variables == {'${backup_repository}':'destination-id'}
    assert 'synthetic-generated-value' not in json.dumps(result)
    assert not any('synthetic-generated-value' in c for c in calls)
    assert levels == ['NONE','INFO']
    schedule_command=next(c for c in calls if 'api-cli run add-backup --data' in c)
    assert '"enabled": true' in schedule_command
    assert '2099-01-01 00:00:00' in schedule_command


def offline_database(monkeypatch, run):
    import subprocess

    def command(args, **kwargs):
        if args[:3] == ['systemctl', '--user', 'is-active'] and args[3] in {
                'czero-postgres.service', 'czero.service', 'czero-pod.service'}:
            return SimpleNamespace(returncode=3, stdout='inactive\n')
        return run(args, **kwargs)

    monkeypatch.setattr(subprocess, 'run', command)


@pytest.mark.parametrize('fail',[False,True])
def test_offline_restore_is_transactional_and_failure_has_no_receipt(monkeypatch,tmp_path,fail):
    import subprocess
    agent_fixture(monkeypatch)
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE','database-image')
    (tmp_path/'czero.pg_dump').write_bytes(b'PGDMP fixture')
    calls=[]
    def run(command,**kwargs):
        calls.append(command)
        if '--entrypoint=sh' in command: return SimpleNamespace(returncode=0, stdout=b'fresh\n')
        if '--interactive' in command:
            script=(tmp_path/'restore-database/10restore.sh').read_text()
            assert 'BEGIN;' in script and 'COMMIT;' in script and 'ON_ERROR_STOP=1' in script
            assert script.index('pg_restore') < script.index('ALTER DATABASE') < script.index('COMMIT;')
            assert '--no-owner' in script and '--no-privileges' in script
            assert '--network=none' in command
            if fail: raise subprocess.CalledProcessError(1,command)
        return SimpleNamespace(returncode=0)
    offline_database(monkeypatch, run)
    script=str(ROOT/'imageroot/actions/restore-module/40restore-database')
    if fail:
        with pytest.raises(subprocess.CalledProcessError): runpy.run_path(script)
        assert not (tmp_path/'restore-receipt.json').exists()
    else:
        runpy.run_path(script)
        assert json.loads((tmp_path/'restore-receipt.json').read_text())['format'] == 1
    assert not (tmp_path/'restore-database').exists()
    assert any('--interactive' in c for c in calls)


def test_initialized_restore_target_cannot_be_overwritten(monkeypatch,tmp_path,capsys):
    import subprocess
    agent_fixture(monkeypatch)
    calls=[]
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE','database-image')
    (tmp_path/'czero.pg_dump').write_bytes(b'PGDMP fixture')
    offline_database(monkeypatch, lambda command,**kwargs: calls.append(command) or SimpleNamespace(
        returncode=0, stdout=b'initialized\n'))
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(ROOT/'imageroot/actions/restore-module/40restore-database'))
    assert error.value.code == 1
    assert not any('--interactive' in c for c in calls)
    assert capsys.readouterr().out == ''


def test_restore_settings_keep_new_platform_port_and_identity(restore_settings):
    agent, _, run = restore_settings
    values={}
    agent.mset_env=values.update
    run('20persist-settings', CZERO_HOST='Old.Test', CZERO_MODULE_ID='czero1', TCP_PORT='11111', NODE_ID='1',
        IMAGE_URL='old-image', CZERO_LETS_ENCRYPT='false')
    assert values == {'CZERO_MODULE_ID':'czero9','CZERO_HOST':'old.test','CZERO_LETS_ENCRYPT':'false','CZERO_BASE_PATH':'',
        'CZERO_SESSION_ABSOLUTE_SECONDS':'28800','CZERO_SESSION_IDLE_SECONDS':'3600',
        'CZERO_CONNECTION_IDLE_SECONDS':'2592000',
        'CZERO_EXTRACTION_UNITS':'0','CZERO_EXTRACTION_WORKERS':'2',
        'CZERO_EXTRACTION_DOCUMENT_WORKERS':'2','CZERO_EXTRACTION_SPACE_WORKERS':'2',
        'CZERO_EXTRACTION_MAX_QUEUED_UNITS':'2000','CZERO_EXTRACTION_MAX_STAGING_BYTES':'33554432',
        'CZERO_EXTRACTION_CACHE_ENABLED':'1','CZERO_EXTRACTION_OCR_ENABLED':'0','CZERO_EXTRACTION_OCR_LANGUAGE':'eng',
        'CZERO_EXTRACTION_MEMORY':'2g','CZERO_EXTRACTION_SWAP':'4g',
        **{key:'' for key in ('CZERO_USER_DOMAIN','CZERO_IDP_UUID','CZERO_OWNER_USERNAME','CZERO_OWNER_LDAP_UUID')}}
    assert not {'TCP_PORT','NODE_ID','IMAGE_URL'} & values.keys()


def test_completed_restore_receipt_preserves_initialized_data(monkeypatch,tmp_path):
    import hashlib
    import subprocess
    agent_fixture(monkeypatch)
    calls=[]
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE','database-image')
    archive=b'PGDMP fixture'
    (tmp_path/'czero.pg_dump').write_bytes(archive)
    (tmp_path/'restore-receipt.json').write_text(json.dumps({'format':1,'dump_sha256':hashlib.sha256(archive).hexdigest()}))
    offline_database(monkeypatch, lambda command,**kwargs: calls.append(command) or SimpleNamespace(
        returncode=0, stdout=b'initialized\n'))
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(ROOT/'imageroot/actions/restore-module/40restore-database'))
    assert error.value.code == 0
    assert not any('--interactive' in c for c in calls)


def test_restore_rebuilds_receipt_after_committed_import(monkeypatch, tmp_path):
    from hashlib import sha256
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    receipt = tmp_path / 'restore-receipt.json'
    pending = tmp_path / 'restore-database-attempt.json'
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    marker = None
    imports = 0
    agent_fixture(monkeypatch)
    safe_open = sys.modules['agent'].safe_open
    fail_receipt = True

    def write(path, mode='w'):
        if Path(path) == receipt and fail_receipt:
            raise OSError('receipt interrupted')
        return safe_open(path, mode)

    def run(command, **kwargs):
        nonlocal marker, imports
        if '--entrypoint=sh' in command:
            return SimpleNamespace(returncode=0, stdout=b'initialized\n' if imports else b'fresh\n')
        if '--interactive' in command:
            imports += 1
            if pending.exists():
                attempt = json.loads(pending.read_text())
                marker = attempt['nonce'] + ':' + attempt['dump_sha256']
        if '--entrypoint=bash' in command:
            assert '--network=none' in command
            return SimpleNamespace(returncode=0, stdout=marker + '\n')
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(sys.modules['agent'], 'safe_open', write)
    offline_database(monkeypatch, run)
    script = str(ROOT / 'imageroot/actions/restore-module/40restore-database')
    with pytest.raises(OSError, match='receipt interrupted'):
        runpy.run_path(script)
    assert imports == 1 and not receipt.exists()
    fail_receipt = False
    runpy.run_path(script)
    assert imports == 1
    assert json.loads(receipt.read_text()) == {
        'format': 1, 'dump_sha256': sha256(archive).hexdigest(), 'nonce': marker.split(':')[0],
    }
    assert not pending.exists()


@pytest.mark.parametrize('mismatch', ['dump', 'marker'])
def test_restore_refuses_unproven_import_attempt(monkeypatch, tmp_path, mismatch):
    from hashlib import sha256
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    digest = sha256(archive).hexdigest()
    (tmp_path / 'restore-database-attempt.json').write_text(json.dumps({
        'nonce': 'a' * 32,
        'dump_sha256': 'b' * 64 if mismatch == 'dump' else digest,
    }))
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    commands = []

    def run(command, **kwargs):
        commands.append(command)
        if '--entrypoint=sh' in command:
            return SimpleNamespace(returncode=0, stdout=b'initialized\n')
        return SimpleNamespace(returncode=0, stdout=f'{"c" * 32}:{digest}\n')

    offline_database(monkeypatch, run)
    with pytest.raises(SystemExit, match='1'):
        runpy.run_path(str(ROOT / 'imageroot/actions/restore-module/40restore-database'))
    assert not (tmp_path / 'restore-receipt.json').exists()
    assert not any('--interactive' in command for command in commands)
    assert any('--entrypoint=bash' in command for command in commands) == (mismatch == 'marker')


def test_database_restore_lock_precedes_pod_changes(monkeypatch, tmp_path):
    import fcntl
    import subprocess

    (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')
    agent_fixture(monkeypatch)
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    monkeypatch.setattr(subprocess, 'run', lambda *a, **kw: pytest.fail('restore already locked'))
    with (tmp_path / 'restore-database.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with pytest.raises(BlockingIOError):
            runpy.run_path(str(ROOT / 'imageroot/actions/restore-module/40restore-database'))


def test_restore_pending_import_takes_precedence_over_old_matching_receipt(monkeypatch, tmp_path):
    from hashlib import sha256
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    receipt = tmp_path / 'restore-receipt.json'
    prior_receipt = {'format': 1, 'dump_sha256': sha256(archive).hexdigest()}
    receipt.write_text(json.dumps(prior_receipt))
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    initialized = False
    commands = []

    def run(command, **kwargs):
        nonlocal initialized
        commands.append(command)
        if '--entrypoint=sh' in command:
            return SimpleNamespace(returncode=0, stdout=b'initialized\n' if initialized else b'fresh\n')
        if '--interactive' in command:
            initialized = True
            raise subprocess.CalledProcessError(1, command)
        return SimpleNamespace(returncode=0, stdout='')

    offline_database(monkeypatch, run)
    script = str(ROOT / 'imageroot/actions/restore-module/40restore-database')
    with pytest.raises(subprocess.CalledProcessError):
        runpy.run_path(script)
    assert (tmp_path / 'restore-database-attempt.json').exists()
    with pytest.raises(SystemExit, match='1'):
        runpy.run_path(script)
    assert json.loads(receipt.read_text()) == prior_receipt
    assert any('--entrypoint=bash' in command for command in commands)
    assert sum('--interactive' in command for command in commands) == 1


def test_new_restore_receipt_identifies_the_completed_database(monkeypatch, tmp_path):
    from hashlib import sha256
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    digest = sha256(archive).hexdigest()
    receipt = tmp_path / 'restore-receipt.json'
    pending = tmp_path / 'restore-database-attempt.json'
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    imports = 0
    marker = ''

    def run(command, **kwargs):
        nonlocal imports, marker
        if '--entrypoint=sh' in command:
            return SimpleNamespace(returncode=0, stdout=b'initialized\n' if imports else b'fresh\n')
        if '--interactive' in command:
            imports += 1
            attempt = json.loads(pending.read_text())
            marker = attempt['nonce'] + ':' + attempt['dump_sha256'] + '\n'
        if '--entrypoint=bash' in command:
            assert '--network=none' in command
            return SimpleNamespace(returncode=0, stdout=marker)
        return SimpleNamespace(returncode=0)

    offline_database(monkeypatch, run)
    script = str(ROOT / 'imageroot/actions/restore-module/40restore-database')
    runpy.run_path(script)
    assert not pending.exists()
    completed = json.loads(receipt.read_text())
    same_volume_marker = marker
    with pytest.raises(SystemExit) as replay:
        runpy.run_path(script)
    assert replay.value.code == 0
    marker = ''    # A different, initialized volume now occupies the slot.
    with pytest.raises(SystemExit) as replaced:
        runpy.run_path(script)
    assert replaced.value.code == 1
    assert completed == {'format': 1, 'dump_sha256': digest, 'nonce': same_volume_marker.split(':')[0]}
    assert json.loads(receipt.read_text()) == completed and imports == 1


def test_restore_route_keeps_database_receipt_proof(monkeypatch, tmp_path):
    from io import StringIO

    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('MODULE_ID', 'czero9')
    monkeypatch.setenv('TCP_PORT', '22222')
    monkeypatch.setattr(sys, 'stdin', StringIO(json.dumps({'environment': {'CZERO_HOST': 'Czero.Example.Test'}})))
    receipt = tmp_path / 'restore-receipt.json'
    proof = {'format': 1, 'dump_sha256': 'a' * 64, 'nonce': 'b' * 32}
    receipt.write_text(json.dumps(proof))
    (tmp_path / 'restore-previous-host').write_text('czero.example.test')
    agent_fixture(monkeypatch)
    agent = sys.modules['agent']
    routes = []
    agent.set_route = routes.append
    agent.http_route_in_use = lambda **kwargs: False
    runpy.run_path(str(ROOT / 'imageroot/actions/restore-module/50configure-route'))
    assert json.loads(receipt.read_text()) == {**proof, 'module_id': 'czero9', 'host': 'czero.example.test'}
    assert routes[0]['instance'] == 'czero9'


def test_restore_retries_interrupted_import_only_on_owned_bootstrap(monkeypatch, tmp_path):
    from hashlib import sha256
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    digest = sha256(archive).hexdigest()
    pending = tmp_path / 'restore-database-attempt.json'
    receipt = tmp_path / 'restore-receipt.json'
    nonce = 'a' * 32
    pending.write_text(json.dumps({'nonce': nonce, 'dump_sha256': digest}))
    marker = f'pending:{nonce}:{digest}:' + 'b' * 64
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    attempts = []

    def run(command, **kwargs):
        if '--entrypoint=sh' in command:
            return SimpleNamespace(returncode=0, stdout=b'initialized\n')
        if '--entrypoint=bash' in command:
            assert '--network=none' in command
            if '--interactive' in command:
                attempts.append(kwargs['stdin'].read())
                assert 'restore_fingerprint' in command[command.index('-c') + 1]
            else:
                return SimpleNamespace(returncode=0, stdout=marker + '\n')
        return SimpleNamespace(returncode=0)

    offline_database(monkeypatch, run)
    runpy.run_path(str(ROOT / 'imageroot/actions/restore-module/40restore-database'))
    assert attempts == [archive]
    assert json.loads(receipt.read_text()) == {'format': 1, 'dump_sha256': digest, 'nonce': nonce}
    assert not pending.exists()


@pytest.mark.parametrize(('returncode', 'stdout'), [
    (125, b''),  # A surviving temporary container can hold the restore name.
    (0, b''),
    (0, b'fresh'),
    (0, b'fresh\nextra\n'),
    (1, b'fresh\n'),
])
def test_restore_requires_an_exact_successful_volume_probe(monkeypatch, tmp_path, returncode, stdout):
    import subprocess

    (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    commands = []

    def run(command, **kwargs):
        commands.append(command)
        if '--entrypoint=sh' in command:
            assert '--name=czero-restore-database' in command
            assert '--rm' in command and '--replace' not in command
            return SimpleNamespace(returncode=returncode, stdout=stdout)
        return SimpleNamespace(returncode=0)

    offline_database(monkeypatch, run)
    with pytest.raises(SystemExit) as denied:
        runpy.run_path(str(ROOT / 'imageroot/actions/restore-module/40restore-database'))
    assert denied.value.code == 1
    assert sum(command[:2] == ['podman', 'run'] for command in commands) == 1
    assert not (tmp_path / 'restore-database-attempt.json').exists()
    assert not (tmp_path / 'restore-receipt.json').exists()


@pytest.mark.parametrize('target', [
    'empty', 'initialized', 'missing', 'not-directory', 'hidden-child', 'newline-child',
    'empty-marker', 'marker-directory', 'marker-loop', 'unreadable-directory',
    'unsearchable-directory', 'unreadable-marker',
])
def test_restore_volume_probe_runs_in_a_real_shell(monkeypatch, tmp_path, target):
    from hashlib import sha256
    import os
    from shlex import quote
    import subprocess

    if target in {'unreadable-directory', 'unsearchable-directory', 'unreadable-marker'} and os.geteuid() == 0:
        pytest.skip('Permission checks need an unprivileged user')
    data = tmp_path / 'database volume'
    marker = data / 'PG_VERSION'
    if target == 'not-directory':
        data.touch()
    elif target != 'missing':
        data.mkdir()
    if target in {'initialized', 'unreadable-marker'}:
        marker.write_text('17\n')
    elif target == 'empty-marker':
        marker.touch()
    elif target == 'marker-directory':
        marker.mkdir()
    elif target == 'marker-loop':
        marker.symlink_to(marker.name)
    elif target in {'hidden-child', 'newline-child'}:
        (data / ('.leftover' if target == 'hidden-child' else '\n')).touch()

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    attempt = {'dump_sha256': sha256(archive).hexdigest(), 'nonce': 'a' * 32}
    pending = tmp_path / 'restore-database-attempt.json'
    receipt = tmp_path / 'restore-receipt.json'
    pending.write_text(json.dumps(attempt))
    receipt.write_text(json.dumps({'format': 1, **attempt, 'host': 'restore.test'}, indent=2))
    before = pending.read_bytes(), receipt.read_bytes()
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    agent_fixture(monkeypatch)
    probes = []
    operations = []
    shell_run = subprocess.run

    def run(command, **kwargs):
        if command[:2] != ['podman', 'run']:
            assert command == ['systemctl', '--user', 'stop', 'czero-pod.service']
            return SimpleNamespace(returncode=0)
        if '--entrypoint=sh' in command:
            script = command[command.index('-c') + 1]
            script = script.replace('/var/lib/postgresql/data', quote(str(data)))
            result = shell_run(['sh', '-c', script], capture_output=True, timeout=5)
            probes.append((result.returncode, result.stdout))
            return result
        if '--entrypoint=bash' in command:
            operations.append('isolated marker check')
            return SimpleNamespace(returncode=0, stdout=f"{attempt['nonce']}:{attempt['dump_sha256']}\n")
        operations.append('import')
        assert '--interactive' in command and '--env=POSTGRES_DB=czero' in command
        assert not any(arg.startswith('--entrypoint=') for arg in command)
        assert kwargs['stdin'].read() == archive
        return SimpleNamespace(returncode=0)

    offline_database(monkeypatch, run)
    permissions = {
        'unreadable-directory': (data, 0o300),
        'unsearchable-directory': (data, 0o600),
        'unreadable-marker': (marker, 0o000),
    }.get(target)
    try:
        if permissions:
            permissions[0].chmod(permissions[1])
        if target in {'empty', 'initialized'}:
            runpy.run_path(str(RESTORE / '40restore-database'))
        else:
            with pytest.raises(SystemExit) as denied:
                runpy.run_path(str(RESTORE / '40restore-database'))
            assert denied.value.code == 1
    finally:
        if permissions:
            permissions[0].chmod(0o700)

    if target == 'empty':
        assert probes == [(0, b'fresh\n')]
        assert operations == ['import'] and not pending.exists()
        completed = json.loads(receipt.read_text())
        assert completed['dump_sha256'] == attempt['dump_sha256'] and completed['nonce'] != attempt['nonce']
    elif target == 'initialized':
        assert probes == [(0, b'initialized\n')]
        assert operations == ['isolated marker check'] and not pending.exists()
        assert receipt.read_bytes() == before[1]
    else:
        assert len(probes) == 1
        assert not operations
        assert (pending.read_bytes(), receipt.read_bytes()) == before


@pytest.mark.parametrize('receipt_kind', ['same', 'legacy', 'wrong-nonce', 'wrong-digest', 'wrong-format'])
def test_restore_recovery_keeps_only_the_verified_route_receipt(monkeypatch, tmp_path, receipt_kind):
    from hashlib import sha256
    from io import StringIO
    import os
    import stat
    import subprocess

    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    digest = sha256(archive).hexdigest()
    nonce = 'a' * 32
    host = 'czero.example.test'
    module_id = 'czero9'
    completed = {'format': 1, 'dump_sha256': digest, 'nonce': nonce}
    receipt = tmp_path / 'restore-receipt.json'
    pending = tmp_path / 'restore-database-attempt.json'
    pending.write_text(json.dumps({'dump_sha256': digest, 'nonce': nonce}))
    prior = {**completed, 'module_id': module_id, 'host': host, 'extra': 'preserve with the same proof'}
    if receipt_kind == 'legacy':
        del prior['nonce']
    elif receipt_kind == 'wrong-nonce':
        prior['nonce'] = 'b' * 32
    elif receipt_kind == 'wrong-digest':
        prior['dump_sha256'] = 'c' * 64
    elif receipt_kind == 'wrong-format':
        prior['format'] = True
    receipt.write_text(json.dumps(prior, indent=2))
    prior_bytes = receipt.read_bytes()
    (tmp_path / 'restore-previous-host').write_text(host)
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    monkeypatch.setenv('MODULE_ID', module_id)
    monkeypatch.setenv('TCP_PORT', '22222')
    agent_fixture(monkeypatch)
    agent = sys.modules['agent']
    routes = []
    agent.set_route = routes.append
    agent.http_route_in_use = lambda **kwargs: True
    agent.resolve_agent_id = {'traefik@node': 'traefik1'}.__getitem__
    agent.tasks = SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': [{
        'instance': module_id, 'host': host, 'url': 'http://127.0.0.1:22222', 'path': None}]})
    offline_database(monkeypatch, lambda command, **kwargs: SimpleNamespace(
        returncode=0, stdout=b'initialized\n' if '--entrypoint=sh' in command else f'{nonce}:{digest}\n',
    ))
    syncs_with_pending = []
    fsync = os.fsync

    def record_fsync(fd):
        if stat.S_ISDIR(os.fstat(fd).st_mode):
            syncs_with_pending.append(pending.exists())
        fsync(fd)

    monkeypatch.setattr(os, 'fsync', record_fsync)
    restore = ROOT / 'imageroot/actions/restore-module'
    runpy.run_path(str(restore / '40restore-database'))
    stage40_receipt = receipt.read_bytes()
    monkeypatch.setattr(sys, 'stdin', StringIO(json.dumps({'environment': {'CZERO_HOST': host}})))
    if receipt_kind == 'same':
        runpy.run_path(str(restore / '50configure-route'))
        assert stage40_receipt == prior_bytes and json.loads(receipt.read_text()) == prior
        assert len(routes) == 1 and routes[0]['host'] == host
        assert syncs_with_pending == [False]
    else:
        with pytest.raises(SystemExit) as denied:
            runpy.run_path(str(restore / '50configure-route'))
        assert denied.value.code == 1
        assert json.loads(stage40_receipt) == completed and not routes
        assert syncs_with_pending == [True, False]
    assert not pending.exists()


@pytest.mark.parametrize('case', [
    'state-failure', 'state-timeout', 'transition', 'app-active', 'app-unknown', 'app-starting',
    'pod-active', 'pod-activating', 'pod-deactivating', 'pod-restarting', 'pod-unknown', 'pod-timeout',
    'volume-failure', 'volume-timeout', 'marker-failure', 'marker-timeout', 'wrong-marker',
    'wrong-archive', 'missing-receipt', 'malformed-receipt', 'pending', 'invalid-nonce',
    'legacy-mismatch', 'legacy-empty-marker',
    'match', 'legacy',
])
def test_running_restore_checks_target_before_stopping(monkeypatch, tmp_path, case):
    from hashlib import sha256
    import subprocess

    agent_fixture(monkeypatch)
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('CZERO_POSTGRES_IMAGE', 'database-image')
    archive = b'PGDMP fixture'
    (tmp_path / 'czero.pg_dump').write_bytes(archive)
    digest = sha256(archive).hexdigest()
    proof = {'format': 1, 'dump_sha256': digest, 'nonce': 'c' * 32, 'module_id': 'czero9', 'host': 'restore.test'}
    if case == 'wrong-archive':
        proof['dump_sha256'] = 'a' * 64
    if case.startswith('legacy'):
        del proof['nonce']
    if case == 'invalid-nonce':
        proof['nonce'] = 'short'
    if case != 'missing-receipt':
        (tmp_path / 'restore-receipt.json').write_text('{' if case == 'malformed-receipt' else json.dumps(proof))
    if case == 'pending':
        (tmp_path / 'restore-database-attempt.json').write_text(json.dumps(proof))
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    services = {'czero-pod.service': 'active', 'czero.service': 'active', 'czero-postgres.service': 'active'}
    if case.startswith('app-'):
        services['czero-postgres.service'] = 'failed'
    if case == 'transition':
        services['czero-postgres.service'] = 'activating'
    if case == 'app-starting':
        services['czero.service'] = 'activating'
    if case.startswith('pod-'):
        services.update({'czero.service': 'inactive', 'czero-postgres.service': 'inactive',
                         'czero-pod.service': case.removeprefix('pod-')})
    original_services = services.copy()
    events = []

    def run(command, **kwargs):
        if command[:3] == ['systemctl', '--user', 'is-active']:
            unit = command[3]
            events.append(unit)
            if case == 'state-timeout' or (case == 'pod-timeout' and unit == 'czero-pod.service'):
                raise subprocess.TimeoutExpired(command, kwargs['timeout'])
            if (case == 'state-failure' or (case == 'app-unknown' and unit == 'czero.service')
                    or (case == 'pod-unknown' and unit == 'czero-pod.service')):
                return SimpleNamespace(returncode=1, stdout='')
            status = services[unit]
            return SimpleNamespace(returncode=0 if status == 'active' else 3, stdout=f'{status}\n')
        if command == ['podman', 'volume', 'exists', 'czero-db-data']:
            events.append('volume')
            if case == 'volume-timeout':
                raise subprocess.TimeoutExpired(command, kwargs['timeout'])
            return SimpleNamespace(returncode=int(case == 'volume-failure'))
        if command[:4] == ['podman', 'exec', 'czero-postgres', 'psql']:
            assert 'pg_db_role_setting' in command[-1]
            events.append('marker')
            if case == 'marker-timeout':
                raise subprocess.TimeoutExpired(command, kwargs['timeout'])
            if case == 'legacy':
                return SimpleNamespace(returncode=0, stdout='')
            if case == 'legacy-empty-marker':
                return SimpleNamespace(returncode=0, stdout='\n')
            nonce = 'b' * 32 if case == 'wrong-marker' else 'c' * 32
            return SimpleNamespace(returncode=int(case == 'marker-failure'), stdout=f'{nonce}:{digest}\n')
        if command == ['systemctl', '--user', 'stop', 'czero-pod.service']:
            events.append('stop')
            services.update(dict.fromkeys(services, 'inactive'))
            return SimpleNamespace(returncode=0)
        if command[:2] == ['podman', 'run'] and '--entrypoint=sh' in command:
            events.append('isolated-probe')
            return SimpleNamespace(returncode=0, stdout=b'initialized\n')
        if command[:2] == ['podman', 'run'] and '--entrypoint=bash' in command and '--interactive' not in command:
            events.append('isolated-probe')
            return SimpleNamespace(returncode=0, stdout=f'{"b" * 32}:{digest}\n')
        pytest.fail('A running target must never start an isolated database or import an archive')

    monkeypatch.setattr(subprocess, 'run', run)
    with pytest.raises((SystemExit, ValueError)) as result:
        runpy.run_path(str(RESTORE / '40restore-database'))
    if case in {'match', 'legacy'}:
        assert result.value.code == 0
        assert set(services.values()) == {'inactive'}
        assert events == ['czero-postgres.service', 'volume', 'marker', 'stop']
    else:
        assert services == original_services
        assert isinstance(result.value, SystemExit)
        assert result.value.code
        assert 'stop' not in events
        assert 'isolated-probe' not in events
        if case.startswith('pod-'):
            assert 'czero-pod.service' in events
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()
            if p.name != 'restore-database.lock'} == before
