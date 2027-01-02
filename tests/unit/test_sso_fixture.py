# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import runpy
import shutil
import sys
from types import ModuleType, SimpleNamespace
from urllib.parse import parse_qs
import pytest

from robot.api import TestSuite as RobotSuite
from robot.libraries.BuiltIn import BuiltIn

ROOT = Path(__file__).resolve().parents[2]


def test_robot_loads_native_helpers_before_restoring_import_path(tmp_path):
    import os
    import subprocess
    import sys
    script = f'''
import sys
from types import SimpleNamespace
from robot.utils.importer import Importer
library = Importer().import_class_or_module({str(ROOT/'tests/CzeroSso.py')!r})
module = sys.modules[library.__module__]
assert {str(ROOT/'tests')!r} not in sys.path
calls = []
module.assert_accessibility = lambda *args: calls.append(args[1:])
website = module.NativeWebsite.__new__(module.NativeWebsite)
website.browser = object()
website.accessible('sources', 'reader')
assert calls == [('sources', 'reader')]
module.BuiltIn = lambda: SimpleNamespace(set_log_level=lambda value: 'INFO')
module.NativeWebsite = lambda *args: SimpleNamespace(search=lambda: calls.append('search'))
library().verify_disposable_search_browser('c0.example.test')
assert calls[-1] == 'search'
'''
    result = subprocess.run([sys.executable, '-c', script], cwd=tmp_path,
        env={**os.environ, 'PYTHONPATH':''}, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr


def test_generated_robot_library_uploads_workspace_access_helpers(tmp_path):
    import subprocess
    import sys
    from test_fork_example import assert_workspace_guest_selector

    destination = tmp_path / 'consumer'
    subprocess.run([sys.executable, '-ISB', str(ROOT / 'examples/fork/create.py'), str(destination)],
        cwd=tmp_path, check=True, timeout=30)
    test_dir = destination / 'tests'
    guest = tmp_path / 'guest'
    guest.mkdir()
    provision = """
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace
from robot.utils.importer import Importer

library = Importer().import_class_or_module(sys.argv[1])
guest = Path(sys.argv[2])

def put_file(source, destination, **kwargs):
    shutil.copyfile(source, guest / Path(destination).name)

def execute(command, **kwargs):
    if command == 'test -f /tmp/czero-oidc-fixture/resources.json':
        return '', 2
    if command != 'rm -f /tmp/czero-sso-payload.json':
        raise AssertionError('Unexpected command in local upload stand-in')

ssh = SimpleNamespace(put_file=put_file, execute_command=execute)
sys.modules[library.__module__].BuiltIn = lambda: SimpleNamespace(
    get_library_instance=lambda name: ssh, set_log_level=lambda level: 'INFO')
try:
    library().provision_disposable_sso('czero7', 'fixture.invalid')
except AssertionError as error:
    if str(error) != 'Cannot inspect disposable SSO fixture':
        raise
else:
    raise AssertionError('Expected the simulated inspection to stop provisioning')
"""
    result = subprocess.run(
        [sys.executable, '-IB', '-c', provision, str(test_dir / 'CzeroSso.py'), str(guest)],
        cwd=tmp_path, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    for name in ('access_fixture.py', 'workspace_access_evidence.py'):
        assert (guest / name).read_bytes() == (test_dir / name).read_bytes()
    assert_workspace_guest_selector(guest)


@pytest.mark.parametrize('change', ['valid', 'missing_project', 'missing_compiler', 'missing_compiler_reference', 'extra', 'replacement'])
def test_native_download_guard_checks_the_actual_five_skill_package(tmp_path, change):
    from czero_app.agent_packages import plugin_payload, zip_bytes
    payload = plugin_payload('https://c0.example.test/mcp', 'asdk_app_disposable', 'c0-fixture')
    if change in {'missing_project', 'replacement'}:
        payload.pop('skills/c0-projects/SKILL.md')
    if change == 'missing_compiler':
        payload.pop('skills/c0-knowledge-compiler/SKILL.md')
    if change == 'missing_compiler_reference':
        payload.pop('references/compiler.md')
    if change in {'extra', 'replacement'}:
        payload['skills/developer/SKILL.md'] = b'Unexpected developer instructions'
    path = tmp_path / 'plugin.zip'
    path.write_bytes(zip_bytes(payload))
    library = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['CzeroSso']()
    if change == 'valid':
        library._verify_agent_archive(path, 'c0.example.test', plugin=True)
    else:
        with pytest.raises(AssertionError, match='Unexpected generated archive contents'):
            library._verify_agent_archive(path, 'c0.example.test', plugin=True)


@pytest.mark.parametrize('plugin', [False, True], ids=['skill', 'plugin'])
def test_native_download_guard_rejects_another_instance(tmp_path, plugin):
    from czero_app.agent_packages import plugin_payload, skill_payload, zip_bytes

    url = 'https://other.example.test/mcp'
    payload = plugin_payload(url, 'asdk_app_disposable', 'c0-fixture') if plugin else skill_payload(url)
    path = tmp_path / 'archive.zip'
    path.write_bytes(zip_bytes(payload))
    library = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['CzeroSso']()
    library._verify_agent_archive(path, 'other.example.test', plugin=plugin)
    with pytest.raises(AssertionError, match='Archive is not bound to this instance'):
        library._verify_agent_archive(path, 'c0.example.test', plugin=plugin)


def test_native_download_guard_rejects_another_application(tmp_path):
    from czero_app.agent_packages import plugin_payload, zip_bytes

    payload = plugin_payload('https://c0.example.test/mcp', 'asdk_app_other', 'c0-fixture')
    path = tmp_path / 'plugin.zip'
    path.write_bytes(zip_bytes(payload))
    library = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['CzeroSso']()
    with pytest.raises(AssertionError, match='Archive is not bound to the fixture application'):
        library._verify_agent_archive(path, 'c0.example.test', plugin=True)


@pytest.fixture
def accessibility_measurement(monkeypatch):
    monkeypatch.setattr(BuiltIn, 'log_to_console', lambda self, *args: None)
    return lambda *args: {'controls_checked': 4, 'links_checked': 7,
        'unnamed_controls': 0, 'unnamed_links': 0, 'missing_language': 0,
        'missing_main': 0, 'missing_h1': 0, 'missing_navigation': 0, 'missing_skip_target': 0}


@pytest.mark.parametrize('existing', [False, True])
def test_sso_password_uploaded_privately_never_in_argv(monkeypatch, existing):
    commands, uploads, levels = [], [], []
    def upload(source, destination, **kwargs):
        if destination.endswith('payload.json'):
            uploads.append((Path(source).read_text(), kwargs, Path(source).stat().st_mode & 0o777))
    def execute(command, **kwargs):
        commands.append(command)
        if command == 'test -f /tmp/czero-oidc-fixture/resources.json':
            return '', 0 if existing else 1
        if ' setup ' in command or ' reuse ' in command:
            return json.dumps({'domain': 'users.czero.test', 'idp': 'fixture-id', 'owner': 'c0owner'}), '', 0
        if '/get-configuration' in command:
            return json.dumps({'host': 'czero7.test', 'lets_encrypt': False, 'user_domain': 'users.czero.test',
                               'idp': 'fixture-id', 'owner': 'c0owner'}), 0
        return '', 0
    ssh = SimpleNamespace(put_file=upload, execute_command=execute)
    monkeypatch.setattr(BuiltIn, 'get_library_instance', lambda self, name: ssh)
    def log_level(self, level):
        levels.append(level)
        return 'INFO'
    monkeypatch.setattr(BuiltIn, 'set_log_level', log_level)
    library = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['CzeroSso']()
    library.provision_disposable_sso('czero7', 'czero7.test')
    assert len(uploads) == (0 if existing else 1)
    assert sum(' setup ' in command for command in commands) == (0 if existing else 1)
    assert sum(' reuse ' in command for command in commands) == (1 if existing else 0)
    if not existing:
        payload, options, mode = uploads[0]
        assert mode == 0o600 and options['mode'] == '0600'
        assert json.loads(payload)['password'] not in '\n'.join(commands)
    assert commands[-1] == 'rm -f /tmp/czero-sso-payload.json'
    assert levels == ['NONE', 'INFO']


def test_real_provider_form_decodes_html_action_and_preserves_hidden_fields():
    parser = runpy.run_path(str(ROOT / 'tests/oidc_probe.py'))['LoginForm']()
    parser.feed('<form id="kc-form-login" action="https://idp.czero.test/login?a=1&amp;b=2">'
                '<input type="hidden" name="credentialId" value=""></form>')
    assert parser.action == 'https://idp.czero.test/login?a=1&b=2'
    assert parser.fields == {'credentialId': ''}


def test_provider_logout_relative_action_uses_provider_origin():
    Browser = runpy.run_path(str(ROOT / 'tests/oidc_probe.py'))['Browser']
    browser = Browser.__new__(Browser)
    browser.origin = 'https://czero7.test'
    provider_logout = 'https://idp.czero.test/realms/test/logout'
    confirmation_url = 'https://idp.czero.test/realms/test/logout-confirm'
    calls = []

    def api(path, *args):
        calls.append(('api', path, args))
        if path == '/auth/logout':
            return 200, json.dumps({'provider_logout': True,
                'logout_url': provider_logout}).encode(), ''
        return 401, b'{}', ''

    def request(path, data=None, headers=None):
        calls.append(('request', path, (data, headers)))
        if path == provider_logout:
            return 200, b'<form action="/realms/test/logout-confirm"><input type="hidden" name="session_code" value="fixture"></form>', path
        if path == confirmation_url:
            assert parse_qs(data.decode('ascii')) == {'session_code': ['fixture'], 'confirmLogout': ['Logout']}
            assert headers == {'Content-Type': 'application/x-www-form-urlencoded'}
            return 200, b'<html>Application</html>', browser.origin + '/'
        assert path == '/auth/sign-in'
        if data is None:
            return 200, b'<script id="c0-boot" type="application/json">{"intent":"fixture-intent"}</script>', browser.origin + path
        assert data == b'intent=fixture-intent'
        assert headers == {'Origin': browser.origin, 'Content-Type': 'application/x-www-form-urlencoded'}
        return 200, b'<form id="kc-form-login" action="/login"></form>', 'https://idp.czero.test/login'

    browser.api, browser.request = api, request
    browser.logout({'csrf_token': 'fixture'})
    assert [(kind, path) for kind, path, _ in calls] == [
        ('api', '/auth/logout'),
        ('request', provider_logout),
        ('request', confirmation_url),
        ('api', '/api/v1/me'),
        ('request', '/auth/sign-in'),
        ('request', '/auth/sign-in'),
    ]
    assert calls[4][2] == (None, None)
    assert calls[5][2] == (
        b'intent=fixture-intent',
        {'Origin': browser.origin, 'Content-Type': 'application/x-www-form-urlencoded'},
    )


def test_disposable_ca_is_owned_by_rootless_module_before_mount(monkeypatch, tmp_path):
    module = runpy.run_path(str(ROOT / 'tests/oidc_fixture.py'))
    network = module['apply_czero_network']
    state, install = tmp_path / 'state', tmp_path / 'install'
    state.mkdir()
    install.mkdir()
    (state / 'ca.pem').write_text('public-test-certificate')
    network.__globals__['STATE'] = state
    calls = []
    monkeypatch.setattr(shutil, 'chown', lambda path, **kw: calls.append((Path(path), kw)))
    def command(args):
        if 'AGENT_INSTALL_DIR' in args[-1]: return str(install)
        if 'ip_address' in args[-1]: return '10.5.4.1'
        if 'cat' in args: return (ROOT / 'imageroot/systemd/user' / args[-1]).read_text()
        return ''
    network.__globals__['command'] = command
    network('czero7')
    assert calls[0] == (install / 'czero-test-ca.pem', {'user': 'czero7', 'group': 'czero7'})
    assert (install / 'czero-test-ca.pem').stat().st_mode & 0o777 == 0o644
    assert not (install/'systemd/user/czero-pod.service.d').exists()
    assert '--add-host' not in (install/'systemd/user/czero.service.d/90-test-oidc.conf').read_text()


def test_cleanup_removes_private_files_after_interrupted_setup(monkeypatch, tmp_path):
    module = runpy.run_path(str(ROOT / 'tests/oidc_fixture.py'))
    state = tmp_path / 'fixture'
    calls = []

    def command(arguments):
        calls.append(arguments[0])
        raise RuntimeError('fixture prerequisite unavailable')

    monkeypatch.setitem(module['setup'].__globals__, 'STATE', state)
    monkeypatch.setitem(module['setup'].__globals__, 'command', command)
    with pytest.raises(RuntimeError, match='fixture prerequisite unavailable'):
        module['setup']({'host': 'fixture.example.test', 'password': 'synthetic-only'})
    assert (state / 'personas.json').stat().st_mode & 0o777 == 0o600
    assert not (state / 'resources.json').exists()

    module['cleanup']()
    module['cleanup']()
    assert not state.exists()
    assert calls == ['runagent']


def test_cleanup_keeps_recorded_resources_when_removal_fails(monkeypatch, tmp_path):
    cleanup = runpy.run_path(str(ROOT / 'tests/oidc_fixture.py'))['cleanup']
    state = tmp_path / 'fixture'
    state.mkdir()
    manifest = state / 'resources.json'
    manifest.write_text(json.dumps({'ldap': 'fixture-ldap'}))

    def command(arguments):
        calls.append(arguments)
        if len(calls) == 1:
            raise RuntimeError('fixture removal interrupted')

    calls = []
    monkeypatch.setitem(cleanup.__globals__, 'STATE', state)
    monkeypatch.setitem(cleanup.__globals__, 'command', command)
    with pytest.raises(RuntimeError, match='fixture removal interrupted'):
        cleanup()
    assert json.loads(manifest.read_text()) == {'ldap': 'fixture-ldap'}
    cleanup()
    assert calls == [['remove-module', '--no-preserve', 'fixture-ldap']] * 2
    assert not state.exists()


def test_oidc_fixture_cli_rejects_unknown_operation(tmp_path):
    import subprocess
    import sys

    result = subprocess.run(
        [sys.executable, str(ROOT / 'tests/oidc_fixture.py'), 'synthetic-unknown'],
        cwd=tmp_path, check=False, capture_output=True, text=True,
    )
    assert result.returncode != 0
    assert result.stderr.strip() == 'Unknown disposable SSO fixture operation'
    assert result.stdout == ''


@pytest.mark.parametrize('output,rejected', [('GET /api/v1/me HTTP/1.1', False),
                                          ('GET /auth/callback?code=fixture&state=fixture HTTP/1.1', True)])
def test_disposable_log_assertion_checks_both_streams(output, rejected):
    check = runpy.run_path(str(ROOT / 'tests/oidc_fixture.py'))['check_private_logs']
    def command(args, *, merge_stderr):
        assert merge_stderr
        return output
    check.__globals__['command'] = command
    if rejected:
        with pytest.raises(RuntimeError, match='OAuth query values'):
            check('czero7')
    else:
        check('czero7')


@pytest.mark.parametrize('ready', [False, True])
def test_identity_probe_waits_for_health_after_native_restart(monkeypatch, ready):
    library = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['CzeroSso']()
    calls=[]
    monkeypatch.setattr(BuiltIn, 'get_library_instance', lambda self, name: SimpleNamespace(
        execute_command=lambda *a, **kw: ('',0)))
    monkeypatch.setattr(BuiltIn, 'set_log_level', lambda self, level: 'INFO')
    library._network=lambda *args: calls.append('network')
    library._persistence=lambda *args: calls.append('probe')
    library._retrieval=lambda *args: calls.append('retrieval')
    library._oauth_persistence=lambda *args: calls.append('oauth')
    library._remembered_persistence=lambda *args: calls.append('remembered')
    library._cimd_persistence=lambda *args: calls.append('cimd')
    def wait(self, name, *args):
        assert name == 'Wait Until Keyword Succeeds'
        assert args == ('30s','2s','Check application route')
        calls.append('health')
        if not ready: raise AssertionError('application not ready')
    monkeypatch.setattr(BuiltIn, 'run_keyword', wait)
    if ready:
        library.verify_disposable_identity_persistence('czero7')
        assert calls == ['network','health','cimd','probe','retrieval','oauth','remembered']
    else:
        with pytest.raises(AssertionError, match='application not ready'):
            library.verify_disposable_identity_persistence('czero7')
        assert calls == ['network','health']


def test_identity_backup_reuses_existing_encryption_repository(monkeypatch):
    library = runpy.run_path(str(ROOT / 'tests/CzeroBackup.py'))['CzeroBackup']()
    commands=[]
    def execute(command, **kwargs):
        commands.append(command)
        assert 'add-backup-repository' not in command
        if 'api-cli run add-backup ' in command:
            import shlex
            request=json.loads(shlex.split(command)[-1])
            assert request['repository']=='existing-repository'
            assert request['instances']==['czero7']
            return '2',0
        return 'czero/stable-logical-uuid',0
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:SimpleNamespace(execute_command=execute))
    monkeypatch.setattr(BuiltIn,'set_log_level',lambda self,level:'INFO')
    result=library.create_disposable_backup('czero7','existing-repository')
    assert result=={'repository':'existing-repository','backup_id':2,'path':'czero/stable-logical-uuid'}
    assert len(commands)==2


def test_objects_browser_fills_credentials_without_robot_keyword_arguments(monkeypatch, accessibility_measurement):
    from vue_native_browser import NativeWebsite
    invocations=[]; filled=[]; commands=[]; secret='private-browser-fixture-value'
    def execute(command,**kwargs):
        commands.append(command)
        if command.startswith('cat '): return json.dumps({'password':secret})
        return '', '', 0
    ssh=SimpleNamespace(execute_command=execute)
    browser=SimpleNamespace(fill_text=lambda selector,value:filled.append((selector,value)),
        get_element_count=lambda selector:0,
        evaluate_javascript=accessibility_measurement)
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:ssh if name=='SSHLibrary' else browser)
    monkeypatch.setattr(BuiltIn,'set_log_level',lambda self,level:'INFO')
    monkeypatch.setattr(BuiltIn,'run_keyword',lambda self,name,*args:invocations.append((name,args)))
    # Public REST fixture writes are independently exercised against PostgreSQL.
    # This harness test isolates the credentials/Robot reporting boundary.
    def api(self,path,data=None,method=None,**options):
        if path=='me':return {'browser_session':{'remembered':True}}
        return {'id':'00000000-0000-4000-8000-000000000001','revision':2 if method=='PUT' else 1}
    monkeypatch.setattr(NativeWebsite,'api',api)
    library=runpy.run_path(str(ROOT/'tests/CzeroSso.py'))['CzeroSso']()
    library.verify_disposable_objects_browser('czero7.test')
    assert filled.count(('input[name="password"]',secret))==2
    assert sum(name == 'Browser.Go To' and args[0].endswith('/tables') for name,args in invocations) == 2
    assert sum(name == 'Browser.Click' and 'Browser inventory' in args[0] for name,args in invocations) == 2
    assert all(secret not in str(item) for item in invocations+commands)


def test_search_browser_keeps_credentials_out_of_robot_arguments(monkeypatch, accessibility_measurement):
    invocations=[]; filled=[]; commands=[]; secret='private-search-fixture-value'
    def execute(command, **kwargs):
        commands.append(command)
        if command.endswith('/expected-identities.json'):
            return json.dumps({'knowledge':{'page':{'title':'Synthetic Wiki'}}})
        return json.dumps({'password':secret}) if command.startswith('cat ') else ('', '', 0)
    ssh=SimpleNamespace(execute_command=execute)
    browser=SimpleNamespace(fill_text=lambda selector,value:filled.append((selector,value)),
        evaluate_javascript=accessibility_measurement,get_element_count=lambda selector:0,
        get_property=lambda selector,name:False)
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:ssh if name=='SSHLibrary' else browser)
    monkeypatch.setattr(BuiltIn,'set_log_level',lambda self,level:'INFO')
    monkeypatch.setattr(BuiltIn,'run_keyword',lambda self,name,*args:invocations.append((name,args)))
    library=runpy.run_path(str(ROOT/'tests/CzeroSso.py'))['CzeroSso']()
    library.verify_disposable_search_browser('czero7.test')
    assert filled.count(('input[name="password"]',secret))==2
    assert all(secret not in str(item) for item in invocations+commands)


def test_sso_dependency_installation_can_use_a_longer_bounded_deadline(monkeypatch):
    namespace=runpy.run_path(str(ROOT/'tests/oidc_fixture.py')); durations=[]
    def run(args,**kwargs):
        durations.append(kwargs['timeout'])
        return SimpleNamespace(returncode=0,stdout=b'installed')
    monkeypatch.setattr(namespace['subprocess'],'run',run)
    assert namespace['command'](['safe-fixture-command'])=='installed'
    assert namespace['command'](['add-module','fixture-image','1'],timeout=480)=='installed'
    assert durations==[180,480]


def test_account_switch_uses_provider_restart_and_keeps_password_private(monkeypatch):
    calls=[];filled=[];private='private-switch-fixture-value'
    def execute(command,**kwargs):
        if command.startswith('cat '): return json.dumps({'password':private})
        return '','',0
    ssh=SimpleNamespace(execute_command=execute)
    browser=SimpleNamespace(fill_text=lambda selector,value:filled.append((selector,value)),
        get_element_count=lambda selector:1 if selector=='#reset-login' else 0)
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:ssh if name=='SSHLibrary' else browser)
    monkeypatch.setattr(BuiltIn,'set_log_level',lambda self,level:'INFO')
    monkeypatch.setattr(BuiltIn,'run_keyword',lambda self,name,*args:calls.append((name,args)))
    library=runpy.run_path(str(ROOT/'tests/CzeroSso.py'))['CzeroSso']()
    library.verify_disposable_account_switch_browser('czero7','czero7.test')
    assert ('Browser.Click',('#reset-login',)) in calls
    assert filled.count(('input[name="password"]',private))==2
    assert all(private not in str(call) for call in calls)


@pytest.fixture
def native_admin(accessibility_measurement):
    from vue_native_browser import NativeWebsite

    calls, reads = [], []
    old_id = '00000000-0000-4000-8000-000000000001'
    submitted_id = '00000000-0000-4000-8000-000000000002'
    transport = SimpleNamespace(
        armed=False, response_seen=False, selected=None,
        responses=[{'status': 201, 'id': submitted_id}],
        states={old_id: 'succeeded', submitted_id: 'succeeded'},
        detail_job=None, detail_run=None, reported_job=None,
    )
    app = NativeWebsite.__new__(NativeWebsite)
    app.origin = 'https://c0.example.test'
    app.host = 'c0.example.test'

    def evaluate(selector, script):
        if '__c0NativeJobResponse' not in script:
            return accessibility_measurement(selector, script)
        if 'XMLHttpRequest' in script:
            assert not transport.armed
            transport.armed = True
            return
        assert transport.armed
        transport.armed = False
        return transport.responses if transport.response_seen else []

    def job(identifier):
        return {'id': identifier, 'handler': 'health', 'state': transport.states[identifier]}

    def api(path):
        reads.append(path)
        if path == 'jobs':
            return {'jobs': [job(old_id), job(submitted_id)]}
        assert path.startswith('jobs/')
        exact = job(path.removeprefix('jobs/'))
        if transport.reported_job:
            exact['id'] = transport.reported_job
        return exact

    app.browser = SimpleNamespace(
        fill_text=lambda *args: calls.append(('Fill Text', args)),
        evaluate_javascript=evaluate,
        get_url=lambda: app.origin + '/admin/work',
    )
    app.ssh = SimpleNamespace(execute_command=lambda *args, **kwargs: (json.dumps({}), 0))
    app.builtin = SimpleNamespace(run_keyword=lambda name, *args: calls.append((name, args)))
    app.people_access = lambda *args: None
    app.discovery = lambda *args: None
    app.api = api

    def run(name, *args):
        calls.append((name, args))
        if name == 'Click' and args[0] == app.button('Queue job', '[role="dialog"] '):
            transport.response_seen = transport.armed
        if name == 'Click' and 'Details' in args[0]:
            transport.selected = next((identifier for identifier in transport.states if identifier in args[0]), None)
        if name == 'Get Text' and args[0].startswith('main pre') and transport.selected:
            return json.dumps({
                'job': job(transport.detail_job or transport.selected),
                'runs': {'runs': [{'job_id': transport.detail_run or transport.selected, 'state': 'succeeded'}]},
            })

    app.run = run
    return app, calls, reads, transport, old_id, submitted_id


def test_admin_browser_checks_real_controls_without_private_arguments(native_admin):
    app,calls,_,_,_,_=native_admin
    app.admin('admin','czero7')
    assert ('Click',(app.button('Load application','[role="dialog"] '),)) in calls
    assert ('Click',('role=option[name="health"]',)) in calls
    assert ('Uncheck Checkbox',('role=checkbox[name="Enabled"]',)) in calls
    assert ('Reload',()) in calls
    for role in ('reader','editor'):
        denied=[]
        app.run=lambda name,*args:denied.append((name,args))
        app.admin(role,'czero7')
        assert ('Get Element Count',('[role="grid"], aside a:text-is("Administration")','==',0)) in denied
        assert all(name not in ('Click','Fill Text') for name,_ in denied)


def test_native_admin_verifies_the_submitted_job_among_interleaved_health_jobs(native_admin):
    app, calls, reads, transport, old_id, submitted_id = native_admin
    transport.states[old_id] = 'failed'
    app.admin('admin', 'czero7')
    assert reads == ['jobs/' + submitted_id]
    assert ('Click', (app.button('Details', f'main li:has(> span:text-is("{submitted_id}"))'),)) in calls
    assert not any(name == 'Click' and old_id in args[0] for name, args in calls)
    assert not transport.armed


def test_native_job_details_selectors_survive_robot_dispatch(native_admin, monkeypatch):
    app, calls, _, transport, old_id, submitted_id = native_admin
    transport.states[old_id] = 'failed'
    dispatch = app.run
    del app.run
    app.builtin = BuiltIn()

    panel = f'main pre:has-text("{submitted_id}")'
    browser = ModuleType('_native_job_browser_fixture')

    def wait_for_elements_state(selector, state, timeout):
        if selector.startswith('main pre'):
            assert selector == panel
        return dispatch('Wait For Elements State', selector, state, f'timeout={timeout}')

    def get_text(selector):
        assert selector == panel
        return dispatch('Get Text', selector)

    browser.click = lambda selector: dispatch('Click', selector)
    browser.wait_for_elements_state = wait_for_elements_state
    browser.get_text = get_text
    browser.check_health_job = app._check_health_job
    monkeypatch.setitem(sys.modules, browser.__name__, browser)
    suite = RobotSuite('Native job selector dispatch')
    suite.resource.imports.library(browser.__name__, alias='Browser')
    suite.tests.create('Check submitted job').body.create_keyword('Browser.Check Health Job')

    result = suite.run(output=None, report=None, log=None, console='none').suite.tests[0]

    assert result.status == 'PASS', result.message
    row = f'main li:has(> span:text-is("{submitted_id}"))'
    assert ('Click', (app.button('Details', row),)) in calls
    assert ('Wait For Elements State', (panel, 'visible', 'timeout=30s')) in calls
    assert ('Get Text', (panel,)) in calls


@pytest.mark.parametrize(('defect', 'message'), [
    ('failed', 'Submitted health job did not succeed'),
    ('missing_response', 'Queue job did not return exactly one HTTP 201 response'),
    ('multiple_responses', 'Queue job did not return exactly one HTTP 201 response'),
    ('wrong_status', 'Queue job did not return exactly one HTTP 201 response'),
    ('invalid_id', 'Queue job response did not identify a job'),
    ('wrong_poll_id', 'Worker readback did not identify the submitted health job'),
    ('wrong_detail_job', 'Job details did not show the submitted health job'),
    ('wrong_detail_run', 'Job details did not show the submitted health job'),
])
def test_native_admin_rejects_missing_or_misattributed_job_evidence(native_admin, defect, message):
    app, _, reads, transport, old_id, submitted_id = native_admin
    if defect == 'failed':
        transport.states[submitted_id] = 'failed'
    elif defect == 'missing_response':
        transport.responses.clear()
    elif defect == 'multiple_responses':
        transport.responses.append({'status': 201, 'id': old_id})
    elif defect == 'wrong_status':
        transport.responses[0]['status'] = 200
    elif defect == 'invalid_id':
        transport.responses[0]['id'] = 'not-a-job-id'
    elif defect == 'wrong_poll_id':
        transport.reported_job = old_id
    elif defect == 'wrong_detail_job':
        transport.detail_job = old_id
    else:
        transport.detail_run = old_id
    with pytest.raises(AssertionError, match=message):
        app.admin('admin', 'czero7')
    reads_worker = defect in {'failed', 'wrong_poll_id', 'wrong_detail_job', 'wrong_detail_run'}
    assert reads == (['jobs/' + submitted_id] if reads_worker else [])
    assert not transport.armed


@pytest.mark.parametrize('page', ['home', 'projects'])
def test_accessibility_diagnostics_contain_only_counts_and_fixed_context(monkeypatch, accessibility_measurement, page):
    messages = []
    monkeypatch.setattr(BuiltIn, 'log_to_console', lambda self, value: messages.append(value))
    check = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['assert_accessibility']
    check(SimpleNamespace(evaluate_javascript=accessibility_measurement), page, 'admin')
    assert len(messages) == 1 and json.loads(messages[0].split('C0 accessibility: ',1)[1])['page'] == page
    assert '"controls_checked": 4' in messages[0]


@pytest.mark.parametrize('changes', [
    {'controls_checked': 'private fixture value'}, {'private fixture key': 1}, {'unnamed_controls': 1},
])
def test_accessibility_rejects_private_or_failing_results(monkeypatch, accessibility_measurement, changes):
    messages = []
    monkeypatch.setattr(BuiltIn, 'log_to_console', lambda self, value: messages.append(value))
    check = runpy.run_path(str(ROOT / 'tests/CzeroSso.py'))['assert_accessibility']
    browser = SimpleNamespace(evaluate_javascript=lambda *args: {**accessibility_measurement(), **changes})
    with pytest.raises(AssertionError) as error:
        check(browser, 'sources', 'reader')
    assert 'private fixture' not in str(error.value) + ''.join(messages)


@pytest.mark.parametrize('fault', [None, 'host', 'provider', 'certificate'])
def test_existing_sso_fixture_requires_exact_host_provider_and_valid_tls(tmp_path, fault):
    reuse=runpy.run_path(str(ROOT/'tests/oidc_fixture.py'))['reuse']
    (tmp_path/'personas.json').write_text(json.dumps({'host':'changed-czero7.test','password':'private-fixture'}))
    (tmp_path/'resources.json').write_text(json.dumps({'idp':'idp7','provider':'stable-fixture-id'}))
    reuse.__globals__['STATE']=tmp_path
    before=(tmp_path/'personas.json').read_bytes();calls=[]
    def command(args):
        calls.append(args)
        if args[0]=='openssl':
            if fault=='certificate':raise RuntimeError('Expired certificate')
            return ''
        return 'another-provider' if fault=='provider' else 'stable-fixture-id'
    reuse.__globals__['command']=command
    if fault:
        with pytest.raises(RuntimeError):reuse('other.test' if fault=='host' else 'changed-czero7.test')
    else:
        assert reuse('changed-czero7.test')=={'domain':'users.czero.test','idp':'stable-fixture-id','owner':'c0owner'}
    assert (tmp_path/'personas.json').read_bytes()==before
    assert not any('add-module' in arg or 'setup' in arg for args in calls for arg in args)


@pytest.mark.parametrize('stage,expected_app,expected_core',[
    ('seed','0.51.0','0.32.0'),('verify','0.53.0','0.34.0')])
def test_predecessor_profile_wrapper_uses_supplied_health_version(monkeypatch,stage,expected_app,expected_core):
    calls,levels,network = [],[],[]
    def execute(command,**options):
        calls.append(command)
        return ('C0 predecessor background: '+json.dumps({'stage':stage,'verified':True}),'',0) if options.get('return_stderr') else ('',0)
    ssh = SimpleNamespace(execute_command=execute)
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda self,name:ssh)
    monkeypatch.setattr(BuiltIn,'set_log_level',lambda self,level: levels.append(level) or ('NONE' if level=='INFO' else 'INFO'))
    monkeypatch.setattr(BuiltIn,'log',lambda *args:None)
    monkeypatch.setattr(BuiltIn,'log_to_console',lambda *args:None)
    waits=[]
    monkeypatch.setattr(BuiltIn,'run_keyword',lambda self,*args: waits.append(args))
    library = runpy.run_path(str(ROOT/'tests/CzeroSso.py'))['CzeroSso']()
    monkeypatch.setattr(library,'_network',lambda *args: network.append(args))
    library.predecessor_profile('czero7','czero7.test',stage,expected_app,expected_core)
    assert waits == [('Wait Until Keyword Succeeds','30s','2s','Check application route',expected_app,'czero7.test',expected_core)]
    assert network == ([(ssh,'czero7')] if stage=='verify' else [])
    admission = ' --reader-admission' if stage=='seed' else ''
    assert calls == ['python3 /tmp/profile_fixture.py '+stage+admission+' --background-module czero7','python3 /tmp/oidc_fixture.py check-logs czero7']
    assert levels == ['NONE','INFO','NONE','INFO']


def test_people_browser_never_toggles_discovery_after_browser_failure(monkeypatch):
    from vue_native_browser import NativeWebsite
    import shlex
    changed=[]
    def execute(command, **options):
        if '/get-configuration' in command:
            return json.dumps({}),0
        if '/configure-module' in command:
            args=shlex.split(command)
            changed.append(json.loads(args[args.index('--data')+1])['cimd_enabled'])
            return '','',0
        assert command == 'python3 /tmp/access_fixture.py czero7 prepare'
        return 'C0 workspace access: '+json.dumps({'phase':'prepare','fresh_reader':True,'pending_request':True,'self_service_read':True,'default_space_read':True}),'',0
    monkeypatch.setattr(BuiltIn,'get_library_instance',lambda *args:SimpleNamespace(execute_command=execute))
    monkeypatch.setattr(BuiltIn,'log_to_console',lambda *args:None)
    app=NativeWebsite.__new__(NativeWebsite)
    app.host='c0.example.test';app.builtin=BuiltIn()
    app.ssh=SimpleNamespace(execute_command=execute)
    def fail_browser(*args):raise AssertionError('Forced browser stop')
    app.run=fail_browser
    with pytest.raises(AssertionError,match='Forced browser stop'):
        app.people_access('czero7')
    assert changed == []


@pytest.mark.parametrize('after', ['https://c0.test/?space_id=selected#main-content',
    'https://c0.test/admin/spaces?space_id=other#main-content'])
def test_native_skip_guard_rejects_page_or_space_changes(after):
    from vue_native_browser import NativeWebsite
    urls=iter(['https://c0.test/admin/spaces?space_id=selected',after])
    app=NativeWebsite.__new__(NativeWebsite)
    app.browser=SimpleNamespace(get_url=lambda:next(urls));app.run=lambda *args:None
    with pytest.raises(AssertionError,match='Skip link changed page or selected space'):
        app.skip()
