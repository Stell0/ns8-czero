# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock, call

import pytest


PROBE = Path(__file__).resolve().parents[1] / 'custom_apps_probe.py'
IMAGES = {
	'acceptance-one': 'docker.io/nginxinc/nginx-unprivileged@sha256:5aea7cc516b419e3526f47dd1531be31a56a046cfe44754d94f9383e13e2ee99',
	'acceptance-two': 'docker.io/nginxinc/nginx-unprivileged@sha256:c97ff0bf7cbae369953c6da1232ec14ad9f971d66360c5698db0856a4cd657a0',
}


@pytest.fixture
def restored_probe(monkeypatch, tmp_path):
	host = MagicMock()
	host.name.side_effect = lambda app: app
	host.unit.side_effect = lambda app: f'c0app-{app}.service'

	def probe(app=None, active_state='inactive', unit_state='disabled'):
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
			return command[2].encode() if command[:2] == ('podman', 'exec') else b''

		hosting = SimpleNamespace(Host=lambda: host, run=run, active=lambda unit: True, HostingError=RuntimeError)
		monkeypatch.setitem(sys.modules, 'czero_custom_apps', hosting)
		monkeypatch.setenv('AGENT_INSTALL_DIR', str(tmp_path))
		monkeypatch.setattr(sys, 'path', sys.path.copy())
		monkeypatch.setattr(sys, 'argv', [str(PROBE), 'restored'])
		runpy.run_path(str(PROBE), run_name='__main__')

	return host, probe


@pytest.mark.parametrize('app', IMAGES)
@pytest.mark.parametrize(('active_state', 'unit_state', 'diagnostic'), [
	('active', 'disabled', 'running before explicit start'),
	('inactive', 'enabled', 'disabled before explicit start'),
	('activating', 'disabled', 'inactive before explicit start'),
	('deactivating', 'disabled', 'inactive before explicit start'),
])
def test_restored_probe_checks_native_state_before_start(restored_probe, app, active_state, unit_state, diagnostic):
	host, probe = restored_probe
	with pytest.raises(AssertionError, match=f'{app} .*{diagnostic}'):
		probe(app, active_state, unit_state)

	assert host.inspect.call_args_list == [call(app) for app in IMAGES]
	host.start.assert_not_called()


def test_restored_probe_starts_both_inactive_disabled_apps(restored_probe):
	host, probe = restored_probe
	host.record.side_effect = lambda app: {'id': app}

	probe()

	assert host.inspect.call_args_list == [call(app) for app in IMAGES]
	assert host.start.call_args_list == [call({'id': app}) for app in IMAGES]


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
