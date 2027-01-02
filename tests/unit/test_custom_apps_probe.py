# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, call
import urllib.request

import pytest


PROBE = Path(__file__).resolve().parents[1] / 'custom_apps_probe.py'
IMAGES = {
	'acceptance-one': 'docker.io/nginxinc/nginx-unprivileged@sha256:5aea7cc516b419e3526f47dd1531be31a56a046cfe44754d94f9383e13e2ee99',
	'acceptance-two': 'docker.io/nginxinc/nginx-unprivileged@sha256:c97ff0bf7cbae369953c6da1232ec14ad9f971d66360c5698db0856a4cd657a0',
}


@pytest.fixture
def execute_probe(monkeypatch, tmp_path):
	host = MagicMock()
	host.name.side_effect = lambda app: f'c0app-{app}'
	host.unit.side_effect = lambda app: f'{host.name(app)}.service'
	host.record.side_effect = lambda app: {'id': app}
	host.state = host.root = tmp_path
	host.units = tmp_path / 'units'
	host.units.mkdir()
	hosting = SimpleNamespace(Host=lambda: host, run=Mock(), active=lambda unit: True,
		HostingError=type('HostingError', (RuntimeError,), {}), save=Mock())
	monkeypatch.setitem(sys.modules, 'czero_custom_apps', hosting)
	monkeypatch.setenv('AGENT_INSTALL_DIR', str(tmp_path))
	monkeypatch.setenv('XDG_CONFIG_HOME', str(tmp_path / 'config'))

	def execute(phase, *, optimized=False):
		with monkeypatch.context() as patch:
			patch.setattr(sys, 'path', sys.path.copy())
			patch.setattr(sys, 'argv', [str(PROBE), phase])
			if optimized:
				exec(compile(PROBE.read_bytes(), str(PROBE), 'exec', optimize=1), {'__name__': '__main__'})
			else:
				runpy.run_path(str(PROBE), run_name='__main__')

	return host, hosting, execute


@pytest.fixture
def restored_probe(execute_probe):
	host, hosting, execute = execute_probe

	def probe(app=None, active_state='inactive', unit_state='disabled', *, container=b'', retained=None, optimized=False):
		inspections = {
			name: {'id': name, 'port': port, 'image': image, 'ready': False, 'enabled': False,
				'pinned': True, 'running': name == app and active_state == 'active'}
			for port, (name, image) in enumerate(IMAGES.items(), 20000)
		}
		host.inspect.side_effect = inspections.__getitem__

		def run(*command):
			if command[:3] == ('systemctl', '--user', 'show'):
				host.start.assert_not_called()
				target = app is not None and command[-1] == host.unit(app)
				active = active_state if target else 'inactive'
				enabled = unit_state if target else 'disabled'
				assert command[3:-1] == ('--property=ActiveState', '--property=UnitFileState')
				return f'UnitFileState={enabled}\nActiveState={active}\n'.encode()
			if command[:2] == ('podman', 'ps'):
				host.start.assert_not_called()
				assert command[2] == '--all'
				assert command[3] == '--filter'
				assert command[4] in {f'name=^{host.name(name)}$' for name in IMAGES}
				assert command[5:] == ('--format', '{{.State}}')
				return container if app and command[4] == f'name=^{host.name(app)}$' else b''
			if command[:2] == ('podman', 'exec'):
				if retained is not None and command[3] == 'cat':
					return retained
				return command[2].removeprefix('c0app-').encode()
			assert command in {
				('systemctl', '--user', 'is-enabled', 'czero-custom-app-updates.timer'),
				('systemctl', '--user', 'is-active', 'czero-custom-app-updates.timer'),
			}
			return b''

		hosting.run.side_effect = run
		execute('restored', optimized=optimized)

	return host, hosting.run, probe


@pytest.mark.parametrize('app', IMAGES)
@pytest.mark.parametrize(('active_state', 'unit_state', 'diagnostic'), [
	('active', 'disabled', 'running before explicit start'),
	('inactive', 'enabled', 'disabled before explicit start'),
	('activating', 'disabled', 'inactive before explicit start'),
	('deactivating', 'disabled', 'inactive before explicit start'),
])
def test_restored_probe_checks_native_state_before_start(restored_probe, app, active_state, unit_state, diagnostic):
	host, _, probe = restored_probe
	with pytest.raises(AssertionError, match=f'{app} .*{diagnostic}'):
		probe(app, active_state, unit_state)

	assert host.inspect.call_args_list == [call(app) for app in IMAGES]
	host.start.assert_not_called()


def test_restored_probe_starts_both_inactive_disabled_apps(restored_probe):
	host, _, probe = restored_probe

	probe()

	assert host.inspect.call_args_list == [call(app) for app in IMAGES]
	assert host.start.call_args_list == [call({'id': app}) for app in IMAGES]


@pytest.mark.parametrize(('active_state', 'container', 'diagnostic'), [
	('activating', b'', 'inactive before explicit start'),
	('private unexpected state', b'', 'inactive before explicit start'),
	('inactive', b'running\n', 'container must be stopped before explicit start'),
	('inactive', b'paused\n', 'container must be stopped before explicit start'),
	('inactive', b'private unexpected state\n', 'container must be stopped before explicit start'),
])
def test_optimized_restore_rejects_unsafe_second_app(restored_probe, capsys, active_state, container, diagnostic):
	host, _, probe = restored_probe
	with pytest.raises(AssertionError, match=f'acceptance-two .*{diagnostic}') as error:
		probe('acceptance-two', active_state, container=container, optimized=True)

	host.start.assert_not_called()
	assert 'private unexpected state' not in str(error.value)
	assert json.loads(capsys.readouterr().out) == {'phase': 'restored', 'error': 'AssertionError'}


@pytest.mark.parametrize('retained', [None, b'private incorrect content'])
def test_optimized_restore_executes_retention_checks(restored_probe, capsys, retained):
	host, run, probe = restored_probe
	if retained is None:
		probe('acceptance-two', container=b'exited\n', optimized=True)
		assert json.loads(capsys.readouterr().out) == {'phase': 'restored', 'verified': True}
		assert host.stop.call_args_list == [call({'id': app}) for app in IMAGES]
		assert [command for command in run.call_args_list if command.args[:2] == ('podman', 'exec')] == [
			command for app in IMAGES for command in (
				call('podman', 'exec', host.name(app), 'cat', '/usr/share/nginx/html/retained.txt'),
				call('podman', 'exec', host.name(app), 'printenv', 'SYNTHETIC_NAME'),
			)
		]
	else:
		with pytest.raises(AssertionError, match='retained data did not match') as error:
			probe(retained=retained, optimized=True)
		assert 'private incorrect content' not in str(error.value)
		host.stop.assert_not_called()
	assert host.start.call_args_list == [call({'id': app}) for app in IMAGES]


def test_optimized_seed_requires_clean_registry(execute_probe):
	host, hosting, execute = execute_probe
	host.records.return_value = [{'id': 'private-existing-app'}]
	with pytest.raises(AssertionError, match='fixture requires a clean disposable registry'):
		execute('seed', optimized=True)

	host.deploy.assert_not_called()
	hosting.run.assert_not_called()


@pytest.mark.parametrize(('phase', 'recovery', 'running', 'diagnostic'), [
	('backup-failure', True, True, 'backup failure left a recovery record'),
	('backup-failure', False, False, 'backup failure did not restore readiness'),
	('interrupt', False, False, 'interrupted backup did not leave a recovery record'),
	('interrupt', True, True, 'interrupted backup left an application running'),
	('interrupt', True, False, None),
])
def test_optimized_probe_checks_backup_recovery(execute_probe, tmp_path, capsys, phase, recovery, running, diagnostic):
	host, _, execute = execute_probe
	host.recovery.exists.return_value = recovery
	host.inspect.return_value = {'ready': running, 'running': running}
	dump = tmp_path / 'bin/module-dump-state'
	dump.parent.mkdir()
	dump.write_text("import subprocess\nsubprocess.run(['podman', 'volume', 'export', 'fixture'])\n"
		if phase == 'backup-failure' else '')

	if diagnostic:
		with pytest.raises(AssertionError, match=diagnostic):
			execute(phase, optimized=True)
	else:
		execute(phase, optimized=True)
		assert json.loads(capsys.readouterr().out) == {'phase': phase, 'verified': True}


@pytest.mark.parametrize('override', ['timer', 'registry'])
def test_optimized_updates_leave_existing_overrides_alone(execute_probe, tmp_path, override):
	host, hosting, execute = execute_probe
	paths = {
		'timer': host.units / 'czero-custom-app-updates.timer.d/90-acceptance.conf',
		'registry': tmp_path / 'config/containers/registries.conf.d/90-c0-acceptance.conf',
	}
	path = paths[override]
	path.parent.mkdir(parents=True)
	path.symlink_to(tmp_path / 'missing')
	hosting.run.side_effect = AssertionError('fixture issued a command before reserving its overrides')

	with pytest.raises(AssertionError, match='fixture override already exists'):
		execute('updates', optimized=True)

	assert path.is_symlink()
	hosting.run.assert_not_called()


@pytest.mark.parametrize(('private_env', 'service_result', 'diagnostic'), [
	(b'synthetic-private-value', b'success', None),
	(b'unexpected private value', b'success', 'private environment was lost'),
	(b'synthetic-private-value', b'unexpected unit metadata', 'updater service did not succeed'),
])
def test_optimized_updates_check_private_environment_and_service_result(
	execute_probe, tmp_path, monkeypatch, capsys, private_env, service_result, diagnostic,
):
	host, hosting, execute = execute_probe
	timer = 'czero-custom-app-updates.timer'
	service = 'czero-custom-app-updates.service'
	app = 'acceptance-timer'
	registry = 'c0-update-fixture-registry'
	digest = 'sha256:' + 'a' * 64
	candidate = '127.0.0.1:20000/acceptance/image@' + digest
	(host.root / app).mkdir()
	(host.root / app / 'record.json').touch()
	host.inspect.return_value = {'image': candidate, 'status': 'running', 'ready': True}
	preview = iter([
		{'id': app, 'channel': 'ci', 'candidate_image': candidate},
		{'id': app, 'channel': 'release', 'outcome': 'unchanged'},
	])
	triggers = iter([b'previous\n', b'current\n'])
	private_command = ('podman', 'exec', host.name(app), 'printenv', 'PRIVATE_VALUE')
	result_command = ('systemctl', '--user', 'show', '--property=Result', '--value', service)
	responses = {
		('podman', 'port', registry, '5000/tcp'): b'127.0.0.1:20000\n',
		('systemctl', '--user', 'show', '--property=ActiveState', '--value', service): b'inactive\n',
		('podman', 'container', 'inspect', '--format', '{{.ImageName}} {{.Image}}', host.name(app)):
			f'{candidate} fixture-image-id\n'.encode(),
		('podman', 'image', 'inspect', '--format', '{{.Id}}', candidate): b'fixture-image-id\n',
		private_command: private_env,
		result_command: service_result,
	}

	def run(*command):
		if command in responses:
			return responses[command]
		if command[:3] == ('podman', 'push', '--digestfile'):
			value = digest if command[-1].endswith(':ci') else 'sha256:' + 'b' * 64
			Path(command[3]).write_text(value)
		if command == ('czero-custom-app', 'check-updates'):
			return json.dumps({'applications': [next(preview)]}).encode()
		if command == ('systemctl', '--user', 'show', '--property=LastTriggerUSec', '--value', timer):
			return next(triggers)
		return b''

	hosting.run.side_effect = run
	response = MagicMock()
	response.__enter__.return_value = response
	response.read.return_value = b'synthetic manifest'
	response.headers = {'Content-Type': 'application/vnd.oci.image.manifest.v1+json', 'Docker-Content-Digest': digest}
	urlopen = Mock(return_value=response)
	monkeypatch.setattr(urllib.request, 'urlopen', urlopen)

	if diagnostic:
		with pytest.raises(AssertionError, match=diagnostic) as error:
			execute('updates', optimized=True)
		assert 'unexpected' not in str(error.value)
		urlopen.assert_not_called()
	else:
		execute('updates', optimized=True)
		assert json.loads(capsys.readouterr().out) == {'phase': 'updates', 'verified': True, 'candidate_image': candidate}
		assert [entry.args[0].get_method() for entry in urlopen.call_args_list] == ['GET', 'PUT']
	hosting.run.assert_any_call(*private_command)
	if private_env == b'synthetic-private-value':
		hosting.run.assert_any_call(*result_command)
	assert hosting.run.call_args_list[-5:] == [
		call('systemctl', '--user', 'stop', timer, service),
		call('czero-custom-app', 'remove', app),
		call('podman', 'rm', '--force', '--ignore', registry),
		call('systemctl', '--user', 'daemon-reload'),
		call('systemctl', '--user', 'start', timer),
	]
	assert not (host.units / f'{timer}.d/90-acceptance.conf').exists()
	assert not (tmp_path / 'config/containers/registries.conf.d/90-c0-acceptance.conf').exists()


@pytest.mark.parametrize('reaches_export', [False, True])
def test_backup_failure_probe_requires_its_export_failure(monkeypatch, tmp_path, reaches_export):
	import subprocess

	host = MagicMock()
	host.recovery.exists.return_value = False
	host.inspect.return_value = {'ready': True}
	monkeypatch.setitem(sys.modules, 'czero_custom_apps', SimpleNamespace(Host=lambda: host, HostingError=RuntimeError))
	monkeypatch.setenv('AGENT_INSTALL_DIR', str(tmp_path))
	monkeypatch.setattr(sys, 'path', sys.path.copy())
	monkeypatch.setattr(sys, 'argv', [str(PROBE), 'backup-failure'])
	dump = tmp_path / 'bin/module-dump-state'
	dump.parent.mkdir()
	dump.write_text("import subprocess\nsubprocess.run(['podman', 'volume', 'export', 'fixture'])\n"
		if reaches_export else "raise OSError('unrelated pre-export failure')\n")
	original = subprocess.run

	if reaches_export:
		runpy.run_path(str(PROBE), run_name='__main__')
	else:
		with pytest.raises(OSError, match='unrelated pre-export failure'):
			runpy.run_path(str(PROBE), run_name='__main__')
	assert subprocess.run is original
