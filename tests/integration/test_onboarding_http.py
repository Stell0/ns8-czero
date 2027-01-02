# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""First-time real OAuth handlers, signed native identity and controlled TLS."""
import asyncio
import json
import os
import secrets
from threading import get_ident
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import uuid4

from oauth_browser import OAuthBrowser
from httpx import ASGITransport
import pytest
from sqlalchemy import text

from czero_core.oauth_grants import pkce_challenge
from test_auth_http import application, ORIGIN
from test_cimd_http import cimd_http, certificates, Harness, URL, approve, document
from test_oauth_server_http import CALLBACK, RESOURCE

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')
MIXED_HTTPS_CLIENT_ID = 'HtTpS://' + URL.removeprefix('https://')


def parameters(**updates):
    verifier = secrets.token_urlsafe(32)
    return {'client_id': URL, 'redirect_uri': CALLBACK, 'response_type': 'code',
            'code_challenge_method': 'S256', 'code_challenge': pkce_challenge(verifier),
            'state': secrets.token_urlsafe(32), 'scope': 'c0:read', 'resource': RESOURCE, **updates}, verifier


async def signin(client, *, code='unit-only-code', target='/', return_to=None):
    if target == '/' and not return_to:
        response = await client.get('/auth/login', params={})
    else:
        response = await client.get('/auth/login', params={'return_to': return_to} if return_to else None)
    state = parse_qs(urlsplit(response.headers['location']).query)['state'][0]
    response = await client.get('/auth/callback', params={'state': state, 'code': code})
    assert response.status_code == 302 and urlsplit(response.headers['location']).path == target
    response = await client.get('/api/v1/me')
    assert response.status_code == 200
    return response.json()


def browser(app):
    return OAuthBrowser(transport=ASGITransport(app=app), base_url=ORIGIN)


def headers(profile):
    return {'Origin': ORIGIN, 'X-C0-CSRF': profile['csrf_token']}


@pytest.mark.parametrize('authorize_method', ['GET', 'POST'])
@pytest.mark.parametrize('public_id', [URL, MIXED_HTTPS_CLIENT_ID], ids=['lowercase', 'mixed-case'])
def test_new_reader_gets_signin_visible_approval_then_explicit_consent_and_real_token(
        cimd_http, monkeypatch, certificates, authorize_method, public_id):
    async def check():
        app, owner, registry = cimd_http
        registry.access.admit_readers = True
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            harness.body = document(public_id)
            async with browser(app) as user, browser(app) as admin:
                raw, verifier = parameters(client_id=public_id)
                form = {'params': raw} if authorize_method == 'GET' else {'data': raw}
                response = await user.request(authorize_method, '/oauth/authorize', **form)
                assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/oauth/connect'
                assert all(flag in response.headers['set-cookie'] for flag in ('HttpOnly', 'Secure', 'SameSite=lax'))
                assert raw['state'] not in response.headers['location'] and not harness.requests
                with registry.access.database.engine.connect() as connection:
                    pending = connection.execute(text(
                        "SELECT metadata_url, parameters->>'client_id' FROM c0_client_onboarding WHERE issuer=:issuer"
                    ), {'issuer': registry.access.issuer}).one()
                assert tuple(pending) == (public_id, public_id)
                response = await user.get('/oauth/connect')
                assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/auth/login'
                profile = await signin(user, code='unit-only-forbidden-code', target='/oauth/connect')
                assert profile['role'] == 'reader' and not profile['is_owner']
                assert (await user.get('/oauth/connect')).status_code == 200
                assert (await user.post('/oauth/connect/request', json={})).status_code == 403
                with monkeypatch.context() as during_consent:
                    def unexpected_profile(_):
                        pytest.fail('A direct consent handoff must not read the review profile')

                    during_consent.setattr(registry.access, 'profile', unexpected_profile)
                    request = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
                assert request.status_code == 200 and urlsplit(request.json()['next']).path == '/oauth/consent'
                assert harness.requests
                assert (await user.get('/api/v1/oauth/connection-requests')).status_code == 403
                admin.headers['Authorization'] = 'Bearer ' + owner
                assert (await admin.get('/api/v1/oauth/connection-requests')).json()['requests'] == []
                assert 'c0_onboarding' not in user.cookies
                with registry.access.database.engine.connect() as connection:
                    assert connection.execute(text('SELECT count(*) FROM c0_oauth_grants WHERE account_id=:id'), {'id': profile['id']}).scalar_one() == 0
                consent = await user.get('/oauth/consent/request')
                assert consent.status_code == 200 and consent.json()['eligible_scopes'] == ['c0:read']
                assert consent.json()['client_id'] == public_id
                assert registry.approval(public_id)['metadata_url'] == public_id
                other_spelling = URL if public_id == MIXED_HTTPS_CLIENT_ID else MIXED_HTTPS_CLIENT_ID
                assert registry.clients._lookup(other_spelling) is None
                result = await user.post('/oauth/consent',
                    json={'draft_id': consent.json()['draft_id'], 'approve': True, 'scopes': ['c0:read']},
                    headers=headers(profile))
                assert result.status_code == 200
                callback = parse_qs(urlsplit(result.json()['redirect_uri']).query)
                assert callback['state'] == [raw['state']]
                result = await user.post('/oauth/token', data={'grant_type': 'authorization_code', 'client_id': public_id,
                    'redirect_uri': CALLBACK, 'code': callback['code'][0], 'code_verifier': verifier, 'resource': RESOURCE})
                assert result.status_code == 200 and result.json()['scope'] == 'c0:read'
                pair = result.json()
                assert (await admin.get('/api/v1/profile', headers={'Authorization': 'Bearer ' + pair['access_token']})).json()['id'] == profile['id']
                assert (await user.post('/oauth/connect/continue', json={'scopes': ['c0:read']}, headers=headers(profile))).status_code == 410
    asyncio.run(check())


def test_full_registry_preserves_new_read_handoff_and_existing_client(cimd_http, monkeypatch, certificates):
    async def check():
        app, owner, registry = cimd_http
        registry.access.admit_readers = True
        engine = registry.access.database.engine
        pending_url = URL.replace('client.json', 'pending-reader.json')
        issuer = registry.access.issuer
        installed = []

        def registry_rows():
            with engine.connect() as connection:
                return (
                    connection.execute(text('SELECT to_jsonb(c) FROM c0_oauth_clients c ORDER BY c.id')).scalars().all(),
                    connection.execute(text('SELECT to_jsonb(c) FROM c0_cimd_clients c ORDER BY c.client_id')).scalars().all(),
                )

        def handoff():
            with engine.connect() as connection:
                return connection.execute(text('''SELECT account_id, expires_at, review_requested
                    FROM c0_client_onboarding WHERE issuer=:issuer AND metadata_url=:url'''),
                    {'issuer': issuer, 'url': pending_url}).one()

        try:
            async with Harness(monkeypatch, certificates) as harness:
                app.state.cimd.fetcher = harness.fetcher
                async with browser(app) as admin, browser(app) as existing, OAuthBrowser(
                        transport=ASGITransport(app=app, raise_app_exceptions=False), base_url=ORIGIN) as reader:
                    admin.headers['Authorization'] = 'Bearer ' + owner
                    await approve(admin)
                    with engine.begin() as connection:
                        count = connection.execute(text('SELECT count(*) FROM c0_oauth_clients')).scalar_one()
                        installed = [uuid4() for _ in range(64 - count)]
                        connection.execute(text('''INSERT INTO c0_oauth_clients(id,name,descriptor_hash,redirect_uris,scopes)
                            VALUES (:id,'Capacity fixture',:hash,CAST(:uris AS jsonb),'["c0:read"]'::jsonb)'''),
                            [{'id': identifier, 'hash': identifier.hex, 'uris': json.dumps([CALLBACK])}
                             for identifier in installed])

                    known = await existing.get('/oauth/authorize', params=parameters()[0])
                    assert known.status_code == 302 and urlsplit(known.headers['location']).path == '/oauth/consent'
                    await signin(existing, code='unit-only-forbidden-code', target='/oauth/consent')
                    known_consent = await existing.get('/oauth/consent/request')
                    assert known_consent.status_code == 200 and known_consent.json()['client_id'] == URL

                    started = await reader.get('/oauth/authorize', params=parameters(client_id=pending_url)[0])
                    assert started.status_code == 302 and urlsplit(started.headers['location']).path == '/oauth/connect'
                    profile = await signin(reader, code='unit-only-forbidden-code', target='/oauth/connect')
                    flow = reader.flow
                    before = registry_rows()
                    before_handoff = handoff()
                    assert len(before[0]) == 64
                    full = await reader.post('/oauth/connect/request', json={}, headers=headers(profile))
                    assert full.status_code == 409
                    assert full.json() == {'detail': 'oauth_client_limit'}
                    assert full.headers['cache-control'] == 'no-store'
                    assert full.headers['referrer-policy'] == 'no-referrer'
                    assert registry_rows() == before
                    pending = handoff()
                    assert str(pending.account_id) == profile['id']
                    assert pending.expires_at == before_handoff.expires_at and not pending.review_requested

                    with engine.begin() as connection:
                        connection.execute(text('DELETE FROM c0_oauth_clients WHERE id=:id'), {'id': installed[-1]})
                    assert len(registry_rows()[0]) == 63
                    available = await reader.post('/oauth/connect/request', json={}, headers=headers(profile))
                    assert available.status_code == 200
                    assert available.json() == {'next': f'/oauth/consent?flow={flow}'}
                    consent = await reader.get('/oauth/consent/request')
                    assert consent.status_code == 200 and consent.json()['client_id'] == pending_url
                    assert consent.json()['eligible_scopes'] == ['c0:read']
                    assert len(registry_rows()[0]) == 64
        finally:
            if installed:
                with engine.begin() as connection:
                    connection.execute(text('DELETE FROM c0_oauth_clients WHERE id=:id'),
                                       [{'id': identifier} for identifier in installed])
    asyncio.run(check())


def test_onboarding_review_reads_profile_off_event_loop(cimd_http, monkeypatch):
    async def check():
        app, _, registry = cimd_http
        async with browser(app) as user:
            started = await user.get('/oauth/authorize', params=parameters(scope='c0:write')[0])
            assert started.status_code == 302 and urlsplit(started.headers['location']).path == '/oauth/connect'
            signed_in = await signin(user, target='/oauth/connect')
            calls = []
            read_profile = registry.access.profile

            def observed_profile(actor):
                calls.append(get_ident())
                return read_profile(actor)

            monkeypatch.setattr(registry.access, 'profile', observed_profile)
            response = await user.post('/oauth/connect/request', json={}, headers=headers(signed_in))
            assert response.status_code == 200
            data = response.json()
            assert data['review_requested'] is True
            assert data['profile']['id'] == signed_in['id']
            assert data['profile']['username'] == signed_in['username']
            assert data['csrf_token'] == signed_in['csrf_token']
            assert len(calls) == 1 and calls[0] != get_ident()
    asyncio.run(check())


@pytest.mark.parametrize('expand', [False, True])
def test_eligible_admin_can_keep_read_or_approve_requested_application_scopes(cimd_http, monkeypatch, certificates, expand):
    async def consent_token(client, profile, consent, raw, verifier, scopes):
        accepted = await client.post('/oauth/consent', json={
            'draft_id': consent['draft_id'], 'approve': True, 'scopes': scopes}, headers=headers(profile))
        assert accepted.status_code == 200
        values = parse_qs(urlsplit(accepted.json()['redirect_uri']).query)
        assert values['state'] == [raw['state']]
        token = await client.post('/oauth/token', data={
            'grant_type': 'authorization_code', 'client_id': URL, 'redirect_uri': CALLBACK,
            'code': values['code'][0], 'code_verifier': verifier, 'resource': RESOURCE})
        assert token.status_code == 200
        pair = token.json()
        assert set(pair['scope'].split()) == set(scopes)
        return pair

    async def reader_token(reader, profile):
        raw, verifier = parameters()
        response = await reader.get('/oauth/authorize', params=raw)
        assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/oauth/consent'
        consent = (await reader.get('/oauth/consent/request')).json()
        assert consent['scopes'] == consent['eligible_scopes'] == ['c0:read']
        return await consent_token(reader, profile, consent, raw, verifier, ['c0:read'])

    async def check():
        app, owner, registry = cimd_http
        registry.access.admit_readers = True
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as user, browser(app) as admin, browser(app) as reader:
                admin.headers['Authorization'] = 'Bearer ' + owner
                application = await approve(admin)
                reader_profile = await signin(reader, code='unit-only-forbidden-code')
                assert reader_profile['role'] == 'reader'
                original = await reader_token(reader, reader_profile)
                reader_bearer = {'Authorization': 'Bearer ' + original['access_token']}
                raw, verifier = parameters(scope='c0:read c0:write c0:admin')
                response = await user.get('/oauth/authorize', params=raw)
                assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/oauth/connect'
                profile = await signin(user, target='/oauth/connect')
                assert profile['id'] != reader_profile['id']
                result = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
                assert result.status_code == 200
                view = result.json()
                assert view['allowed_scopes'] == ['c0:read']
                assert set(view['eligible_scopes']) == {'c0:read', 'c0:write', 'c0:admin'}
                scopes = ['c0:read', 'c0:write', 'c0:admin'] if expand else ['c0:read']
                if expand:
                    approval = {'scopes': scopes, 'metadata_digest': application['metadata_digest'],
                        'expected_revision': application['revision'], 'review_id': view['review_id']}
                    invalid = await user.post('/oauth/connect/approve', json={
                        **approval, 'review_id': 'private-approval-input'}, headers=headers(profile))
                    assert invalid.status_code == 422 and invalid.json() == {'detail': 'invalid_consent'}
                    assert (await user.post('/oauth/connect/approve', json={
                        **approval, 'review_id': '0' * 64}, headers=headers(profile))).status_code == 410
                    same = {**approval, 'scopes': ['c0:read']}
                    assert (await user.post('/oauth/connect/approve', json=same, headers=headers(profile))).status_code == 204
                    current = app.state.cimd.service.approval(URL)
                    assert current['revision'] == application['revision']
                    assert (await admin.get('/api/v1/profile', headers=reader_bearer)).json()['id'] == reader_profile['id']
                    assert (await user.post('/oauth/connect/approve', json=approval,
                        headers=headers(profile))).status_code == 204
                    # Registry approval changes /authorize routing before this browser leaves onboarding.
                    original_flow = user.flow
                    retried = await user.get('/oauth/authorize', params=raw)
                    assert urlsplit(retried.headers['location']).path == '/oauth/connect'
                    assert user.flow == original_flow
                    assert 'c0_consent' not in user.cookies
                response = await user.post('/oauth/connect/continue', json={'scopes': scopes}, headers=headers(profile))
                assert response.status_code == 200 and urlsplit(response.json()['next']).path == '/oauth/consent'
                original_flow = user.flow
                retried = await user.get('/oauth/authorize', params=raw)
                assert urlsplit(retried.headers['location']).path == '/oauth/consent'
                assert user.flow == original_flow
                consent = (await user.get('/oauth/consent/request')).json()
                assert set(consent['scopes']) == set(scopes)
                owner_pair = await consent_token(user, profile, consent, raw, verifier, scopes)
                if expand:
                    assert (await admin.get('/api/v1/profile', headers=reader_bearer)).status_code == 401
                    refresh = await reader.post('/oauth/token', data={
                        'grant_type': 'refresh_token', 'client_id': URL,
                        'refresh_token': original['refresh_token'], 'resource': RESOURCE})
                    assert refresh.status_code == 400
                    reader_pair = await reader_token(reader, reader_profile)
                    reader_bearer = {'Authorization': 'Bearer ' + reader_pair['access_token']}
                assert (await admin.get('/api/v1/profile', headers=reader_bearer)).json()['id'] == reader_profile['id']
                owner_bearer = {'Authorization': 'Bearer ' + owner_pair['access_token']}
                assert (await admin.get('/api/v1/profile', headers=owner_bearer)).json()['id'] == profile['id']
    asyncio.run(check())


def test_application_approval_does_not_apply_after_the_handoff_expires_during_metadata_io(
        cimd_http, monkeypatch, certificates):
    async def check():
        app, owner, registry = cimd_http
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as user, browser(app) as admin:
                admin.headers['Authorization'] = 'Bearer ' + owner
                original = await approve(admin)
                await user.get('/oauth/authorize', params=parameters(scope='c0:read c0:write')[0])
                profile = await signin(user, target='/oauth/connect')
                view = (await user.post('/oauth/connect/request', json={}, headers=headers(profile))).json()
                preview = app.state.cimd.preview

                async def expire_after_fetch(*args):
                    result = await preview(*args)
                    with registry.access.database.engine.begin() as connection:
                        connection.execute(text("""UPDATE c0_client_onboarding
                            SET expires_at=now()-interval '1 second' WHERE issuer=:issuer"""),
                            {'issuer': registry.access.issuer})
                    return result

                monkeypatch.setattr(app.state.cimd, 'preview', expire_after_fetch)
                response = await user.post('/oauth/connect/approve', json={
                    'scopes': ['c0:read', 'c0:write'], 'metadata_digest': original['metadata_digest'],
                    'expected_revision': original['revision'], 'review_id': view['review_id']},
                    headers=headers(profile))
                assert response.status_code == 410
                current = registry.approval(URL)
                assert current['allowed_scopes'] == ['c0:read'] and current['revision'] == original['revision']
                assert 'c0_consent' not in user.cookies
    asyncio.run(check())


def pending_flow_cookies(user):
    return {cookie.name: cookie.value for cookie in user.cookies.jar
            if cookie.name.startswith('__Host-c0-flow-') or cookie.name in ('c0_onboarding', 'c0_consent')}


@pytest.mark.parametrize('method', ['GET', 'POST'])
@pytest.mark.parametrize('change', [{'resource': RESOURCE + '/wrong'}, {'redirect_uri': 'javascript:alert(1)'},
    {'code_challenge_method': 'plain'}, {'client_secret': 'rejected'}, {'response_type': 'token'}])
def test_invalid_first_connection_does_not_create_handoff_or_fetch(cimd_http, monkeypatch, certificates, change, method):
    async def check():
        app, *_ = cimd_http
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as user:
                raw, _ = parameters()
                field = 'params' if method == 'GET' else 'data'
                before = pending_flow_cookies(user)
                response = await user.request(method, '/oauth/authorize', **{field: {**raw, **change}})
                assert response.status_code == 400
                assert pending_flow_cookies(user) == before
                assert not harness.requests

                accepted = await user.request(method, '/oauth/authorize', **{field: raw})
                assert accepted.status_code == 302 and urlsplit(accepted.headers['location']).path == '/oauth/connect'
                assert len(pending_flow_cookies(user)) == len(before) + 1
                assert user.binding_cookie in pending_flow_cookies(user)
                assert not harness.requests
    asyncio.run(check())


def test_duplicate_known_or_unknown_fields_fail_before_handoff(cimd_http):
    async def check():
        app, *_ = cimd_http
        async with browser(app) as user:
            before = pending_flow_cookies(user)
            for method in ('GET', 'POST'):
                for field in ('client_id', 'future_extension'):
                    raw = parameters()[0]; raw['future_extension'] = 'ignored'
                    value = urlencode([*raw.items(), (field, raw[field])])
                    response = await user.get('/oauth/authorize?' + value) if method == 'GET' else await user.post('/oauth/authorize', content=value, headers={'Content-Type': 'application/x-www-form-urlencoded'})
                    assert response.status_code == 400
                    assert pending_flow_cookies(user) == before
    asyncio.run(check())


def test_handoff_policy_change_binding_and_expired_page_are_human_readable(cimd_http):
    async def check():
        app, _, registry = cimd_http
        async with browser(app) as user, browser(app) as other:
            await user.get('/oauth/authorize', params=parameters(scope='c0:write')[0])
            profile = await signin(user, target='/oauth/connect')
            view = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
            assert view.status_code == 200 and view.json()['review_requested'] is True
            pending = (await user.get('/api/v1/oauth/connection-requests')).json()['requests']
            assert len(pending) == 1 and pending[0]['scopes'] == ['c0:write']
            other.flow, other.stage = user.flow, user.stage
            other.cookies.set(user.binding_cookie, user.cookies.get(user.binding_cookie), domain='c0.example.test', path='/')
            assert (await other.post('/oauth/connect/request', json={}, headers=headers(profile))).status_code == 401
            registry.sync_policy(False); registry.sync_policy(True)
            assert (await user.post('/oauth/connect/request', json={}, headers=headers(profile))).status_code == 410
            page = await user.get('/oauth/connect')
            assert page.status_code == 200 and 'id="app"' in page.text
            assert 'type="application/json">{}</script>' in page.text
            assert page.headers['cache-control'] == 'no-store' and page.headers['referrer-policy'] == 'no-referrer'
    asyncio.run(check())


@pytest.mark.parametrize('target', ['agents', 'admin', 'https://evil.example.test', '//evil.example.test'])
def test_normal_signin_returns_only_to_fixed_local_pages(application, target):
    async def check():
        async with browser(application[0]) as user:
            expected = '/' + target if target in ('agents', 'admin') else '/'
            await signin(user, target=expected, return_to=target)
            assert 'c0_login_return' not in user.cookies
    asyncio.run(check())


def test_self_service_rechecks_account_block_after_metadata_io(cimd_http, monkeypatch, certificates):
    from uuid import UUID
    async def check():
        app, owner, registry = cimd_http
        access = registry.access
        access.admit_readers = True
        administrator = access.resolve(app.state.auth.oidc.verify_access_token(owner))
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            async with browser(app) as user:
                profile = await signin(user, code='unit-only-forbidden-code')
                assert (await user.get('/oauth/authorize', params=parameters()[0])).status_code == 302
                harness.gate = asyncio.Event()
                pending = asyncio.create_task(user.post('/oauth/connect/request', json={}, headers=headers(profile)))
                async with asyncio.timeout(3):
                    while not harness.requests:
                        await asyncio.sleep(0.01)
                from czero_core.workspace_access import WorkspaceAccessService
                from czero_core.client_onboarding import ClientOnboardingService
                assert ClientOnboardingService(app.state.delegated_grants).requests(administrator) == []
                assert WorkspaceAccessService(app.state.delegated_grants).applications(administrator, UUID(profile['id']))['applications'] == []
                access.set_role(administrator, UUID(profile['id']), None)
                harness.gate.set()
                assert (await pending).status_code in (401, 403)
                assert registry.status(administrator)['clients'] == []
                with access.database.engine.connect() as connection:
                    assert connection.execute(text('SELECT count(*) FROM c0_oauth_grants WHERE account_id=:id'),
                                              {'id': UUID(profile['id'])}).scalar_one() == 0
    asyncio.run(check())


def test_mixed_case_client_metadata_must_match_the_exact_handoff_id(cimd_http, monkeypatch, certificates):
    async def check():
        app, _, registry = cimd_http
        async with Harness(monkeypatch, certificates) as harness:
            app.state.cimd.fetcher = harness.fetcher
            harness.body = document(URL)
            async with browser(app) as user:
                raw, _ = parameters(client_id=MIXED_HTTPS_CLIENT_ID)
                response = await user.get('/oauth/authorize', params=raw)
                assert response.status_code == 302 and urlsplit(response.headers['location']).path == '/oauth/connect'
                assert not harness.requests
                profile = await signin(user, target='/oauth/connect')
                denied = await user.post('/oauth/connect/request', json={}, headers=headers(profile))
                assert denied.status_code == 503 and denied.json() == {'detail': 'metadata_rejected'}
                assert denied.headers['cache-control'] == 'no-store'
                assert len(harness.requests) == 1
                assert registry.clients._lookup(MIXED_HTTPS_CLIENT_ID) is None
                assert registry.clients._lookup(URL) is None
                assert (await user.get('/oauth/consent/request')).status_code == 400
    asyncio.run(check())
