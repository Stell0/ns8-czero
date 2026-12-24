# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""NS8 operator-only custom application hosting. No knowledge API bindings."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import time
import urllib.request
import uuid

CONTRACT = {'version': 1, 'containers_per_app': 1, 'volumes_per_app': 1, 'max_apps': 32}
IDENTIFIER = re.compile(r'[a-z][a-z0-9-]{0,31}\Z')
IMAGE = re.compile(r'[a-z0-9][a-z0-9.:-]*/[a-z0-9][a-z0-9_./-]*@sha256:[a-f0-9]{64}\Z')
KEY = re.compile(r'[A-Z_][A-Z0-9_]{0,127}\Z')
DEFERRED_RESTORE_STATUSES = {'restored_stopped', 'image_unavailable'}
RESUMABLE_UNIT_STATES = {b'active', b'activating', b'reloading'}
DEPLOYMENT_VOLUME_LABEL = 'io.czero.deployment'


class HostingError(Exception):
	pass


def require(condition, reason):
	if not condition:
		raise HostingError(reason)


def identifier(value):
	require(isinstance(value, str) and IDENTIFIER.fullmatch(value), 'invalid_application_id')
	return value


def validate(manifest):
	required = {'version', 'id', 'image', 'http_port', 'readiness_path', 'data_path', 'memory_mb', 'pids_limit', 'shutdown_seconds'}
	require(isinstance(manifest, dict) and required <= manifest.keys() and not manifest.keys() - required - {'hostname', 'environment', 'secrets', 'grafana_dashboard'}, 'invalid_manifest_fields')
	if 'grafana_dashboard' in manifest:
		dashboard = manifest['grafana_dashboard']
		require(isinstance(dashboard, dict) and isinstance(dashboard.get('title'), str)
			and 0 < len(dashboard['title']) <= 128 and isinstance(dashboard.get('panels'), list), 'invalid_grafana_dashboard')
		try:
			serialized = json.dumps(dashboard, allow_nan=False)
		except ValueError:
			raise HostingError('invalid_grafana_dashboard') from None
		require(len(serialized) <= 262144, 'invalid_grafana_dashboard')
	require(type(manifest['version']) is int and manifest['version'] == 1, 'unsupported_contract')
	identifier(manifest['id'])
	require(isinstance(manifest['image'], str) and IMAGE.fullmatch(manifest['image']), 'digest_required')
	for key, low, high in [('http_port', 1, 65535), ('memory_mb', 32, 1048576), ('pids_limit', 16, 65536), ('shutdown_seconds', 1, 300)]:
		require(type(manifest[key]) is int and low <= manifest[key] <= high, 'invalid_' + key)
	path = manifest['data_path']
	require(isinstance(path, str) and re.fullmatch(r'/[a-zA-Z0-9_/-]+', path) and '..' not in PurePosixPath(path).parts and str(PurePosixPath(path)) == path, 'invalid_data_path')
	require(path not in {'/', '/etc', '/proc', '/sys', '/dev', '/run', '/usr', '/bin', '/lib', '/tmp'}, 'reserved_data_path')
	require(isinstance(manifest['readiness_path'], str) and re.fullmatch(r'/(?!/)[a-zA-Z0-9_./-]*', manifest['readiness_path']) and '..' not in PurePosixPath(manifest['readiness_path']).parts, 'invalid_readiness_path')
	host = manifest.get('hostname')
	if host is not None:
		require(isinstance(host, str) and len(host) <= 253 and '.' in host and all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', part) for part in host.split('.')), 'invalid_hostname')
	for field in ('environment', 'secrets'):
		values = manifest.get(field, {})
		require(isinstance(values, dict) and len(values) <= 128, 'invalid_' + field)
		for key, value in values.items():
			require(KEY.fullmatch(key) and isinstance(value, str) and len(value) <= 65536 and not any(char in value for char in '\r\n\0'), 'invalid_' + field)
			if field == 'secrets':
				require(re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}', value) and value not in {'.', '..'}, 'invalid_secret_reference')
	require(not manifest.get('environment', {}).keys() & manifest.get('secrets', {}).keys(), 'duplicate_environment_key')
	return manifest


def read_json(path):
	require(not path.is_symlink() and not path.parent.is_symlink() and path.is_file(), 'regular_configuration_required')
	require(path.stat().st_size <= 1024 * 1024, 'configuration_too_large')
	return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
	save_text(path, json.dumps(value, sort_keys=True) + '\n')


def sync_directory(path):
	directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
	try:
		os.fsync(directory)
	finally:
		os.close(directory)


def save_text(path, text):
	path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
	temporary = path.with_name('.' + path.name + '-' + uuid.uuid4().hex)
	try:
		# Preserve escaped surrogates from JSON inputs while writing ordinary UTF-8 directly.
		with temporary.open('x', encoding='utf-8', errors='backslashreplace') as output:
			os.chmod(temporary, 0o600)
			output.write(text)
			output.flush()
			os.fsync(output.fileno())
		os.replace(temporary, path)
		sync_directory(path.parent)
	finally:
		temporary.unlink(missing_ok=True)


def run(*command, **options):
	# Neither private environment nor command output is printed on failure.
	result = subprocess.run(list(command), stdout=options.pop('stdout', subprocess.PIPE), stderr=subprocess.PIPE, timeout=options.pop('timeout', 600), **options)
	require(result.returncode == 0, 'command_failed_' + Path(command[0]).name)
	return result.stdout


def active(unit):
	return subprocess.run(['systemctl', '--user', 'is-active', '--quiet', unit], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def process_identity(pid):
	try:
		return Path('/proc/sys/kernel/random/boot_id').read_text().strip() + ':' + Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[19]
	except OSError:
		return None


def deployment_owner():
	pid = os.getpid()
	identity = process_identity(pid)
	require(identity is not None, 'deployment_owner_unavailable')
	return {'owner': pid, 'identity': identity}


class Host:
	def __init__(self, state=None, units=None):
		self.state = Path(state or os.environ['AGENT_STATE_DIR'])
		self.root = self.state / 'custom-apps'
		self.units = Path(units or Path.home() / '.config/systemd/user')
		self.recovery = self.state / 'custom-app-recovery.json'
		self.exports = self.state / 'custom-app-backup'
		self.module = os.environ.get('MODULE_ID', '')

	@contextmanager
	def locked(self, recovery=False):
		require(not self.root.is_symlink(), 'symlink_rejected')
		self.root.mkdir(mode=0o700, exist_ok=True)
		with (self.state / 'custom-apps.lock').open('a') as lock:
			os.chmod(lock.name, 0o600)
			fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
			require(recovery or not self.recovery.exists(), 'maintenance_recovery_required')
			yield

	def records(self):
		return [self.record(p.parent.name) for p in sorted(self.root.glob('*/record.json'))]

	def record(self, app):
		identifier(app)
		path = self.root / app
		require(not path.is_symlink(), 'symlink_rejected')
		return read_json(path / 'record.json')

	def write(self, record):
		save(self.root / identifier(record['id']) / 'record.json', record)

	def manifest(self, record):
		generation = record['generation']
		require(re.fullmatch(r'[a-f0-9]{32}', generation), 'invalid_generation')
		return validate(read_json(self.root / identifier(record['id']) / generation / 'manifest.json'))

	def name(self, app):
		return 'c0app-' + identifier(app)

	def unit(self, app):
		return self.name(app) + '.service'

	def volume_status(self, app):
		return subprocess.run(['podman', 'volume', 'exists', self.name(app) + '-data'],
			stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode

	def port_pool(self):
		path = self.state / 'custom-app-ports.json'
		if path.exists():
			data = read_json(path)
			require(data.get('module') == self.module and data.get('status') == 'allocated', 'port_allocation_requires_reconciliation')
			return data['ports']
		allocation = os.environ.get('TCP_PORTS_RANGE', '')
		if allocation:
			start, end = map(int, allocation.split('-'))
			ports = [port for port in range(start, end + 1) if port != int(os.environ['TCP_PORT'])]
			require(len(ports) >= CONTRACT['max_apps'], 'insufficient_platform_ports')
		else:
			# Existing C0 installations retain their original TCP_PORT during upgrade.
			import agent
			save(path, {'module': self.module, 'status': 'allocating'})
			start, end = agent.allocate_ports(CONTRACT['max_apps'], 'tcp', keep_existing=True)
			ports = list(range(start, end + 1))
			require(len(ports) == CONTRACT['max_apps'] and int(os.environ['TCP_PORT']) not in ports, 'invalid_platform_allocation')
		save(path, {'module': self.module, 'status': 'allocated', 'ports': ports})
		return ports

	def route(self, record, manifest, remove=False):
		import agent
		require(re.fullmatch(r'[a-z][a-z0-9]*[0-9]+', self.module), 'invalid_module_identity')
		instance = self.module + '-' + self.name(record['id'])
		target = agent.resolve_agent_id('traefik@node')
		def call(action, data):
			response = agent.tasks.run(agent_id=target, action=action, data=data, extra={'isNotificationHidden': True})
			require(response['exit_code'] == 0, 'route_operation_failed')
			return response.get('output') or {}
		current = call('get-route', {'instance': instance})
		expected = 'http://127.0.0.1:' + str(record['port'])
		require(not current or current.get('url') == expected, 'route_ownership_conflict')
		if remove or not manifest.get('hostname'):
			if current:
				call('delete-route', {'instance': instance})
			return
		hostname = manifest['hostname']
		require(current.get('host') == hostname or not agent.http_route_in_use(domain=hostname), 'hostname_in_use')
		call('set-route', {'instance': instance, 'host': hostname, 'path': None, 'url': expected, 'http2https': True, 'lets_encrypt': True, 'lets_encrypt_check': True})

	def generate(self, record):
		manifest = self.manifest(record)
		self.units.mkdir(parents=True, exist_ok=True)
		unit = self.units / self.unit(record['id'])
		require(not unit.is_symlink(), 'symlink_rejected')
		# Only validated identifiers enter unit syntax; private values stay in files.
		save_text(unit, '[Unit]\nDescription=C0 custom application ' + record['id'] + '\nWants=czero.service\nAfter=czero.service\n\n[Service]\nType=simple\nExecStart=/usr/local/bin/runagent czero-custom-app launch ' + record['id'] + '\nExecStop=/usr/bin/podman stop --ignore --time=' + str(manifest['shutdown_seconds']) + ' ' + self.name(record['id']) + '\nRestart=on-failure\nRestartSec=10\nTimeoutStopSec=' + str(manifest['shutdown_seconds'] + 15) + '\nSyslogIdentifier=' + self.name(record['id']) + '\n\n[Install]\nWantedBy=default.target\n')

	def sync_dashboards(self, records=None, *, pending_only=False):
		"""Reconcile operator dashboards in this module's own namespace."""
		managed = [record for record in (self.records() if records is None else records)
			if record.get('dashboard_managed') and (not pending_only or record.get('dashboard_pending'))]
		if not managed:
			return
		import agent
		require(re.fullmatch(r'[a-z][a-z0-9]*[0-9]+', self.module), 'invalid_module_identity')
		namespace = 'module/' + self.module
		key = namespace + '/metrics_dashboards'
		dashboards = [(record['id'], None if record['status'] == 'removed'
			else self.manifest(record).get('grafana_dashboard')) for record in managed]
		pending = False
		try:
			with agent.redis_connect(privileged=True, socket_connect_timeout=2, socket_timeout=2).pipeline() as pipe:
				for app, dashboard in dashboards:
					name = self.name(app)
					if dashboard is None:
						pipe.hdel(key, name)
					else:
						# NS8 Metrics provisions dashboards from all modules in one folder.
						uid = hashlib.sha256((namespace + '/' + name).encode()).hexdigest()[:32]
						title = f'{self.module}/{app}: {dashboard["title"]}'[:128]
						pipe.hset(key, name, json.dumps({**dashboard, 'id': None, 'uid': uid, 'title': title}))
				pipe.publish(namespace + '/event/metrics-dashboard-changed', '{}')
				pipe.execute()
		except Exception:
			pending = True
			print('Grafana registration changes pending', file=sys.stderr)
		for record in managed:
			if pending != record.get('dashboard_pending', False):
				record['dashboard_pending'] = pending
				self.write(record)

	def stage(self, manifest, secrets_dir, *, private_environment=None, generation=None):
		manifest = validate(manifest)
		generation = generation or uuid.uuid4().hex
		require(not (self.root / manifest['id']).is_symlink(), 'symlink_rejected')
		directory = self.root / manifest['id'] / generation
		directory.mkdir(parents=True, mode=0o700)
		try:
			# Validate the stored bytes before replacing registration or stopping an app.
			serialized = json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
			save_text(directory / 'manifest.json', serialized)
			self.manifest({'id': manifest['id'], 'generation': generation})
			with (directory / 'environment').open('xb') as output:
				os.chmod(output.name, 0o600)
				if private_environment is not None:
					mode = private_environment.lstat().st_mode
					require(stat.S_ISREG(mode) and mode & 0o077 == 0, 'private_environment_required')
					with private_environment.open('rb') as source:
						shutil.copyfileobj(source, output)
				else:
					environment = dict(manifest.get('environment', {}))
					for key, filename in manifest.get('secrets', {}).items():
						require(secrets_dir is not None, 'secret_directory_required')
						path = Path(secrets_dir) / filename
						require(not path.is_symlink() and path.is_file() and path.stat().st_mode & 0o077 == 0 and path.stat().st_size <= 65536, 'private_secret_file_required')
						value = path.read_text().rstrip('\n')
						require(value and not any(c in value for c in '\r\n\0'), 'invalid_secret_value')
						environment[key] = value
					output.write(''.join(key + '=' + value + '\n' for key, value in sorted(environment.items())).encode())
				output.flush()
				os.fsync(output.fileno())
			# The installation journal may need this generation after a host restart.
			for parent in (directory, directory.parent, self.root):
				sync_directory(parent)
		except BaseException:
			shutil.rmtree(directory)
			raise
		return generation

	def unit_enablement(self, unit):
		return run('systemctl', '--user', 'show', '--property=UnitFileState', '--value', unit).decode().strip()

	def disarm_deployment_unit(self, unit, *, stop=False):
		# Persistent enablement can hide separate runtime links in UnitFileState.
		run('systemctl', '--user', 'disable', '--runtime', unit)
		stop_option = ('--now',) if stop else ()
		run('systemctl', '--user', 'disable', *stop_option, unit)
		require(self.unit_enablement(unit) == 'disabled', 'application_disarm_failed')

	def finish_deployment_journal(self):
		self.recovery.unlink()
		sync_directory(self.recovery.parent)

	def deploy(self, manifest, secrets_dir=None, update=False, start=False, *, unattended=False):
		manifest = validate(manifest)
		require(not self.recovery.exists(), 'maintenance_recovery_required')
		owner = deployment_owner()
		app = manifest['id']
		directory = self.root / app
		require(not directory.is_symlink(), 'symlink_rejected')
		path = directory / 'record.json'
		previous = self.record(app) if path.exists() else None
		require(bool(previous and previous['status'] != 'removed') == update, 'application_missing' if update else 'application_already_registered')
		if previous:
			require(self.manifest(previous)['data_path'] == manifest['data_path'], 'data_mount_change_forbidden')
		else:
			require(len(self.records()) < CONTRACT['max_apps'], 'application_capacity_exceeded')
		exists = self.volume_status(app)
		require(exists == (0 if previous else 1), 'registered_volume_unavailable' if previous else 'unregistered_volume_exists')
		if previous:
			port = previous['port']
		else:
			used = {item['port'] for item in self.records()}
			port = next((p for p in self.port_pool() if p not in used), None)
			require(port is not None, 'application_port_unavailable')
		generation = uuid.uuid4().hex
		require(not (directory / generation).exists(), 'deployment_generation_exists')
		previous_generation = previous['generation'] if previous else None
		record = {'id': app, 'generation': generation, 'port': port, 'enabled': False,
			'status': 'deploying', 'previous_generation': previous_generation}
		for key in ('pinned', 'update_failed_image'):
			if previous and key in previous:
				record[key] = previous[key]
		if unattended:
			# Persist suspension before the new image can migrate its data volume.
			record['update_failed_image'] = manifest['image']
		route_deferred = update and (previous['status'] in DEFERRED_RESTORE_STATUSES or previous.get('route_deferred'))
		if route_deferred:
			# Keep the restore intent while the status records deployment progress or failure.
			record['route_deferred'] = True
		if 'grafana_dashboard' in manifest or (previous and previous.get('dashboard_managed')):
			record['dashboard_managed'] = True
			record['dashboard_pending'] = True
		should_start = previous['enabled'] if update else start
		journal = {'kind': 'deployment', **owner,
			'app': app, 'generation': generation, 'previous_generation': previous_generation, 'port': port}
		unit = self.unit(app)
		try:
			save(self.recovery, journal)
			private_environment = directory / previous_generation / 'environment' if unattended else None
			self.stage(manifest, secrets_dir, private_environment=private_environment, generation=generation)
			if not unattended:
				run('podman', 'pull', manifest['image'])
			if unattended and not active(unit):
				self.recover_deployment(journal)
				return None
			if previous:
				save(directory / previous_generation / 'deployment.json', previous)
			if update:
				state = run('systemctl', '--user', 'show', '--property=ActiveState', '--value', unit).strip()
				enablement = self.unit_enablement(unit)
				require(enablement in {'enabled', 'enabled-runtime', 'disabled'}, 'application_enablement_unavailable')
				journal['previous_runtime'] = {'running': state in RESUMABLE_UNIT_STATES, 'enablement': enablement}
				save(self.recovery, journal)
				# Disarm the unit before it can read the replacement registration.
				run('systemctl', '--user', 'stop', unit)
				self.disarm_deployment_unit(unit)
			elif not previous:
				journal['creating_volume'] = True
				save(self.recovery, journal)
				run('podman', 'volume', 'create', '--label=' + DEPLOYMENT_VOLUME_LABEL + '=' + generation, self.name(app) + '-data')
			self.write(record)
			self.generate(record)
			run('systemctl', '--user', 'daemon-reload')
			if not route_deferred:
				self.route(record, manifest)
			if should_start:
				journal['launch_generation'] = generation
				save(self.recovery, journal)
				self.start(record)
			else:
				record['status'] = 'restored_stopped' if route_deferred else 'stopped'
				record.pop('update_failed_image', None)
				self.write(record)
				self.sync_dashboards([record])
			self.finish_deployment_journal()
		except BaseException:
			if self.recovery.exists():
				try:
					self.recover_deployment(read_json(self.recovery))
				except Exception:
					print('deployment_recovery_required', file=sys.stderr)
			raise
		return self.inspect(app)

	def recover_deployment(self, journal):
		app = identifier(journal['app'])
		generation = journal['generation']
		require(re.fullmatch(r'[a-f0-9]{32}', generation), 'invalid_generation')
		directory = self.root / app
		require(not directory.is_symlink(), 'symlink_rejected')
		record = self.record(app) if (directory / 'record.json').exists() else None
		selected = record['generation'] if record else None
		if selected == generation:
			# Publication may have succeeded despite an error from its final fsync.
			# Once published, the candidate may have written data.
			if record['status'] == 'deploying':
				if journal.pop('launch_generation', None) is not None:
					save(self.recovery, journal)
				self.generate(record)
				self.disarm_deployment_unit(self.unit(app), stop=True)
				record.update(status='deployment_failed', enabled=False)
				self.write(record)
		else:
			require(selected == journal['previous_generation'], 'deployment_registration_changed')
			if self.retain_interrupted_install(journal):
				self.finish_deployment_journal()
				return
			runtime = journal.get('previous_runtime')
			if runtime:
				unit = self.unit(app)
				if runtime['running']:
					journal.update(deployment_owner(), launch_generation=selected)
					save(self.recovery, journal)
					run('systemctl', '--user', 'start', unit)
					require(self.ready(record), 'application_not_ready')
				if runtime['enablement'] == 'enabled':
					run('systemctl', '--user', 'enable', unit)
				elif runtime['enablement'] == 'enabled-runtime':
					run('systemctl', '--user', 'enable', '--runtime', unit)
			staged = directory / generation
			if staged.exists():
				shutil.rmtree(staged)
			if directory.exists():
				# Retry the sync even if a prior recovery already removed the generation.
				sync_directory(directory)
		self.finish_deployment_journal()

	def retain_interrupted_install(self, journal):
		if not journal.get('creating_volume'):
			return False
		app, generation = journal['app'], journal['generation']
		status = self.volume_status(app)
		require(status in (0, 1), 'registered_volume_unavailable')
		if status == 1:
			return False
		volume = self.name(app) + '-data'
		template = '{{.Name}} {{index .Labels "' + DEPLOYMENT_VOLUME_LABEL + '"}}'
		owner = run('podman', 'volume', 'inspect', '--format', template, volume).decode().strip()
		if owner != volume + ' ' + generation:
			return False
		# Preserve proven app storage under a retained registration for a normal install retry.
		record = {'id': app, 'generation': generation, 'port': journal['port'],
			'enabled': False, 'status': 'removed', 'previous_generation': None}
		self.manifest(record)
		self.write(record)
		return True

	def ready(self, record, seconds=60):
		manifest = self.manifest(record)
		deadline = time.monotonic() + seconds
		opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
		while True:
			try:
				with opener.open('http://127.0.0.1:' + str(record['port']) + manifest['readiness_path'], timeout=2) as response:
					if response.status == 200:
						return True
			except OSError:
				pass
			if time.monotonic() >= deadline:
				return False
			time.sleep(1)

	def start(self, record):
		require(record['status'] != 'removed', 'application_removed')
		require(self.volume_status(record['id']) == 0, 'registered_volume_unavailable')
		if record['status'] == 'deployment_failed':
			self.generate(record)
			run('systemctl', '--user', 'daemon-reload')
		self.route(record, self.manifest(record))
		run('systemctl', '--user', 'start', self.unit(record['id']))
		if not self.ready(record):
			run('systemctl', '--user', 'stop', self.unit(record['id']))
			raise HostingError('application_not_ready')
		run('systemctl', '--user', 'enable', self.unit(record['id']))
		record.update(enabled=True, status='running')
		record.pop('update_failed_image', None)
		record.pop('route_deferred', None)
		self.write(record)
		if record.get('dashboard_pending'):
			self.sync_dashboards([record])

	def stop(self, record):
		require(record['status'] != 'removed', 'application_removed')
		if record['status'] in DEFERRED_RESTORE_STATUSES:
			record['route_deferred'] = True
		# Persist the stop before systemd: interrupted stops cannot re-enable on upgrade.
		record.update(enabled=False, status='stopping')
		self.write(record)
		run('systemctl', '--user', 'disable', '--now', self.unit(record['id']))
		record.update(enabled=False, status='stopped')
		self.write(record)

	def remove(self, record):
		self.stop(record)
		self.route(record, self.manifest(record), remove=True)
		(self.units / self.unit(record['id'])).unlink(missing_ok=True)
		run('systemctl', '--user', 'daemon-reload')
		record['status'] = 'removed'
		if record.get('dashboard_managed'):
			record['dashboard_pending'] = True
		self.write(record)
		self.sync_dashboards([record])

	def inspect(self, app):
		record = self.record(app)
		manifest = self.manifest(record)
		running = active(self.unit(app))
		return {'id': app, 'image': manifest['image'], 'status': record['status'], 'enabled': record['enabled'], 'running': running, 'ready': running and self.ready(record, seconds=0), 'port': record['port'], 'recovery_required': self.recovery.exists(),
			'pinned': record.get('pinned', False), 'update_failed_image': record.get('update_failed_image')}

	def set_pin(self, app, pinned):
		record = self.record(app)
		require(record['status'] != 'removed', 'application_removed')
		record['pinned'] = pinned
		self.write(record)

	def update_skip_reason(self, record):
		if record['status'] == 'removed':
			return 'removed'
		if record.get('pinned'):
			return 'pinned'
		if record.get('update_failed_image'):
			return 'suspended'
		unit = self.unit(record['id'])
		if not record['enabled'] or record['status'] != 'running' or not active(unit):
			return 'stopped'
		if subprocess.run(['systemctl', '--user', 'is-enabled', '--quiet', unit], capture_output=True).returncode != 0:
			return 'disabled'
		return None

	def hosted_updates(self, *, apply):
		require(not self.root.is_symlink(), 'symlink_rejected')
		env = os.environ.copy()
		helper = Path(__file__).with_name('czero-registry-digest')
		results = []
		for path in sorted(self.root.glob('*/record.json')):
			if self.recovery.exists():
				break
			result = dict(id=path.parent.name, old_image=None, channel=None, candidate_image=None)
			try:
				record = self.record(path.parent.name)
				manifest = self.manifest(record)
				result['old_image'] = old_image = manifest['image']
				skip = self.update_skip_reason(record)
				if skip:
					result['outcome'] = skip
				else:
					repository = old_image.split('@', 1)[0]
					lookup = subprocess.run([str(helper), repository], capture_output=True, env=env, timeout=35)
					selected = json.loads(lookup.stdout)
					channel = selected['channel']
					require(channel in ('', 'release', 'ci'), 'invalid_registry_channel')
					result['channel'] = channel or None
					require(lookup.returncode == 0, 'registry_lookup_failed')
					if channel:
						candidate = repository + '@' + selected['digest']
						require(IMAGE.fullmatch(candidate), 'invalid_registry_digest')
						result['candidate_image'] = candidate
						if candidate == old_image:
							result['outcome'] = 'unchanged'
						elif apply:
							auth = selected.get('auth_file')
							pull_env = {**env, 'REGISTRY_AUTH_FILE': auth} if auth else env
							result['outcome'] = self.apply_hosted_update(record, manifest, candidate, pull_env)
						else:
							result['outcome'] = 'update_available'
					else:
						result['outcome'] = 'tags_absent'
			except BlockingIOError:
				result.update(outcome='deferred', reason='hosting_lock_busy')
			except (HostingError, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
				result.update(outcome='error', reason=str(error) if isinstance(error, HostingError) else type(error).__name__)
			results.append(result)
			if apply:
				print(json.dumps(result, sort_keys=True), file=sys.stderr, flush=True)
		if self.recovery.exists() or any(result['outcome'] == 'maintenance_deferred' for result in results):
			if apply:
				print('maintenance_recovery_required', file=sys.stderr)
			return {'outcome': 'deferred', 'reason': 'maintenance_recovery_required', 'applications': results}
		return {'outcome': 'complete', 'applications': results}

	def apply_hosted_update(self, record, manifest, candidate, env):
		# Pull without the hosting lock so operators can still pin or stop an app.
		if self.recovery.exists():
			return 'maintenance_deferred'
		run('podman', 'pull', candidate, env=env)
		with self.locked(recovery=True):
			if self.recovery.exists():
				return 'maintenance_deferred'
			current = self.record(record['id'])
			if current['generation'] != record['generation']:
				return 'registration_changed'
			skip = self.update_skip_reason(current)
			if skip:
				return skip
			return 'updated' if self.deploy({**manifest, 'image': candidate}, update=True, unattended=True) else 'stopped'

	def quiesce(self, kind):
		require(not self.recovery.exists(), 'maintenance_recovery_required')
		records = self.records()
		# An automatic restart is still pending work. Stopping the unit cancels it,
		# so retain activating/reloading units as well as already active services.
		running = [r['id'] for r in records if r['status'] != 'removed' and run('systemctl', '--user', 'show', '--property=ActiveState', '--value', self.unit(r['id'])).strip() in RESUMABLE_UNIT_STATES]
		journal = {'kind': kind, 'owner': os.getppid(), 'identity': process_identity(os.getppid()), 'running': running}
		save(self.recovery, journal)
		for record in records:
			if record['status'] != 'removed':
				run('systemctl', '--user', 'stop', self.unit(record['id']))

	def export(self):
		require(self.recovery.exists(), 'maintenance_required')
		self.exports.mkdir(mode=0o700, exist_ok=True)
		inventory = []
		for record in self.records():
			archive = self.exports / (record['id'] + '.tar')
			with archive.open('wb') as output:
				os.chmod(archive, 0o600)
				run('podman', 'volume', 'export', self.name(record['id']) + '-data', stdout=output)
				output.flush()
				os.fsync(output.fileno())
			inventory.append({'id': record['id'], 'generation': record['generation'], 'image': self.manifest(record)['image'], 'sha256': digest(archive)})
		save(self.exports / 'inventory.json', {'version': 1, 'applications': inventory})

	def resume(self):
		if not self.recovery.exists():
			return
		journal = read_json(self.recovery)
		if journal['kind'] == 'deployment':
			self.recover_deployment(journal)
			return
		# Launch is allowed only for the recorded recovery set while this lock is held.
		journal['resuming'] = True
		save(self.recovery, journal)
		for app in journal['running']:
			record = self.record(app)
			if record['status'] == 'removed':
				continue
			run('systemctl', '--user', 'start', self.unit(app))
			require(self.ready(record), 'application_not_ready')
		if self.exports.exists():
			shutil.rmtree(self.exports)
		self.recovery.unlink()

	def regenerate(self):
		for record in self.records():
			if record['status'] != 'removed':
				self.generate(record)
		run('systemctl', '--user', 'daemon-reload')

	def restore_volume_imported(self, item, receipt):
		if receipt.exists():
			require(read_json(receipt) == item, 'restore_receipt_mismatch')
			require(self.volume_status(item['id']) == 0, 'registered_volume_unavailable')
			return True
		status = self.volume_status(item['id'])
		require(status != 0, 'restore_volume_exists')
		require(status == 1, 'restore_volume_unavailable')
		return False

	def restore(self):
		if not self.exports.exists():
			require(not self.records(), 'custom_application_archives_missing')
			return
		inventory = read_json(self.exports / 'inventory.json')
		require(inventory.get('version') == 1, 'unsupported_backup')
		records = {r['id']: r for r in self.records()}
		require(not any(active(self.unit(app)) for app in records), 'restore_application_running')
		require(set(records) == {i['id'] for i in inventory['applications']}, 'backup_inventory_mismatch')
		# Validate every archive before changing any application volume.
		for item in inventory['applications']:
			record = records[identifier(item['id'])]
			require(item['generation'] == record['generation'] and item['image'] == self.manifest(record)['image'], 'backup_manifest_mismatch')
			require(digest(self.exports / (item['id'] + '.tar')) == item['sha256'], 'backup_checksum_mismatch')
		targets = [(item, self.state / ('custom-app-restored-' + item['id'] + '.json'))
			for item in inventory['applications']]
		# Reject a known conflict anywhere in the inventory before allocating ports or importing.
		for item, receipt in targets:
			self.restore_volume_imported(item, receipt)
		ports = self.port_pool()
		for index, (item, receipt) in enumerate(targets):
			app = item['id']
			record = records[app]
			if not self.restore_volume_imported(item, receipt):
				run('podman', 'volume', 'create', self.name(app) + '-data')
				run('podman', 'volume', 'import', self.name(app) + '-data', str(self.exports / (app + '.tar')))
				save(receipt, item)
			removed = record['status'] == 'removed'
			record.update(port=ports[index], enabled=False, status='removed' if removed else 'restored_stopped')
			if not removed:
				record['route_deferred'] = True
			if record.get('dashboard_managed'):
				record['dashboard_pending'] = True
			self.write(record)
			if not removed:
				self.generate(record)
				run('systemctl', '--user', 'disable', self.unit(app))
				# Removed registrations restore retained data only; no image or unit.
				# Pull failures never start a restored external writer.
				try:
					run('podman', 'pull', item['image'])
				except HostingError:
					record['status'] = 'image_unavailable'
					self.write(record)
					raise
		run('systemctl', '--user', 'daemon-reload')
		self.sync_dashboards()

	def launch(self, app):
		record = self.record(app)
		if self.recovery.exists():
			journal = read_json(self.recovery)
			if journal['kind'] == 'deployment':
				if journal['app'] == app and (record['generation'] != journal['previous_generation']
						or 'previous_runtime' in journal):
					identity = journal['identity']
					require(identity is not None and journal.get('launch_generation') == record['generation']
						and process_identity(journal['owner']) == identity, 'deployment_recovery_required')
			else:
				require(journal.get('resuming') and app in journal['running'], 'maintenance_in_progress')
		require(record['status'] != 'removed', 'application_removed')
		manifest = self.manifest(record)
		c0 = {'id': app, 'port': int(os.environ['TCP_PORT'])}
		opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
		with opener.open('http://127.0.0.1:' + str(c0['port']) + '/api/v1/health', timeout=5) as response:
			health = json.load(response)
		require(health.get('status') == 'ok' and health.get('service') == 'czero', 'c0_not_ready')
		network = self.name(app)
		if subprocess.run(['podman', 'network', 'exists', network], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
			run('podman', 'network', 'create', network)
		command = ['podman', 'run', '--rm', '--replace', '--name=' + self.name(app), '--network=' + network,
			'--log-driver=journald', '--log-opt=tag=' + self.name(app), '--cap-drop=ALL', '--security-opt=no-new-privileges',
			'--memory=' + str(manifest['memory_mb']) + 'm', '--pids-limit=' + str(manifest['pids_limit']),
			'--stop-timeout=' + str(manifest['shutdown_seconds']), '--publish=127.0.0.1:' + str(record['port']) + ':' + str(manifest['http_port']),
			'--volume=' + self.name(app) + '-data:' + manifest['data_path'] + ':Z',
			'--env-file=' + str(self.root / app / record['generation'] / 'environment'), manifest['image']]
		# Podman can still create a named volume if it disappears after this check.
		require(self.volume_status(app) == 0, 'registered_volume_unavailable')
		os.execvp(command[0], command)


class NoRedirect(urllib.request.HTTPRedirectHandler):
	def redirect_request(self, req, fp, code, msg, headers, newurl):
		return None


def digest(path):
	require(not path.is_symlink(), 'symlink_rejected')
	with path.open('rb') as source:
		checksum = hashlib.sha256()
		for chunk in iter(lambda: source.read(1024 * 1024), b''):
			checksum.update(chunk)
	return checksum.hexdigest()


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	commands = parser.add_subparsers(dest='command', required=True)
	for name in ('contract', 'list', 'regenerate', 'restore', 'maintenance-begin', 'maintenance-end', 'remove-all', 'check-updates', 'apply-updates'):
		commands.add_parser(name)
	commands.add_parser('recover').add_argument('--automatic', action='store_true')
	for name in ('install', 'update'):
		command = commands.add_parser(name)
		command.add_argument('manifest', type=Path)
		command.add_argument('--secrets-dir', type=Path)
		if name == 'install':
			command.add_argument('--start', action='store_true')
	for name in ('start', 'stop', 'inspect', 'remove', 'launch', 'pin', 'unpin'):
		commands.add_parser(name).add_argument('id', type=identifier)
	args = parser.parse_args()
	if args.command == 'contract':
		print(json.dumps(CONTRACT))
		return
	host = Host()
	if args.command == 'launch':
		host.launch(args.id)
		return
	if args.command in {'check-updates', 'apply-updates'}:
		print(json.dumps(host.hosted_updates(apply=args.command == 'apply-updates'), sort_keys=True))
		return
	with host.locked(recovery=args.command in {'recover', 'maintenance-end', 'inspect', 'list'}):
		result = None
		if args.command in {'install', 'update'}:
			result = host.deploy(read_json(args.manifest), args.secrets_dir, update=args.command == 'update', start=getattr(args, 'start', False))
		elif args.command == 'list':
			result = [host.inspect(r['id']) for r in host.records()]
		elif args.command == 'inspect':
			result = host.inspect(args.id)
		elif args.command in {'start', 'stop', 'remove'}:
			getattr(host, args.command)(host.record(args.id))
			result = host.inspect(args.id)
		elif args.command in {'pin', 'unpin'}:
			host.set_pin(args.id, args.command == 'pin')
			result = host.inspect(args.id)
		elif args.command == 'recover':
			recovering = host.recovery.exists()
			if recovering:
				journal = read_json(host.recovery)
				identity = journal['identity']
				verify_owner = journal['kind'] != 'deployment' or identity is not None
				if verify_owner and process_identity(journal['owner']) == identity:
					if args.automatic:
						return
					raise HostingError('maintenance_owner_still_running')
				if journal['kind'] != 'deployment':
					# C0 writers recover before applications; cleanup retains its own journal.
					run('czero-cleanup-database')
					host.regenerate()
				host.resume()
			host.sync_dashboards(pending_only=not recovering)
		elif args.command == 'maintenance-begin':
			host.quiesce('update')
		elif args.command == 'maintenance-end':
			require(host.recovery.exists() and read_json(host.recovery).get('kind') == 'update', 'update_recovery_record_required')
			host.regenerate()
			host.resume()
			host.sync_dashboards()
		elif args.command == 'regenerate':
			host.regenerate()
			host.sync_dashboards()
		elif args.command == 'remove-all':
			for record in host.records():
				if record['status'] != 'removed':
					host.remove(record)
		else:
			getattr(host, args.command)()
		if result is not None:
			print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
	try:
		main()
	except (HostingError, OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
		print(str(error) if isinstance(error, HostingError) else type(error).__name__, file=sys.stderr)
		sys.exit(1)
