# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import importlib.util
import json
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('czero_custom_apps', ROOT / 'imageroot/bin/czero_custom_apps.py')
hosting = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hosting)


def manifest(app='first', **changes):
	return dict(version=1, id=app, image='registry.example.test/apps/demo@sha256:' + 'a' * 64,
		http_port=8080, readiness_path='/ready', data_path='/data', memory_mb=256,
		pids_limit=128, shutdown_seconds=30, **changes)


@pytest.fixture
def dashboard_pipe(platform, monkeypatch):
	from unittest.mock import MagicMock
	connection = MagicMock()
	monkeypatch.setattr(platform.agent, 'redis_connect', MagicMock(return_value=connection), raising=False)
	return connection.pipeline.return_value.__enter__.return_value


def test_hosted_dashboard_lifecycle(platform, dashboard_pipe):
	pipe = dashboard_pipe
	dashboard = {'title': 'Demo', 'panels': [], 'id': 42, 'uid': 'previous-system'}
	host = platform.host
	host.deploy(manifest(grafana_dashboard=dashboard))
	key, field, body = pipe.hset.call_args.args
	assert (key, field) == ('module/czero9/metrics_dashboards', 'c0app-first')
	registered = json.loads(body)
	assert registered['title'] == 'czero9/first: Demo'
	assert registered['id'] is None and registered['uid'] != dashboard['uid']
	assert pipe.publish.call_args.args == ('module/czero9/event/metrics-dashboard-changed', '{}')
	host.deploy(manifest(), update=True)
	pipe.hdel.assert_called_with(key, field)
	host.deploy(manifest(grafana_dashboard=dashboard), update=True)
	assert json.loads(pipe.hset.call_args.args[2])['uid'] == registered['uid']
	host.remove(host.record('first'))
	assert pipe.hdel.call_count == 2


def test_hosted_dashboard_rejects_invalid_data():
	for panels in ('bad', ['x' * 262144], [{'min': float('inf')}]):
		with pytest.raises(hosting.HostingError, match='invalid_grafana_dashboard'):
			hosting.validate(manifest(grafana_dashboard={'title': 'x', 'panels': panels}))
	with pytest.raises(hosting.HostingError, match='invalid_grafana_dashboard'):
		hosting.validate(manifest(grafana_dashboard={}))


def test_dashboard_reconciliation_notifies_metrics_once(platform, dashboard_pipe):
	host = platform.host
	dashboard = {'title': 'Demo', 'panels': []}
	host.deploy(manifest(grafana_dashboard=dashboard))
	host.deploy(manifest('second', grafana_dashboard=dashboard))
	dashboard_pipe.reset_mock()
	dashboard_pipe.execute.side_effect = TimeoutError('registry unavailable')
	host.sync_dashboards()
	assert dashboard_pipe.hset.call_count == 2
	dashboard_pipe.publish.assert_called_once()
	dashboard_pipe.execute.assert_called_once()
	assert all(record['dashboard_pending'] for record in host.records())

	dashboard_pipe.reset_mock(side_effect=True)
	host.sync_dashboards(pending_only=True)
	assert dashboard_pipe.hset.call_count == 2
	dashboard_pipe.publish.assert_called_once()
	assert not any(record['dashboard_pending'] for record in host.records())


def test_dashboard_failure_keeps_application_start_and_recovery_available(platform, dashboard_pipe, monkeypatch):
	p = platform
	pipe = dashboard_pipe
	pipe.execute.side_effect = TimeoutError('registry unavailable')
	p.host.deploy(manifest(grafana_dashboard={'title': 'Demo', 'panels': []}))
	assert p.host.record('first')['dashboard_pending']
	pipe.execute.side_effect = None
	p.host.start(p.host.record('first'))
	assert p.running == {'c0app-first.service'}
	assert not p.host.record('first')['dashboard_pending']

	p.host.quiesce('update')
	assert not p.running
	pipe.execute.side_effect = TimeoutError('registry unavailable')
	monkeypatch.setattr(hosting, 'Host', lambda: p.host)
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'maintenance-end'])
	hosting.main()
	assert p.running == {'c0app-first.service'}
	assert not p.host.recovery.exists()
	assert p.host.record('first')['dashboard_pending']


def test_removed_dashboard_registration_is_retried(platform, dashboard_pipe, monkeypatch):
	p = platform
	pipe = dashboard_pipe
	p.host.deploy(manifest(grafana_dashboard={'title': 'Demo', 'panels': []}))
	pipe.execute.side_effect = TimeoutError('registry unavailable')
	p.host.remove(p.host.record('first'))
	assert p.host.record('first')['status'] == 'removed'
	assert p.host.record('first')['dashboard_pending']

	pipe.execute.side_effect = None
	monkeypatch.setattr(hosting, 'Host', lambda: p.host)
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
	hosting.main()
	assert not p.host.record('first')['dashboard_pending']
	assert pipe.hdel.call_count == 2
	pipe.hdel.assert_called_with('module/czero9/metrics_dashboards', 'c0app-first')


def test_dashboard_restore_changes_module_namespace_and_stays_stopped(platform, dashboard_pipe, monkeypatch):
	p = platform
	writes = dashboard_pipe.hset
	p.host.deploy(manifest(grafana_dashboard={'title': 'Example', 'panels': []}), start=True)
	source = json.loads(writes.call_args.args[2])
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	(p.host.state / 'custom-app-ports.json').unlink()
	p.host.module = 'czero10'
	p.host.restore()
	key, _, dashboard = writes.call_args.args
	assert key == 'module/czero10/metrics_dashboards'
	destination = json.loads(dashboard)
	assert destination['uid'] != source['uid']
	assert destination['title'] != source['title']
	assert not p.running and not p.enabled
	monkeypatch.setattr(hosting, 'Host', lambda: p.host)
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'regenerate'])
	hosting.main()
	assert writes.call_count == 3
	assert writes.call_args.args[2] == dashboard
	assert not p.running


@pytest.fixture
def platform(monkeypatch, tmp_path):
	state = tmp_path / 'state'
	state.mkdir()
	monkeypatch.setenv('AGENT_STATE_DIR', str(state))
	monkeypatch.setenv('MODULE_ID', 'czero9')
	monkeypatch.setenv('TCP_PORT', '20000')
	monkeypatch.setenv('TCP_PORTS_RANGE', '20000-20032')
	host = hosting.Host(state, tmp_path / 'units')
	volumes, running, enabled, routes, calls = {}, set(), set(), {}, []
	fail, activating = set(), set()
	def run(command, **options):
		calls.append(command)
		if tuple(command) in fail:
			return SimpleNamespace(returncode=1, stdout=b'private-error', stderr=b'secret')
		if command[:3] == ['systemctl', '--user', 'is-active']:
			return SimpleNamespace(returncode=0 if command[-1] in running else 3)
		if command[:3] == ['systemctl', '--user', 'is-enabled']:
			return SimpleNamespace(returncode=0 if command[-1] in enabled else 1)
		if command[:3] == ['systemctl', '--user', 'show']:
			state = b'activating' if command[-1] in activating else b'active' if command[-1] in running else b'inactive'
			return SimpleNamespace(returncode=0, stdout=state + b'\n')
		if command[:3] == ['systemctl', '--user', 'start']:
			activating.discard(command[-1])
			running.add(command[-1])
		if command[:3] == ['systemctl', '--user', 'stop']:
			activating.discard(command[-1])
			running.discard(command[-1])
		if command[:3] == ['systemctl', '--user', 'enable']:
			enabled.add(command[-1])
		if command[:3] == ['systemctl', '--user', 'disable']:
			enabled.discard(command[-1])
			if '--now' in command:
				running.discard(command[-1])
		if command[:3] == ['podman', 'volume', 'create']:
			if command[-1] in volumes:
				return SimpleNamespace(returncode=125, stdout=b'', stderr=b'volume already exists')
			volumes[command[-1]] = b''
		if command[:3] == ['podman', 'volume', 'export']:
			options['stdout'].write(volumes[command[-1]])
		if command[:3] == ['podman', 'volume', 'import']:
			volumes[command[-2]] = Path(command[-1]).read_bytes()
		if command[:3] == ['podman', 'volume', 'exists']:
			return SimpleNamespace(returncode=0 if command[-1] in volumes else 1)
		return SimpleNamespace(returncode=0, stdout=b'', stderr=b'')
	def task(*, action, data, **kw):
		instance = data['instance']
		if action == 'set-route':
			routes[instance] = data
		elif action == 'delete-route':
			routes.pop(instance, None)
		return {'exit_code': 0, 'output': routes.get(instance, {})}
	agent = SimpleNamespace(resolve_agent_id=lambda value: 'module/traefik1', tasks=SimpleNamespace(run=task),
		http_route_in_use=lambda domain: any(r.get('host') == domain for r in routes.values()))
	monkeypatch.setitem(sys.modules, 'agent', agent)
	monkeypatch.setattr(subprocess, 'run', run)
	monkeypatch.setattr(host, 'ready', lambda record, seconds=60: host.unit(record['id']) in running)
	return SimpleNamespace(host=host, volumes=volumes, running=running, enabled=enabled, routes=routes, calls=calls, fail=fail, activating=activating, agent=agent)


@pytest.mark.parametrize('field,value', [
	('id', '../other'), ('id', 'czero\nExecStart=evil'), ('image', 'registry.test/app:latest'),
	('image', '--privileged'), ('http_port', True), ('version', True), ('pids_limit', 0),
	('shutdown_seconds', 7200), ('data_path', '/data/../etc'), ('data_path', '/etc'),
	('readiness_path', '//evil.test/'), ('hostname', 'example.test\nInjected'),
	('environment', {'TOKEN': 'first\nNEXT=bad'}), ('secrets', {'TOKEN': '../key'}),
])
def test_manifest_rejects_unsafe_or_unsupported_values(field, value):
	data = manifest()
	data[field] = value
	with pytest.raises(hosting.HostingError):
		hosting.validate(data)


def test_two_applications_have_independent_configuration_units_ports_and_volumes(platform, tmp_path):
	p = platform
	secret = tmp_path / 'key'
	secret.write_text('never-report-this-value\n')
	secret.chmod(0o600)
	with p.host.locked():
		first = p.host.deploy(manifest(secrets={'TOKEN': 'key'}, hostname='one.example.test'), tmp_path, start=True)
		second = p.host.deploy(manifest('second', environment={'MODE': 'other'}, hostname='two.example.test'), start=True)
	assert first['ready'] and second['ready'] and first['port'] != second['port']
	assert set(p.volumes) == {'c0app-first-data', 'c0app-second-data'}
	assert len(p.routes) == 2
	assert 'never-report-this-value' not in json.dumps(first) + json.dumps(second) + json.dumps(p.calls)
	for record in p.host.records():
		unit = (p.host.units / p.host.unit(record['id'])).read_text()
		assert 'runagent czero-custom-app launch ' + record['id'] in unit
		assert 'never-report-this-value' not in unit
		assert (p.host.root / record['id'] / record['generation'] / 'environment').stat().st_mode & 0o777 == 0o600


def test_update_stops_old_image_before_replacement_and_preserves_data(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	previous = p.host.record('first')
	p.volumes['c0app-first-data'] = b'durable sqlite data'
	new = manifest()
	new['image'] = new['image'].replace('a' * 64, 'b' * 64)
	p.host.deploy(new, update=True)
	current = p.host.record('first')
	assert current['generation'] != previous['generation']
	assert current['previous_generation'] == previous['generation']
	assert hosting.read_json(p.host.root / 'first' / previous['generation'] / 'deployment.json') == previous
	assert p.volumes['c0app-first-data'] == b'durable sqlite data'
	assert current['enabled'] and current['port'] == previous['port']
	stop = p.calls.index(['systemctl', '--user', 'stop', 'c0app-first.service'])
	assert ['systemctl', '--user', 'start', 'c0app-first.service'] in p.calls[stop + 1:]


@pytest.fixture
def custom_app_cli(platform, monkeypatch):
	monkeypatch.setitem(sys.modules, 'czero_custom_apps', hosting)
	monkeypatch.setattr(hosting, 'Host', lambda: platform.host)

	def call(*args):
		monkeypatch.setattr(sys, 'argv', ['czero-custom-app', *map(str, args)])
		runpy.run_path(str(ROOT / 'imageroot/bin/czero-custom-app'), run_name='__main__')

	return call


def write_custom_manifest(path, data, *, at_limit=False, compact_number=False):
	if at_limit:
		data['environment'].update({f'FILL_{index}': '青' * 21_000 for index in range(16)})
		data['environment']['TAIL'] = ''
	payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
	if compact_number:
		payload = payload.replace(b'"threshold":10.0', b'"threshold":1e1')
	if at_limit:
		payload = payload.replace(b'"TAIL":""', b'"TAIL":"' + b'x' * (1024 * 1024 - len(payload)) + b'"')
		assert len(payload) == 1024 * 1024
	path.write_bytes(payload)


@pytest.mark.parametrize('at_limit', [False, True], ids=['ordinary', 'exact-byte-limit'])
def test_cli_keeps_utf8_manifest_readable(platform, custom_app_cli, tmp_path, capsys, at_limit):
	path = tmp_path / 'manifest.json'
	message = 'Caffè a 東京 🌿'
	write_custom_manifest(path, manifest(environment={'MESSAGE': message}), at_limit=at_limit)
	custom_app_cli('install', path, '--start')
	assert json.loads(capsys.readouterr().out)['running']
	custom_app_cli('inspect', 'first')
	assert json.loads(capsys.readouterr().out)['ready']
	record = platform.host.record('first')
	assert platform.host.manifest(record)['environment']['MESSAGE'] == message
	environment = platform.host.root / 'first' / record['generation'] / 'environment'
	assert f'MESSAGE={message}\n' in environment.read_text(encoding='utf-8')


@pytest.mark.parametrize('failure', ['oversized', 'read_failure'])
def test_cli_rejects_unreadable_staged_update_before_replacing_service(
		platform, custom_app_cli, tmp_path, capsys, monkeypatch, failure):
	p = platform
	path = tmp_path / 'manifest.json'
	write_custom_manifest(path, manifest(hostname='old.example.test'))
	custom_app_cli('install', path, '--start')
	before = json.loads(capsys.readouterr().out)
	previous = p.host.record('first')
	app_directory = p.host.root / 'first'
	directory_entries = set(app_directory.iterdir())
	p.calls.clear()
	candidate = manifest(hostname='new.example.test', environment={'MESSAGE': '東京'})
	if failure == 'oversized':
		candidate['grafana_dashboard'] = {'title': 'New dashboard', 'panels': [{'threshold': 10.0}]}
		write_custom_manifest(path, candidate, at_limit=True, compact_number=True)
	else:
		write_custom_manifest(path, candidate)
		read_text = Path.read_text

		def fail_staged_read(file, *args, **kwargs):
			if (file.name == 'manifest.json' and file.parent.parent == app_directory
					and file.parent.name != previous['generation']):
				raise OSError('simulated staged manifest read failure')
			return read_text(file, *args, **kwargs)

		monkeypatch.setattr(Path, 'read_text', fail_staged_read)

	with pytest.raises(SystemExit) as exit_status:
		custom_app_cli('update', path)
	assert exit_status.value.code == 1
	assert capsys.readouterr().err.strip() == ('configuration_too_large' if failure == 'oversized' else 'OSError')
	assert p.host.record('first') == previous
	assert set(app_directory.iterdir()) == directory_entries
	assert ['systemctl', '--user', 'stop', 'c0app-first.service'] not in p.calls
	assert p.routes['czero9-c0app-first']['host'] == 'old.example.test'
	custom_app_cli('inspect', 'first')
	assert json.loads(capsys.readouterr().out) == before


def test_failed_update_remains_visible_without_automatic_image_rollback(platform, monkeypatch):
	p = platform
	p.host.deploy(manifest(), start=True)
	new = manifest()
	new['image'] = new['image'].replace('a' * 64, 'b' * 64)
	monkeypatch.setattr(p.host, 'ready', lambda *a, **kw: False)
	with pytest.raises(hosting.HostingError, match='not_ready'):
		p.host.deploy(new, update=True)
	assert p.host.inspect('first')['status'] == 'deployment_failed'
	assert p.host.inspect('first')['image'] == new['image']
	assert 'c0app-first.service' not in p.running


def test_stopped_application_stays_stopped_across_update(platform):
	p = platform
	p.host.deploy(manifest(hostname='before.example.test'), start=True)
	p.host.stop(p.host.record('first'))
	p.host.deploy(manifest(hostname='after.example.test'), update=True)
	assert p.routes['czero9-c0app-first']['host'] == 'after.example.test'
	assert p.host.inspect('first')['status'] == 'stopped'
	assert not p.host.inspect('first')['enabled']
	assert not p.host.inspect('first')['running']


def test_remove_preserves_data_and_can_reinstall(platform):
	p = platform
	p.host.deploy(manifest(hostname='one.example.test'), start=True)
	p.volumes['c0app-first-data'] = b'retained'
	p.host.remove(p.host.record('first'))
	assert not p.routes and not p.running
	assert p.volumes['c0app-first-data'] == b'retained'
	assert not (p.host.units / 'c0app-first.service').exists()
	p.host.deploy(manifest())
	assert p.volumes['c0app-first-data'] == b'retained'


def test_cold_backup_blocks_changes_until_cleanup_and_restores_running_set(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.host.deploy(manifest('second'))
	p.volumes.update({'c0app-first-data': b'first-data', 'c0app-second-data': b'second-data'})
	with p.host.locked():
		p.host.quiesce('backup')
		p.host.export()
	assert not p.running
	with pytest.raises(hosting.HostingError, match='recovery_required'):
		with p.host.locked():
			pytest.fail('mutation admitted during backup')
	assert (p.host.exports / 'first.tar').read_bytes() == b'first-data'
	assert (p.host.exports / 'second.tar').read_bytes() == b'second-data'
	with p.host.locked(recovery=True):
		p.host.resume()
	assert p.running == {'c0app-first.service'}
	assert not p.host.recovery.exists() and not p.host.exports.exists()


@pytest.mark.parametrize('kind', ['backup', 'update'])
def test_maintenance_resumes_pending_restart_and_preserves_stopped_app(platform, kind):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.host.deploy(manifest('second'))
	p.running.remove('c0app-first.service')
	p.activating.add('c0app-first.service')
	p.host.quiesce(kind)
	assert not p.running and not p.activating
	assert hosting.read_json(p.host.recovery)['running'] == ['first']
	p.host.resume()
	assert p.running == {'c0app-first.service'}
	assert p.host.inspect('first')['ready']
	assert not p.host.inspect('second')['enabled']
	assert not p.host.recovery.exists()


def test_failed_recovery_retains_intent_for_retry(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.host.quiesce('backup')
	p.fail.add(('systemctl', '--user', 'start', 'c0app-first.service'))
	with pytest.raises(hosting.HostingError):
		p.host.resume()
	assert p.host.recovery.exists()
	p.fail.clear()
	p.host.resume()
	assert not p.host.recovery.exists()


def test_restore_verifies_archive_and_never_activates_external_writers(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.host.deploy(manifest('second'), start=True)
	p.volumes.update({'c0app-first-data': b'first-data', 'c0app-second-data': b'second-data'})
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	p.calls.clear()
	p.host.restore()
	assert p.volumes == {'c0app-first-data': b'first-data', 'c0app-second-data': b'second-data'}
	assert not p.running and not p.enabled
	assert all(r['status'] == 'restored_stopped' for r in p.host.records())
	assert not any(c[:3] == ['systemctl', '--user', 'start'] for c in p.calls)
	# Same completed restoration is a readback, never a second import.
	p.calls.clear()
	p.host.restore()
	assert not any(c[:3] == ['podman', 'volume', 'import'] for c in p.calls)


@pytest.mark.parametrize('scenario', [
	'fresh_restore', 'failed_update', 'failed_restore', 'legacy_restore_stop',
	'legacy_failed_restore', 'legacy_failed_restore_stop',
])
def test_restored_app_updates_defer_routing_until_explicit_start(platform, monkeypatch, tmp_path, scenario):
	p = platform
	p.host.deploy(manifest(hostname='source.example.test'))
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	p.routes.clear()
	route_task = p.agent.tasks.run
	published = []

	def record_route(*, action, data, **options):
		if action == 'set-route':
			published.append(data['host'])
		return route_task(action=action, data=data, **options)

	monkeypatch.setattr(p.agent.tasks, 'run', record_route)
	monkeypatch.setattr(hosting, 'Host', lambda: p.host)
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'restore'])
	if 'failed_restore' in scenario:
		pull_image = ('podman', 'pull', manifest()['image'])
		p.fail.add(pull_image)
		with pytest.raises(hosting.HostingError, match='command_failed_podman'):
			hosting.main()
		p.fail.remove(pull_image)
		assert p.host.inspect('first')['status'] == 'image_unavailable'
	else:
		hosting.main()
	if scenario.startswith('legacy_'):
		# Use the persisted registration layout from before route deferral was recorded separately.
		record = p.host.record('first')
		record.pop('route_deferred', None)
		p.host.write(record)
	if scenario.endswith('_stop'):
		monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'stop', 'first'])
		hosting.main()
		assert p.host.inspect('first')['status'] == 'stopped'
	assert not published and not p.routes and not p.running and not p.enabled
	manifest_path = tmp_path / 'update.json'
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'update', str(manifest_path)])
	if scenario == 'failed_update':
		manifest_path.write_text(json.dumps(manifest(hostname='first-copy.example.test')))
		reload_unit = ('systemctl', '--user', 'daemon-reload')
		p.fail.add(reload_unit)
		with pytest.raises(hosting.HostingError, match='command_failed_systemctl'):
			hosting.main()
		p.fail.remove(reload_unit)
		assert p.host.inspect('first')['status'] == 'deployment_failed'
		assert not published and not p.routes
	for hostname in ('first-copy.example.test', 'final-copy.example.test'):
		manifest_path.write_text(json.dumps(manifest(hostname=hostname)))
		hosting.main()
		assert not published and not p.routes
		assert p.host.inspect('first')['status'] == 'restored_stopped'
		assert not p.running and not p.enabled

	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'start', 'first'])
	hosting.main()
	assert published == ['final-copy.example.test']
	assert p.routes['czero9-c0app-first']['host'] == 'final-copy.example.test'
	assert p.host.inspect('first')['ready']

	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'stop', 'first'])
	hosting.main()
	manifest_path.write_text(json.dumps(manifest(hostname='renamed.example.test')))
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'update', str(manifest_path)])
	hosting.main()
	assert published == ['final-copy.example.test', 'renamed.example.test']
	assert p.host.inspect('first')['status'] == 'stopped'


@pytest.mark.parametrize('removed', [False, True])
@pytest.mark.parametrize('lookup_status', [1, 125], ids=['missing', 'lookup-error'])
def test_restore_replay_refuses_unavailable_registered_data(platform, monkeypatch, custom_app_cli, capsys, removed, lookup_status):
	p = platform
	p.host.deploy(manifest())
	if removed:
		p.host.remove(p.host.record('first'))
	p.volumes['c0app-first-data'] = b'first-data'
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	p.host.restore()
	receipt = p.host.state / 'custom-app-restored-first.json'
	archive = p.host.exports / 'first.tar'
	receipt_before = receipt.read_bytes()
	record_before = p.host.record('first')
	if lookup_status == 1:
		p.volumes.clear()
	else:
		run = subprocess.run
		def fail_lookup(command, **options):
			if command == ['podman', 'volume', 'exists', 'c0app-first-data']:
				return SimpleNamespace(returncode=125)
			return run(command, **options)
		monkeypatch.setattr(subprocess, 'run', fail_lookup)
	volumes_before = dict(p.volumes)
	p.calls.clear()

	with pytest.raises(SystemExit) as failure:
		custom_app_cli('restore')

	assert failure.value.code == 1
	assert capsys.readouterr().err == 'registered_volume_unavailable\n'
	assert receipt.read_bytes() == receipt_before
	assert archive.read_bytes() == b'first-data'
	assert p.host.record('first') == record_before
	assert p.volumes == volumes_before and not p.running and not p.enabled
	assert not any(c[:3] in (['podman', 'volume', 'create'], ['podman', 'volume', 'import']) for c in p.calls)


def test_restore_replay_preflights_later_missing_volume_before_writing(platform, custom_app_cli, capsys):
	p = platform
	p.host.deploy(manifest())
	p.host.deploy(manifest('second'))
	p.volumes.update({'c0app-first-data': b'first-archive', 'c0app-second-data': b'second-archive'})
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	p.host.restore()

	p.host.stop(p.host.record('first'))
	p.volumes['c0app-first-data'] = b'first-current'
	del p.volumes['c0app-second-data']
	ports = p.host.state / 'custom-app-ports.json'
	ports.unlink()
	records = p.host.records()
	files = [*p.host.state.glob('custom-app-restored-*.json'), *p.host.exports.iterdir()]
	evidence = {path: path.read_bytes() for path in files}
	p.calls.clear()
	with pytest.raises(SystemExit) as failure:
		custom_app_cli('restore')

	assert failure.value.code == 1
	assert capsys.readouterr().err == 'registered_volume_unavailable\n'
	assert p.host.records() == records
	assert p.volumes == {'c0app-first-data': b'first-current'}
	assert {path: path.read_bytes() for path in files} == evidence
	assert not ports.exists()
	assert all(c[:3] in (['podman', 'volume', 'exists'], ['systemctl', '--user', 'is-active']) for c in p.calls)


def test_restore_preflights_later_unreceipted_volume_before_importing(platform, custom_app_cli, capsys):
	p = platform
	p.host.deploy(manifest())
	p.host.deploy(manifest('second'))
	p.volumes.update({'c0app-first-data': b'first-archive', 'c0app-second-data': b'second-archive'})
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	del p.volumes['c0app-first-data']
	p.volumes['c0app-second-data'] = b'preexisting-data'
	records = p.host.records()
	p.calls.clear()

	with pytest.raises(SystemExit) as failure:
		custom_app_cli('restore')

	assert failure.value.code == 1
	assert capsys.readouterr().err == 'restore_volume_exists\n'
	assert p.host.records() == records
	assert p.volumes == {'c0app-second-data': b'preexisting-data'}
	assert not list(p.host.state.glob('custom-app-restored-*.json'))
	assert all(c[:3] in (['podman', 'volume', 'exists'], ['systemctl', '--user', 'is-active']) for c in p.calls)


def test_corrupt_archive_rejected_before_any_volume_change(platform):
	p = platform
	p.host.deploy(manifest())
	p.host.quiesce('backup')
	p.host.export()
	(p.host.exports / 'first.tar').write_bytes(b'tampered')
	p.calls.clear()
	with pytest.raises(hosting.HostingError, match='checksum'):
		p.host.restore()
	assert not any(c[0] == 'podman' for c in p.calls)


def test_restore_never_overwrites_existing_unreceipted_volume(platform):
	p = platform
	p.host.deploy(manifest())
	p.host.quiesce('backup')
	p.host.export()
	with pytest.raises(hosting.HostingError, match='volume_exists'):
		p.host.restore()


def test_upgrade_allocates_extra_ports_without_replacing_c0_port(platform, monkeypatch):
	p = platform
	monkeypatch.delenv('TCP_PORTS_RANGE')
	calls = []
	p.agent.allocate_ports = lambda *a, **kw: calls.append((a, kw)) or (21000, 21031)
	assert p.host.port_pool() == list(range(21000, 21032))
	assert p.host.port_pool() == list(range(21000, 21032))
	assert calls == [((32, 'tcp'), {'keep_existing': True})]


def test_uncertain_port_allocation_cannot_blindly_allocate_again(platform, monkeypatch):
	p = platform
	monkeypatch.delenv('TCP_PORTS_RANGE')
	def allocate(*a, **kw):
		raise OSError('connection lost after allocation')
	p.agent.allocate_ports = allocate
	with pytest.raises(OSError):
		p.host.port_pool()
	with pytest.raises(hosting.HostingError, match='reconciliation'):
		p.host.port_pool()


def test_route_ownership_and_hostname_conflicts_do_not_overwrite(platform):
	p = platform
	p.host.deploy(manifest(hostname='one.example.test'))
	with pytest.raises(hosting.HostingError, match='hostname_in_use'):
		p.host.deploy(manifest('second', hostname='one.example.test'))
	p.routes['czero9-c0app-first']['url'] = 'http://127.0.0.1:9999'
	with pytest.raises(hosting.HostingError, match='ownership'):
		p.host.remove(p.host.record('first'))
	assert p.routes['czero9-c0app-first']['url'] == 'http://127.0.0.1:9999'


def test_private_secret_symlink_and_world_readable_file_rejected(platform, tmp_path):
	path = tmp_path / 'key'
	path.write_text('secret')
	path.chmod(0o644)
	with pytest.raises(hosting.HostingError, match='private_secret'):
		platform.host.stage(manifest(secrets={'TOKEN': 'key'}), tmp_path)
	path.chmod(0o600)
	(tmp_path / 'alias').symlink_to(path)
	with pytest.raises(hosting.HostingError, match='private_secret'):
		platform.host.stage(manifest(secrets={'TOKEN': 'alias'}), tmp_path)


def test_backup_fixed_paths_exclude_host_allocations_and_recovery_journal():
	paths = (ROOT / 'imageroot/etc/state-include.conf').read_text().splitlines()
	assert 'state/custom-apps' in paths and 'state/custom-app-backup' in paths
	assert 'state/custom-app-ports.json' not in paths
	assert 'state/custom-app-recovery.json' not in paths


def test_install_refuses_unregistered_volume(platform):
	p = platform
	p.volumes['c0app-first-data'] = b'unrelated data'
	with pytest.raises(hosting.HostingError, match='unregistered_volume'):
		p.host.deploy(manifest())
	assert p.volumes['c0app-first-data'] == b'unrelated data'
	assert not p.host.records()


def test_launcher_limits_mounts_and_keeps_private_values_out_of_arguments(platform, monkeypatch):
	from io import BytesIO
	p = platform
	p.host.deploy(manifest(environment={'PRIVATE_VALUE': 'synthetic-private-data'}))
	monkeypatch.setattr(hosting.urllib.request, 'build_opener', lambda *args: SimpleNamespace(open=lambda *a, **kw: BytesIO(b'{"status":"ok","service":"czero"}')))
	commands = []
	monkeypatch.setattr(hosting.os, 'execvp', lambda executable, command: commands.append(command))
	p.host.launch('first')
	command = commands[0]
	assert '--publish=127.0.0.1:20001:8080' in command
	assert '--network=c0app-first' in command
	assert '--cap-drop=ALL' in command and '--pids-limit=128' in command
	assert [v for v in command if v.startswith('--volume=')] == ['--volume=c0app-first-data:/data:Z']
	assert 'synthetic-private-data' not in ' '.join(command)
	assert not any(v in command for v in ('--privileged', '--network=host', '--env-host'))
	p.host.quiesce('backup')
	with pytest.raises(hosting.HostingError, match='maintenance_in_progress'):
		p.host.launch('first')


def test_start_command_reports_missing_registered_data(platform, custom_app_cli, capsys):
	p = platform
	p.host.deploy(manifest(hostname='first.example.org'))
	p.routes.clear()
	p.volumes.clear()
	p.calls.clear()

	with pytest.raises(SystemExit) as failure:
		custom_app_cli('start', 'first')

	assert failure.value.code == 1
	assert capsys.readouterr().err == 'registered_volume_unavailable\n'
	assert not p.routes and not p.running and not p.enabled
	assert not any(c[:3] == ['systemctl', '--user', 'start'] for c in p.calls)


def test_launcher_refuses_missing_registered_data(platform, monkeypatch, custom_app_cli, capsys):
	from io import BytesIO
	p = platform
	p.host.deploy(manifest())
	p.volumes.clear()
	monkeypatch.setattr(hosting.urllib.request, 'build_opener', lambda *args: SimpleNamespace(open=lambda *a, **kw: BytesIO(b'{"status":"ok","service":"czero"}')))
	commands = []
	monkeypatch.setattr(hosting.os, 'execvp', lambda executable, command: commands.append(command))

	with pytest.raises(SystemExit) as failure:
		custom_app_cli('launch', 'first')

	assert failure.value.code == 1
	assert capsys.readouterr().err == 'registered_volume_unavailable\n'
	assert not commands and not p.volumes


def test_recovery_waits_for_owner_then_restores_after_owner_exit(platform, monkeypatch):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.host.quiesce('backup')
	monkeypatch.setattr(hosting, 'Host', lambda: p.host)
	monkeypatch.setattr(sys, 'argv', ['czero-custom-app', 'recover', '--automatic'])
	hosting.main()
	assert p.host.recovery.exists() and not p.running
	journal = hosting.read_json(p.host.recovery)
	journal['identity'] = 'previous-boot'
	hosting.save(p.host.recovery, journal)
	hosting.main()
	assert not p.host.recovery.exists() and p.host.inspect('first')['ready']


def test_removed_application_restore_needs_no_image_and_keeps_data(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	p.volumes['c0app-first-data'] = b'retained after removal'
	p.host.remove(p.host.record('first'))
	p.fail.add(('systemctl', '--user', 'show', '--property=ActiveState', '--value', 'c0app-first.service'))
	p.host.quiesce('backup')
	p.host.export()
	p.host.recovery.unlink()
	p.volumes.clear()
	p.fail.add(('podman', 'pull', manifest()['image']))
	p.calls.clear()
	p.host.restore()
	assert p.volumes['c0app-first-data'] == b'retained after removal'
	assert p.host.inspect('first')['status'] == 'removed'
	assert not p.running and not p.enabled
	assert not (p.host.units / 'c0app-first.service').exists()
	assert not any(c[:2] == ['podman', 'pull'] for c in p.calls)


def test_update_never_recreates_missing_registered_data(platform):
	p = platform
	p.host.deploy(manifest(), start=True)
	before = p.host.record('first')
	p.volumes.clear()
	p.calls.clear()
	with pytest.raises(hosting.HostingError, match='registered_volume_unavailable'):
		p.host.deploy(manifest(), update=True)
	assert p.host.record('first') == before
	assert not p.volumes
	assert not any(c[:3] in (['podman', 'volume', 'create'], ['systemctl', '--user', 'stop']) for c in p.calls)


@pytest.fixture
def update_cli(platform, monkeypatch, capsys):
	lookup = {'channel': 'ci', 'digest': 'sha256:' + 'b' * 64}
	original = subprocess.run

	def run(command, **options):
		if Path(command[0]).name == 'czero-registry-digest':
			platform.calls.append(command)
			return SimpleNamespace(returncode=lookup.get('error', 0), stdout=json.dumps(lookup).encode())
		return original(command, **options)

	monkeypatch.setattr(subprocess, 'run', run)
	monkeypatch.setattr(hosting, 'Host', lambda: platform.host)

	def cli(*args):
		monkeypatch.setattr(sys, 'argv', ['czero-custom-app', *args])
		hosting.main()
		output = capsys.readouterr()
		return json.loads(output.out), output.err

	return cli, lookup


def test_hosted_update_preview_preserves_private_configuration(platform, update_cli, tmp_path):
	host = platform.host
	cli, lookup = update_cli
	secret = tmp_path / 'key'
	secret.write_text('synthetic-private-value\n')
	secret.chmod(0o600)
	original = manifest(secrets={'TOKEN': 'key'}, environment={'MODE': 'test'})
	host.deploy(original, tmp_path, start=True)
	previous = host.record('first')
	secret.unlink()
	platform.calls.clear()

	preview, journal = cli('check-updates')
	selected, = preview['applications']
	assert selected['channel'] == 'ci' and selected['outcome'] == 'update_available'
	assert host.record('first') == previous
	assert not any(call[:2] == ['podman', 'pull'] for call in platform.calls)
	assert not journal

	result, journal = cli('apply-updates')
	assert result['applications'] == [{**selected, 'outcome': 'updated'}]
	assert json.loads(journal) == result['applications'][0]
	assert 'synthetic-private-value' not in journal
	current = host.record('first')
	assert host.manifest(current) == {**original, 'image': selected['candidate_image']}
	assert platform.running == {host.unit('first')}
	new_env = host.root / 'first' / current['generation'] / 'environment'
	old_env = host.root / 'first' / previous['generation'] / 'environment'
	assert new_env.read_bytes() == old_env.read_bytes() == b'MODE=test\nTOKEN=synthetic-private-value\n'
	assert new_env.stat().st_mode & 0o777 == 0o600

	lookup['channel'] = 'release'
	platform.calls.clear()
	result, _ = cli('apply-updates')
	assert result['applications'][0]['outcome'] == 'unchanged'
	assert result['applications'][0]['channel'] == 'release'
	assert host.record('first') == current
	assert not any(call[:3] == ['systemctl', '--user', 'stop'] for call in platform.calls)


@pytest.mark.parametrize('command,expected', [('pin', 'pinned'), ('stop', 'stopped'), ('maintenance-begin', 'maintenance_deferred')])
def test_hosted_update_rechecks_registration_after_pull(platform, update_cli, monkeypatch, command, expected):
	host = platform.host
	cli, _ = update_cli
	host.deploy(manifest(), start=True)
	generation = host.record('first')['generation']
	original = subprocess.run

	def run(args, **options):
		if args[:2] == ['podman', 'pull']:
			with host.locked():
				if command == 'pin':
					host.set_pin('first', True)
				elif command == 'stop':
					host.stop(host.record('first'))
				else:
					host.quiesce('update')
		return original(args, **options)

	monkeypatch.setattr(subprocess, 'run', run)
	result, _ = cli('apply-updates')
	assert result['applications'][0]['outcome'] == expected
	assert host.record('first')['generation'] == generation
	if command == 'pin':
		assert cli('unpin', 'first')[0]['pinned'] is False
	elif command == 'maintenance-begin':
		assert cli('apply-updates')[0] == {'outcome': 'deferred', 'reason': 'maintenance_recovery_required', 'applications': []}


def test_hosted_update_failure_suspends_only_one_app(platform, update_cli, monkeypatch):
	host = platform.host
	cli, _ = update_cli
	for app in ('first', 'second'):
		host.deploy(manifest(app), start=True)
	previous_ready = host.ready
	monkeypatch.setattr(host, 'ready', lambda record, seconds=60: record['id'] == 'second' and previous_ready(record, seconds))

	result, _ = cli('apply-updates')
	first, second = result['applications']
	assert first['outcome'] == 'error' and first['reason'] == 'application_not_ready'
	assert second['outcome'] == 'updated'
	assert host.inspect('first')['update_failed_image'] == first['candidate_image']
	assert host.inspect('second')['update_failed_image'] is None
	result, _ = cli('apply-updates')
	assert [item['outcome'] for item in result['applications']] == ['suspended', 'unchanged']

	host.quiesce('backup')
	host.export()
	host.recovery.unlink()
	platform.volumes.clear()
	host.restore()
	assert host.inspect('first')['update_failed_image'] == first['candidate_image']
	assert not host.inspect('first')['running']

	monkeypatch.setattr(host, 'ready', previous_ready)
	assert cli('start', 'first')[0]['update_failed_image'] is None


@pytest.mark.parametrize('lookup,expected', [({'channel': '', 'digest': ''}, 'tags_absent'),
	({'channel': 'release', 'digest': '', 'error': 1}, 'error')])
def test_hosted_update_fail_closed(platform, update_cli, lookup, expected):
	host = platform.host
	cli, selected = update_cli
	selected.update(lookup)
	host.deploy(manifest(), start=True)
	previous = host.record('first')
	platform.calls.clear()
	result, _ = cli('apply-updates')
	assert result['applications'][0]['outcome'] == expected
	assert not any(call[:2] == ['podman', 'pull'] for call in platform.calls)
	assert host.record('first') == previous


def test_hosted_update_pin_survives_manual_replacement_and_restore(platform, update_cli):
	host = platform.host
	cli, _ = update_cli
	app = manifest()
	host.deploy(app, start=True)
	assert cli('pin', 'first')[0]['pinned']
	assert host.deploy({**app, 'image': app['image'].replace('a' * 64, 'c' * 64)}, update=True)['pinned']
	host.quiesce('backup')
	host.export()
	host.recovery.unlink()
	platform.volumes.clear()
	host.restore()
	restored = host.inspect('first')
	assert restored['pinned'] and not restored['enabled'] and not restored['running']
	assert cli('check-updates')[0]['applications'][0]['outcome'] == 'pinned'
