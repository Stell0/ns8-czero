# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import nullcontext
import json
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler

import pytest


ROOT = Path(__file__).resolve().parents[2]
POLICY = {'absolute_seconds': 28800, 'idle_seconds': 3600}
SHORT_POLICY = {'absolute_seconds': 120, 'idle_seconds': 60}
CLIENT = {'client_id': 'fixture', 'revision': 1}


@pytest.fixture
def renewal_case(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    import renewal_fixture

    monkeypatch.setattr(renewal_fixture, 'STATE', tmp_path)
    (tmp_path / 'personas.json').write_text(json.dumps({
        'host': 'renewal.example.test', 'password': 'synthetic-password',
    }))
    monkeypatch.setattr(renewal_fixture, 'verify_profile', lambda _, profile: profile['id'])
    profile = {'id': 'synthetic-owner', 'csrf_token': 'synthetic-csrf'}

    class Response:
        def __init__(self, request, status, payload):
            self.status = status
            self.geturl = lambda: request.full_url
            self.read = lambda: json.dumps(payload).encode()

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

    configured, disabled = [], []

    def run(*, discard_expired_cookie=False, failure=None, fail_restore=False):
        elapsed = 0
        policy = POLICY
        browsers, observations, refreshes = [], [], {}

        def configure(value):
            nonlocal policy
            configured.append(value)
            if value == POLICY and fail_restore:
                raise RuntimeError('Synthetic policy restoration failure')
            policy = value

        def sleep(seconds):
            nonlocal elapsed
            elapsed += seconds

        def issue(browser, *_):
            token = f'inert-refresh-{browser.number}-{browser.issued}'
            browser.issued += 1
            refreshes[token] = browser
            return {'expires_in': 900, 'scope': 'c0:read', 'refresh_token': token,
                    'access_token': f'inert-access-{browser.number}'}

        class Browser(renewal_fixture.Browser):
            def __init__(self, origin):
                self.origin = origin
                self.number = len(browsers)
                self.deadline = elapsed + policy['absolute_seconds']
                self.idle_deadline = elapsed + policy['idle_seconds']
                self.issued = 0
                self.logged_out = False
                self.cookie = f'inert-session-{self.number}'
                self.cookies = [SimpleNamespace(name='c0_session', value=self.cookie)]
                self.opener = self
                self.profile_opener = self
                browsers.append(self)

            def login(self, *_):
                return profile

            def expired(self):
                return self.logged_out or elapsed >= (self.idle_deadline if self.number == 2 else self.deadline)

            def open(self, request, timeout):
                path = urlsplit(request.full_url).path
                if path == '/api/v1/me':
                    expected = f'c0_session={self.cookie}'
                    explicit = request.get_header('Cookie')
                    carried = explicit or (expected if not self.expired() else None)
                    if self.number == 1:
                        if self.expired() and discard_expired_cookie:
                            carried = None
                        observations.append((self.expired(), carried == expected, explicit == expected))
                    if not carried:
                        return Response(request, 401, {'detail': 'not_authenticated'})
                    if carried != expected or self.expired():
                        return Response(request, 401, {'detail': 'invalid_session'})
                    return Response(request, 200, profile)
                if path == '/oauth/token':
                    token = parse_qs(request.data.decode())['refresh_token'][0]
                    owner = refreshes.pop(token, None)
                    if owner is None or owner.expired():
                        return Response(request, 400, {'error': 'invalid_grant'})
                    return Response(request, 200, issue(owner))
                if path == '/api/v1/object-types':
                    return Response(request, 401 if self.expired() else 200, {})
                if path == '/auth/logout':
                    self.logged_out = True
                    return Response(request, 200, {})
                if path == '/api/v1/oauth/clients/fixture':
                    assert request.get_method() == 'PUT'
                    assert request.get_header('X-c0-csrf') == profile['csrf_token']
                    disabled.append(json.loads(request.data))
                    return Response(request, 200, {})
                raise AssertionError('Unexpected disposable renewal request')

        def snapshot(_, browser):
            if (failure, browser.number) in {('initial snapshot', 0), ('short snapshot', 1)}:
                raise RuntimeError('Synthetic snapshot failure')
            generation = int(elapsed >= 300)
            return {'id': browser.number, 'absolute': browser.deadline, 'idle': browser.idle_deadline,
                    'native_expiry': 240 + 240 * generation,
                    'access_fingerprint': generation, 'refresh_fingerprint': generation}

        def sdk(*_):
            if failure == 'SDK':
                raise RuntimeError('Synthetic SDK failure')

        monkeypatch.setattr(renewal_fixture, 'issue', issue)
        clock = SimpleNamespace(monotonic=lambda: elapsed, time=lambda: elapsed, sleep=sleep)
        measurement = renewal_fixture.run(
            'czero901', browser_factory=Browser, snapshot_fn=snapshot, sdk_fn=sdk,
            configure_fn=configure, policy=POLICY, clock=clock,
            register_fn=lambda *_, **__: CLIENT.copy(),
        )
        return measurement, observations

    return SimpleNamespace(run=run, configured=configured, disabled=disabled)


def test_absolute_expiry_uses_same_private_cookie_before_and_after_deadline(renewal_case):
    measurement, observations = renewal_case.run()
    assert measurement['absolute_bound_preserved'] == 1
    assert measurement['absolute_elapsed_seconds'] >= 120
    assert (False, True, True) in observations
    assert [event for event in observations if event[0]] == [(True, True, True)]
    assert 'inert-session-' not in json.dumps(measurement)
    assert renewal_case.disabled == [{'enabled': False, 'expected_revision': CLIENT['revision']}]


def test_cookie_free_401_cannot_qualify_as_absolute_expiry(renewal_case):
    with pytest.raises(AssertionError, match='Captured session rejection was not established'):
        renewal_case.run(discard_expired_cookie=True)


@pytest.mark.parametrize(('failure', 'expected_error', 'expected_policy'), [
    ('initial snapshot', 'Synthetic snapshot failure', []),
    ('short snapshot', 'Synthetic snapshot failure', [SHORT_POLICY, POLICY]),
    ('SDK', 'Synthetic SDK failure', [SHORT_POLICY, POLICY]),
])
def test_failure_disables_registered_client(renewal_case, failure, expected_error, expected_policy):
    with pytest.raises(RuntimeError, match=expected_error):
        renewal_case.run(failure=failure)
    assert renewal_case.configured == expected_policy
    assert renewal_case.disabled == [{'enabled': False, 'expected_revision': CLIENT['revision']}]


def test_restore_failure_still_attempts_client_disable(renewal_case):
    with pytest.raises(RuntimeError, match='Synthetic policy restoration failure'):
        renewal_case.run(failure='short snapshot', fail_restore=True)
    assert renewal_case.configured == [SHORT_POLICY, POLICY]
    assert renewal_case.disabled == [{'enabled': False, 'expected_revision': CLIENT['revision']}]


def test_captured_cookie_is_excluded_from_redirects(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    from oidc_probe import Browser, NoRedirect

    redirected_url = 'https://other.example.test/api/v1/me'
    browser = Browser.__new__(Browser)
    browser.origin = 'https://renewal.example.test'

    def redirect(request, timeout):
        assert request.get_header('Cookie') == 'c0_session=inert-test-cookie'
        redirected = HTTPRedirectHandler().redirect_request(
            request, None, 302, 'Found', {}, redirected_url,
        )
        assert not redirected.has_header('Cookie')
        assert NoRedirect().redirect_request(request, None, 302, 'Found', {}, redirected_url) is None
        raise HTTPError(request.full_url, 302, 'Found', {'Location': redirected_url}, BytesIO())

    browser.profile_opener = SimpleNamespace(open=redirect)
    with pytest.raises(AssertionError, match='Session profile check unexpectedly redirected'):
        browser.session_profile('inert-test-cookie')


@pytest.mark.parametrize(('status', 'body'), [
    (200, b'{"id":"synthetic-owner"}'),
    (401, b'{"detail":"invalid_session"}'),
    (302, b''),
])
def test_signed_http_adapter_sends_the_captured_cookie_directly(monkeypatch, tmp_path, status, body):
    monkeypatch.syspath_prepend(str(ROOT / 'tests' / 'integration'))
    from fastapi import testclient
    from test_session_renewal_http import ORIGIN, test_exact_native_renewal_probe_through_signed_http_with_controlled_clock
    import renewal_fixture

    cookie = 'inert-captured-cookie'
    profile_url = ORIGIN + '/api/v1/me'
    requests = []
    engine = SimpleNamespace(begin=nullcontext)
    app = SimpleNamespace(state=SimpleNamespace(auth=SimpleNamespace(
        access=SimpleNamespace(database=SimpleNamespace(engine=engine)),
    )))

    class HttpClient:
        def __init__(self, application, *, base_url, follow_redirects):
            assert application is app and base_url == ORIGIN and follow_redirects is False
            self.cookies = SimpleNamespace(jar=[])

        def get(self, path, *, headers, follow_redirects):
            requests.append((path, headers, follow_redirects))
            return SimpleNamespace(status_code=status, content=body, url=profile_url,
                                   headers={'location': 'https://other.example.test/'})

        def close(self):
            pass

    def run(_, *, browser_factory, **kwargs):
        browser = browser_factory(ORIGIN)
        if status == 302:
            with pytest.raises(AssertionError, match='Session profile check unexpectedly redirected'):
                browser.session_profile(cookie)
        else:
            assert browser.session_profile(cookie) == (status, body, profile_url)
        return {'elapsed_seconds': 330, 'idle_elapsed_seconds': 60, 'absolute_elapsed_seconds': 120,
                'native_access_renewals': 1, 'client_disabled': 1, 'logout_and_reconnect': 1}

    monkeypatch.setattr(testclient, 'TestClient', HttpClient)
    monkeypatch.setattr(renewal_fixture, 'run', run)
    test_exact_native_renewal_probe_through_signed_http_with_controlled_clock(
        (app, {}, [0], {'values': []}), monkeypatch, tmp_path,
    )
    assert requests == [('/api/v1/me', {'Origin': ORIGIN, 'Cookie': 'c0_session=' + cookie}, False)]
