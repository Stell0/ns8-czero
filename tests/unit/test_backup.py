# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import contextmanager
from io import StringIO
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
RESTORE = ROOT / 'imageroot/actions/restore-module'


def agent_fixture(monkeypatch):
    @contextmanager
    def safe_open(path, mode='w'):
        with open(path,mode) as f:
            yield f
    monkeypatch.setitem(sys.modules,'agent',SimpleNamespace(safe_open=safe_open, unset_env=lambda key: None))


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


@pytest.mark.parametrize('existing_host,existing_url,receipt_module,owned', [
    ('restored.test', 'http://127.0.0.1:22222', 'czero9', True),
    ('restored.test', 'http://127.0.0.1:33333', 'czero9', False),
    ('foreign.test', 'http://127.0.0.1:22222', 'czero9', False),
    ('restored.test', 'http://127.0.0.1:22222', 'czero8', False),
])
def test_named_restore_replay_checks_own_route(restore_settings, tmp_path, existing_host, existing_url, receipt_module, owned):
    agent, _, run = restore_settings
    (tmp_path / 'restore-previous-host').write_text('')
    receipt = tmp_path / 'restore-receipt.json'
    receipt.write_text(json.dumps({'format': 1, 'module_id': receipt_module, 'host': 'restored.test'}))
    published = []
    agent.set_route = published.append
    agent.http_route_in_use = lambda *, domain: domain == 'restored.test'
    agent.resolve_agent_id = lambda name: 'traefik1' if name == 'traefik@node' else pytest.fail(name)

    def get_route(*, agent_id, action, data, extra):
        assert (agent_id, action, data) == ('traefik1', 'get-route', {'instance': 'czero9'})
        return {'exit_code': 0, 'output': {'host': existing_host, 'url': existing_url}}

    agent.tasks = SimpleNamespace(run=get_route)
    if owned:
        run('50configure-route')
        assert [(route['instance'], route['host'], route['url']) for route in published] == [
            ('czero9', 'restored.test', 'http://127.0.0.1:22222')]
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
    import os
    import subprocess

    agent, destination, run = restore_settings
    destination['CZERO_HOST'] = previous_host
    systemctl = tmp_path / 'systemctl'
    systemctl.write_text(
        '#!/bin/sh\n'
        'if [ "$*" = "--user enable --now czero-custom-app-recovery.timer" ]; then\n'
        '    exit "${RESTORE_TIMER_EXIT:-0}"\n'
        'fi\n'
    )
    systemctl.chmod(0o700)
    monkeypatch.setenv('PATH', f'{tmp_path}:{os.environ["PATH"]}')
    published = []
    agent.set_route = published.append
    agent.http_route_in_use = lambda *, domain: any(route['host'] == domain for route in published)
    agent.resolve_agent_id = {'traefik@node': 'traefik1'}.__getitem__
    live_route = {'host': 'restored.test', 'url': 'http://127.0.0.1:33333'}

    def get_route(*, agent_id, action, data, extra):
        assert (agent_id, action, data) == ('traefik1', 'get-route', {'instance': 'czero9'})
        return {'exit_code': 0, 'output': live_route.copy()}

    agent.tasks = SimpleNamespace(run=get_route)
    run('20persist-settings')
    staged = {
        name: (tmp_path / name).read_bytes()
        for name in ('restore-previous-host', 'czero.pg_dump', 'backup-metadata.json')
    }
    run('50configure-route')
    run('80start-services')
    recovery = [RESTORE / '85custom-app-recovery']
    failed_env = {**os.environ, 'RESTORE_TIMER_EXIT': '17'}
    assert subprocess.run(recovery, env=failed_env, check=False).returncode == 17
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
    subprocess.run(recovery, check=True)
    assert not any((tmp_path / name).exists() for name in staged)
    assert (tmp_path / 'passwords.env').is_file()
    assert (tmp_path / 'restore-receipt.json').is_file()


@pytest.mark.parametrize('fail',[False,True])
def test_dump_failure_and_cold_database_leave_service_state_intact(monkeypatch,tmp_path,capsys,fail):
    import subprocess
    calls=[]
    def run(command,**kwargs):
        calls.append(command)
        if 'is-active' in command or 'is-enabled' in command:
            return SimpleNamespace(returncode=1)
        if command[:3] == ['podman','exec','czero-postgres']:
            if fail:
                raise subprocess.CalledProcessError(1,command)
            kwargs['stdout'].write(b'PGDMP fixture')
        return SimpleNamespace(returncode=0)
    agent_fixture(monkeypatch)
    monkeypatch.setattr(subprocess,'run',run)
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    script=str(ROOT / 'imageroot/bin/module-dump-state')
    if fail:
        with pytest.raises(subprocess.CalledProcessError): runpy.run_path(script)
        assert not (tmp_path/'czero.pg_dump').exists()
        assert not (tmp_path/'backup-metadata.json').exists()
    else:
        runpy.run_path(script)
        assert (tmp_path/'czero.pg_dump').read_bytes().startswith(b'PGDMP')
        assert json.loads((tmp_path/'backup-metadata.json').read_text()) == {'format':1,'app_active':False,'app_enabled':False,'scheduler_active':False,'extraction_active':False}
    assert ['systemctl','--user','start','czero-postgres.service'] in calls
    assert ['systemctl','--user','stop','czero-postgres.service'] in calls
    assert ['systemctl','--user','stop','czero-pod.service'] in calls
    assert not any(c[:3]==['systemctl','--user','start'] and c[-1]=='czero.service' for c in calls)
    assert capsys.readouterr().out == ''


@pytest.mark.parametrize('fail',[False,True])
def test_backup_pauses_worker_until_cleanup_and_resumes_after_failure(monkeypatch,tmp_path,fail):
    import subprocess
    calls=[]
    def run(command,**options):
        calls.append(command)
        if command[:3]==['podman','exec','czero-postgres']:
            if fail:raise subprocess.CalledProcessError(1,command)
            options['stdout'].write(b'PGDMP fixture')
        return SimpleNamespace(returncode=0)
    agent_fixture(monkeypatch)
    monkeypatch.setattr(subprocess,'run',run)
    monkeypatch.setenv('AGENT_STATE_DIR',str(tmp_path))
    script=str(ROOT/'imageroot/bin/module-dump-state')
    resume=['systemctl','--user','start','czero-worker.timer']
    stop=['systemctl','--user','stop','czero-worker.timer','czero-worker.service']
    if fail:
        with pytest.raises(subprocess.CalledProcessError):runpy.run_path(script)
        assert resume in calls
        assert not (tmp_path/'backup-worker-state.json').exists()
    else:
        runpy.run_path(script)
        assert resume not in calls
        assert (tmp_path/'backup-worker-state.json').stat().st_mode & 0o777==0o600
        assert calls.index(stop)<next(i for i,c in enumerate(calls) if c[:3]==['podman','exec','czero-postgres'])
        assert calls.index(['systemctl','--user','stop','czero-extraction.timer','czero-extraction.service'])<next(i for i,c in enumerate(calls) if c[:3]==['podman','exec','czero-postgres'])
        assert calls.index(['systemctl','--user','stop','czero.service'])<next(i for i,c in enumerate(calls) if c[:3]==['podman','exec','czero-postgres'])
        assert ['systemctl','--user','start','czero.service'] not in calls
        runpy.run_path(str(ROOT/'imageroot/bin/module-cleanup-state'))
        assert resume in calls
        assert ['systemctl','--user','start','czero.service'] in calls
        assert not (tmp_path/'backup-worker-state.json').exists()
        assert not (tmp_path/'czero.pg_dump').exists()


@pytest.mark.parametrize('app_active,timer_active', [(True, False), (True, True), (False, False)])
@pytest.mark.parametrize('failed', [False, True])
def test_backup_quiesces_app_through_copy_and_preserves_prior_states(monkeypatch, tmp_path, app_active, timer_active, failed):
    import subprocess
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        if 'is-active' in command:
            state = {'czero.service': app_active, 'czero-worker.timer': timer_active}
            return SimpleNamespace(returncode=0 if state.get(command[-1], True) else 1)
        if command[:3] == ['podman', 'exec', 'czero-postgres']:
            if failed:
                raise subprocess.CalledProcessError(1, command)
            kwargs['stdout'].write(b'PGDMP fixture')
        return SimpleNamespace(returncode=0)
    agent_fixture(monkeypatch)
    monkeypatch.setattr(subprocess, 'run', run)
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    if failed:
        with pytest.raises(subprocess.CalledProcessError):
            runpy.run_path(str(ROOT / 'imageroot/bin/module-dump-state'))
    else:
        runpy.run_path(str(ROOT / 'imageroot/bin/module-dump-state'))
        assert ['systemctl','--user','start','czero.service'] not in calls
        assert ['systemctl','--user','start','czero-worker.timer'] not in calls
        runpy.run_path(str(ROOT / 'imageroot/bin/module-cleanup-state'))
    assert (['systemctl','--user','start','czero.service'] in calls) == app_active
    assert ['systemctl','--user','start' if timer_active else 'stop','czero-worker.timer'] == calls[-1]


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
    outputs=[('10.5.4.1',0),(json.dumps({'id':'destination-id','password':'synthetic-generated-value'}),0),('3',0),('czero/space-id',0)]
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
    library=runpy.run_path(str(ROOT/'tests/CzeroBackup.py'))['CzeroBackup']()
    result=library.create_disposable_backup('czero1')
    assert result == {'repository':'destination-id','backup_id':3,'path':'czero/space-id'}
    assert 'synthetic-generated-value' not in json.dumps(result)
    assert not any('synthetic-generated-value' in c for c in calls)
    assert levels == ['NONE','INFO']
    schedule_command=next(c for c in calls if 'api-cli run add-backup --data' in c)
    assert '"enabled": true' in schedule_command
    assert '2099-01-01 00:00:00' in schedule_command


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
        if '--entrypoint=sh' in command: return SimpleNamespace(returncode=1)
        if '--interactive' in command:
            script=(tmp_path/'restore-database/10restore.sh').read_text()
            assert '--single-transaction' in script and '--exit-on-error' in script
            assert '--no-owner' in script and '--no-privileges' in script
            assert '--network=none' in command
            if fail: raise subprocess.CalledProcessError(1,command)
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(subprocess,'run',run)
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
    monkeypatch.setattr(subprocess,'run',lambda command,**kwargs: calls.append(command) or SimpleNamespace(returncode=0))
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
    monkeypatch.setattr(subprocess,'run',lambda command,**kwargs: calls.append(command) or SimpleNamespace(returncode=0))
    with pytest.raises(SystemExit) as error:
        runpy.run_path(str(ROOT/'imageroot/actions/restore-module/40restore-database'))
    assert error.value.code == 0
    assert not any('--interactive' in c for c in calls)
