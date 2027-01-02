#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic native fixture, called only inside the disposable Robot module."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, str(Path(os.environ['AGENT_INSTALL_DIR']) / 'bin'))
import czero_custom_apps as hosting

OLD = 'docker.io/nginxinc/nginx-unprivileged@sha256:c97ff0bf7cbae369953c6da1232ec14ad9f971d66360c5698db0856a4cd657a0'
NEW = 'docker.io/nginxinc/nginx-unprivileged@sha256:5aea7cc516b419e3526f47dd1531be31a56a046cfe44754d94f9383e13e2ee99'
APPS = ('acceptance-one', 'acceptance-two')
REGISTRY = 'docker.io/library/registry@sha256:6c5666b861f3505b116bb9aa9b25175e71210414bd010d92035ff64018f9457e'
UPDATES_TIMER = 'czero-custom-app-updates.timer'
UPDATES_SERVICE = 'czero-custom-app-updates.service'
host = hosting.Host()


def check(condition, message):
	# Robot may run the probe with Python optimizations enabled.
	if not condition:
		raise AssertionError(message)


def verify(restored=False):
	results = [host.inspect(app) for app in APPS]
	check(results[0]['port'] != results[1]['port'], 'fixture apps share a port')
	check(results[0]['image'] == NEW and results[1]['image'] == OLD, 'fixture image identities did not match')
	check(results[0]['ready'] == (not restored), 'unexpected readiness for the updated fixture')
	if restored:
		for app, result in zip(APPS, results):
			check(not result['running'], f'{app} is running before explicit start')
			properties = hosting.run('systemctl', '--user', 'show',
				'--property=ActiveState', '--property=UnitFileState', host.unit(app)).splitlines()
			active_states = [line for line in properties if line.startswith(b'ActiveState=')]
			unit_states = [line for line in properties if line.startswith(b'UnitFileState=')]
			check(active_states == [b'ActiveState=inactive'], f'{app} must be inactive before explicit start')
			check(unit_states == [b'UnitFileState=disabled'], f'{app} must be disabled before explicit start')
			# An inactive unit does not establish that its container has stopped.
			container_states = hosting.run('podman', 'ps', '--all', '--filter', f'name=^{host.name(app)}$',
				'--format', '{{.State}}').splitlines()
			check(container_states in ([], [b'created'], [b'exited'], [b'stopped']),
				f'{app} container must be stopped before explicit start')
		hosting.run('systemctl', '--user', 'is-enabled', UPDATES_TIMER)
		hosting.run('systemctl', '--user', 'is-active', UPDATES_TIMER)
		check(results[0]['pinned'], 'restored fixture lost its update pin')
		check(not any(result['enabled'] for result in results), 'restored fixture registration is enabled')
		for app in APPS:
			host.start(host.record(app))
	else:
		check(not results[1]['running'], 'stopped fixture is running')
	for app in APPS:
		if not hosting.active(host.unit(app)):
			host.start(host.record(app))
		data = hosting.run('podman', 'exec', host.name(app), 'cat', '/usr/share/nginx/html/retained.txt')
		check(data.strip() == app.encode(), f'{app} retained data did not match')
		environment = hosting.run('podman', 'exec', host.name(app), 'printenv', 'SYNTHETIC_NAME')
		check(environment.strip() == app.encode(), f'{app} retained environment did not match')
		host.stop(host.record(app))
	if not restored:
		host.start(host.record(APPS[0]))


def exercise_updates():
	app = 'acceptance-timer'
	registry = 'c0-update-fixture-registry'
	unit_directory = host.units / (UPDATES_TIMER + '.d')
	timer_override = unit_directory / '90-acceptance.conf'
	config_home = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
	registries = config_home / 'containers/registries.conf.d'
	registry_override = registries / '90-c0-acceptance.conf'
	check(not any(path.exists() or path.is_symlink() for path in (timer_override, registry_override)),
		'fixture override already exists')
	registries.mkdir(parents=True, exist_ok=True)
	hosting.run('systemctl', '--user', 'is-enabled', UPDATES_TIMER)
	hosting.run('systemctl', '--user', 'is-active', UPDATES_TIMER)
	hosting.run('czero-custom-app', 'pin', APPS[0])
	created_overrides = []
	hosting.run('podman', 'run', '--detach', '--rm', '--name', registry, '--publish=127.0.0.1::5000', REGISTRY)
	try:
		address = hosting.run('podman', 'port', registry, '5000/tcp').decode().strip()
		hosting.run('curl', '--fail', '--silent', '--retry', '10', '--retry-connrefused', '--retry-delay', '1', 'http://' + address + '/v2/')
		with registry_override.open('x') as file:
			created_overrides.append(registry_override)
			file.write(f'[[registry]]\nlocation = "{address}"\ninsecure = true\n')
		repository = address + '/acceptance/image'
		with tempfile.TemporaryDirectory(dir=host.state) as temporary:
			directory = Path(temporary)
			def push(image, channel):
				path = directory / 'digest'
				hosting.run('podman', 'push', '--digestfile', str(path), image, 'docker://' + repository + ':' + channel)
				return repository + '@' + path.read_text().strip()

			previous = push(OLD, 'base')
			candidate = push(NEW, 'ci')
			secret_path = directory / 'secret'
			secret_path.write_text('synthetic-private-value\n')
			secret_path.chmod(0o600)
			manifest = {**host.manifest(host.record(APPS[0])), 'id': app, 'image': previous, 'secrets': {'PRIVATE_VALUE': 'secret'}}
			manifest_path = directory / 'manifest.json'
			hosting.save(manifest_path, manifest)
			hosting.run('czero-custom-app', 'install', str(manifest_path), '--secrets-dir', str(directory), '--start')
		# An operator's source secret files can be deleted immediately after install.
		def preview():
			result = json.loads(hosting.run('czero-custom-app', 'check-updates'))
			return next(row for row in result['applications'] if row['id'] == app)

		selected = preview()
		check(selected['channel'] == 'ci' and selected['candidate_image'] == candidate,
			'update preview did not select the fixture CI image')
		hosting.run('systemctl', '--user', 'stop', UPDATES_TIMER)
		unit_directory.mkdir(exist_ok=True)
		with timer_override.open('x') as file:
			created_overrides.append(timer_override)
			file.write('[Timer]\nOnCalendar=\nOnActiveSec=2s\nRandomizedDelaySec=0\n')
		hosting.run('systemctl', '--user', 'daemon-reload')
		before = hosting.run('systemctl', '--user', 'show', '--property=LastTriggerUSec', '--value', UPDATES_TIMER)
		hosting.run('systemctl', '--user', 'start', UPDATES_TIMER)
		deadline = time.monotonic() + 85
		while time.monotonic() < deadline:
			current = host.inspect(app)
			if current['image'] == candidate and current['status'] == 'running' and current['ready']:
				state = hosting.run('systemctl', '--user', 'show', '--property=ActiveState', '--value', UPDATES_SERVICE).strip()
				if state == b'inactive':
					break
			time.sleep(1)
		else:
			raise AssertionError('nightly timer did not replace the fixture')
		triggered = hosting.run('systemctl', '--user', 'show', '--property=LastTriggerUSec', '--value', UPDATES_TIMER)
		check(triggered != before and triggered.strip() not in {b'', b'n/a'}, 'timer trigger did not advance')
		# Podman may report a different digest for the same locally stored image
		# when it was previously pulled from another repository.
		image_name, image_id = hosting.run('podman', 'container', 'inspect', '--format', '{{.ImageName}} {{.Image}}', host.name(app)).decode().split()
		candidate_id = hosting.run('podman', 'image', 'inspect', '--format', '{{.Id}}', candidate).decode().strip()
		check(image_name == candidate and image_id == candidate_id, 'container did not launch the selected repository digest')
		private_environment = hosting.run('podman', 'exec', host.name(app), 'printenv', 'PRIVATE_VALUE')
		check(private_environment.strip() == b'synthetic-private-value', 'private environment was lost')
		service_result = hosting.run('systemctl', '--user', 'show', '--property=Result', '--value', UPDATES_SERVICE)
		check(service_result.strip() == b'success', 'updater service did not succeed')
		manifest_url = 'http://' + address + '/v2/acceptance/image/manifests/'
		accept = ', '.join(('application/vnd.docker.distribution.manifest.v2+json', 'application/vnd.docker.distribution.manifest.list.v2+json',
			'application/vnd.oci.image.manifest.v1+json', 'application/vnd.oci.image.index.v1+json'))
		with urllib.request.urlopen(urllib.request.Request(manifest_url + candidate.split('@')[1], headers={'Accept': accept}), timeout=10) as response:
			blob = response.read()
			media_type = response.headers['Content-Type']
		with urllib.request.urlopen(urllib.request.Request(manifest_url + 'release', data=blob, headers={'Content-Type': media_type}, method='PUT'), timeout=10) as response:
			check(response.headers['Docker-Content-Digest'] == candidate.split('@')[1],
				'registry promotion returned an unexpected digest')
		promoted = preview()
		check(promoted['channel'] == 'release' and promoted['outcome'] == 'unchanged', 'promotion changed the image identity')
		return candidate
	finally:
		try:
			hosting.run('systemctl', '--user', 'stop', UPDATES_TIMER, UPDATES_SERVICE)
			if (host.root / app / 'record.json').exists():
				hosting.run('czero-custom-app', 'remove', app)
		finally:
			for override in reversed(created_overrides):
				override.unlink(missing_ok=True)
			hosting.run('podman', 'rm', '--force', '--ignore', registry)
			hosting.run('systemctl', '--user', 'daemon-reload')
			hosting.run('systemctl', '--user', 'start', UPDATES_TIMER)


phase = sys.argv[1]
result = {'phase': phase, 'verified': True}
try:
	if phase == 'seed':
		with host.locked():
			check(not host.records(), 'fixture requires a clean disposable registry')
			for app in APPS:
				manifest = {'version': 1, 'id': app, 'image': OLD, 'http_port': 8080,
					'readiness_path': '/', 'data_path': '/usr/share/nginx/html', 'memory_mb': 128,
					'pids_limit': 128, 'shutdown_seconds': 15, 'environment': {'SYNTHETIC_NAME': app}}
				host.deploy(manifest, start=True)
				hosting.run('podman', 'exec', '--user=0', host.name(app), 'sh', '-c', 'printf "%s" "$SYNTHETIC_NAME" > /usr/share/nginx/html/retained.txt')
			host.stop(host.record(APPS[1]))
			manifest = host.manifest(host.record(APPS[0]))
			manifest['image'] = NEW
			host.deploy(manifest, update=True)
			verify()
	elif phase == 'verify':
		with host.locked():
			verify()
	elif phase == 'updates':
		result['candidate_image'] = exercise_updates()
	elif phase == 'restored':
		with host.locked():
			verify(restored=True)
	elif phase == 'backup-failure':
		class SyntheticExportFailure(OSError):
			pass

		original = subprocess.run
		def fail_export(command, **options):
			if command[:3] == ['podman', 'volume', 'export']:
				raise SyntheticExportFailure('synthetic full backup filesystem')
			return original(command, **options)
		subprocess.run = fail_export
		try:
			try:
				runpy.run_path(str(Path(os.environ['AGENT_INSTALL_DIR']) / 'bin/module-dump-state'))
			except SyntheticExportFailure:
				pass
			else:
				raise AssertionError('expected synthetic backup failure')
		finally:
			subprocess.run = original
		check(not host.recovery.exists(), 'backup failure left a recovery record')
		check(host.inspect(APPS[0])['ready'], 'backup failure did not restore readiness')
	elif phase == 'interrupt':
		# Returning before cleanup simulates loss of the native backup parent process.
		runpy.run_path(str(Path(os.environ['AGENT_INSTALL_DIR']) / 'bin/module-dump-state'))
		check(host.recovery.exists(), 'interrupted backup did not leave a recovery record')
		check(not any(host.inspect(app)['running'] for app in APPS), 'interrupted backup left an application running')
	else:
		raise ValueError('unknown fixture phase')
	print(json.dumps(result))
except Exception as error:
	print(json.dumps({"phase": phase, "error": str(error) if isinstance(error, hosting.HostingError) else type(error).__name__}))
	raise
