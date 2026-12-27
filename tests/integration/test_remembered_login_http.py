# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""First-party intents, signed offline issuance and successful-browser-only renewal."""
import asyncio
import hashlib
import json
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from oauth_browser import OAuthBrowser
from httpx import ASGITransport
import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from test_session_renewal_http import renewing_app, login, refresh
from test_auth_http import ORIGIN, application
from czero_core.identity import Role, VerifiedIdentity
from czero_core.sessions import REMEMBER_SECONDS


async def form(client):
    page=await client.get('/auth/sign-in?remember=yes')
    assert page.status_code==200 and page.headers['cache-control']=='no-store'
    assert page.headers['referrer-policy']=='strict-origin'
    boot=json.loads(page.text.split('<script id="c0-boot" type="application/json">')[1].split('</script>')[0])
    assert boot['intent'] and set(boot)=={'intent','return_to'}
    assert all(flag in page.headers['set-cookie'] for flag in ('Secure','HttpOnly','SameSite=lax','Max-Age=300'))
    return {'intent':boot['intent'],'return_to':''}


async def remembered_login(client,state):
    data=await form(client)
    started=await client.post('/auth/sign-in',data={**data,'remember':'yes'},headers={'Origin':ORIGIN})
    assert started.status_code==302
    assert started.headers['referrer-policy']=='no-referrer'
    fields=parse_qs(urlsplit(started.headers['location']).query)
    assert fields['scope']==['openid profile offline_access'] and 'consent' in fields['prompt'][0]
    state['nonce']=fields['nonce'][0];state['offline']=True
    completed=await client.get('/auth/callback',params={'code':'private-code','state':fields['state'][0]})
    assert completed.status_code==302
    assert all(flag in completed.headers['set-cookie'] for flag in ('Secure','HttpOnly','SameSite=lax','Max-Age=604800'))
    return (await client.get('/api/v1/me')).json()


def browser_deadlines(app, cookie):
    token = hashlib.sha256(cookie.encode('ascii')).hexdigest()
    with app.state.auth.access.database.engine.connect() as connection:
        return connection.execute(text('''SELECT s.browser_idle_until,s.expires_at,n.idle_until
            FROM c0_sessions s JOIN c0_native_authority n ON n.id=s.native_authority_id
            WHERE s.token_hash=:token'''), {'token': token}).one()


@pytest.mark.parametrize('remembered', [False, True])
def test_passive_authority_rechecks_do_not_extend_browser_or_native_idle(renewing_app, remembered):
    async def check():
        app, _, clock, state = renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app), base_url=ORIGIN) as client:
            profile = await (remembered_login(client, state) if remembered else login(client, state))
            shared = next(space for space in (await client.get('/api/v1/spaces')).json()['spaces'] if space['shared'])
            cookie = client.cookies.get('c0_session')
            original = browser_deadlines(app, cookie)
            clock[0] += 301  # Force a provider refresh during the unattended check.
            headers = {'X-C0-Session-Check': '1'}
            for path, extra in (('/api/v1/me', {}),
                                (f"/api/v1/spaces/{shared['id']}", {'X-C0-Session-Match': profile['csrf_token']})):
                response = await client.get(path, headers={**headers, **extra})
                assert response.status_code == 200
                assert 'c0_session=' not in response.headers.get('set-cookie', '')
            assert browser_deadlines(app, cookie) == original
            clock[0] = original[0].timestamp() - 1
            last = await client.get('/api/v1/me', headers=headers)
            assert last.status_code == 200 and 'c0_session=' not in last.headers.get('set-cookie', '')
            assert browser_deadlines(app, cookie) == original
            clock[0] = original[0].timestamp()
            expired = await client.get('/api/v1/me', headers=headers)
            assert expired.status_code == 401
            assert 'c0_session=' not in expired.headers.get('set-cookie', '')
    asyncio.run(check())


@pytest.mark.parametrize('headers', [None, {'X-C0-Session-Check': '0'},
    [('X-C0-Session-Check', '1'), ('X-C0-Session-Check', '1')]])
@pytest.mark.parametrize('remembered', [False, True])
def test_user_read_still_renews_browser_and_native_idle(renewing_app, remembered, headers):
    async def check():
        app, _, clock, state = renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app), base_url=ORIGIN) as client:
            await (remembered_login(client, state) if remembered else login(client, state))
            cookie = client.cookies.get('c0_session')
            original = browser_deadlines(app, cookie)
            clock[0] += 301
            response = await client.get('/api/v1/me', headers=headers)
            assert response.status_code == 200
            current = browser_deadlines(app, cookie)
            assert current[0] > original[0] and current[2] > original[2]
            assert (current[1] > original[1]) is remembered
            assert ('c0_session=' in response.headers.get('set-cookie', '')) is remembered
    asyncio.run(check())


@pytest.mark.parametrize('operation', ['read', 'write'])
def test_renewal_storage_failure_preserves_completed_response(renewing_app, monkeypatch, caplog, operation):
    async def check():
        app, _, clock, state = renewing_app
        auth = app.state.auth
        async with OAuthBrowser(transport=ASGITransport(app=app, raise_app_exceptions=False),
                                base_url=ORIGIN) as client:
            profile = await remembered_login(client, state)
            cookie = client.cookies.get('c0_session')
            expires_at = browser_deadlines(app, cookie)[1]
            clock[0] += 60
            renewals = []

            def unavailable(value):
                renewals.append(value == cookie)
                raise SQLAlchemyError('private renewal storage detail')

            with monkeypatch.context() as faults:
                faults.setattr(auth.sessions, 'renew_browser', unavailable)
                if operation == 'read':
                    result = await client.get('/api/v1/me')
                    assert (result.status_code, result.headers.get('cache-control')) == (200, 'no-store')
                    assert result.json() == profile
                else:
                    key = str(uuid4())
                    member = auth.access.resolve(VerifiedIdentity(auth.access.issuer, key, key, 'member',
                                                                  'Member', clock[0] + 300))
                    result = await client.put(f'/api/v1/access/accounts/{member.user_id}', json={'role': 'editor'},
                                              headers={'Origin': ORIGIN, 'X-C0-CSRF': profile['csrf_token']})
                    assert auth.access.profile(member)['role'] == Role.EDITOR.value
                    assert (result.status_code, result.headers.get('cache-control')) == (204, 'no-store')
                    assert result.content == b''
                assert 'set-cookie' not in result.headers
                assert client.cookies.get('c0_session') == cookie
                assert browser_deadlines(app, cookie)[1] == expires_at

            assert renewals == [True]
            assert [record.getMessage() for record in caplog.records if record.name == 'czero.auth'] == [
                'Remembered browser session renewal failed (storage_error)',
            ]
            assert 'private renewal storage detail' not in caplog.text
            recovered = await client.get('/api/v1/me')
            assert recovered.status_code == 200 and 'Max-Age=604800' in recovered.headers['set-cookie']
            assert browser_deadlines(app, cookie)[1] > expires_at
    asyncio.run(check())


@pytest.mark.parametrize('failure_at', ['initial_authentication', 'handler'])
def test_pre_renewal_storage_failures_keep_the_sanitized_error(renewing_app, monkeypatch, failure_at):
    async def check():
        app, _, _, state = renewing_app
        auth = app.state.auth
        async with OAuthBrowser(transport=ASGITransport(app=app), base_url=ORIGIN) as client:
            await remembered_login(client, state)

            def unavailable(*args, **kwargs):
                raise SQLAlchemyError('private request storage detail')

            subject, method = (auth.sessions, 'get') if failure_at == 'initial_authentication' else (auth.access, 'profile')
            monkeypatch.setattr(subject, method, unavailable)
            result = await client.get('/api/v1/me')
            assert result.status_code == 503 and result.json() == {'detail': 'service_unavailable'}
            assert result.headers['cache-control'] == 'no-store' and 'set-cookie' not in result.headers
    asyncio.run(check())


def test_rolling_cookie_survives_restart_hour_day_and_expires_at_seven_days(renewing_app):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            profile=await remembered_login(client,state)
            assert profile['browser_session']=={'remembered':True,'idle_seconds':604800}
            for elapsed in (3601,28801,6*86400):
                clock[0]+=elapsed
                result=await client.get('/api/v1/me')
                assert result.status_code==200 and 'Max-Age=604800' in result.headers['set-cookie']
            cookies=client.cookies
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN,cookies=cookies) as restarted:
            clock[0]+=REMEMBER_SECONDS-1
            assert (await restarted.get('/api/v1/me')).status_code==200
            clock[0]+=REMEMBER_SECONDS
            expired=await restarted.get('/api/v1/me')
            assert expired.status_code==401 and 'set-cookie' not in expired.headers
    asyncio.run(check())


def test_ordinary_form_and_compatibility_entry_cannot_be_upgraded_by_query(renewing_app):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            data=await form(client)
            started=await client.post('/auth/sign-in?remember=yes',data=data,headers={'Origin':ORIGIN})
            fields=parse_qs(urlsplit(started.headers['location']).query)
            assert fields['scope']==['openid profile']
            state['nonce']=fields['nonce'][0]
            completed=await client.get('/auth/callback',params={'code':'private-code','state':fields['state'][0]})
            assert completed.status_code==302 and 'Max-Age=28800' in completed.headers['set-cookie']
            assert (await client.get('/api/v1/me')).json()['browser_session']['remembered'] is False
            clock[0]+=3600
            assert (await client.get('/api/v1/me')).status_code==401
            assert (await client.get('/auth/sign-in')).status_code == 200
            started=await client.get('/auth/login?remember=yes')
            assert parse_qs(urlsplit(started.headers['location']).query)['scope']==['openid profile']
    asyncio.run(check())


def test_intent_origin_binding_replay_duplicates_size_and_expiry(renewing_app):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            data=await form(client)
            for origin in (None,'null','https://attacker.example.test'):
                result=await client.post('/auth/sign-in',data={**data,'remember':'yes'},headers={'Origin':origin} if origin else {})
                assert result.status_code==403
            async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as other:
                assert (await other.post('/auth/sign-in',data=data,headers={'Origin':ORIGIN})).status_code==400
            headers={'Origin':ORIGIN,'Content-Type':'application/x-www-form-urlencoded'}
            for body in ('intent='+data['intent']+'&remember=yes&remember=yes','intent='+data['intent']+'&unknown=yes','intent='+'x'*16384):
                assert (await client.post('/auth/sign-in',content=body,headers=headers)).status_code==400
            assert (await client.post('/auth/sign-in',data=data,headers={'Origin':ORIGIN})).status_code==302
            assert (await client.post('/auth/sign-in',data=data,headers={'Origin':ORIGIN})).status_code==400
            data=await form(client);clock[0]+=300
            assert (await client.post('/auth/sign-in',data=data,headers={'Origin':ORIGIN})).status_code==400
    asyncio.run(check())


@pytest.mark.parametrize('failure',['scope','provider','account','code','refresh'])
def test_offline_failure_explains_ordinary_signin_and_never_sets_remembered_cookie(renewing_app,failure):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            data=await form(client)
            started=await client.post('/auth/sign-in',data={**data,'remember':'yes'},headers={'Origin':ORIGIN})
            fields=parse_qs(urlsplit(started.headers['location']).query);state['nonce']=fields['nonce'][0];state['offline']=True
            if failure=='scope':state['offline_scope']='openid profile'
            elif failure=='provider':state['status']=503
            elif failure=='refresh':state['omit_refresh']=True
            elif failure=='code':pass
            else:state['nonce']='wrong-nonce'
            response=await client.get('/auth/callback',params={'code':'' if failure=='code' else 'private-code','state':fields['state'][0]})
            if failure == 'code':
                # Malformed callbacks leave the legitimate transaction available.
                assert response.status_code == 400 and 'callback_rejected' in response.text
                good = await client.get('/auth/callback',params={'code':'private-code','state':fields['state'][0]})
                assert good.status_code == 302
            else:
                assert response.status_code==403 and 'remembered_unavailable' in response.text
                assert 'Max-Age=604800' not in response.headers.get('set-cookie','')
                assert (await client.get('/api/v1/me')).status_code==401
                assert (await client.get('/auth/callback',params={'code':'private-code','state':fields['state'][0]})).status_code==400
    asyncio.run(check())


def test_failed_public_bearer_and_mcp_requests_do_not_renew_browser(renewing_app):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            profile=await remembered_login(client,state);clock[0]+=86400
            for path,headers in (('/',{}),('/api/v1/auth/status',{}),('/api/v1/me',{'Authorization':'Bearer invalid'}),('/mcp',{})):
                response=await client.get(path,headers=headers)
                assert 'c0_session=' not in response.headers.get('set-cookie','')
            failed=await client.post('/api/v1/wiki/pages',json={})
            assert failed.status_code>=400 and 'set-cookie' not in failed.headers
            response=await client.get('/api/v1/me')
            assert response.status_code==200 and 'Max-Age=604800' in response.headers['set-cookie']
            cookie=client.cookies['c0_session']
            logout=await client.post('/auth/logout',headers={'Origin':ORIGIN,'X-C0-CSRF':profile['csrf_token']})
            assert logout.status_code==200 and 'set-cookie' not in logout.headers
            assert client.cookies['c0_session']==cookie
            assert (await client.get('/api/v1/me')).status_code==401
    asyncio.run(check())


def test_background_consent_preserves_remembered_browser_and_profile_isolation(renewing_app):
    async def check():
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            await remembered_login(client,state)
            # Existing helper begins ordinary login; stage the actual background flow here instead.
            from test_oauth_server_http import authorize,CALLBACK,RESOURCE
            verifier,_=await authorize(client,saved,scope='c0:read')
            profile=(await client.get('/api/v1/me')).json()
            view = (await client.get('/oauth/consent/request')).json()
            result = await client.post('/oauth/consent/background',
                json={'draft_id': view['draft_id'], 'scopes': ['c0:read']},
                headers={'Origin': ORIGIN, 'X-C0-CSRF': profile['csrf_token']})
            assert result.status_code==200
            started=await client.get('/auth/login');fields=parse_qs(urlsplit(started.headers['location']).query)
            assert 'consent' in fields['prompt'][0]
            state['nonce']=fields['nonce'][0]
            completed=await client.get('/auth/callback',params={'code':'private-code','state':fields['state'][0]})
            assert completed.status_code==302 and 'Max-Age=604800' in completed.headers['set-cookie']
            profile=(await client.get('/api/v1/me')).json();assert profile['browser_session']['remembered']
            view = (await client.get('/oauth/consent/request')).json()
            accepted = await client.post('/oauth/consent',
                json={'draft_id': view['draft_id'], 'approve': True, 'scopes': ['c0:read'], 'persistent': True},
                headers={'Origin': ORIGIN, 'X-C0-CSRF': profile['csrf_token']})
            assert accepted.status_code==200
            code=parse_qs(urlsplit(accepted.json()['redirect_uri']).query)['code'][0]
            pair=(await client.post('/oauth/token',data={'grant_type':'authorization_code','client_id':saved['client_id'],'code':code,'redirect_uri':CALLBACK,'code_verifier':verifier,'resource':RESOURCE})).json()
            delegated=await client.get('/api/v1/me',headers={'Authorization':'Bearer '+pair['access_token']})
            assert delegated.status_code==200 and 'browser_session' not in delegated.json() and 'set-cookie' not in delegated.headers
            assert 'browser_session' not in (await client.get('/api/v1/profile',headers={'Authorization':'Bearer '+pair['access_token']})).json()
    asyncio.run(check())


def test_unavailable_offline_support_offers_ordinary_signin(application):
    async def check():
        app,*_=application
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            data=await form(client)
            response=await client.post('/auth/sign-in',data={**data,'remember':'yes'},headers={'Origin':ORIGIN})
            assert response.status_code==403 and 'remembered_unavailable' in response.text
            assert 'Max-Age=604800' not in response.headers.get('set-cookie','')
    asyncio.run(check())


def test_reauthentication_retires_old_cookie_and_retains_existing_connection(renewing_app):
    async def check():
        from test_oauth_server_http import authorize,CALLBACK,RESOURCE
        app,saved,clock,state=renewing_app
        async with OAuthBrowser(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            profile=await remembered_login(client,state)
            old=next(c.value for c in client.cookies.jar if c.name=='c0_session')
            verifier,_=await authorize(client,saved,scope='c0:read')
            view = (await client.get('/oauth/consent/request')).json()
            accepted = await client.post('/oauth/consent',
                json={'draft_id': view['draft_id'], 'approve': True, 'scopes': ['c0:read']},
                headers={'Origin':ORIGIN,'X-C0-CSRF':profile['csrf_token']})
            assert accepted.status_code==200
            code=parse_qs(urlsplit(accepted.json()['redirect_uri']).query)['code'][0]
            pair=(await client.post('/oauth/token',data={'grant_type':'authorization_code','client_id':saved['client_id'],
                'code':code,'redirect_uri':CALLBACK,'code_verifier':verifier,'resource':RESOURCE})).json()
            state['offline']=False
            ordinary=await login(client,state)
            assert ordinary['browser_session']['remembered'] is False
            assert (await client.get('/api/v1/me',headers={'Cookie':'c0_session='+old})).status_code==401
            assert (await client.get('/api/v1/me')).json()['id']==profile['id']
            delegated=await client.get('/api/v1/me',headers={'Authorization':'Bearer '+pair['access_token']})
            assert delegated.status_code==200 and 'set-cookie' not in delegated.headers
            rotated=await refresh(client,saved,pair)
            assert rotated.status_code==200 and rotated.json()['scope']=='c0:read'
    asyncio.run(check())

def test_native_revocation_fences_login_start_and_bind(renewing_app):
    from czero_core.sessions import LoginStateRejected

    async def check():
        app, _, _, state = renewing_app
        auth = app.state.auth
        async with OAuthBrowser(transport=ASGITransport(app=app), base_url=ORIGIN) as client:
            await login(client, state)
            cookie = client.cookies.get('c0_session')
            context = auth.sessions.get(cookie)
            pending = auth.sessions.begin_login(prior_cookie=cookie)
            with auth.access.database.engine.begin() as connection:
                connection.execute(text("UPDATE c0_native_authority SET revoked=true, credential=NULL WHERE id=:id"),
                                   {'id': context.native_authority_id})
            denied = await client.get('/api/v1/me', headers={'X-C0-Session-Check': '1'})
            assert denied.status_code == 401 and 'c0_session=' not in denied.headers.get('set-cookie', '')
            with pytest.raises(LoginStateRejected):
                auth.sessions.bind_browser_login(pending, pending.browser_binding, cookie)
            assert (await client.get('/auth/login')).status_code == 400
            # An explicitly chosen fresh sign-in retires the stale cookie.
            assert (await client.get('/auth/sign-in')).status_code == 200
            assert client.cookies.get('c0_session') is None
            await login(client, state)
    asyncio.run(check())
