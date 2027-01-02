# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import copy
import json
from pathlib import Path
import runpy
import secrets
import sys
from tempfile import TemporaryDirectory
from types import ModuleType, SimpleNamespace
from urllib.parse import parse_qs, urlsplit

import pytest
from robot.api import TestSuite as RobotSuite, logger

ROOT=Path(__file__).resolve().parents[2]
MODULE=runpy.run_path(str(ROOT/'tests/workspace_access_evidence.py'))
VALID=[{'phase':phase,**copy.deepcopy(fields)} for phase,fields in MODULE['EXPECTED'].items()]
DISCONNECTED = {
    'phase': 'disconnected', 'selected_status': 401, 'selected_refresh_status': 400,
    'sibling_status': 200, 'sibling_refresh_status': 200, 'other_status': 200,
    'other_refresh_status': 200,
}


def test_all_actual_access_stages_are_required():
    assert MODULE['require_stages'](VALID)==VALID
    for index in range(len(VALID)):
        with pytest.raises(AssertionError):MODULE['require_stages'](VALID[:index]+VALID[index+1:])
    with pytest.raises(AssertionError):MODULE['require_stages'](VALID+[VALID[0]])


@pytest.mark.parametrize('phase,key,value',[
    ('approved','allowed_scopes',['c0:read']),('approved','user_role','editor'),
    ('disconnected','selected_status',200),('disconnected','sibling_status',401),
    ('disconnected','other_status',401),('disconnected','selected_refresh_status',200),
    ('disconnected','sibling_refresh_status',400),('disconnected','other_refresh_status',400),
    ('blocked_after_restart','blocked_signins',0),
    ('blocked','blocked',1),('blocked_after_restart','restart_changed',False),('unblocked','member_statuses',[200,401]),
    ('manage_permissions','workspace_status',403),('editor_permissions','workspace_status',200),
    ('unblocked','clients_disabled',False),('prepare','fresh_reader',False),
    ('prepare','self_service_read',False),('prepare','default_space_read',False),
    ('blocked_after_restart','public_space_preserved',False),
])
def test_false_or_private_access_evidence_is_rejected(phase,key,value):
    rows=copy.deepcopy(VALID);row=next(r for r in rows if r['phase']==phase);row[key]=value
    with pytest.raises(AssertionError):MODULE['require_stages'](rows)
    row[key]=MODULE['EXPECTED'][phase][key];row['private']='must-not-appear'
    with pytest.raises(AssertionError):MODULE['require_stages'](rows)


def test_disconnect_validator_rejects_swapped_and_aggregate_results():
    validate = MODULE['validate_measurement']
    assert validate(DISCONNECTED) == DISCONNECTED
    with pytest.raises(AssertionError, match='Incomplete workspace access evidence'):
        validate({**DISCONNECTED, 'selected_status': 200, 'selected_refresh_status': 200,
                  'sibling_status': 401, 'sibling_refresh_status': 400})
    with pytest.raises(AssertionError, match='Incomplete workspace access evidence'):
        validate({'phase': 'disconnected', 'member_statuses': [200, 401],
                  'other_status': 200, 'refresh_status': 400})


@pytest.mark.parametrize('outcome', [
    'selected', 'wrong-row', 'swapped', 'sibling-renewal-denied', 'rotated-access-denied',
])
def test_native_disconnect_dispatch_preserves_the_bound_sibling(monkeypatch, tmp_path, capsys, outcome):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    run = runpy.run_path(str(ROOT / 'tests/access_fixture.py'))['run']
    state = tmp_path / 'workspace-access.json'
    state.write_text(json.dumps({'member_id': 'member-id', 'request_id': 'pending-id'}))
    client = {'client_id': 'fixture-client'}
    identifiers = {'selected': 'z-selected', 'sibling': 'a-sibling'}
    grants = {}
    refreshes = []
    listed_offsets = []
    disconnected = False
    removed = 'sibling' if outcome == 'wrong-row' else 'selected'

    class PersonaState:
        def __truediv__(self, name):
            assert name == 'personas.json'
            return SimpleNamespace(read_text=lambda: json.dumps({'host': 'isolated.test', 'password': 'inert'}))

    def pair(label):
        return {'access_token': label + '-access', 'refresh_token': label + '-refresh'}

    def issue(browser, profile, client):
        label = 'other' if browser.persona == 'c0owner' else ('sibling' if grants else 'selected')
        grants[label] = pair(label)
        return grants[label]

    class Browser:
        def __init__(self, origin):
            self.origin = origin

        def login(self, persona, password):
            self.persona = persona
            return {'role': 'reader', 'csrf_token': 'inert'}

        def logout(self, profile):
            pass

        def api(self, path, data, method, csrf):
            route = urlsplit(path)
            if route.path == '/api/v1/access/workspace':
                return 200, json.dumps({'accounts': [
                    {'id': 'member-id', 'username': 'c0member', 'role': 'reader', 'blocked': False}
                ]}), None
            if path == '/api/v1/access/requests/pending-id':
                assert method == 'DELETE'
                return 204, '', None
            assert route.path == '/api/v1/access/accounts/member-id/applications'
            rows = [{'kind': 'request', 'id': 'pending-id'}]
            rows += [{'kind': 'connection', 'id': identifier, **client}
                     for label, identifier in sorted(identifiers.items(), key=lambda item: item[1])
                     if label in grants and not (disconnected and label == removed)]
            if not route.query:
                return 200, json.dumps({'applications': rows}), None
            offset = int(parse_qs(route.query)['offset'][0])
            listed_offsets.append(offset)
            return 200, json.dumps({'applications': rows[offset:offset+1], 'has_more': offset+1 < len(rows)}), None

        def request(self, path, body=None, method=None, headers=None):
            revoked = 'sibling' if outcome == 'swapped' else 'selected'
            if path == '/api/v1/profile':
                token = headers['Authorization'].removeprefix('Bearer ')
                rejected = disconnected and (token == grants[revoked]['access_token']
                                             or outcome == 'rotated-access-denied' and token == 'sibling-rotated-access')
                return (401 if rejected else 200), '', None
            assert path == '/oauth/token' and method == 'POST'
            form = parse_qs(body.decode())
            assert form['client_id'] == [client['client_id']] and form['resource'] == [self.origin + '/mcp']
            label = next(label for label, issued in grants.items() if form['refresh_token'] == [issued['refresh_token']])
            refreshes.append(label)
            if label == revoked or (label == 'sibling' and outcome == 'sibling-renewal-denied'):
                return 400, '{"error":"invalid_grant"}', None
            return 200, json.dumps(pair(label + '-rotated')), None

    for key, value in {'STATE': PersonaState(), 'PATH': state, 'Browser': Browser,
                       'registered': lambda *args, **kwargs: client, 'issue': issue}.items():
        monkeypatch.setitem(run.__globals__, key, value)
    run('czero7', 'declined')
    capsys.readouterr()
    bound = json.loads(state.read_text())['member_connections']
    assert bound == {label: {'id': identifier, 'pair': grants[label]} for label, identifier in identifiers.items()}
    assert max(listed_offsets) == 2  # The second issuance changes the first page.
    run('czero7', 'selectors')
    assert json.loads(capsys.readouterr().out) == {
        'member_id': 'member-id', 'request_id': 'pending-id', 'selected_connection_id': 'z-selected',
    }

    disconnected = True
    if outcome == 'selected':
        run('czero7', 'disconnected')
        marker, evidence = capsys.readouterr().out.split(': ', 1)
        assert marker == 'C0 workspace access' and json.loads(evidence) == DISCONNECTED
        updated = json.loads(state.read_text())
        assert updated['member_connections']['sibling']['pair'] == pair('sibling-rotated')
        assert updated['owner_pair'] == pair('other-rotated')
    else:
        expected = {
            'wrong-row': 'wrong connection rows',
            'swapped': 'Incomplete workspace access evidence',
            'sibling-renewal-denied': 'Incomplete workspace access evidence',
            'rotated-access-denied': 'usable renewal',
        }
        with pytest.raises(AssertionError, match=expected[outcome]):
            run('czero7', 'disconnected')
        assert capsys.readouterr().out == ''
        assert json.loads(state.read_text())['member_connections'] == bound
    assert refreshes == ([] if outcome == 'wrong-row' else ['selected', 'sibling', 'other'])


@pytest.mark.parametrize('click_fails', [False, True], ids=['selected', 'click-error'])
def test_native_browser_clicks_the_private_selector_and_reports_only_measurements(monkeypatch, capfd, click_fails):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    from vue_native_browser import NativeWebsite

    phases = []
    selectors = {'member_id': 'member-id', 'request_id': 'request-id'}
    private_id = secrets.token_hex(16)
    selected = f'[data-application-id="{private_id}"] >> role=button[name="Disconnect"]'
    confirmation = '[role="dialog"] >> role=button[name="Disconnect"]'
    disconnect_clicks = []

    def execute(command, **options):
        if command == 'cat /tmp/czero-oidc-fixture/personas.json':
            return '{"password": "synthetic-password"}'
        if command == 'api-cli run module/czero7/get-configuration':
            return '{}', 0
        if command == 'api-cli run node/1/restart-module --data \'{"module_id": "czero7"}\'':
            return '', '', 0
        prefix = 'python3 /tmp/access_fixture.py czero7 '
        assert command.startswith(prefix)
        phase = command.removeprefix(prefix)
        if phase == 'selectors':
            if phases[-1] == 'declined':
                return json.dumps({**selectors, 'selected_connection_id': private_id}), 0
            assert phases[-1] == 'prepare'
            return json.dumps(selectors), 0
        phases.append(phase)
        return 'C0 workspace access: ' + json.dumps({'phase': phase, **MODULE['EXPECTED'][phase]}), '', 0

    def click(selector):
        if selector.endswith('role=button[name="Disconnect"]'):
            disconnect_clicks.append(selector)
            logger.info('Synthetic browser click: ' + selector)
            if click_fails and selector == selected:
                raise RuntimeError('Synthetic browser click failed: ' + selector)

    def no_operation(*args):
        pass

    browser = ModuleType('_workspace_access_browser_fixture')
    browser.click = click
    browser.reload = browser.get_text = browser.get_property = no_operation
    browser.check_checkbox = no_operation
    browser.wait_for_elements_state = lambda selector, state, timeout: None
    ssh = ModuleType('_workspace_access_ssh_fixture')
    ssh.execute_command = execute
    monkeypatch.setitem(sys.modules, browser.__name__, browser)
    monkeypatch.setitem(sys.modules, ssh.__name__, ssh)
    monkeypatch.setattr(NativeWebsite, 'spaces', NativeWebsite.people_access)
    monkeypatch.setattr(NativeWebsite, 'accessible', no_operation)

    suite = RobotSuite('Native workspace disconnect')
    suite.resource.imports.library(browser.__name__, alias='Browser')
    suite.resource.imports.library(ssh.__name__, alias='SSHLibrary')
    suite.resource.imports.library(str(ROOT / 'tests' / 'CzeroSso.py'))
    route_check = suite.resource.keywords.create('Check application route')
    route_check.body.create_keyword('No Operation')
    test = suite.tests.create('Disconnect selected connection')
    test.body.create_keyword('Verify Disposable Spaces Browser', args=('czero7', 'workspace.invalid'))

    with TemporaryDirectory(prefix='czero-disconnect-robot-') as directory:
        output = Path(directory) / 'output.xml'
        result = suite.run(output=str(output), log=None, report=None, console='none')
        console = capfd.readouterr()
        expected_clicks = [selected] if click_fails else [selected, confirmation]
        if disconnect_clicks != expected_clicks:
            pytest.fail('Disconnect did not target the selected row and expected confirmation', pytrace=False)
        if private_id.encode() in output.read_bytes():
            pytest.fail('Selected connection identifier entered Robot XML', pytrace=False)

    if any(value in console.out or value in console.err for value in [private_id, *selectors.values()]):
        pytest.fail('Private access selector entered Robot console output', pytrace=False)
    evidence = [json.loads(message.split(': ', 1)[1]) for message in console.out.splitlines()]
    test_result = result.suite.tests[0]
    if click_fails:
        assert test_result.status == 'FAIL'
        assert test_result.message == 'Disposable spaces browser failed (RuntimeError)'
        assert evidence == VALID[:3]
    else:
        assert test_result.status == 'PASS', test_result.message
        assert MODULE['require_stages'](evidence) == VALID
