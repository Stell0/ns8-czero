# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Vue candidate against genuine HTTPS, cookies, Core, database and extraction."""
from pathlib import Path
import runpy
from types import SimpleNamespace
from urllib.parse import urlencode
import pytest
from playwright.sync_api import expect, sync_playwright


@pytest.fixture(autouse=True)
def vue_candidate(monkeypatch):
    directory=Path(__file__).resolve().parents[2]/'app/frontend/dist'
    assert (directory/'index.html').is_file(), 'Build the frozen frontend before browser acceptance'
    monkeypatch.setenv('CZERO_FRONTEND_DIR', str(directory))


@pytest.fixture
def vue_browser(live):
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        context=browser.new_context(ignore_https_errors=True)
        context.add_cookies([{'name':'fixture_persona','value':'reader','url':live.origin}])
        page=context.new_page()
        page.goto(live.origin+'/auth/login')
        expect(page.get_by_role('button',name='Knowledge space Shared',exact=True)).to_be_visible()
        yield page
        context.close();browser.close()


def test_vue_actual_source_and_wiki_readback_and_csp(live,vue_browser):
    page=vue_browser
    version=live.upload('# Original evidence\n\nRetained source body.\n\n<script>window.executed=true</script>')
    stored=live.client.call('wiki_pages_create',data={'slug':'manual/setup','title':'Setup manual','body':'# Procedure\n\nAssistant-authored knowledge.','idempotency_key':'vue-readback'})
    errors=[];external=[];writes=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('request',lambda request:external.append(request.url) if not request.url.startswith(live.origin) else None)
    page.on('request',lambda request:writes.append(request.url) if request.method!='GET' else None)
    response=page.goto(live.origin+'/wiki/'+stored['id']+'?'+urlencode({'space_id':live.space}))
    assert "script-src 'self'" in response.headers['content-security-policy']
    expect(page.locator('article')).to_contain_text('Assistant-authored knowledge.')
    page.goto(live.origin+'/sources/'+version['source_id']+'?'+urlencode({'space_id':live.space}))
    expect(page.locator('article')).to_contain_text('Retained source body.')
    expect(page.locator('article script,article img')).to_have_count(0)
    assert page.evaluate('window.executed') is None
    expect(page.get_by_role('button',name='Upload replacement',exact=True)).to_have_count(0)
    expect(page.get_by_role('link',name='Administration',exact=True)).to_have_count(0)
    assert not errors and not external and not writes


def test_vue_native_signin_form_and_owner_key_lifecycle(live,vue_browser):
    NativeWebsite=runpy.run_path(str(Path(__file__).resolve().parents[1]/'vue_native_browser.py'))['NativeWebsite']
    native=NativeWebsite.__new__(NativeWebsite)
    page=vue_browser
    native.browser=SimpleNamespace(evaluate_javascript=lambda _,code:page.evaluate(code))
    page.context.clear_cookies()
    page.goto(live.origin+'/auth/sign-in')
    expect(page.get_by_role('checkbox',name='Remember this device',exact=True)).not_to_be_checked()
    expect(page.locator(native.button('Continue with NethServer'))).to_be_visible()
    page.locator(native.button('Continue with NethServer')).click()
    expect(page.get_by_role('link',name='Administration',exact=True)).to_be_visible()
    shared=next(item for item in native.api('spaces')['spaces'] if item['shared'])
    other=native.api('api-keys',{'name':'Preserved disposable key','scopes':['c0:read'],'space_ids':[shared['id']],'lifetime_days':1},status=201)
    page.goto(live.origin+'/account')
    expect(page.locator(native.button('Create API key'))).to_be_visible()
    def count(name,selector,operator,value):
        assert name=='Get Element Count' and operator=='=='
        assert page.locator(selector).count()==value
    native.run=count
    # A real Nebula creation control must trip the native read-only guard.
    with pytest.raises(AssertionError):native.read_only()
    page.locator(native.button('Create API key')).click()
    dialog=page.get_by_role('dialog')
    from test_nebula_theme import assert_accessibility
    assert_accessibility(page)
    dialog.get_by_role('textbox',name='Name',exact=True).fill('Disposable workflow')
    dialog.get_by_role('checkbox',name='Shared',exact=True).check()
    page.locator(native.button('Create API key','[role="dialog"] ')).click()
    expect(page.get_by_role('textbox',name='Copy this key now. It will not be shown again.',exact=True)).to_be_visible()
    key=page.get_by_role('textbox',name='Copy this key now. It will not be shown again.',exact=True).input_value()
    assert key.startswith('c0k_')
    assert live.rest.get('/api/v1/me',headers={'Authorization':'Bearer '+key}).status_code==200
    assert native.key_status(key)==200
    page.locator(native.button('I saved the key')).click()
    expect(page.get_by_role('textbox',name='Copy this key now. It will not be shown again.',exact=True)).to_have_count(0)
    row='main li:has-text("Disposable workflow") '
    expect(page.locator(native.button('Revoke API key',row))).to_be_visible()
    assert_accessibility(page)
    page.locator(native.button('Revoke API key',row)).click()
    page.locator(native.button('Revoke API key','[role="dialog"] ')).click()
    expect(page.get_by_role('dialog')).to_have_count(0)
    expect(page.locator(native.button('Revoke API key',row))).to_have_count(0)
    assert live.rest.get('/api/v1/me',headers={'Authorization':'Bearer '+key}).status_code==401
    assert native.key_status(key)==401
    assert native.key_status(other['key'])==200
    assert key not in page.content()
    page.goto(live.origin+'/wiki')
    expect(page.get_by_role('heading',name='Wiki',exact=True)).to_be_visible()
    native.read_only()


def test_vue_native_wiki_fixture_and_search_title(live,vue_browser):
    NativeWebsite=runpy.run_path(str(Path(__file__).resolve().parents[1]/'vue_native_browser.py'))['NativeWebsite']
    native=NativeWebsite.__new__(NativeWebsite)
    page=vue_browser
    native.browser=SimpleNamespace(evaluate_javascript=lambda _,code:page.evaluate(code))
    page.context.clear_cookies()
    page.goto(live.origin+'/auth/login')
    expect(page.get_by_role('link',name='Administration',exact=True)).to_be_visible()
    stored=native.create_wiki_fixture()
    assert stored['revision']==2
    assert native.api('wiki/pages/'+stored['id']+'?revision=1',status=410)['detail']=='content_superseded'
    page.goto(live.origin+'/search?'+urlencode({'query':'Revised browser content','kind':'wiki'}))
    result=page.locator('main').locator(native.role('link',stored['title']))
    expect(result).to_have_count(1)
    expect(page.locator('main')).to_contain_text('Revised browser content')
    native.browser.get_property=lambda selector,name:page.locator(selector).evaluate('(element, name) => element[name]',name)
    def run(name,*args):
        selector=page.locator(args[0])
        if name=='Wait For Elements State':selector.wait_for(state=args[1],timeout=30000)
        elif name=='Click':selector.click()
        else:
            assert name=='Get Text' and args[1]=='contains'
            expect(selector).to_contain_text(args[2])
    native.run=run
    native.search_details('text')
    page.get_by_role('button',name='Content Wiki',exact=True).click()
    page.get_by_role('option',name='All knowledge',exact=True).click()
    native.search_details('text')
    result.click()
    expect(page.locator('article')).to_contain_text('Revised browser content')
    expect(page.locator('main img')).to_have_count(0)


def test_vue_native_approval_waits_for_saved_metadata(live,vue_browser,request,monkeypatch):
    import asyncio
    import time
    from czero_app.cimd_fetch import FetchedMetadata
    from czero_core.cimd_metadata import parse_metadata
    NativeWebsite=runpy.run_path(str(Path(__file__).resolve().parents[1]/'vue_native_browser.py'))['NativeWebsite']
    app=request.getfixturevalue('transport')[0]
    registry=app.state.delegated_grants.cimd
    registry.sync_policy(True)
    metadata_url='https://client.example.test/browser-approval.json'
    import json
    metadata=parse_metadata(metadata_url,json.dumps({'client_id':metadata_url,'client_name':'Delayed approval',
        'redirect_uris':['https://client.example.test/callback'],'scope':'c0:read c0:write',
        'token_endpoint_auth_method':'none','grant_types':['authorization_code','refresh_token']}).encode())
    fetches=0
    async def fetch(url,**_):
        nonlocal fetches
        assert url==metadata_url
        fetches+=1
        if fetches==2:await asyncio.sleep(2)
        return FetchedMetadata(metadata,time.monotonic()+60)
    monkeypatch.setattr(app.state.cimd.fetcher,'fetch',fetch)
    page=vue_browser
    params={'client_id':metadata_url,'redirect_uri':'https://client.example.test/callback',
        'response_type':'code','code_challenge_method':'S256','code_challenge':'a'*43,
        'scope':'c0:write','resource':live.origin+'/mcp'}
    with page.expect_response('**/oauth/connect/request?flow=*') as onboarding:
        page.goto(live.origin+'/oauth/authorize?'+urlencode(params))
    pending = onboarding.value
    assert pending.request.method == 'POST' and pending.status == 200
    assert not pending.json()['approved']
    context=page.context.browser.new_context(ignore_https_errors=True)
    try:
        admin=context.new_page();admin.goto(live.origin+'/auth/login')
        expect(admin.get_by_role('link',name='Administration',exact=True)).to_be_visible()
        admin.goto(live.origin+'/admin')
        admin.get_by_role('button',name='Approve application',exact=True).click()
        dialog=admin.get_by_role('dialog')
        expect(dialog.get_by_role('checkbox',name='Read',exact=True)).not_to_be_checked()
        for name in ('Write','Manage'):
            expect(dialog.get_by_role('checkbox',name=name,exact=True)).not_to_be_checked()
        dialog.get_by_role('checkbox',name='Write',exact=True).check()
        dialog.get_by_role('button',name='Approve application',exact=True).click()
        native=NativeWebsite.__new__(NativeWebsite)
        def wait(name,selector,state,timeout):
            assert name=='Wait For Elements State' and timeout=='timeout=30s'
            admin.locator(selector).wait_for(state=state,timeout=30000)
        native.run=wait
        native.dialog_closed()
        clients=admin.request.get(live.origin+'/api/v1/oauth/cimd').json()['clients']
        saved=next((client for client in clients if client['metadata_url']==metadata_url),None)
        assert saved is not None,'Native verifier ran before approval was saved'
        assert saved['enabled'] and saved['allowed_scopes']==['c0:write']
        assert saved['metadata_digest']==metadata.digest
        assert fetches==2
    finally:
        context.close();registry.sync_policy(False)


def test_vue_protected_denial_and_late_response(live,vue_browser):
    from test_document_explorer import hold_document_read

    page = vue_browser
    version = live.upload('PRIVATE-LATE-BODY')
    denied_path = '/wiki?' + urlencode({'space_id': live.second})
    denied = page.get_by_text('You do not have access to this space. Ask a C0 administrator for access.', exact=True)
    page.goto(live.origin + denied_path)
    expect(denied).to_be_visible()

    with hold_document_read(page, live, version['source_id']) as pending:
        page.evaluate('window.heldDocumentMarker = true')
        assert pending()
        page.evaluate("path => document.getElementById('app').__vue_app__.config.globalProperties.$router.push(path)",
                      denied_path)
        assert page.evaluate('window.heldDocumentMarker') is True
        expect(denied).to_be_visible()
    expect(denied).to_be_visible()
    expect(page.locator('main')).not_to_contain_text('PRIVATE-LATE-BODY')
    expect(page.get_by_role('heading', name='Knowledge sections', exact=True)).to_have_count(0)


def test_vue_replacement_preserves_published_body_until_ready_and_retires_exact_evidence(live,vue_browser):
    page=vue_browser
    version=live.upload('# Original\n\nPublished-before-replacement.',retain_original='true')
    params={'space_id':live.space}
    before=live.rest.get('/api/v1/source-documents/'+version['source_id'],params=params).json()
    page.context.add_cookies([{'name':'fixture_persona','value':'owner','url':live.origin}])
    page.goto(live.origin+'/auth/login')
    page.goto(live.origin+'/sources/'+version['source_id']+'?'+urlencode(params))
    expect(page.locator('article')).to_contain_text('Published-before-replacement.')
    live.pause_worker()
    try:
        page.get_by_role('button',name='Upload replacement',exact=True).click()
        dialog=page.get_by_role('dialog')
        expect(dialog.get_by_role('checkbox',name='Retain the original file',exact=True)).not_to_be_checked()
        dialog.locator('input[type=file]').set_input_files({'name':'replacement.md','mimeType':'text/markdown','buffer':b'# Replacement\n\nValidated-after-replacement.'})
        dialog.get_by_role('button',name='Upload replacement',exact=True).click()
        expect(dialog).to_have_count(0)
        expect(page.locator('article')).to_contain_text('Published-before-replacement.')
        expect(page.get_by_text('A replacement is processing. The published document stays available until validation completes.',exact=True)).to_be_visible()
        pending=live.rest.get('/api/v1/source-documents/'+version['source_id'],params=params).json()
        assert pending['revision_id']==before['revision_id'] and pending['body']==before['body']
    finally:
        live.resume_worker()
    expect(page.locator('article')).to_contain_text('Validated-after-replacement.',timeout=15000)
    after=live.rest.get('/api/v1/source-documents/'+version['source_id'],params=params).json()
    assert after['revision_id']!=before['revision_id'] and after['original_version_ids']==[]
    assert live.rest.get('/api/v1/source-versions/'+version['id']+'/full-document',params=params).status_code==410
    page.goto(live.origin+'/sources/'+version['source_id']+'?'+urlencode({**params,'version':version['id']}))
    expect(page.get_by_text('This exact evidence has been superseded and is unavailable.',exact=True)).to_be_visible()
    expect(page.locator('main')).not_to_contain_text('Validated-after-replacement.')
    expect(page.locator('main')).not_to_contain_text('Published-before-replacement.')


def test_vue_unavailable_remembered_signin_and_provider_logout(live,vue_browser):
    page=vue_browser
    page.context.clear_cookies()
    page.goto(live.origin+'/auth/sign-in')
    page.get_by_role('checkbox',name='Remember this device',exact=True).check()
    page.get_by_role('button',name='Continue with NethServer',exact=True).click()
    expect(page.get_by_role('heading',name='Remembered sign-in unavailable',exact=True)).to_be_visible()
    page.get_by_role('link',name='Return to sign-in',exact=True).click()
    expect(page.get_by_role('checkbox',name='Remember this device',exact=True)).not_to_be_checked()
    page.get_by_role('button',name='Continue with NethServer',exact=True).click()
    expect(page.get_by_role('link',name='Administration',exact=True)).to_be_visible()
    profile=page.request.get(live.origin+'/api/v1/me').json()
    assert profile['browser_session']['remembered'] is False
    page.goto(live.origin+'/account')
    page.get_by_role('button',name='Sign out',exact=True).click()
    expect(page.get_by_role('heading',name='Signed out of disposable provider',exact=True)).to_be_visible()
    assert page.request.get(live.origin+'/api/v1/me').status==401
    page.go_back()
    expect(page.get_by_role('button',name='Create API key',exact=True)).to_have_count(0)
    expect(page.get_by_role('link',name='Administration',exact=True)).to_have_count(0)


def test_delayed_logout_keeps_new_browser_account(live,vue_browser):
    page=vue_browser
    page.goto(live.origin+'/account')
    expect(page.get_by_text('member',exact=True)).to_be_visible()
    live.delay.logout=True
    with page.expect_request(live.origin+'/auth/logout') as posted:
        page.get_by_role('button',name='Sign out',exact=True).click()
    assert posted.value.method=='POST'
    try:
        assert live.delay.captured.wait(10)
        assert page.request.get(live.origin+'/api/v1/me').status==401
        page.context.clear_cookies(name='fixture_persona')
        other=page.context.new_page()
        try:
            other.goto(live.origin+'/auth/sign-in')
            other.get_by_role('button',name='Continue with NethServer',exact=True).click()
            expect(other.get_by_role('link',name='Administration',exact=True)).to_be_visible()
        finally:
            other.close()
        page.get_by_role('button',name='Reload',exact=True).click()
        expect(page.get_by_text('owner',exact=True)).to_be_visible()
        assert page.request.get(live.origin+'/api/v1/me').json()['username']=='owner'
        with page.expect_response(live.origin+'/auth/logout') as late:
            live.delay.release.set()
        assert late.value.status==200
        page.wait_for_load_state('networkidle')
        assert page.url==live.origin+'/account'
        current=page.request.get(live.origin+'/api/v1/me')
        assert current.status==200 and current.json()['username']=='owner'
        expect(page.get_by_text('owner',exact=True)).to_be_visible()
    finally:
        live.delay.release.set()


from test_session_renewal_http import renewing_app


@pytest.fixture
def renewable_live(browser_database,vue_candidate,monkeypatch,request,tmp_path):
    """Real HTTPS C0 with the existing signed, rotating offline-provider fixture."""
    import socket,threading,uvicorn
    from datetime import datetime,timedelta,timezone
    from urllib.parse import urlsplit,parse_qs
    from types import SimpleNamespace
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes,serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID
    from fastapi import Request
    from fastapi.responses import RedirectResponse,HTMLResponse
    import test_session_renewal_http
    sock=socket.socket()
    request.addfinalizer(sock.close)
    sock.bind(('127.0.0.1',0))
    origin='https://localhost:'+str(sock.getsockname()[1])
    monkeypatch.setattr(test_session_renewal_http,'ORIGIN',origin)
    app,saved,clock,state=request.getfixturevalue('renewing_app')
    original=app.state.auth.oidc.authorization_url
    def authorization(pending,**kwargs):
        fields=parse_qs(urlsplit(original(pending,**kwargs)).query)
        state['nonce']=fields['nonce'][0]
        state['offline']='offline_access' in fields['scope'][0].split()
        return origin+'/fixture-renewable?'+urlencode({'state':fields['state'][0]})
    monkeypatch.setattr(app.state.auth.oidc,'authorization_url',authorization)
    monkeypatch.setattr(app.state.auth.oidc,'logout_url',lambda:origin+'/fixture-renewable/logout')
    @app.get('/fixture-renewable',include_in_schema=False)
    def provider(state:str):
        return RedirectResponse(origin+'/auth/callback?'+urlencode({'state':state,'code':'private-code'}),status_code=302)
    @app.get('/fixture-renewable/logout',include_in_schema=False)
    def logout():return HTMLResponse('<h1>Signed out of disposable provider</h1>')
    providers=[route for route in app.router.routes if route.path.startswith('/fixture-renewable')]
    app.router.routes[:]=providers+[route for route in app.router.routes if route not in providers]
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'localhost')]);now=datetime.now(timezone.utc)
    cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(minutes=1)).not_valid_after(now+timedelta(days=1)).add_extension(x509.SubjectAlternativeName([x509.DNSName('localhost')]),critical=False).sign(key,hashes.SHA256())
    key_path=tmp_path/'renewable-key.pem';cert_path=tmp_path/'renewable-cert.pem'
    request.addfinalizer(lambda: key_path.unlink(missing_ok=True))
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));key_path.chmod(0o600)
    request.addfinalizer(lambda: cert_path.unlink(missing_ok=True))
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    ready=threading.Event()
    class Server(uvicorn.Server):
        async def startup(self,*args,**kwargs):
            await super().startup(*args,**kwargs);ready.set()
    server=Server(uvicorn.Config(app,log_level='critical',access_log=False,ssl_keyfile=str(key_path),ssl_certfile=str(cert_path)))
    thread=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)

    def join_server():
        if thread.ident is not None:
            thread.join(15)
            assert not thread.is_alive()

    request.addfinalizer(join_server)
    request.addfinalizer(lambda: setattr(server,'should_exit',True))
    thread.start()
    assert ready.wait(15)
    return SimpleNamespace(origin=origin,saved=saved,clock=clock,state=state)


def test_vue_signed_offline_login_oauth_consent_disconnect_and_logout(renewable_live):
    import secrets
    from urllib.parse import urlsplit,parse_qs
    from czero_core.oauth_grants import pkce_challenge
    live=renewable_live
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        context=browser.new_context(ignore_https_errors=True)
        page=context.new_page()
        try:
            page.goto(live.origin+'/auth/sign-in')
            page.get_by_role('checkbox',name='Remember this device',exact=True).check()
            page.get_by_role('button',name='Continue with NethServer',exact=True).click()
            expect(page.get_by_role('link',name='Administration',exact=True)).to_be_visible()
            assert page.request.get(live.origin+'/api/v1/me').json()['browser_session']['remembered'] is True
            # Real signed renewable responses cross the ordinary browser request path.
            live.clock[0]+=3601
            assert page.request.get(live.origin+'/api/v1/me').status==200
            assert live.state['refreshes']>=1
            callback='https://client.example.test/callback'
            page.route(callback+'**',lambda route:route.fulfill(status=200,body='<h1>Disposable client callback</h1>',content_type='text/html'))
            verifier=secrets.token_urlsafe(32);state=secrets.token_urlsafe(32)
            page.goto(live.origin+'/oauth/authorize?'+urlencode({'client_id':live.saved['client_id'],'redirect_uri':callback,'response_type':'code','code_challenge':pkce_challenge(verifier),'code_challenge_method':'S256','state':state,'scope':'c0:read c0:write','resource':live.origin+'/mcp'}))
            expect(page.get_by_role('checkbox',name='Read',exact=True)).to_be_checked()
            page.get_by_role('checkbox',name='Write',exact=True).uncheck()
            background=page.get_by_role('checkbox',name='Allow background access',exact=True)
            expect(background).to_be_checked()
            background.uncheck()
            page.reload()
            expect(background).not_to_be_checked()
            expect(page.get_by_role('checkbox',name='Write',exact=True)).not_to_be_checked()
            page.get_by_role('button',name='Authorize',exact=True).click()
            expect(page.get_by_role('heading',name='Disposable client callback',exact=True)).to_be_visible()
            result=parse_qs(urlsplit(page.url).query)
            assert result['state']==[state]
            response=page.request.post(live.origin+'/oauth/token',form={'grant_type':'authorization_code','client_id':live.saved['client_id'],'redirect_uri':callback,'code':result['code'][0],'code_verifier':verifier,'resource':live.origin+'/mcp'})
            assert response.status==200
            token=response.json()
            assert token['scope']=='c0:read'
            page.goto(live.origin+'/account')
            page.get_by_role('button',name='Disconnect',exact=True).click()
            page.get_by_role('dialog').get_by_role('button',name='Disconnect',exact=True).click()
            expect(page.get_by_role('dialog')).to_have_count(0)
            assert page.request.get(live.origin+'/api/v1/me',headers={'Authorization':'Bearer '+token['access_token']}).status==401
            page.get_by_role('button',name='Sign out',exact=True).click()
            expect(page.get_by_role('heading',name='Signed out of disposable provider',exact=True)).to_be_visible()
            assert page.request.get(live.origin+'/api/v1/me').status==401
        finally:
            context.close();browser.close()


def test_vue_admin_surfaces_space_creation_and_reader_denial(live,vue_browser):
    page=vue_browser
    page.goto(live.origin+'/admin')
    expect(page.get_by_role('grid')).to_have_count(0)
    page.context.add_cookies([{'name':'fixture_persona','value':'owner','url':live.origin}])
    page.goto(live.origin+'/auth/login')
    failures=[];errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('response',lambda response:failures.append((response.status,response.url.split('/api/v1/')[-1])) if '/api/v1/' in response.url and response.status>=400 and '/oauth/cimd' not in response.url else None)
    page.goto(live.origin+'/admin')
    expect(page.get_by_role('grid')).to_contain_text('member')
    for area in ('advanced','work','spaces'):
        page.goto(live.origin+'/admin/'+area)
        expect(page.get_by_role('heading',name='Administration',exact=True)).to_be_visible()
        expect(page.get_by_text('Cannot load content',exact=True)).to_have_count(0)
    page.get_by_role('textbox',name='Name',exact=True).fill('Browser-created protected space')
    page.get_by_role('button',name='Create space',exact=True).click()
    expect(page.get_by_role('button',name='Knowledge space Browser-created protected space',exact=True)).to_be_visible()
    expect(page.get_by_role('button',name='member No additional grant',exact=True)).to_be_visible()
    space=next(row for row in live.rest.get('/api/v1/spaces').json()['spaces'] if row['name']=='Browser-created protected space')
    assert not space['shared']
    assert live.rest.get('/api/v1/spaces/'+space['id'],headers={'Authorization':'Bearer '+live.member}).status_code==403
    assert not failures and not errors


def test_vue_admin_can_identify_and_inspect_each_queued_job(live,vue_browser):
    page=vue_browser
    page.context.clear_cookies();page.goto(live.origin+'/auth/login')
    page.goto(live.origin+'/admin/work')
    for _ in range(2):
        page.get_by_role('button',name='Queue job',exact=True).click()
        dialog=page.get_by_role('dialog')
        dialog.get_by_role('button',name='Handler',exact=False).click()
        page.get_by_role('option',name='health',exact=True).click()
        dialog.get_by_role('textbox',name='Parameters (JSON)',exact=True).fill('{}')
        dialog.get_by_role('button',name='Queue job',exact=True).click()
        expect(dialog).to_have_count(0)
    jobs=[row for row in live.rest.get('/api/v1/jobs').json()['jobs'] if row['handler']=='health']
    assert len(jobs)==2 and jobs[0]['id']!=jobs[1]['id']
    for job in jobs:
        row=page.locator('main li').filter(has_text=job['id'])
        expect(row).to_be_visible()
        row.get_by_role('button',name='Details',exact=True).click()
        expect(page.locator('main pre')).to_contain_text(job['id'])


@pytest.mark.parametrize('persona', ['owner', 'reader'])
def test_vue_self_service_read_connects_then_preserves_existing_approval(live,request,monkeypatch,persona):
    import json
    import secrets
    import time
    from urllib.parse import urlsplit,parse_qs
    from czero_app.cimd_fetch import FetchedMetadata
    from czero_core.cimd_metadata import parse_metadata
    from czero_core.oauth_grants import pkce_challenge
    app=request.getfixturevalue('transport')[0]
    registry=app.state.delegated_grants.cimd
    registry.sync_policy(True)
    identity='https://client.example.test/simple-approval.json'
    callback='https://client.example.test/callback'
    metadata=parse_metadata(identity,json.dumps({'client_id':identity,'client_name':'Grok fixture',
        'redirect_uris':[callback],'scope':'c0:read c0:write','token_endpoint_auth_method':'none',
        'grant_types':['authorization_code','refresh_token']}).encode())
    async def fetch(url,**_):
        assert url==identity
        return FetchedMetadata(metadata,time.monotonic()+60)
    monkeypatch.setattr(app.state.cimd.fetcher,'fetch',fetch)
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(headless=True)
        context=browser.new_context(ignore_https_errors=True)
        context.add_cookies([{'name':'fixture_persona','value':persona,'url':live.origin}])
        page=context.new_page()
        try:
            page.goto(live.origin+'/auth/login')
            verifier=secrets.token_urlsafe(32)
            page.route(callback+'**',lambda route:route.fulfill(status=200,body='<h1>Client connected</h1>',content_type='text/html'))
            page.goto(live.origin+'/oauth/authorize?'+urlencode({'client_id':identity,'redirect_uri':callback,
                'response_type':'code','code_challenge':pkce_challenge(verifier),'code_challenge_method':'S256',
                'state':'browser-fixture','scope':'c0:read c0:write','resource':live.origin+'/mcp'}))
            expect(page.get_by_role('heading',name='Grok fixture',exact=True)).to_be_visible()
            if persona == 'owner':
                write=page.get_by_role('checkbox',name='Write',exact=True)
                expect(write).to_be_checked()
                write.uncheck()
                page.get_by_role('button',name='Continue with selected permissions',exact=True).click()
            expect(page.get_by_role('checkbox',name='Read',exact=True)).to_be_checked()
            expect(page.get_by_role('checkbox',name='Write',exact=True)).to_have_count(0)
            background=page.get_by_role('checkbox',name='Allow background access',exact=True)
            if background.count():
                background.uncheck()
            expect(page.get_by_role('button',name='Authorize',exact=True)).to_be_enabled()
            expect(page.get_by_role('checkbox',name='Write',exact=True)).to_have_count(0)
            page.get_by_role('button',name='Authorize',exact=True).click()
            expect(page.get_by_role('heading',name='Client connected',exact=True)).to_be_visible()
            result=parse_qs(urlsplit(page.url).query)
            assert result['state']==['browser-fixture']
            response=page.request.post(live.origin+'/oauth/token',form={'grant_type':'authorization_code',
                'client_id':identity,'redirect_uri':callback,'code':result['code'][0],
                'code_verifier':verifier,'resource':live.origin+'/mcp'})
            assert response.status==200
            token=response.json()
            assert token['scope']=='c0:read'
            if persona == 'reader':
                assert page.request.get(live.origin+'/api/v1/me', headers={'Authorization':'Bearer '+token['access_token']}).status == 200
                return
            before=next(client for client in page.request.get(live.origin+'/api/v1/oauth/cimd').json()['clients'] if client['metadata_url']==identity)
            page.goto(live.origin+'/admin/advanced')
            row=page.locator('li').filter(has=page.get_by_role('heading',name='Grok fixture',exact=True))
            row.get_by_role('button',name='Approve application',exact=True).click()
            dialog=page.get_by_role('dialog')
            expect(dialog.get_by_text('Grok fixture',exact=True)).to_be_visible()
            dialog.get_by_role('button',name='Approve application',exact=True).click()
            expect(dialog).to_have_count(0)
            expect(page.get_by_role('status')).to_contain_text('No application permissions changed')
            after=next(client for client in page.request.get(live.origin+'/api/v1/oauth/cimd').json()['clients'] if client['metadata_url']==identity)
            assert after['revision']==before['revision']
            assert page.request.get(live.origin+'/api/v1/me',headers={'Authorization':'Bearer '+token['access_token']}).status==200
        finally:
            context.close();browser.close();registry.sync_policy(False)


def test_vue_replayed_callback_offers_fresh_signin(live):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page(ignore_https_errors=True)
            with page.expect_request(lambda req: '/auth/callback?' in req.url) as callback:
                page.goto(live.origin + '/auth/login')
            expect(page.get_by_role('link', name='Administration', exact=True)).to_be_visible()
            rejected = page.goto(callback.value.url)
            assert rejected.status == 400
            expect(page.get_by_role('heading', name='This sign-in request is unavailable')).to_be_visible()
            expect(page.get_by_text('Support reference ' + rejected.headers['x-c0-request-id'])).to_be_visible()
            page.get_by_role('link', name='Start fresh sign-in').click()
            page.get_by_role('button', name='Continue with NethServer').click()
            expect(page.get_by_role('link', name='Administration', exact=True)).to_be_visible()
            assert page.request.get(live.origin + '/api/v1/me').json()['is_owner']
        finally:
            browser.close()
