# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[2]
OLD_WINDOW = 30 * 86400
NEW_WINDOW = 7 * 86400


@pytest.fixture
def policy_case(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    import oauth_fixture
    import oidc_fixture
    import oidc_probe
    import persistent_fixture
    import renewal_fixture

    def run(fault=None):
        host = 'policy.example.test'
        settings = {'connection_idle_seconds': OLD_WINDOW, 'host': host, 'lets_encrypt': False}
        profile = {'id': 'fixture-account', 'csrf_token': 'fixture-csrf'}
        client = {'client_id': 'fixture-client', 'revision': 1}
        grants, tokens, authorities = [], [], {}
        consents, renewed, revoked, configured, disabled = [], [], [], [], []
        now = 100.0
        current_window = OLD_WINDOW

        def date(timestamp):
            return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()

        class Browser:
            def __init__(self, origin):
                self.origin = origin
                self.cookies = []

            def login(self, *_):
                return profile

            def api(self, path, payload=None, method=None, csrf=None):
                if path == '/api/v1/oauth/clients/fixture-client':
                    assert method == 'PUT' and csrf == profile['csrf_token']
                    disabled.append(payload)
                else:
                    assert path in {'/api/v1/me', '/auth/logout'}
                return 200, json.dumps(profile).encode(), self.origin + path

        def task(path, payload):
            nonlocal current_window
            if path == 'module/czero901/configure-module':
                current_window = payload['connection_idle_seconds']
                configured.append(current_window)
                return {}
            assert path == 'module/czero901/get-configuration'
            return {**settings, 'connection_idle_seconds': current_window}

        def pair(grant, suffix):
            access_token = f'inert-access-{grant["id"]}-{suffix}'
            tokens.append({'hash': hashlib.sha256(access_token.encode()).hexdigest(),
                           'kind': 'access', 'grant_id': grant['id']})
            return {'access_token': access_token, 'refresh_token': f'inert-refresh-{grant["id"]}-{suffix}'}

        def issue(browser, _, __, ___, *, offline, expect_policy=None):
            assert offline
            consents.append(expect_policy)
            authority = {'id': f'authority-{len(grants)}', 'idle_seconds': current_window}
            authorities[authority['id']] = authority
            browser.cookies = [SimpleNamespace(name='c0_session', value=authority['id'])]
            grant = {'id': f'grant-{len(grants)}', 'native_authority_id': authority['id'],
                     'persistent': True, 'expires_at': None,
                     'last_used_at': date(now), 'idle_until': date(now + current_window)}
            grants.append(grant)
            return pair(grant, 'issued'), profile

        def native(_, payload):
            if payload['operation'] == 'snapshot':
                return authorities[payload['cookie']]
            assert payload['operation'] == 'revoke'
            revoked.append(payload['id'])
            return {'provider_revoked': True}

        def snapshot(module_id, client_id):
            assert (module_id, client_id) == ('czero901', client['client_id'])
            return deepcopy({'grants': grants, 'tokens': tokens})

        def refresh(_, __, previous):
            nonlocal now
            index = len(renewed)
            assert previous['refresh_token'] == f'inert-refresh-grant-{index}-issued'
            renewed.append(index)
            now += 2
            grant = grants[index]
            seconds = authorities[grant['native_authority_id']]['idle_seconds']
            if fault == 'shortened_old':
                seconds = NEW_WINDOW
            if fault == 'extended_new' and index == 1:
                seconds = OLD_WINDOW
            activity = now + 30 if fault == 'future_activity' else now
            if fault != 'stale_activity':
                grant.update(last_used_at=date(activity), idle_until=date(activity + seconds))
            if fault == 'shortened_both_on_second_refresh' and index == 1:
                for existing in grants:
                    last_used = datetime.fromisoformat(existing['last_used_at']).timestamp()
                    existing['idle_until'] = date(last_used + NEW_WINDOW)
            if fault == 'unchanged_access':
                return 200, previous
            if fault == 'wrong_grant':
                grant = grants[1 - index]
            return 200, pair(grant, 'renewed')

        monkeypatch.setattr(oidc_fixture, 'task', task)
        monkeypatch.setattr(oidc_probe, 'Browser', Browser)
        monkeypatch.setattr(oauth_fixture, 'registered', lambda *_, **__: client)
        monkeypatch.setattr(oauth_fixture, 'snapshot', snapshot)
        monkeypatch.setattr(renewal_fixture, 'public_refresh', refresh)
        monkeypatch.setattr(persistent_fixture, 'issue', issue)
        monkeypatch.setattr(persistent_fixture, 'native', native)
        monkeypatch.setattr(persistent_fixture, 'time', SimpleNamespace(time=lambda: now))
        try:
            result = persistent_fixture.policy_change('czero901', settings, {'host': host, 'password': 'fixture'})
            assert renewed == [0, 1]
            return result
        finally:
            if fault == 'shortened_both_on_second_refresh':
                assert renewed == [0, 1]
            assert consents == [None, NEW_WINDOW]
            assert configured == [NEW_WINDOW, OLD_WINDOW]
            assert disabled == [{'enabled': False, 'expected_revision': client['revision']}]
            assert revoked == ['authority-0', 'authority-1']

    return run


def test_policy_change_verifies_both_retained_windows(policy_case):
    assert policy_case() is True


def test_second_refresh_cannot_shorten_the_first_grant(policy_case):
    with pytest.raises(AssertionError, match='Renewed background grant changed inactivity policy'):
        policy_case('shortened_both_on_second_refresh')


@pytest.mark.parametrize(('fault', 'message'), [
    ('shortened_old', 'Renewed background grant changed inactivity policy'),
    ('extended_new', 'Renewed background grant changed inactivity policy'),
    ('stale_activity', 'Background grant activity did not reflect the refresh'),
    ('future_activity', 'Background grant activity did not reflect the refresh'),
    ('wrong_grant', 'Could not identify the fixture background grant'),
    ('unchanged_access', 'Background refresh did not issue a new access token'),
])
def test_successful_refresh_alone_cannot_prove_retained_windows(policy_case, fault, message):
    with pytest.raises(AssertionError, match=message):
        policy_case(fault)
