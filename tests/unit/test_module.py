# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import runpy
import sys
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

import pytest
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[2]
ACTIONS = ROOT / 'imageroot/actions'


def run_step(monkeypatch, name, agent, data=None):
    monkeypatch.setitem(sys.modules, 'agent', agent)
    monkeypatch.setenv('MODULE_ID', 'czero7')
    monkeypatch.setenv('TCP_PORT', '20007')
    monkeypatch.setattr(sys, 'stdin', StringIO(json.dumps(data)))
    return runpy.run_path(str(ACTIONS / name))


@pytest.mark.parametrize('data', [{}, {'host':'localhost'}, {'host':'127.0.0.1'},
    {'host':'https://c0.example.test'}, {'host':'bad-.example.test'},
    {'host':'a'*64+'.test'}, {'host':'c0.test\n'}, {'host':'c0.test','lets_encrypt':'false'},
    {'host':'c0.test','unknown':True}])
def test_invalid_configuration_schema(data):
    schema = json.loads((ACTIONS / 'configure-module/validate-input.json').read_text())
    assert list(Draft7Validator(schema).iter_errors(data))


def test_valid_configuration_schema():
    schema = json.loads((ACTIONS / 'configure-module/validate-input.json').read_text())
    Draft7Validator(schema).validate({'host':'C0.example.test','lets_encrypt':False})


def test_owned_host_can_be_reconfigured(monkeypatch, capsys):
    monkeypatch.setenv('CZERO_HOST', 'c0.example.test')
    run_step(monkeypatch, 'configure-module/10validate', SimpleNamespace(
        set_weight=lambda *a: None, http_route_in_use=lambda **kw: pytest.fail('own route must be exempt')),
        {'host':'C0.example.test'})
    assert capsys.readouterr().out == ''


def test_collision_reports_native_field_error(monkeypatch, capsys):
    monkeypatch.delenv('CZERO_HOST', raising=False)
    statuses = []
    with pytest.raises(SystemExit) as e:
        run_step(monkeypatch, 'configure-module/10validate', SimpleNamespace(
            set_weight=lambda *a: None, http_route_in_use=lambda **kw: True,
            set_status=statuses.append), {'host':'C0.example.test'})
    assert e.value.code == 2
    assert statuses == ['validation-failed']
    assert json.loads(capsys.readouterr().out) == [{'field':'host','parameter':'host',
        'value':'c0.example.test','error':'domain_already_used_in_traefik'}]


def test_route_clears_legacy_path_and_delegates_tls(monkeypatch, capsys):
    routes = []
    run_step(monkeypatch, 'configure-module/20configure-route', SimpleNamespace(set_route=routes.append),
        {'host':'C0.example.test','lets_encrypt':True})
    assert routes == [{'instance':'czero7','url':'http://127.0.0.1:20007',
        'host':'c0.example.test','path':None,'http2https':True,'lets_encrypt':True}]
    assert capsys.readouterr().out == ''


def test_route_failure_is_not_suppressed(monkeypatch):
    def fail(data):
        raise RuntimeError('route rejected')
    with pytest.raises(RuntimeError, match='route rejected'):
        run_step(monkeypatch, 'configure-module/20configure-route', SimpleNamespace(set_route=fail),
            {'host':'c0.example.test'})


@pytest.mark.parametrize('archived_certificate', ['true', 'false'])
def test_restore_defers_certificate_until_explicit_configuration(
    monkeypatch, capsys, tmp_path, archived_certificate
):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
    (tmp_path / 'backup-metadata.json').write_text(json.dumps({
        'format': 1, 'app_active': False, 'app_enabled': False,
    }))
    (tmp_path / 'czero.pg_dump').write_bytes(b'PGDMP fixture')
    (tmp_path / 'passwords.env').touch()
    original = {'CZERO_HOST': 'C0.example.test', 'CZERO_LETS_ENCRYPT': archived_certificate}
    route = {'instance': 'czero7', 'url': 'http://127.0.0.1:20007',
             'host': 'c0.example.test', 'path': None, 'http2https': True}
    routes = []
    dns_ready = False

    def set_route(settings):
        if settings['lets_encrypt'] and not dns_ready:
            raise RuntimeError('certificate issuance rejected before DNS cutover')
        routes.append(settings)

    def persist(values):
        for key, value in values.items():
            monkeypatch.setenv(key, value)

    agent = SimpleNamespace(read_envfile=lambda _: {}, safe_open=lambda name: open(name, 'w'),
                            mset_env=persist, unset_env=lambda _: None,
                            http_route_in_use=lambda **_: False, set_route=set_route,
                            resolve_agent_id=lambda _: 'traefik1',
                            tasks=SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': []}),
                            set_weight=lambda *_: None)
    run_step(monkeypatch, 'restore-module/20persist-settings', agent, {'environment': original})
    run_step(monkeypatch, 'restore-module/50configure-route', agent, {'environment': original})
    run_step(monkeypatch, 'get-configuration/20read', agent)
    assert json.loads(capsys.readouterr().out)['lets_encrypt'] is False
    assert routes == [{**route, 'lets_encrypt': False, 'lets_encrypt_cleanup': False}]

    dns_ready = True
    request = {'host': original['CZERO_HOST'], 'lets_encrypt': True}
    run_step(monkeypatch, 'configure-module/10validate', agent, request)
    run_step(monkeypatch, 'configure-module/20configure-route', agent, request)
    run_step(monkeypatch, 'configure-module/40persist', agent, request)
    run_step(monkeypatch, 'get-configuration/20read', agent)
    assert json.loads(capsys.readouterr().out)['lets_encrypt'] is True
    assert routes[-1] == {**route, 'lets_encrypt': True}


@pytest.mark.parametrize('owned', [False, True], ids=['legacy-path', 'same-host-replay'])
def test_restore_route_preserves_path_and_owned_replay(monkeypatch, tmp_path, owned):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    host = 'c0.example.test' if owned else ''
    (tmp_path / 'restore-previous-host').write_text(host)
    receipt = tmp_path / 'restore-receipt.json'
    saved = {'format': 1, 'dump_sha256': 'archive-digest', 'module_id': 'czero7', 'host': host}
    receipt.write_text(json.dumps(saved))
    routes = []
    agent = SimpleNamespace(set_route=routes.append, safe_open=lambda name: open(name, 'w'),
                            http_route_in_use=lambda **_: owned,
                            resolve_agent_id=lambda _: 'traefik1',
                            tasks=SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': [{
                                'instance': 'czero7', 'host': host, 'url': 'http://127.0.0.1:20007', 'path': None}]}))
    run_step(monkeypatch, 'restore-module/50configure-route', agent,
             {'environment': {'CZERO_HOST': host}})
    assert routes == [{'instance': 'czero7', 'url': 'http://127.0.0.1:20007',
                       'host': host or None, 'path': None if owned else '/czero/czero7',
                       'http2https': owned, 'lets_encrypt': False, 'lets_encrypt_cleanup': False}]
    assert json.loads(receipt.read_text()) == saved
    assert receipt.stat().st_mode & 0o777 == 0o600


def test_restore_refuses_foreign_hostname(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    (tmp_path / 'restore-previous-host').write_text('')
    agent = SimpleNamespace(resolve_agent_id=lambda _: 'traefik1',
                            tasks=SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': [{
                                'instance': 'foreign1', 'host': 'c0.example.test'}]}),
                            set_route=lambda _: pytest.fail('foreign route must not change'))
    with pytest.raises(SystemExit) as error:
        run_step(monkeypatch, 'restore-module/50configure-route', agent,
                 {'environment': {'CZERO_HOST': 'C0.example.test', 'CZERO_LETS_ENCRYPT': 'true'}})
    assert error.value.code == 1
    assert 'hostname is in use' in capsys.readouterr().err
    assert not (tmp_path / 'restore-receipt.json').exists()


def test_restore_refuses_an_incomplete_route_inventory(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    agent = SimpleNamespace(resolve_agent_id=lambda _: 'traefik1',
                            tasks=SimpleNamespace(run=lambda **_: {'exit_code': 0, 'output': [{}]}),
                            set_route=lambda _: pytest.fail('must verify the route inventory first'))
    with pytest.raises(SystemExit) as error:
        run_step(monkeypatch, 'restore-module/50configure-route', agent,
                 {'environment': {'CZERO_HOST': 'C0.example.test'}})
    assert error.value.code == 1
    assert 'Cannot check the C0 restore hostname' in capsys.readouterr().err


def test_settings_round_trip(monkeypatch, capsys, tmp_path):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
    env = {}
    run_step(monkeypatch, 'configure-module/40persist', SimpleNamespace(mset_env=env.update),
        {'host':'C0.example.test','lets_encrypt':True})
    assert env == {'CZERO_MODULE_ID':'czero7','CZERO_BASE_PATH':'',
                   'CZERO_HOST':'c0.example.test','CZERO_LETS_ENCRYPT':'true',
                   **{key:'' for key in ('CZERO_USER_DOMAIN','CZERO_IDP_UUID','CZERO_OWNER_USERNAME','CZERO_OWNER_LDAP_UUID')}}
    for key, value in env.items():
        monkeypatch.setenv(key,value)
    run_step(monkeypatch, 'get-configuration/20read', SimpleNamespace())
    config = json.loads(capsys.readouterr().out)
    from czero_retrieval_config import public, defaults
    assert config == {'host':'c0.example.test','lets_encrypt':True, 'retrieval':public(defaults()),
        'extraction':{'enabled':False,'workers':2,'document_workers':2,'space_workers':2,
            'max_queued_units':2000,'max_staging_bytes':33554432,'ocr_enabled':False,'ocr_language':'eng','cache_enabled':True},
        'session_policy':{'absolute_seconds':28800,'idle_seconds':3600},
        'connection_idle_seconds':2592000,
        **{key:'' for key in ('user_domain','idp','owner','owner_ldap_uuid')}}
    schema = json.loads((ACTIONS / 'get-configuration/validate-output.json').read_text())
    Draft7Validator(schema).validate(config)


def test_unconfigured_defaults_are_machine_readable(monkeypatch, capsys, tmp_path):
    monkeypatch.setenv('AGENT_STATE_DIR', str(tmp_path))
    monkeypatch.setenv('AGENT_INSTALL_DIR', str(ROOT / 'imageroot'))
    monkeypatch.delenv('CZERO_HOST',raising=False)
    monkeypatch.delenv('CZERO_LETS_ENCRYPT',raising=False)
    run_step(monkeypatch,'get-configuration/20read',SimpleNamespace())
    from czero_retrieval_config import public, defaults
    assert json.loads(capsys.readouterr().out) == {'host':'','lets_encrypt':False, 'retrieval':public(defaults()),
        'extraction':{'enabled':False,'workers':2,'document_workers':2,'space_workers':2,
            'max_queued_units':2000,'max_staging_bytes':33554432,'ocr_enabled':False,'ocr_language':'eng','cache_enabled':True},
        'session_policy':{'absolute_seconds':28800,'idle_seconds':3600},
        'connection_idle_seconds':2592000,
        **{key:'' for key in ('user_domain','idp','owner','owner_ldap_uuid')}}


@pytest.mark.parametrize('base_path', [None, '', '/czero/czero7'])
def test_upgrade_preserves_root_or_initializes_legacy_path(monkeypatch, capsys, base_path):
    env = {}
    monkeypatch.delenv('CZERO_MODULE_ID',raising=False)
    monkeypatch.delenv('CZERO_BASE_PATH',raising=False)
    if base_path is not None:
        monkeypatch.setenv('CZERO_BASE_PATH',base_path)
    monkeypatch.setenv('MODULE_ID','czero7')
    monkeypatch.setitem(sys.modules,'agent',SimpleNamespace(mset_env=env.update))
    runpy.run_path(str(ROOT / 'imageroot/update-module.d/20instance-id'))
    assert env == {'CZERO_MODULE_ID':'czero7', **({'CZERO_BASE_PATH':'/czero/czero7'} if base_path is None else {})}
    assert capsys.readouterr().out == ''


def test_readiness_retries_then_accepts_only_health_contract(monkeypatch, capsys):
    from contextlib import contextmanager
    import urllib.request
    import time
    responses = [OSError('starting'), {'status':'starting','service':'czero'},
                 {'status':'ok','service':'czero'}]
    progress = []
    @contextmanager
    def open_url(url, timeout):
        assert url == 'http://127.0.0.1:20007/api/v1/health'
        assert timeout == 2
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        yield StringIO(json.dumps(response))
    monkeypatch.setattr(urllib.request,'urlopen',open_url)
    monkeypatch.setattr(time,'sleep',lambda seconds: None)
    run_step(monkeypatch,'configure-module/90wait-ready',SimpleNamespace(set_progress=progress.append))
    assert not responses
    assert progress[-1] == 100
    assert capsys.readouterr().out == ''


def test_unready_service_fails_configuration_without_success_output(monkeypatch, capsys):
    import urllib.request
    import time
    calls = []
    def fail(url, timeout):
        calls.append(timeout)
        raise OSError('unavailable')
    monkeypatch.setattr(urllib.request,'urlopen',fail)
    monkeypatch.setattr(time,'sleep',lambda seconds: None)
    with pytest.raises(SystemExit) as error:
        run_step(monkeypatch,'configure-module/90wait-ready',SimpleNamespace(set_progress=lambda n: None))
    assert error.value.code == 1
    assert len(calls) == 15
    output = capsys.readouterr()
    assert output.out == ''
    assert 'did not become ready' in output.err
