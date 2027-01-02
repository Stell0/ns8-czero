# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
import json
import os
import secrets
import time
from uuid import UUID, uuid4

import httpx2
from httpx import ASGITransport, AsyncClient
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError
import pytest
from project_contract import TOOL_COUNT
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from czero_core.identity import PermissionDenied, Role
from czero_core.oauth_clients import OAuthClientService
from czero_core.oauth_grants import OAuthGrantService, pkce_challenge
from czero_app import mcp_metrics
from czero_app.mcp_transport import create_mcp_app
from test_auth_http import application, create_synthetic_app, ORIGIN, PrivateFixture
from test_knowledge_http import knowledge_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')
RESOURCE = ORIGIN + '/mcp'
ISSUER = ORIGIN + '/oauth'
CALLBACK = 'https://client.example.test/callback'


@pytest.fixture
def transport(application):
    app, owner_token, member_token, _, _, _ = application
    access = app.state.auth.access
    owner_identity = app.state.auth.oidc.verify_access_token(owner_token)
    owner = access.resolve(owner_identity)
    clients = OAuthClientService(access)
    client = clients.register(owner, 'MCP HTTP fixture ' + uuid4().hex, [CALLBACK],
        scopes=['c0:read', 'c0:write', 'c0:admin'])
    grants = app.state.delegated_grants
    child = app.state.mcp_app
    def token(identity, scopes):
        cookie = app.state.auth.sessions.create(identity)
        session = app.state.auth.sessions.get(cookie)
        verifier = secrets.token_urlsafe(32)
        code = grants.issue_code(session, client['client_id'], callback=CALLBACK, scopes=scopes,
            challenge=pkce_challenge(verifier), resource=RESOURCE)
        return grants.exchange_code(code, client['client_id'], callback=CALLBACK,
            verifier=verifier, resource=RESOURCE)
    pair = token(owner_identity, {'c0:read', 'c0:write', 'c0:admin'})
    yield PrivateFixture((app, child, grants, client, pair, token, owner_token, member_token))
    with access.database.engine.begin() as connection:
        actors = {'issuer': access.issuer}
        connection.execute(text('DELETE FROM c0_annotation_targets WHERE created_by IN (SELECT id FROM c0_accounts WHERE issuer=:issuer)'), actors)
        connection.execute(text('''DELETE FROM c0_evidence_links WHERE claim_id IN
            (SELECT id FROM c0_claims WHERE actor_id IN (SELECT id FROM c0_accounts WHERE issuer=:issuer))'''),actors)
        for table in ('c0_claims','c0_entity_links','c0_relations'):
            connection.execute(text('DELETE FROM '+table+' WHERE actor_id IN (SELECT id FROM c0_accounts WHERE issuer=:issuer)'),actors)
        pages = connection.execute(text('''SELECT DISTINCT page_id FROM c0_wiki_revisions
            WHERE actor_id IN (SELECT id FROM c0_accounts WHERE issuer=:issuer)'''), actors).scalars().all()
        for page in pages:
            connection.execute(text('DELETE FROM c0_wiki_revisions WHERE page_id=:id'), {'id': page})
            connection.execute(text('DELETE FROM c0_wiki_pages WHERE id=:id'), {'id': page})
        # The richer HTTP fixture discovers entities through these event IDs.
        # Remove our owned entities before their events, even when transport is
        # the inner fixture; later tests must not inherit its Shared records.
        for table in ('c0_entity_aliases','c0_entities'):
            column='entity_id' if table=='c0_entity_aliases' else 'id'
            connection.execute(text('DELETE FROM '+table+' WHERE '+column+''' IN
                (SELECT resource_id FROM c0_knowledge_events WHERE kind='entity' AND actor_id IN
                 (SELECT id FROM c0_accounts WHERE issuer=:issuer))'''),actors)
        for table in ('c0_knowledge_receipts', 'c0_knowledge_events'):
            connection.execute(text(f'''DELETE FROM {table} WHERE actor_id IN
                (SELECT id FROM c0_accounts WHERE issuer=:issuer)'''), actors)
        connection.execute(text('DELETE FROM c0_oauth_clients WHERE id=:id'), {'id': UUID(client['client_id'])})


def test_official_sdk_current_legacy_tools_resources_match_real_rest(transport, tmp_path):
    metrics_file = tmp_path / 'tool-counts.json'
    assert json.loads(metrics_file.read_text()) == {'success': 0, 'error': 0}

    async def check():
        app, child, _, _, pair, _, owner_token, _ = transport
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner_token}) as rest:
            response = await rest.get('/api/v1/object-types')
            assert response.status_code == 200
            expected_types = response.json()
            expected_index = (await rest.get('/api/v1/knowledge/index/status')).json()
            assert expected_index['source_indexed']==0 and expected_index['wiki_indexed']==0
            payload = {'slug':'mcp-' + uuid4().hex, 'title':'MCP parity', 'body':'Authored exact body.',
                       'idempotency_key':'mcp-' + uuid4().hex}
            page = await rest.post('/api/v1/wiki/pages', json=payload)
            assert page.status_code == 201
            expected_page = page.json()
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + pair.access_token}) as http:
                for mode in ('auto', 'legacy'):
                    async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                        tools = (await client.list_tools()).tools
                        assert len(tools) == TOOL_COUNT and any(t.name == 'wiki_pages_create' for t in tools)
                        assert next(t for t in tools if t.name == 'objects_list').annotations.read_only_hint
                        result = await client.call_tool('object_types_list', {})
                        assert not result.is_error and result.structured_content == expected_types
                        assert json.loads(result.content[0].text) == expected_types
                        index_result = await client.call_tool('knowledge_index_status', {})
                        assert not index_result.is_error and index_result.structured_content == expected_index
                        page_result = await client.call_tool('wiki_pages_get', {'page_id':expected_page['id']})
                        assert page_result.structured_content == expected_page
                        assert str((await client.list_resources()).resources[0].uri) == 'c0://capabilities'
                        assert len((await client.list_resource_templates()).resource_templates) == 6
                        resource = await client.read_resource('c0://wiki/pages/' + expected_page['id'])
                        assert json.loads(resource.contents[0].text) == expected_page
                        descriptions = json.loads((await client.read_resource('c0://capabilities')).contents[0].text)
                        assert len(descriptions['operations']) == TOOL_COUNT
                        assert (await client.call_tool('unregistered_operation', {})).is_error
                        assert (await client.call_tool('object_types_list', {'unknown':1})).is_error
                        with pytest.raises(MCPError, match='invalid_resource_request'):
                            await client.read_resource('https://unauthorized.invalid/resource')
    asyncio.run(check())
    assert json.loads(metrics_file.read_text()) == {'success': 6, 'error': 4}
    assert metrics_file.stat().st_mode & 0o777 == 0o600


def test_synthetic_apps_keep_tool_counts_in_their_fixture_directories(transport, tmp_path, monkeypatch):
    first, _, _, _, pair, *_ = transport
    second_directory = tmp_path / 'second'
    second = create_synthetic_app(monkeypatch, second_directory, 'czero900', first.state.website.directory, '',
                                  first.state.auth.access.database, auth=first.state.auth)

    metrics_file = tmp_path / 'tool-counts.json'
    second_path = second_directory / 'tool-counts.json'
    assert metrics_file.is_file() and second_path.is_file()
    initial = {'success': 0, 'error': 0}
    assert json.loads(metrics_file.read_text()) == json.loads(second_path.read_text()) == initial

    async def call(app, name):
        async with app.router.lifespan_context(app):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization': 'Bearer ' + pair.access_token}) as http:
                async with Client(streamable_http_client(RESOURCE, http_client=http)) as client:
                    return (await client.call_tool(name, {})).is_error

    assert not asyncio.run(call(first, 'object_types_list'))
    assert json.loads(metrics_file.read_text()) == {'success': 1, 'error': 0}
    assert json.loads(second_path.read_text()) == initial
    assert asyncio.run(call(second, 'unregistered_operation'))
    assert json.loads(second_path.read_text()) == {'success': 0, 'error': 1}
    assert json.loads(metrics_file.read_text()) == {'success': 1, 'error': 0}


def test_reader_scope_and_current_revocation_are_enforced_by_real_sdk(transport):
    async def check():
        app, child, grants, _, owner_pair, token, owner_token, member_token = transport
        access = app.state.auth.access
        owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
        with pytest.raises(PermissionDenied):
            access.resolve(app.state.auth.oidc.verify_access_token(member_token))
        member_id = next(row['id'] for row in access.list_accounts(owner) if row['username'] == 'member')
        access.set_role(owner, member_id, Role.READER)
        reader_pair = token(app.state.auth.oidc.verify_access_token(member_token), {'c0:read'})
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + reader_pair.access_token}) as http:
                async with Client(streamable_http_client(RESOURCE, http_client=http)) as client:
                    tools = (await client.list_tools()).tools
                    assert tools and all(t.annotations.read_only_hint for t in tools)
                    assert 'wiki_pages_create' not in {t.name for t in tools}
                    result = await client.call_tool('objects_create', {'data':{'type_name':'not_registered','data':{}}})
                    assert result.is_error and result.content[0].text == 'permission_denied'
                    assert not result.meta or 'mcp/www_authenticate' not in result.meta
                    access.set_role(owner, member_id, None)
                    response = await http.post('/mcp', json={})
                    assert response.status_code == 401 and 'resource_metadata=' in response.headers['www-authenticate']
        assert grants.verify(owner_pair.access_token, resource=RESOURCE).actor == owner
    asyncio.run(check())


@pytest.mark.parametrize('mode', ['auto', 'legacy'])
@pytest.mark.parametrize('role', [Role.READER, Role.EDITOR, Role.ADMIN])
def test_role_eligible_discovery_and_explicit_scope_upgrade(transport, mode, role):
    async def check():
        app, child, _, _, _, token, owner_token, member_token = transport
        access = app.state.auth.access
        owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
        identity = app.state.auth.oidc.verify_access_token(member_token)
        with pytest.raises(PermissionDenied):
            access.resolve(identity)
        member_id = next(row['id'] for row in access.list_accounts(owner) if row['username'] == 'member')
        access.set_role(owner, member_id, role)
        pair = token(identity, {'c0:read'})
        wire_tools = []
        async def capture(response):
            if response.status_code == 200 and response.request.url.path == '/mcp':
                body = json.loads(await response.aread())
                if 'tools' in body.get('result', {}):
                    wire_tools.extend(body['result']['tools'])
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + pair.access_token},
                    event_hooks={'response':[capture]}) as http:
                async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                    tools = (await client.list_tools()).tools
                    names = {tool.name for tool in tools}
                    assert ('wiki_pages_create' in names) == (role is not Role.READER)
                    assert ('job_handlers_list' in names) == (role is Role.ADMIN)
                    assert len(wire_tools) == len(tools)
                    for tool, wire in zip(tools, wire_tools):
                        definition = app.state.operations.definition(tool.name)
                        scopes = definition.get('required_scopes', [definition['required_scope']])
                        schemes = [{'type':'oauth2', 'scopes':scopes}]
                        assert tool.meta['securitySchemes'] == schemes
                        assert wire['securitySchemes'] == wire['_meta']['securitySchemes'] == schemes
                    assert not (await client.call_tool('object_types_list', {})).is_error
                    # Resource and REST capabilities still reflect actual authority.
                    capabilities = json.loads((await client.read_resource('c0://capabilities')).contents[0].text)
                    assert all(item['required_scope'] == 'c0:read' for item in capabilities['operations'])
                    denied = await client.call_tool('objects_create', {'data':{'type_name':'absent','data':{}}})
                    assert denied.is_error
                    if role is Role.READER:
                        assert denied.content[0].text == 'permission_denied'
                        assert not denied.meta or 'mcp/www_authenticate' not in denied.meta
                        with pytest.raises(PermissionDenied):
                            token(identity, {'c0:read', 'c0:write'})
                    else:
                        assert denied.content[0].text == 'insufficient_scope'
                        challenge, = denied.meta['mcp/www_authenticate']
                        assert challenge.startswith('Bearer ')
                        for field in ('error="insufficient_scope"', 'error_description="',
                                'scope="c0:write"', 'resource_metadata="' + ORIGIN + '/.well-known/oauth-protected-resource/mcp"'):
                            assert field in challenge
                        assert 'c0:admin' not in challenge
                    admin = await client.call_tool('job_handlers_list', {})
                    assert admin.is_error
                    if role is Role.ADMIN:
                        assert 'scope="c0:admin"' in admin.meta['mcp/www_authenticate'][0]
                    else:
                        assert admin.content[0].text == 'permission_denied'
                        assert not admin.meta or 'mcp/www_authenticate' not in admin.meta
                # A newly consented token is needed; an existing token cannot gain scopes.
                if role is not Role.READER:
                    upgraded = token(identity, {'c0:read', 'c0:write'})
                    http.headers['Authorization'] = 'Bearer ' + upgraded.access_token
                    async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                        result = await client.call_tool('wiki_pages_create', {'data':{
                            'slug':'scope-' + uuid4().hex, 'title':'Scoped write', 'body':'Isolated fixture.',
                            'idempotency_key':'scope-' + uuid4().hex}})
                        assert not result.is_error and result.structured_content['title'] == 'Scoped write'
                if role is Role.ADMIN:
                    admin_pair = token(identity, {'c0:admin'})
                    http.headers['Authorization'] = 'Bearer ' + admin_pair.access_token
                    async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                        assert not (await client.call_tool('job_handlers_list', {})).is_error
                        read = await client.call_tool('object_types_list', {})
                        assert read.is_error and 'scope="c0:read"' in read.meta['mcp/www_authenticate'][0]
    asyncio.run(check())


@pytest.mark.parametrize('failure', ['revoked', 'expired', 'audience', 'role_downgrade', 'client_disabled'])
def test_invalidated_tokens_cannot_discover_or_request_scope_upgrades(transport, monkeypatch, failure):
    async def check():
        app, child, grants, saved, pair, _, owner_token, _ = transport
        access = app.state.auth.access
        owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
        if failure == 'revoked':
            grants.revoke(pair.access_token, saved['client_id'], resource=RESOURCE)
        elif failure == 'expired':
            monkeypatch.setattr(grants, '_now', lambda: time.time() + pair.expires_in + 1)
        elif failure == 'audience':
            # A different configured audience must reject a real, otherwise valid token.
            other = OAuthGrantService(access, grants.native_client, ORIGIN + '/other-mcp')
            monkeypatch.setattr(grants, 'verify', lambda value, *, resource: other.verify(value, resource=other.resource))
        elif failure == 'client_disabled':
            OAuthClientService(access).set_enabled(owner, UUID(saved['client_id']), enabled=False,
                expected_revision=saved['revision'])
        else:
            # An ordinary member's grants are removed atomically on role downgrade.
            # The fixture owner itself cannot be downgraded.
            _, _, _, _, _, issue, _, member_token = transport
            identity = app.state.auth.oidc.verify_access_token(member_token)
            with pytest.raises(PermissionDenied):
                access.resolve(identity)
            member_id = next(row['id'] for row in access.list_accounts(owner) if row['username'] == 'member')
            access.set_role(owner, member_id, Role.EDITOR)
            pair = issue(identity, {'c0:read', 'c0:write'})
            access.set_role(owner, member_id, Role.READER)
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + pair.access_token}) as http:
                assert (await http.get('/api/v1/profile')).status_code == 401
                for method in ('tools/list', 'tools/call'):
                    response = await http.post('/mcp', json={'jsonrpc':'2.0','id':1,'method':method,
                        'params':{} if method == 'tools/list' else {'name':'objects_create','arguments':{}}})
                    assert response.status_code == 401
                    assert 'resource_metadata=' in response.headers['www-authenticate']
                    assert 'securitySchemes' not in response.text and 'mcp/www_authenticate' not in response.text
    asyncio.run(check())


def test_protected_metadata_host_origin_body_and_cookie_do_not_bypass_bearer(transport):
    async def check():
        _, child, _, _, pair, _, _, _ = transport
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=child), base_url=ORIGIN) as http:
                response = await http.post('/mcp', json={})
                assert response.status_code == 401 and response.headers['cache-control'] == 'no-store'
                metadata = (await http.get('/.well-known/oauth-protected-resource/mcp')).json()
                assert metadata['resource'] == RESOURCE and metadata['authorization_servers'] == [ISSUER]
                assert set(metadata['scopes_supported']) == {'c0:read', 'c0:write', 'c0:admin'}
                assert (await http.post('/mcp', json={}, headers={'Cookie':'c0_session=unverified'})).status_code == 401
                http.headers['Authorization'] = 'Bearer ' + pair.access_token
                for headers in [{'Host':'unauthorized.invalid'}, {'Origin':'https://unauthorized.invalid'}]:
                    assert (await http.post('/mcp', json={}, headers=headers)).status_code in (400, 403, 421)
                response = await http.post('/mcp', content=b' ' * (1024 * 1024 + 1),
                    headers={'Content-Type':'application/json', 'Accept':'application/json, text/event-stream'})
                assert response.status_code == 413
                async def chunked():
                    yield b' ' * (1024 * 1024)
                    yield b' '
                response = await http.post('/mcp', content=chunked(), headers={
                    'Content-Type':'application/json', 'Accept':'application/json, text/event-stream'})
                assert response.status_code == 413
    asyncio.run(check())


def test_token_database_failure_has_static_diagnostics(transport, monkeypatch, caplog):
    async def check():
        _, child, grants, _, pair, _, _, _ = transport
        def unavailable(*args, **kwargs):
            raise SQLAlchemyError('synthetic-private-database-diagnostic')
        monkeypatch.setattr(grants, 'verify', unavailable)
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=child), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + pair.access_token}) as http:
                response = await http.post('/mcp', json={})
                assert response.status_code == 503 and response.json() == {'error':'service_unavailable'}
                assert 'synthetic-private-database-diagnostic' not in caplog.text
    asyncio.run(check())


@pytest.mark.parametrize('bypass_origin', [False, True])
@pytest.mark.parametrize('role,scope', [(Role.READER,'c0:read'), (Role.EDITOR,'c0:read'),
    (Role.ADMIN,'c0:read'), (Role.EDITOR,'c0:read c0:write'), (Role.ADMIN,'c0:read c0:write'),
    (Role.ADMIN,'c0:read c0:write c0:admin')])
def test_exact_installed_probe_requires_valid_positive_control_and_proxy_rejection(transport, knowledge_http, monkeypatch, bypass_origin, role, scope):
    import importlib.util
    from pathlib import Path
    from starlette.responses import Response
    app,child,_,_,pair,token,owner_token,member_token=transport
    access=app.state.auth.access
    owner=access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
    identity=app.state.auth.oidc.verify_access_token(member_token)
    with pytest.raises(PermissionDenied):
        access.resolve(identity)
    member_id=next(row['id'] for row in access.list_accounts(owner) if row['username']=='member')
    access.set_role(owner,member_id,role)
    read_pair=token(identity,set(scope.split()))
    path=Path(__file__).resolve().parents[1]/'mcp_tls_probe.py'
    spec=importlib.util.spec_from_file_location('installed_tls_probe',path)
    probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
    created_types=[]
    created_spaces=[]
    create_space=app.state.spaces.create
    def track_space(*args, **kwargs):
        value=create_space(*args, **kwargs)
        if str(value['id']) not in created_spaces:created_spaces.append(str(value['id']))
        return value
    monkeypatch.setattr(app.state.spaces,'create',track_space)
    register_type=app.state.objects.register_type
    def track_type(*args, **kwargs):
        value=register_type(*args, **kwargs)
        created_types.append(value['name'])
        return value
    monkeypatch.setattr(app.state.objects,'register_type',track_type)
    async def proxy(scope,receive,send):
        headers=dict(scope.get('headers',[]))
        if headers.get(b'host')==b'unapproved.invalid':
            return await Response(status_code=404)(scope,receive,send)
        if bypass_origin:
            scope={**scope,'headers':[(k,v) for k,v in scope.get('headers',[]) if k!=b'origin']}
        await app(scope,receive,send)
        # Local signed HTTP drives the real deterministic worker; native probes
        # independently wait for the actual installed one-minute timer.
        from czero_core.worker import Worker
        Worker(access.database,app.state.jobs.registry).tick()
    monkeypatch.setattr(probe,'NodeTransport',lambda *_:httpx2.ASGITransport(app=proxy))
    async def check():
        async with app.router.lifespan_context(app):
            value={'origin':ORIGIN,'address':None,'ca':None,'access_token':read_pair.access_token,'scope':scope}
            if bypass_origin:
                with pytest.raises(AssertionError,match='^Installed origin guard returned HTTP 200$'):
                    await probe.check(value)
            else:
                await probe.check(value)
    try:
        asyncio.run(check())
    finally:
        from test_objects_http import cleanup
        from test_spaces_http import dispose_spaces
        dispose_spaces(access.database,created_spaces)
        cleanup(access.database,created_types)
        with access.database.engine.connect() as connection:
            for identifier in created_spaces:
                assert connection.execute(text('SELECT count(*) FROM c0_sources WHERE space_id=:id'),
                    {'id':UUID(identifier)}).scalar_one()==0
                assert connection.execute(text('SELECT count(*) FROM c0_jobs WHERE space_id=:id'),
                    {'id':UUID(identifier)}).scalar_one()==0


@pytest.mark.parametrize('write_scope',[False,True])
def test_exact_recovery_sdk_preserves_history_and_requires_actual_write_scope(transport,knowledge_http,monkeypatch,write_scope):
    import importlib.util
    from pathlib import Path
    app,_,_,_,_,token,owner_token,_=transport
    identity=app.state.auth.oidc.verify_access_token(owner_token)
    scopes={'c0:read','c0:write'} if write_scope else {'c0:read'}
    pair=token(identity,scopes)
    path=Path(__file__).resolve().parents[1]/'mcp_tls_probe.py'
    spec=importlib.util.spec_from_file_location('installed_recovery_probe',path)
    probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
    monkeypatch.setattr(probe,'NodeTransport',lambda *_:httpx2.ASGITransport(app=app))
    async def check():
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner_token}) as owner:
            response=await owner.post('/api/v1/wiki/pages',json={'slug':'recovery-guard-'+uuid4().hex,
                'title':'Recovery retained Wiki','body':'Original retained content','idempotency_key':uuid4().hex})
            assert response.status_code==201
            page=response.json()
            before=(await owner.get('/api/v1/knowledge/changes',params={'limit':100})).json()
            async with app.router.lifespan_context(app):
                # The negative control supplies a real read-only token despite
                # the fixture's claimed read/write mode; metadata cannot grant scope.
                value={'origin':ORIGIN,'address':None,'ca':None,'access_token':pair.access_token,
                    'scope':'c0:read c0:write','preserve_knowledge':True,'recovery_page':page['id']}
                if write_scope:await probe.check(value)
                else:
                    with pytest.raises(BaseExceptionGroup) as raised:
                        await probe.check(value)
                    errors=[]
                    def collect(error):
                        if isinstance(error,BaseExceptionGroup):
                            for child in error.exceptions:collect(child)
                        else:errors.append(error)
                    collect(raised.value)
                    assert len(errors)==1 and isinstance(errors[0],AssertionError)
                    assert str(errors[0])=='Recovery write authorization or revision guard failed'
            assert (await owner.get('/api/v1/wiki/pages/'+page['id'])).json()==page
            assert (await owner.get('/api/v1/knowledge/changes',params={'limit':100})).json()==before
    asyncio.run(check())


def test_openai_scoring_through_current_and_legacy_sdk(transport):
    from czero_core.providers import SystemOneClient, ScorerSettings
    async def check():
        app, child, _, _, pair, _, owner_token, _ = transport
        def score(request):
            body=json.loads(request.content)
            return httpx2.Response(200,json={'model':body['model'],'answers':[
                {'name':q['name'],'type':'predicate','probability':.9} for q in body['questions']]})
        app.state.search.scorer=SystemOneClient(ScorerSettings('https://score.example.test/v1/decisions','gpt-6-luna'),transport=httpx2.MockTransport(score))
        app.state.search.scorer_mode='filter'
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner_token}) as rest:
            page=await rest.post('/api/v1/wiki/pages',json={'slug':'score-'+uuid4().hex,
                'title':'Scoring evidence','body':'Distinctive relevant evidence.', 'idempotency_key':uuid4().hex})
            assert page.status_code==201
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),base_url=ORIGIN,
                    headers={'Authorization':'Bearer '+pair.access_token}) as http:
                for mode in ('auto','legacy'):
                    async with Client(streamable_http_client(RESOURCE,http_client=http),mode=mode) as client:
                        for selection in ('rerank','filter'):
                            result=await client.call_tool('knowledge_search',{'options':{
                                'query':'Distinctive','mode':'text','rerank':selection}})
                            assert not result.is_error
                            data=result.structured_content
                            assert data['retrieval_method']=='text+'+selection and data['fallback_reason'] is None
                            assert data['scored_count']==1 and data['hits'][0]['relevance_score']==.9
    asyncio.run(check())


def test_concurrent_reads_verify_once_per_http_request(transport, monkeypatch):
    """Use CZERO_MCP_LOAD_CALLS=10000 for the longer isolated acceptance run."""
    from threading import Lock
    app, child, grants, client, first, *_ = transport
    verify, calls, lock = grants.verify, 0, Lock()
    def counted(*args, **kwargs):
        nonlocal calls
        with lock:
            calls += 1
        return verify(*args, **kwargs)
    monkeypatch.setattr(grants,'verify',counted)
    total = int(os.getenv('CZERO_MCP_LOAD_CALLS','123'))
    assert total >= 123
    async def check():
        elapsed = []
        pair = first
        async with child.router.lifespan_context(child):
            async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                    headers={'Accept':'application/json, text/event-stream'}) as http:
                async def read(index):
                    start = time.monotonic()
                    name = ('get_profile','spaces_list','wiki_pages_list')[index%3]
                    response = await http.post('/mcp',headers={'Authorization':'Bearer '+pair.access_token},
                        json={'jsonrpc':'2.0','id':index,'method':'tools/call',
                              'params':{'name':name,'arguments':{}}})
                    elapsed.append(time.monotonic()-start)
                    assert response.status_code == 200 and 'x-c0-request-id' in response.headers
                    result = response.json()
                    assert 'result' in result and not result['result'].get('isError')
                sizes = iter((1,2,8,16,32,64))
                done = 0
                next_refresh = 27
                while done < total:
                    if done >= next_refresh:
                        pair = grants.refresh(pair.refresh_token,client['client_id'],resource=RESOURCE)
                        next_refresh = done + 1000
                    size = min(next(sizes,32),total-done)
                    await asyncio.gather(*(read(i) for i in range(done,done+size)))
                    done += size
                assert calls == total
                if total >= 10000:
                    p95 = sorted(elapsed)[int(total*.95)-1]
                    print(f'{total} MCP reads, p95={p95:.3f}s')
                    assert p95 < 2
    asyncio.run(check())


@pytest.mark.parametrize("name", ["get_profile", "spaces_list", "wiki_pages_list", "wiki_pages_get",
                                  "compilation_status_get"])
@pytest.mark.parametrize("phase", ["verified", "authorized"])
def test_mcp_reads_across_refresh_rotation(transport, monkeypatch, name, phase):
    """Rotate twice between bearer verification and the handler's transaction."""
    from threading import Event
    app, child, grants, client, first, _, owner_token, _ = transport
    target, method = ((grants, 'verify') if phase == 'verified'
                      else (app.state.operation_catalog.registry, '_current'))
    original = getattr(target, method)

    async def check():
        async with child.router.lifespan_context(child), AsyncClient(
                transport=ASGITransport(app=app), base_url=ORIGIN) as http:
            arguments = {}
            owner = {'Authorization': 'Bearer ' + owner_token}
            if name in ('wiki_pages_get', 'compilation_status_get'):
                spaces = await http.get('/api/v1/spaces', headers=owner)
                arguments['space_id'] = spaces.json()['spaces'][0]['id']
            if name == 'wiki_pages_get':
                page = await http.post('/api/v1/wiki/pages', headers=owner, json={
                    'slug':'rotation-' + uuid4().hex, 'title':'Rotation', 'body':'Authored text.',
                    'idempotency_key':'rotation-' + uuid4().hex})
                assert page.status_code == 201
                arguments['page_id'] = page.json()['id']

            async def read(access):
                response = await http.post('/mcp',
                    headers={'Accept':'application/json, text/event-stream','Authorization':'Bearer '+access},
                    json={'jsonrpc':'2.0','id':1,'method':'tools/call',
                          'params':{'name':name,'arguments':arguments}})
                assert response.status_code == 200
                return response.json()['result']

            async def rotate(token, **fields):
                response = await http.post('/oauth/token', data={
                    'grant_type':'refresh_token', 'client_id':client['client_id'],
                    'refresh_token':token, 'resource':RESOURCE, **fields})
                assert response.status_code == 200
                return response.json()

            async def during_read(access, refresh, *, narrow=False):
                reached, release = Event(), Event()
                def pause(*args, **kwargs):
                    value = original(*args, **kwargs)
                    reached.set()
                    assert release.wait(15)
                    return value
                with monkeypatch.context() as patch:
                    patch.setattr(target, method, pause)
                    pending = asyncio.create_task(read(access))
                    try:
                        assert await asyncio.to_thread(reached.wait, 10)
                        if narrow:
                            new = await rotate(refresh, scope='c0:read')
                        else:
                            other = await rotate(refresh)
                            new = await rotate(other['refresh_token'])
                    finally:
                        release.set()
                    return await pending, new

            result, latest = await during_read(first.access_token, first.refresh_token)
            # Also cover the same bearer first reaching the server after rotation.
            for value in (result, await read(first.access_token), await read(latest['access_token'])):
                assert not value['isError']
                if name == 'wiki_pages_get':
                    assert value['structuredContent'] == page.json()
            if name == 'compilation_status_get':
                denied, narrowed = await during_read(latest['access_token'], latest['refresh_token'], narrow=True)
                assert denied['isError']
                assert denied['_meta']['c0/error'] == {'code':'invalid_token','status':401}
                assert not (await read(narrowed['access_token']))['isError']
                arguments['space_id'] = str(uuid4())
                foreign = await read(narrowed['access_token'])
                assert foreign['_meta']['c0/error'] == {'code':'permission_denied','status':403}
    asyncio.run(check())


def test_profile_rejects_token_revoked_after_transport_verification(transport,monkeypatch):
    app, child, grants, client, pair, *_ = transport
    verify = grants.verify
    def invalidate(*args, **kwargs):
        value = verify(*args, **kwargs)
        grants.revoke(pair.access_token,client['client_id'],resource=RESOURCE)
        return value
    monkeypatch.setattr(grants,'verify',invalidate)
    async def check():
        async with child.router.lifespan_context(child):
            async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN) as http:
                response = await http.post('/mcp',
                    headers={'Accept':'application/json, text/event-stream','Authorization':'Bearer '+pair.access_token},
                    json={'jsonrpc':'2.0','id':1,'method':'tools/call',
                          'params':{'name':'get_profile','arguments':{}}})
                assert response.status_code == 200
                result = response.json()['result']
                assert result['isError'] and result['_meta']['c0/error']=={'code':'invalid_token','status':401}
                assert result['_meta']['c0/request_id']==response.headers['x-c0-request-id']
                assert pair.access_token not in response.text
    asyncio.run(check())


def test_mcp_wait_deadline_includes_database_slots(transport,monkeypatch,tmp_path):
    from threading import Event
    app, _, grants, _, pair, *_ = transport
    entered, release = Event(), Event()
    monkeypatch.setenv('CZERO_MCP_WAIT_SECONDS', '0.1')
    monkeypatch.setattr(grants.access.database.engine.pool, 'size', lambda: 1)
    registry = app.state.operation_catalog.registry
    original = registry.execute
    def slow(*args, **kwargs):
        entered.set()
        assert release.wait(5)
        return original(*args, **kwargs)
    monkeypatch.setattr(registry, 'execute', slow)
    directory = tmp_path / 'limited-mcp'
    directory.mkdir()
    with monkeypatch.context() as child_patch:
        child_patch.setattr(mcp_metrics, 'METRICS_FILE', directory / 'tool-counts.json')
        child = create_mcp_app(registry, grants, issuer_url=ISSUER)
    async def check():
        async with child.router.lifespan_context(child):
            async with AsyncClient(transport=ASGITransport(app=child),base_url=ORIGIN) as http:
                async def read():
                    return await http.post('/mcp',
                        headers={'Accept':'application/json, text/event-stream','Authorization':'Bearer '+pair.access_token},
                        json={'jsonrpc':'2.0','id':1,'method':'tools/call',
                              'params':{'name':'get_profile','arguments':{}}})
                first = asyncio.create_task(read())
                try:
                    assert await asyncio.to_thread(entered.wait, 2)
                    busy = await asyncio.wait_for(read(), 1)
                    assert busy.status_code == 503 and busy.json() == {'error':'server_busy'}
                    assert busy.headers['retry-after'] == '5'
                finally:
                    release.set()
                    await first
                assert not first.result().json()['result'].get('isError')
                assert not (await read()).json()['result'].get('isError')
    asyncio.run(check())


def test_stale_proof_after_verification_reports_transient_tool_error(transport,monkeypatch):
    from czero_core.renewal import RenewalUnavailable
    app, child, _, _, pair, *_ = transport
    def stale(*args, **kwargs):
        raise RenewalUnavailable()
    registry = app.state.operation_catalog.registry
    current = registry._current
    async def check():
        async with child.router.lifespan_context(child):
            async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN) as http:
                async def call(name):
                    return await http.post('/mcp',
                        headers={'Accept':'application/json, text/event-stream','Authorization':'Bearer '+pair.access_token},
                        json={'jsonrpc':'2.0','id':1,'method':'tools/call',
                              'params':{'name':name,'arguments':{}}})

                for name in ('get_profile', 'spaces_list', 'sources_list', 'wiki_pages_list'):
                    assert not (await call(name)).json()['result']['isError'], name
                    with monkeypatch.context() as patch:
                        def expire_after_authorization(*args, **kwargs):
                            actor = current(*args, **kwargs)
                            # Exercise the real handler and its validation error mapping.
                            patch.setattr(app.state.auth.access, 'checked_actor', stale)
                            return actor
                        patch.setattr(registry, '_current', expire_after_authorization)
                        response = await call(name)
                    result = response.json()['result']
                    assert result['isError'], name
                    meta = result['_meta']
                    assert meta['c0/error'] == {'code':'service_unavailable','status':503}, name
                    assert meta['c0/request_id'] == response.headers['x-c0-request-id']
                    assert 'mcp/www_authenticate' not in meta
                    assert not (await call(name)).json()['result']['isError'], name
                monkeypatch.setattr(app.state.operation_catalog.registry, 'describe', stale)
                response = await http.post('/mcp',
                    headers={'Accept':'application/json, text/event-stream','Authorization':'Bearer '+pair.access_token},
                    json={'jsonrpc':'2.0','id':2,'method':'tools/list'})
                assert response.json()['error']['message'] == 'service_unavailable'
    asyncio.run(check())
