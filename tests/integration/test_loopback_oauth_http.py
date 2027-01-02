# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Signed Reader approval, real metadata HTTPS and exact code redemption."""
import asyncio
import os
from urllib.parse import parse_qs, urlsplit

import pytest
from sqlalchemy import text

from test_cimd_http import cimd_http, certificates, Harness, URL, document
from test_auth_http import application
from test_onboarding_http import browser, signin, headers, parameters
from test_oauth_server_http import RESOURCE

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.mark.parametrize('host', ['localhost', '127.0.0.1', '[::1]'])
@pytest.mark.parametrize('method', ['GET', 'POST'])
def test_native_reader_approval_consent_reconnect_and_exact_token_callback(cimd_http, monkeypatch, certificates, host, method):
    async def check():
        app, _, registry = cimd_http
        registry.access.admit_readers = True
        registered = 'http://' + host + '/callback'
        async with Harness(monkeypatch, certificates) as harness:
            harness.body = document(redirect_uris=[registered])
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as admin, browser(app) as user:
                admin_profile = await signin(admin)
                profile = await signin(user, code='unit-only-forbidden-code')
                assert profile['role'] == 'reader'
                for port in (53123, 53124):
                    callback = 'http://' + host + ':' + str(port) + '/callback'
                    raw, verifier = parameters(redirect_uri=callback)
                    response = (await user.get('/oauth/authorize', params=raw) if method == 'GET'
                                else await user.post('/oauth/authorize', data=raw))
                    if port == 53123:
                        assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/oauth/connect'
                        pending = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
                        assert pending.status_code == 200 and urlsplit(pending.json()['next']).path == '/oauth/consent'
                        assert registry.clients._lookup(URL)['allowed_scopes'] == ['c0:read']
                        path = '/api/v1/access/accounts/' + profile['id'] + '/applications'
                        assert (await admin.get(path)).json()['applications'] == []
                        for rejected in ('http://localhost.evil.test:53123/callback',
                                         'http://' + host + ':53123/other',
                                         'https://' + host + ':53123/callback'):
                            denied = await user.get('/oauth/authorize', params={**raw, 'redirect_uri': rejected})
                            assert denied.status_code == 400
                            assert 'location' not in denied.headers and 'set-cookie' not in denied.headers
                        repeated = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
                        assert repeated.status_code == 200 and repeated.json() == pending.json()
                    else:
                        # Already approved: exercise both Core and the SDK's authorization guard.
                        assert response.status_code == 302 and response.headers['location'].split('?')[0].endswith('/oauth/consent')
                    view = await user.get('/oauth/consent/request')
                    assert view.status_code == 200 and view.json()['callback'] == callback
                    assert view.json()['eligible_scopes'] == ['c0:read']
                    result = await user.post('/oauth/consent',
                        json={'draft_id': view.json()['draft_id'], 'approve': True, 'scopes': ['c0:read']},
                        headers=headers(profile))
                    assert result.status_code == 200
                    target = urlsplit(result.json()['redirect_uri'])
                    assert target._replace(query='').geturl() == callback
                    query = parse_qs(target.query)
                    assert query['state'] == [raw['state']]
                    token = {'grant_type': 'authorization_code', 'client_id': URL, 'redirect_uri': callback,
                             'code': query['code'][0], 'code_verifier': verifier, 'resource': RESOURCE}
                    for changed in ({'redirect_uri': registered}, {'redirect_uri': callback.replace(str(port), '53125')},
                                    {'code_verifier': 'x' * 43}):
                        assert (await user.post('/oauth/token', data={**token, **changed})).status_code == 400
                    pair = await user.post('/oauth/token', data=token)
                    assert pair.status_code == 200 and pair.json()['scope'] == 'c0:read'
                    async with browser(app) as token_client:
                        assert (await token_client.get('/api/v1/profile')).status_code == 401
                        authorized = await token_client.get('/api/v1/profile',
                            headers={'Authorization': 'Bearer ' + pair.json()['access_token']})
                        assert authorized.status_code == 200
                        assert authorized.json()['id'] == profile['id']
                    assert (await user.post('/oauth/token', data=token)).status_code == 400
                    saved = registry.clients._lookup(URL)
                    assert saved['redirect_uris'] == [registered] and saved['allowed_scopes'] == ['c0:read']
                    assert (await user.get('/api/v1/me')).json()['role'] == 'reader'
    asyncio.run(check())


def test_native_preview_requires_the_bound_administrator_and_rechecks_at_approval(
        cimd_http, monkeypatch, certificates):
    async def check():
        app, _, registry = cimd_http
        registry.access.admit_readers = True
        registered = 'http://127.0.0.1/callback'
        callback = 'http://127.0.0.1:53123/callback'
        path = '/oauth/connect/preview'
        async with Harness(monkeypatch, certificates) as harness:
            harness.body = document(redirect_uris=[registered])
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as admin, browser(app) as reader:
                admin_profile = await signin(admin)
                reader_profile = await signin(reader, code='unit-only-forbidden-code')
                raw, _ = parameters(redirect_uri=callback, scope='c0:write')
                assert (await admin.get('/oauth/authorize', params=raw)).status_code == 302
                handoff = await admin.post('/oauth/connect/request', json={}, headers=headers(admin_profile))
                assert handoff.status_code == 200 and handoff.json()['callback'] == callback

                assert (await admin.post(path, json={})).status_code == 403
                assert (await reader.post(admin.form_url(path), json={}, headers=headers(reader_profile))).status_code == 410
                reader_raw, _ = parameters(redirect_uri=callback, scope='c0:write')
                assert (await reader.get('/oauth/authorize', params=reader_raw)).status_code == 302
                assert (await reader.post(path, json={}, headers=headers(reader_profile))).status_code == 403
                assert not harness.requests

                preview = await admin.post(path, json={}, headers=headers(admin_profile))
                assert preview.status_code == 200 and preview.headers['cache-control'] == 'no-store'
                reviewed = preview.json()
                assert reviewed['callback'] == callback and reviewed['review_id'] == handoff.json()['review_id']
                assert reviewed['descriptor']['redirect_uris'] == [registered]
                assert registry.clients._lookup(URL) is None

                harness.body = document(redirect_uris=['http://127.0.0.1/other'])
                denied = await admin.post('/oauth/connect/approve', json={
                    'metadata_digest': reviewed['metadata_digest'], 'review_id': reviewed['review_id'],
                    'scopes': ['c0:write'],
                }, headers=headers(admin_profile))
                assert denied.status_code == 410 and registry.clients._lookup(URL) is None
    asyncio.run(check())


def test_native_preview_drops_metadata_if_the_handoff_expires_during_io(cimd_http, monkeypatch, certificates):
    async def check():
        app, _, registry = cimd_http
        async with Harness(monkeypatch, certificates) as harness:
            harness.body = document(redirect_uris=['http://127.0.0.1/callback'])
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as admin:
                profile = await signin(admin)
                raw, _ = parameters(redirect_uri='http://127.0.0.1:53123/callback', scope='c0:write')
                assert (await admin.get('/oauth/authorize', params=raw)).status_code == 302
                assert (await admin.post('/oauth/connect/request', json={}, headers=headers(profile))).status_code == 200
                preview = app.state.cimd.preview

                async def expire_handoff(*args):
                    result = await preview(*args)
                    with registry.access.database.engine.begin() as connection:
                        connection.execute(text('''UPDATE c0_client_onboarding
                            SET expires_at=now()-interval '1 second' WHERE issuer=:issuer'''),
                            {'issuer': registry.access.issuer})
                    return result

                monkeypatch.setattr(app.state.cimd, 'preview', expire_handoff)
                response = await admin.post('/oauth/connect/preview', json={}, headers=headers(profile))
                assert response.status_code == 410 and response.headers['cache-control'] == 'no-store'
                assert response.json() == {'detail': 'connection_request_unavailable'}
                assert len(harness.requests) == 1 and registry.clients._lookup(URL) is None
    asyncio.run(check())
