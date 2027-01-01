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
    import os
    import subprocess

    agent, destination, run = restore_settings
    destination['CZERO_HOST'] = previous_host
    systemctl = tmp_path / 'systemctl'
    systemctl.write_text(
        '#!/bin/sh\n'
        'if [ "$*" = "--user enable --now czero-custom-app-recovery.timer '
        'czero-custom-app-updates.timer" ]; then\n'
        '    exit "${RESTORE_TIMER_EXIT:-0}"\n'
        'fi\n'
    )
    systemctl.chmod(0o700)
    monkeypatch.setenv('PATH', f'{tmp_path}:{os.environ["PATH"]}')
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
