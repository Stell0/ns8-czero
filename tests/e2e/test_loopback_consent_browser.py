# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native callback approval through the actual website, OAuth handlers and Core."""

import json
import re
import secrets
import time
from urllib.parse import parse_qs, urlencode, urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright

from czero_app.cimd_fetch import FetchedMetadata
from czero_core.cimd_metadata import parse_metadata
from czero_core.oauth_grants import pkce_challenge

CLIENT_ID = 'https://client.example.test/native-review.json'
CLIENT_NAME = 'Native loopback fixture'


@pytest.mark.parametrize(('language', 'registered', 'callback', 'accepted'), [
    ('en', 'http://127.0.0.1/callback', 'http://127.0.0.1:53123/callback', True),
    ('it', 'http://[::1]/callback', 'http://[::1]:53124/callback', True),
    ('en', 'http://localhost/callback', 'http://127.0.0.1:53123/callback', False),
    ('it', 'http://127.0.0.1/other', 'http://127.0.0.1:53123/callback', False),
    ('en', 'http://127.0.0.1:53124/callback', 'http://127.0.0.1:53123/callback', False),
    ('it', 'https://127.0.0.1/callback', 'https://127.0.0.1:53123/callback', False),
], ids=['en-ipv4', 'it-ipv6', 'different-host', 'different-path', 'explicit-port', 'https-port'])
def test_native_callback_application_review(live, request, monkeypatch, language, registered, callback, accepted):
    app, _, _, _, _, _, owner, _ = request.getfixturevalue('transport')
    registry = app.state.delegated_grants.cimd
    metadata = parse_metadata(CLIENT_ID, json.dumps({
        'client_id': CLIENT_ID, 'client_name': CLIENT_NAME, 'redirect_uris': [registered],
        'scope': 'c0:read c0:write', 'token_endpoint_auth_method': 'none',
        'grant_types': ['authorization_code', 'refresh_token'],
    }).encode())

    async def fetch(url, **_):
        assert url == CLIENT_ID
        return FetchedMetadata(metadata, time.monotonic() + 60)

    monkeypatch.setattr(app.state.cimd.fetcher, 'fetch', fetch)
    registry.sync_policy(True)
    try:
        # A known Read approval exercises expansion. Negative fixtures start
        # unregistered so authorization defers comparison to actual review.
        if accepted:
            actor = registry.access.resolve(app.state.auth.oidc.verify_access_token(owner))
            registry.approve(actor, metadata, scopes=['c0:read'], expected_digest=metadata.digest)
        verifier = secrets.token_urlsafe(32)
        params = {
            'client_id': CLIENT_ID, 'redirect_uri': callback, 'response_type': 'code',
            'code_challenge': pkce_challenge(verifier), 'code_challenge_method': 'S256',
            'scope': 'c0:read c0:write' if accepted else 'c0:write',
            'state': 'native-review-fixture', 'resource': live.origin + '/mcp',
        }
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context(ignore_https_errors=True)
            context.add_init_script(f"localStorage.setItem('c0-language', {json.dumps(language)})")
            page = context.new_page()
            page.goto(live.origin + '/auth/login')
            expect(page.locator('html')).to_have_attribute('lang', language)
            page.route(re.compile(re.escape(callback) + r'\?.*'), lambda route: route.fulfill(
                content_type='text/html', body='<h1>Local client fixture</h1>'))
            with page.expect_response('**/oauth/connect/request?flow=*') as handoff:
                page.goto(live.origin + '/oauth/authorize?' + urlencode(params))
            assert handoff.value.status == 200 and handoff.value.json()['callback'] == callback
            approve = page.get_by_role('button', name=(
                'Approve and continue' if language == 'en' else 'Approva e continua'), exact=True)
            if not accepted:
                expect(page.get_by_role('alert')).to_be_visible()
                expect(approve).to_be_disabled()
                assert registry.clients._lookup(CLIENT_ID) is None
                return

            expect(approve).to_be_enabled()
            with page.expect_response('**/oauth/connect/approve?flow=*') as approval:
                approve.click()
            assert approval.value.status == 204
            expect(page).to_have_url(re.compile(r'/oauth/consent\?flow='))
            expect(page.get_by_text(callback, exact=True)).to_be_visible()
            background_label = 'Allow background access' if language == 'en' else 'Consenti accesso in background'
            background = page.get_by_role('checkbox', name=background_label, exact=True)
            if background.count():
                background.uncheck()
            page.get_by_role('button', name='Authorize' if language == 'en' else 'Autorizza', exact=True).click()
            expect(page.get_by_role('heading', name='Local client fixture')).to_be_visible()
            target = urlsplit(page.url)
            assert target._replace(query='').geturl() == callback
            response = parse_qs(target.query)
            assert response['state'] == [params['state']]
            data = {
                'grant_type': 'authorization_code', 'client_id': CLIENT_ID, 'redirect_uri': callback,
                'code': response['code'][0], 'code_verifier': verifier, 'resource': params['resource'],
            }
            token = live.origin + '/oauth/token'
            assert page.request.post(token, form={**data, 'redirect_uri': registered}).status == 400
            wrong_port = callback.rsplit(':', 1)[0] + ':53125/callback'
            assert page.request.post(token, form={**data, 'redirect_uri': wrong_port}).status == 400
            pair = page.request.post(token, form=data)
            assert pair.status == 200 and pair.json()['scope'] == 'c0:read c0:write'
            saved = registry.clients._lookup(CLIENT_ID)
            assert saved['redirect_uris'] == [registered]
            assert saved['allowed_scopes'] == ['c0:read', 'c0:write']
    finally:
        registry.sync_policy(False)
