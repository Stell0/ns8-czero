# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Space selectors exercise typed signed HTTP rather than mock Core services."""
import asyncio
import os
from uuid import UUID, uuid4

from httpx import ASGITransport, AsyncClient
import pytest
from sqlalchemy import text
from test_auth_http import application, ORIGIN
from test_knowledge_http import knowledge_http
from test_mcp_http import transport
from test_sources_http import source_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.fixture
def space_http(application):
    created, types = [], []
    yield application, created, types
    dispose_spaces(application[4],created,types)


def dispose_spaces(db, created, types=()):
    with db.engine.begin() as c:
        for identifier in created:
            for table in ('c0_content_tombstones','c0_original_cleanup','c0_annotation_targets','c0_evidence_links','c0_entity_links','c0_relations','c0_claims','c0_knowledge_receipts',
                          'c0_knowledge_events','c0_entity_aliases','c0_entities','c0_wiki_revisions','c0_wiki_pages',
                          'c0_chunks','c0_documents','c0_source_versions','c0_sources','c0_jobs','c0_object_relations',
                          'c0_object_keys','c0_objects','c0_object_events','c0_space_grants'):
                c.execute(text('DELETE FROM '+table+' WHERE space_id=:space'),{'space':UUID(identifier)})
            c.execute(text('DELETE FROM c0_spaces WHERE id=:id'),{'id':UUID(identifier)})
        for name in types:c.execute(text('DELETE FROM c0_object_types WHERE name=:name'),{'name':name})


async def create_space(client, fixture):
    response = await client.post('/api/v1/spaces',json={'name':'Investigation '+uuid4().hex,'idempotency_key':uuid4().hex})
    assert response.status_code == 201
    result = response.json(); fixture[1].append(result['id'])
    return result


def test_absent_grant_clear_http_keeps_revision_zero(space_http):
    async def check():
        app, owner, member, *_ = space_http[0]
        app.state.auth.access.admit_readers = True
        app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(member))
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner}) as client:
            private = await create_space(client, space_http)
            account = next(a for a in (await client.get('/api/v1/access/accounts')).json()['accounts']
                           if a['username'] == 'member')
            path = '/api/v1/spaces/' + private['id'] + '/grants/' + account['id']
            request = {'role': None, 'expected_revision': 0, 'idempotency_key': uuid4().hex}
            first = await client.put(path, json=request)
            assert first.status_code == 200 and first.json()['revision'] == 0
            assert (await client.put(path, json=request)).json() == first.json()
            assert (await client.get('/api/v1/spaces/' + private['id'] + '/grants')).json() == {'grants': []}
            created = await client.put(path, json={'role': 'reader', 'expected_revision': 0,
                                                  'idempotency_key': uuid4().hex})
            assert created.status_code == 200 and created.json()['revision'] == 1
            stale = await client.put(path, json={'role': None, 'expected_revision': 0,
                                                'idempotency_key': uuid4().hex})
            assert stale.status_code == 409 and stale.json() == {'detail': 'space_conflict'}
    asyncio.run(check())


def test_grant_account_filter_is_bounded_and_keeps_tombstones(space_http):
    async def check():
        app, owner, member, *_ = space_http[0]
        app.state.auth.access.admit_readers = True
        app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(member))
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner}) as client:
            private = await create_space(client, space_http)
            path = '/api/v1/spaces/' + private['id'] + '/grants'
            selected_path = path + '/selected'
            account = next(a for a in (await client.get('/api/v1/access/accounts')).json()['accounts']
                           if a['username'] == 'member')
            target = account['id']
            granted = await client.put(path + '/' + target, json={
                'role': 'reader', 'expected_revision': 0, 'idempotency_key': uuid4().hex})
            assert granted.status_code == 200
            revoked = await client.put(path + '/' + target, json={
                'role': None, 'expected_revision': 1, 'idempotency_key': uuid4().hex})
            assert revoked.status_code == 200 and revoked.json()['revision'] == 2
            assert (await client.get(path)).json() == {'grants': [revoked.json()]}
            selected = await client.get(selected_path, params=[('account_ids', target),
                                                               ('account_ids', str(uuid4()))])
            assert selected.status_code == 200 and selected.json() == {'grants': [revoked.json()]}
            assert (await client.get(selected_path, params={'account_ids': str(uuid4())})).json() == {'grants': []}
            assert (await client.get(selected_path)).status_code == 422
            for ids in ([('account_ids', '')], [('account_ids', 'invalid')],
                        [('account_ids', target)] * 101):
                assert (await client.get(selected_path, params=ids)).status_code == 422
            assert (await client.get('/api/v1/spaces/' + str(uuid4()) + '/grants/selected',
                                     params={'account_ids': target})).status_code == 403
            client.headers['Authorization'] = 'Bearer ' + member
            assert (await client.get(selected_path, params={'account_ids': target})).status_code == 403
    asyncio.run(check())


def test_selected_grants_and_account_pages_require_admin_oauth_scope(space_http, transport):
    async def check():
        app, _, _, _, _, issue, owner_token, _ = transport
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner_token}) as client:
            private = await create_space(client, space_http)
            owner_id = (await client.get('/api/v1/me')).json()['id']
        identity = app.state.auth.oidc.verify_access_token(owner_token)
        read_only = issue(identity, {'c0:read'})
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + read_only.access_token}) as client:
            assert (await client.get('/api/v1/access/accounts?page_size=10')).status_code == 403
            path = '/api/v1/spaces/' + private['id'] + '/grants/selected'
            assert (await client.get(path, params={'account_ids': owner_id})).status_code == 403
    asyncio.run(check())


def test_legacy_core_keeps_existing_directory_and_grants_available(space_http, monkeypatch):
    async def check():
        app, owner, member, *_ = space_http[0]
        access = app.state.auth.access
        access.admit_readers = True
        account = access.resolve(app.state.auth.oidc.verify_access_token(member))
        monkeypatch.delattr(type(access), 'page_accounts', raising=False)
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner}) as client:
            private = await create_space(client, space_http)
            path = '/api/v1/spaces/' + private['id'] + '/grants'
            target = str(account.user_id)
            legacy = await client.get('/api/v1/access/accounts?limit=1000')
            assert legacy.status_code == 200 and set(legacy.json()) == {'accounts'}
            assert any(row['id'] == target for row in legacy.json()['accounts'])
            grant = await client.put(path + '/' + target, json={
                'role': 'reader', 'expected_revision': 0, 'idempotency_key': uuid4().hex})
            assert grant.status_code == 200
            assert (await client.get(path)).json() == {'grants': [grant.json()]}
            new_paths = ('/api/v1/access/accounts?page_size=10',
                         path + '/selected?account_ids=' + target)
            for new_path in new_paths:
                unsupported = await client.get(new_path)
                assert unsupported.status_code == 501
                assert unsupported.json() == {'detail': 'space_directory_core_upgrade_required'}
            client.headers['Authorization'] = 'Bearer ' + member
            for new_path in new_paths:
                assert (await client.get(new_path)).status_code == 403
    asyncio.run(check())


def test_spaces_expose_personal_policy_without_enabling_writes(space_http):
    async def check():
        app, owner, _, _, database, _ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner}) as client:
            ordinary = await create_space(client, space_http)
            assert ordinary['personal'] is False
            personal = await create_space(client, space_http)
            with database.engine.begin() as connection:
                connection.execute(text('UPDATE c0_spaces SET personal=true WHERE id=:id'),
                                   {'id': UUID(personal['id'])})
            catalogue = (await client.get('/api/v1/spaces')).json()['spaces']
            assert next(row for row in catalogue if row['id'] == personal['id'])['personal'] is True
            path = '/api/v1/spaces/' + personal['id']
            fetched = await client.get(path)
            assert fetched.status_code == 200 and fetched.json()['personal'] is True
            audience = await client.put(path + '/access', json={
                'readable_by_all': True, 'expected_revision': personal['revision'],
                'idempotency_key': uuid4().hex})
            assert audience.status_code == 422
            target = (await client.get('/api/v1/me')).json()['id']
            grant = await client.put(path + '/grants/' + target, json={
                'role': 'reader', 'expected_revision': 0, 'idempotency_key': uuid4().hex})
            assert grant.status_code == 422
    asyncio.run(check())


def test_catalogue_page_is_bound_to_bootstrap_browser_session(space_http, monkeypatch):
    from urllib.parse import parse_qs, urlsplit

    async def sign_in(client):
        started = await client.get('/auth/login')
        state = parse_qs(urlsplit(started.headers['location']).query)['state'][0]
        signed = await client.get('/auth/callback', params={'state':state, 'code':'owner-code'})
        assert signed.status_code == 302
        return (await client.get('/api/v1/me')).json()['csrf_token']

    async def check():
        app, owner, *_ = space_http[0]
        schema = app.state.operation_catalog.registry.definition('spaces_list')['input_schema']
        assert set(schema['properties']) == {'limit', 'offset'}
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as first, \
                   AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as second:
            a, b = await sign_in(first), await sign_in(second)
            assert a != b
            service = app.state.spaces
            called = 0
            original = service.list
            def counted(*args, **kwargs):
                nonlocal called
                called += 1
                return original(*args, **kwargs)
            monkeypatch.setattr(service, 'list', counted)
            path = '/api/v1/spaces?limit=100&offset=0'
            assert (await first.get(path, headers={'X-C0-Session-Match':a})).status_code == 200
            before = called
            changed = await second.get(path, headers={'X-C0-Session-Match':a})
            assert changed.status_code == 409 and changed.json() == {'detail':'session_changed'}
            assert called == before
            for value in ('', 'x'*129):
                invalid = await second.get(path, headers={'X-C0-Session-Match':value})
                assert invalid.status_code == 409 and called == before
            assert (await second.get(path, headers=[('X-C0-Session-Match',b),
                ('X-C0-Session-Match',b)])).status_code == 409
            assert called == before
            assert (await second.get(path, headers={'X-C0-Session-Match':b})).status_code == 200
            assert (await second.get(path)).status_code == 200
            assert (await second.get(path, headers={'Authorization':'Bearer '+owner})).status_code == 200
            assert (await second.get(path, headers={'Authorization':'Bearer '+owner,
                'X-C0-Session-Match':b})).status_code == 409
    asyncio.run(check())


def test_selected_space_detail_is_bound_to_browser_session(space_http, monkeypatch):
    from urllib.parse import parse_qs, urlsplit

    async def sign_in(client):
        started = await client.get('/auth/login')
        state = parse_qs(urlsplit(started.headers['location']).query)['state'][0]
        signed = await client.get('/auth/callback', params={'state':state, 'code':'owner-code'})
        assert signed.status_code == 302
        return (await client.get('/api/v1/me')).json()['csrf_token']

    async def check():
        app, owner, *_ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as first, \
                   AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as second:
            a, b = await sign_in(first), await sign_in(second)
            assert a != b
            selected = (await first.get('/api/v1/spaces')).json()['spaces'][0]
            path = '/api/v1/spaces/' + selected['id']
            service = app.state.spaces
            called = 0
            original = service.get
            def counted(*args, **kwargs):
                nonlocal called
                called += 1
                return original(*args, **kwargs)
            monkeypatch.setattr(service, 'get', counted)
            assert (await first.get(path, headers={'X-C0-Session-Match':a})).status_code == 200
            before = called
            changed = await second.get(path, headers={'X-C0-Session-Match':a})
            assert changed.status_code == 409 and changed.json() == {'detail':'session_changed'}
            assert called == before
            assert (await second.get(path, headers={'X-C0-Session-Match':b})).status_code == 200
            assert (await second.get(path)).status_code == 200
            assert (await second.get(path, headers={'Authorization':'Bearer '+owner})).status_code == 200
    asyncio.run(check())


def test_default_read_exposes_content_and_tightening_retires_oauth(space_http, knowledge_http, transport):
    async def check():
        app, _, _, _, _, issue, owner, member = transport
        access = app.state.auth.access
        access.admit_readers = True
        identity = app.state.auth.oidc.verify_access_token(member)
        assert access.resolve(identity).role.value == 'reader'
        pair = issue(identity, {'c0:read'})
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner}) as admin, AsyncClient(
                transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization':'Bearer '+pair.access_token}) as reader:
            response = await admin.post('/api/v1/spaces', json={
                'name':'Open documentation '+uuid4().hex, 'readable_by_all':True,
                'idempotency_key':uuid4().hex})
            assert response.status_code == 201
            space = response.json(); space_http[1].append(space['id'])
            selected = {'space_id':space['id']}
            page = (await admin.post('/api/v1/wiki/pages/upsert', params=selected, json={
                'slug':'default-read', 'title':'Documentation', 'body':'Available after sign-in.',
                'idempotency_key':uuid4().hex})).json()
            path = '/api/v1/wiki/pages/'+page['id']
            content = await reader.get(path, params=selected)
            assert content.status_code == 200, content.json()
            assert content.json()['content']['body'] == page['content']['body']
            assert (await reader.get(path)).status_code == 404
            assert (await reader.get('/api/v1/spaces/'+space['id']+'/grants')).status_code == 403
            denied = await reader.post('/api/v1/wiki/pages/upsert', params=selected,
                headers={'Authorization':'Bearer '+member}, json={
                    'slug':'denied', 'title':'Denied', 'body':'Denied', 'idempotency_key':uuid4().hex})
            assert denied.status_code == 403
            policy = '/api/v1/spaces/'+space['id']+'/access'
            restricted = await admin.put(policy, json={'readable_by_all':False,
                'expected_revision':space['revision'], 'idempotency_key':uuid4().hex})
            assert restricted.status_code == 200
            assert (await reader.get(path, params=selected)).status_code == 401
            fresh = issue(identity, {'c0:read'})
            headers = {'Authorization':'Bearer '+fresh.access_token}
            assert (await reader.get(path, params=selected, headers=headers)).status_code == 403
            reopened = await admin.put(policy, json={'readable_by_all':True,
                'expected_revision':restricted.json()['revision'], 'idempotency_key':uuid4().hex})
            assert reopened.status_code == 200
            assert (await reader.get(path, params=selected)).status_code == 401
            assert (await reader.get(path, params=selected, headers=headers)).json()['content']['body'] == page['content']['body']
    asyncio.run(check())


@pytest.mark.parametrize('mode', ['auto', 'legacy'])
def test_stale_space_audience_revision_is_a_conflict(space_http, transport, mode):
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client

    async def check():
        app, child, _, _, owner_pair, issue, owner, member = transport
        access = app.state.auth.access
        access.admit_readers = True
        identity = app.state.auth.oidc.verify_access_token(member)
        access.resolve(identity)
        reader_pair = issue(identity, {'c0:read'})
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner}) as rest:
            space = await create_space(rest, space_http)
            path = '/api/v1/spaces/'+space['id']
            changed = await rest.put(path+'/access', json={'readable_by_all':True,
                'expected_revision':space['revision'], 'idempotency_key':uuid4().hex})
            assert changed.status_code == 200
            stale = {'readable_by_all':False, 'expected_revision':space['revision'],
                'idempotency_key':uuid4().hex}
            response = await rest.put(path+'/access', json=stale)
            assert response.status_code == 409 and response.json() == {'detail':'space_conflict'}
            async with child.router.lifespan_context(child):
                for pair, code, status in ((owner_pair, 'space_conflict', 409),
                                          (reader_pair, 'permission_denied', 403)):
                    async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),
                            base_url=ORIGIN, headers={'Authorization':'Bearer '+pair.access_token}) as http:
                        async with Client(streamable_http_client(ORIGIN+'/mcp', http_client=http), mode=mode) as sdk:
                            result = await sdk.call_tool('space_access_set', {'space_id':space['id'], 'data':stale})
                            assert result.is_error
                            assert result.meta['c0/error'] == {'code':code, 'status':status}
            result = (await rest.get(path)).json()
            assert result.pop('automation') == dict(legacy=False,wiki=False,research=False,report=False)
            assert result == changed.json()

    asyncio.run(check())


def test_signed_space_discovery_wiki_names_replay_and_fail_closed_selectors(space_http, knowledge_http):
    async def check():
        app, owner, member, *_ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+owner}) as client:
            private = await create_space(client,space_http)
            second = await create_space(client,space_http)
            shared = next(s for s in (await client.get('/api/v1/spaces')).json()['spaces'] if s['shared'])
            assert private['role'] == 'admin' and shared['id'] != private['id']
            values = {'slug':'same-slug','title':'Private','body':'Private text','idempotency_key':'same-key'}
            a = await client.post('/api/v1/wiki/pages/upsert',params={'space_id':private['id']},json=values)
            b = await client.post('/api/v1/wiki/pages/upsert',params={'space_id':second['id']},json={**values,'body':'Other text'})
            assert a.status_code == b.status_code == 200 and a.json()['id'] != b.json()['id']
            assert (await client.get('/api/v1/wiki/pages/resolve',params={'slug':'same-slug'})).status_code == 404
            assert (await client.get('/api/v1/wiki/pages/resolve',params={'slug':'same-slug','space_id':private['id']})).json() == a.json()
            assert (await client.get('/api/v1/wiki/pages/'+a.json()['id'])).status_code == 404
            for selector, status in (('not-a-uuid',422),(str(uuid4()),403)):
                response = await client.get('/api/v1/wiki/pages',params={'space_id':selector})
                assert response.status_code == status
            assert (await client.get('/api/v1/knowledge/search',params={'query':'Private','space_id':private['id']})).json()['hits'][0]['resource_id'] == a.json()['id']
            assert (await client.get('/api/v1/knowledge/search',params={'query':'Private'})).json()['hits'] == []
            assert (await client.get('/api/v1/me',params={'space_id':private['id']})).json()['role'] == 'admin'
            for path in ('wiki/pages','knowledge/search?query=Private','me'):
                separator = '&' if '?' in path else '?'
                duplicate = await client.get('/api/v1/'+path+separator+'space_id='+private['id']+'&space_id='+private['id'])
                assert duplicate.status_code == 422 and duplicate.json() == {'detail':'invalid_space_request'}
                assert duplicate.headers['cache-control'] == 'no-store'
    asyncio.run(check())


def test_grants_revision_replay_current_role_cap_and_cookie_csrf(space_http, knowledge_http):
    from urllib.parse import parse_qs, urlsplit
    async def check():
        app, owner, member, *_ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+owner}) as client:
            private = await create_space(client,space_http)
            path = '/api/v1/spaces/'+private['id']
            page = (await client.post('/api/v1/wiki/pages/upsert',params={'space_id':private['id']},json={'slug':'grant-page','title':'Private','body':'Retained','idempotency_key':'page'})).json()
            client.headers['Authorization'] = 'Bearer '+member
            assert (await client.get('/api/v1/me')).status_code == 403
            client.headers['Authorization'] = 'Bearer '+owner
            account = next(a for a in (await client.get('/api/v1/access/accounts')).json()['accounts'] if a['username']=='member')
            assert (await client.put('/api/v1/access/accounts/'+account['id'],json={'role':'editor'})).status_code == 204
            grant_path = path+'/grants/'+account['id']
            client.headers['Authorization'] = 'Bearer '+member
            assert (await client.get(path)).status_code == 403
            assert all(s['id'] != private['id'] for s in (await client.get('/api/v1/spaces')).json()['spaces'])
            client.headers['Authorization'] = 'Bearer '+owner
            grant = {'role':'reader','expected_revision':0,'idempotency_key':'initial-grant'}
            first = await client.put(grant_path,json=grant)
            assert first.status_code == 200 and first.json()['revision'] == 1
            assert (await client.put(grant_path,json={**grant,'idempotency_key':'stale'})).status_code == 409
            client.headers['Authorization'] = 'Bearer '+member
            me = (await client.get('/api/v1/me',params={'space_id':private['id']})).json()
            assert me['role']=='reader' and me['application_role']=='editor'
            assert (await client.get('/api/v1/wiki/pages/'+page['id'],params={'space_id':private['id']})).status_code == 200
            assert (await client.post('/api/v1/wiki/pages/upsert',params={'space_id':private['id']},json={'slug':'denied','title':'Denied','body':'Denied','idempotency_key':'denied'})).status_code == 403
            assert (await client.get(path+'/grants')).status_code == 403
            client.headers['Authorization'] = 'Bearer '+owner
            assert (await client.put(grant_path,json={'role':None,'expected_revision':1,'idempotency_key':'revoke'})).json()['revision']==2
            assert (await client.put(grant_path,json=grant)).json() == first.json()
            client.headers['Authorization'] = 'Bearer '+member
            assert (await client.get('/api/v1/me',params={'space_id':private['id']})).status_code == 403
            client.headers['Authorization'] = 'Bearer '+owner
            assert (await client.put(grant_path,json={'role':'editor','expected_revision':2,'idempotency_key':'regrant'})).json()['revision']==3
            assert (await client.put('/api/v1/access/accounts/'+account['id'],json={'role':'reader'})).status_code == 204
            client.headers['Authorization'] = 'Bearer '+member
            assert (await client.get('/api/v1/me',params={'space_id':private['id']})).json()['role']=='reader'
            client.headers.pop('Authorization')
            login=await client.get('/auth/login'); state=parse_qs(urlsplit(login.headers['location']).query)['state'][0]
            assert (await client.get('/auth/callback',params={'code':'owner-code','state':state})).status_code==302
            csrf=(await client.get('/api/v1/me')).json()['csrf_token']
            request={'name':'Cookie space '+uuid4().hex,'idempotency_key':'cookie-space'}
            for headers in ({},{'Origin':ORIGIN},{'X-C0-CSRF':csrf},{'Origin':'https://elsewhere.example.test','X-C0-CSRF':csrf}):
                assert (await client.post('/api/v1/spaces',json=request,headers=headers)).status_code == 403
            response=await client.post('/api/v1/spaces',json=request,headers={'Origin':ORIGIN,'X-C0-CSRF':csrf})
            assert response.status_code == 201;space_http[1].append(response.json()['id'])
    asyncio.run(check())


@pytest.mark.parametrize('mode', ['auto', 'legacy'])
@pytest.mark.parametrize('qualified', [False, True], ids=['shared-default', 'private-qualified'])
def test_sdk_resource_read_distinguishes_authorized_retirement(space_http, source_http, transport, mode, qualified):
    import json
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    from mcp.shared.exceptions import MCPError
    from mcp_types.version import MODERN_PROTOCOL_VERSIONS
    from czero_core.worker import Worker
    from test_mcp_http import RESOURCE

    async def check():
        app, child, _, _, _, issue, owner_token, member_token = transport
        access = app.state.auth.access
        access.admit_readers = True
        reader = app.state.auth.oidc.verify_access_token(member_token)
        account = access.resolve(reader)
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner_token}) as rest:
            private = await create_space(rest, space_http)
            shared = next(s['id'] for s in (await rest.get('/api/v1/spaces')).json()['spaces'] if s['shared'])

            async def publish(body, **revision):
                response = await rest.post('/api/v1/sources/ingest-text',
                    params={'space_id': private['id']} if qualified else {}, json={
                    'title': 'Resource retirement', 'body': body, 'idempotency_key': uuid4().hex, **revision})
                assert response.status_code == 202
                version = response.json()
                if not revision:
                    source_http[1].append(version['source_id'])
                Worker(source_http[0][4], app.state.jobs.registry).tick()
                return version

            old = await publish('First edition.')
            current = await publish('Second edition.', source_id=old['source_id'], expected_revision=1)

        prefix = f"c0://spaces/{private['id']}/source-versions/" if qualified else 'c0://source-versions/'
        wrong_space = shared if qualified else private['id']

        async def generic_error(client, uri):
            with pytest.raises(MCPError, match='^invalid_resource_request$') as error:
                await client.read_resource(uri)
            assert error.value.data is None

        async def correlate(response):
            if response.request.method == 'POST':
                request = json.loads(response.request.content)
                if request.get('method') == 'resources/read':
                    reply = json.loads(await response.aread())
                    assert reply['id'] == request['id']

        owner = app.state.auth.oidc.verify_access_token(owner_token)
        write_only = issue(owner, {'c0:write'})
        async with child.router.lifespan_context(child), httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + write_only.access_token},
                event_hooks={'response': [correlate]}) as http:
            async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as denied:
                await generic_error(denied, prefix + old['id'])

            if qualified:
                http.headers['Authorization'] = 'Bearer ' + issue(reader, {'c0:read'}).access_token
                async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as nonmember:
                    await generic_error(nonmember, prefix + old['id'])
            grant = await http.put(f"/api/v1/spaces/{private['id']}/grants/{account.user_id}",
                headers={'Authorization': 'Bearer ' + owner_token},
                json={'role': 'reader', 'expected_revision': 0, 'idempotency_key': uuid4().hex})
            assert grant.is_success
            http.headers['Authorization'] = 'Bearer ' + issue(reader, {'c0:read'}).access_token
            async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                assert (client.protocol_version in MODERN_PROTOCOL_VERSIONS) == (mode == 'auto')
                document = await client.read_resource(prefix + current['id'])
                assert json.loads(document.contents[0].text)['body'] == 'Second edition.'
                await generic_error(client, prefix + str(uuid4()))
                await generic_error(client, f"c0://spaces/{wrong_space}/source-versions/{old['id']}")

                arguments = {'version_id': old['id']}
                if qualified:
                    arguments['space_id'] = private['id']
                tool = await client.call_tool('documents_get', arguments)
                assert tool.is_error and tool.content[0].text == 'content_superseded'
                assert tool.meta['c0/error'] == {'code': 'content_superseded', 'status': 410}
                with pytest.raises(MCPError) as expired:
                    await client.read_resource(prefix + old['id'])
                assert expired.value.error.model_dump(exclude_none=True) == {
                    'code': -32002, 'message': 'content_superseded', 'data': {'status': 410}}

    asyncio.run(check())


@pytest.mark.parametrize('mode',['auto','legacy'])
def test_current_and_legacy_sdk_spaces_evidence_resources_and_denial_order(space_http, knowledge_http, transport, mode):
    import json
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    from mcp.shared.exceptions import MCPError
    from czero_core.identity import PermissionDenied, Role
    from czero_core.worker import Worker
    from test_mcp_http import RESOURCE
    async def check():
        app, child, _, _, owner_pair, issue, owner_token, member_token = transport
        access = app.state.auth.access
        owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
        member_identity = app.state.auth.oidc.verify_access_token(member_token)
        with pytest.raises(PermissionDenied):access.resolve(member_identity)
        account=next(a for a in access.list_accounts(owner) if a['username']=='member')
        access.set_role(owner,account['id'],Role.EDITOR)
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+owner_token}) as rest:
            private = await create_space(rest,space_http); identifier=private['id']
            await rest.put('/api/v1/spaces/'+identifier+'/grants/'+str(account['id']),json={'role':'reader','expected_revision':0,'idempotency_key':'reader-grant'})
            member_pair=issue(member_identity,{'c0:read'})
            async with child.router.lifespan_context(child):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+owner_pair.access_token}) as owner_http, httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+member_pair.access_token}) as member_http:
                    async with Client(streamable_http_client(RESOURCE,http_client=owner_http),mode=mode) as admin, Client(streamable_http_client(RESOURCE,http_client=member_http),mode=mode) as reader:
                        import importlib.util
                        from pathlib import Path
                        spec=importlib.util.spec_from_file_location('native_protected_sdk',Path(__file__).parents[1]/'mcp_tls_probe.py')
                        probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
                        before_spaces={s['id'] for s in (await owner_http.get('/api/v1/spaces')).json()['spaces']}
                        before_types={t['name'] for t in (await owner_http.get('/api/v1/object-types')).json()['types']}
                        async def wake_worker(request):
                            poll=request.method=='GET' and request.url.path.endswith('/versions')
                            if request.method=='POST' and request.url.path.endswith('/mcp'):
                                message=json.loads(request.content)
                                poll=message.get('method')=='tools/call' and message.get('params',{}).get('name')=='source_versions_list'
                            if poll:
                                Worker(knowledge_http[4],app.state.jobs.registry).tick()
                        owner_http.event_hooks['request'].append(wake_worker)
                        try:
                            state=await probe.protected_spaces(admin,owner_http)
                            assert (await probe.protected_spaces(admin,owner_http,state))==state
                        finally:
                            owner_http.event_hooks['request'].remove(wake_worker)
                            after_spaces={s['id'] for s in (await owner_http.get('/api/v1/spaces')).json()['spaces']}
                            after_types={t['name'] for t in (await owner_http.get('/api/v1/object-types')).json()['types']}
                            space_http[1].extend(after_spaces-before_spaces)
                            space_http[2].extend(after_types-before_types)
                        listed=await admin.call_tool('spaces_list',{})
                        assert not listed.is_error and identifier in {s['id'] for s in listed.structured_content['spaces']}
                        page_values={'data':{'slug':'sdk-private','title':'Private procedure','body':'Private content','idempotency_key':'same-key'},'space_id':identifier}
                        page_result=await admin.call_tool('wiki_pages_upsert',page_values)
                        assert not page_result.is_error;page=page_result.structured_content
                        denied=await reader.call_tool('wiki_pages_upsert',{**page_values,'data':{**page_values['data'],'slug':'denied'}})
                        assert denied.is_error and denied.content[0].text=='permission_denied'
                        assert 'mcp/www_authenticate' not in (denied.meta or {})
                        narrow_owner=issue(app.state.auth.oidc.verify_access_token(owner_token),{'c0:read'})
                        # A role-eligible Admin lacking write scope gets a real
                        # challenge for an accessible space, rather than denial.
                        member_http.headers['Authorization']='Bearer '+narrow_owner.access_token
                    async with Client(streamable_http_client(RESOURCE,http_client=member_http),mode=mode) as narrow:
                        challenged=await narrow.call_tool('wiki_pages_upsert',page_values)
                        assert challenged.is_error and challenged.content[0].text=='insufficient_scope'
                        assert 'scope="c0:write"' in challenged.meta['mcp/www_authenticate'][0]
                    async with Client(streamable_http_client(RESOURCE,http_client=owner_http),mode=mode) as admin:
                        qualified='c0://spaces/'+identifier+'/wiki/pages/'+page['id']
                        assert json.loads((await admin.read_resource(qualified)).contents[0].text)==page
                        with pytest.raises(MCPError,match='invalid_resource_request'):await admin.read_resource('c0://wiki/pages/'+page['id'])
                        templates=[str(t.uri_template) for t in (await admin.list_resource_templates()).resource_templates]
                        assert 'c0://spaces/{space_id}/wiki/pages/{page_id}' in templates
                        request={'space_id':identifier,'data':{'title':'HTTP Wiki evidence '+uuid4().hex,'body':'Immutable private SDK evidence','idempotency_key':'sdk-text'}}
                        submitted=await admin.call_tool('sources_ingest_text',request)
                        assert not submitted.is_error;version=submitted.structured_content
                        Worker(space_http[0][4],app.state.jobs.registry).tick()
                        document=(await admin.call_tool('documents_get',{'version_id':version['id'],'space_id':identifier})).structured_content
                        chunk=(await admin.call_tool('document_chunks_list',{'document_id':document['id'],'space_id':identifier})).structured_content['chunks'][0]
                        citation=(await admin.call_tool('citations_get',{'chunk_id':chunk['id'],'space_id':identifier})).structured_content
                        assert citation['body']=='Immutable private SDK evidence'
                        result=await admin.call_tool('citations_get',{'chunk_id':chunk['id']})
                        assert result.is_error
                        replay=await admin.call_tool('sources_ingest_text',request)
                        assert replay.structured_content==version and replay.structured_content['state']=='queued'
                        assert json.loads((await admin.read_resource('c0://spaces/'+identifier+'/source-versions/'+version['id'])).contents[0].text)==document
                        grant_path='/api/v1/spaces/'+identifier+'/grants/'+str(account['id'])
                        assert (await rest.put(grant_path,json={'role':None,'expected_revision':1,'idempotency_key':'revoke'})).status_code==200
                        assert (await rest.put(grant_path,json={'role':'reader','expected_revision':2,'idempotency_key':'regrant'})).status_code==200
                        stale=await rest.get('/api/v1/wiki/pages/'+page['id'],params={'space_id':identifier},headers={'Authorization':'Bearer '+member_pair.access_token})
                        assert stale.status_code==401
                        conflict=await admin.call_tool('spaces_create',{'data':{'name':private['name'],'idempotency_key':'different'}})
                        assert conflict.is_error and conflict.content[0].text=='space_conflict' and conflict.meta['c0/error']['status']==409
    asyncio.run(check())


def test_typed_content_selectors_cover_originals_history_graph_objects_and_feeds(space_http, knowledge_http):
    from czero_core.worker import Worker
    async def check():
        app, owner, *_ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,headers={'Authorization':'Bearer '+owner}) as client:
            private=await create_space(client,space_http); selected={'space_id':private['id']}
            other=await create_space(client,space_http)
            schema={'type':'object','properties':{'name':{'type':'string','maxLength':64},'space_id':{'type':'string','maxLength':64}},'required':['name']}
            type_name='space-http-'+uuid4().hex;space_http[2].append(type_name)
            assert (await client.post('/api/v1/object-types',json={'name':type_name,'label':'Shared schema','schema':schema,'unique_fields':['name']})).status_code==201
            assert (await client.get('/api/v1/object-types/'+type_name)).status_code==200
            record=(await client.post('/api/v1/objects',params=selected,json={'type_name':type_name,'data':{'name':'Private','space_id':'user payload'}})).json()
            assert record['data']['space_id']=='user payload'
            duplicate=await client.post('/api/v1/objects',params={'space_id':other['id']},json={'type_name':type_name,'data':{'name':'Private'}})
            assert duplicate.status_code==201 and duplicate.json()['id']!=record['id']
            page=(await client.post('/api/v1/wiki/pages/upsert',params=selected,json={'slug':'negative-paths','title':'Private article','body':'Retained private article','idempotency_key':'page'})).json()
            entity=(await client.post('/api/v1/entities',params=selected,json={'kind':'investigation','label':'Private root','idempotency_key':'entity'})).json()
            other_entity=(await client.post('/api/v1/entities',params=selected,json={'kind':'investigation','label':'Private leaf','idempotency_key':'other-entity'})).json()
            relation=await client.post('/api/v1/knowledge/relations',params=selected,json={'source_id':entity['id'],'target_id':other_entity['id'],'kind':'related','idempotency_key':'relation'})
            assert relation.status_code==201
            fields={'title':'HTTP Wiki evidence '+uuid4().hex,'media_type':'text/plain','retain_original':'true'}
            upload=await client.post('/api/v1/sources/upload',params=selected,data=fields,files={'file':('proof.txt',b'Private HTTP evidence')})
            assert upload.status_code==202;version=upload.json()
            Worker(space_http[0][4],app.state.jobs.registry).tick()
            document=(await client.get('/api/v1/source-versions/'+version['id']+'/document',params=selected)).json()
            chunk=(await client.get('/api/v1/documents/'+document['id']+'/chunks',params=selected)).json()['chunks'][0]
            claim=await client.post('/api/v1/claims',params=selected,json={'entity_id':entity['id'],'page_id':page['id'],'predicate':'observed','value':{'unknown':True},'evidence_chunk_ids':[chunk['id']],'idempotency_key':'claim'})
            assert claim.status_code==201;claim=claim.json()
            for kind,identifier in (('object',record['id']),('page',page['id']),('source',version['source_id']),('document',document['id']),('chunk',chunk['id'])):
                response=await client.post('/api/v1/entities/'+entity['id']+'/references',params=selected,json={'target_kind':kind,'target_id':identifier,'idempotency_key':'link-'+kind})
                assert response.status_code==201
                assert (await client.get('/api/v1/references/'+kind+'/'+identifier,params={**selected,'type_name':type_name if kind=='object' else kind})).status_code==200
                assert (await client.get('/api/v1/references/'+kind+'/'+identifier,params={'type_name':type_name if kind=='object' else kind})).status_code==404
            paths=[
                '/api/v1/wiki/pages/'+page['id'], '/api/v1/wiki/pages/'+page['id']+'/revisions',
                '/api/v1/wiki/pages/'+page['id']+'/export', '/api/v1/entities/'+entity['id'],
                '/api/v1/entities/'+entity['id']+'/relations','/api/v1/entities/'+entity['id']+'/references',
                '/api/v1/knowledge/graph/'+entity['id'],'/api/v1/claims/'+claim['id'],
                '/api/v1/objects/'+record['id'],'/api/v1/objects/'+record['id']+'/relations',
                '/api/v1/sources/'+version['source_id'],'/api/v1/sources/'+version['source_id']+'/versions',
                '/api/v1/source-versions/'+version['id']+'/document','/api/v1/source-versions/'+version['id']+'/original',
                '/api/v1/chunks/'+chunk['id']+'/citation']
            for path in paths:
                assert (await client.get(path,params=selected)).status_code==200,path
                assert (await client.get(path)).status_code==404,path
                assert (await client.get(path,params={'space_id':other['id']})).status_code==404,path
            assert (await client.get('/api/v1/documents/'+document['id']+'/chunks')).json()['chunks']==[]
            assert (await client.get('/api/v1/entities/resolve',params={'alias':'Private root'})).status_code==404
            assert (await client.get('/api/v1/entities/resolve',params={**selected,'alias':'Private root'})).json()['id']==entity['id']
            assert (await client.get('/api/v1/objects',params={'type_name':type_name})).json()['objects']==[]
            assert (await client.get('/api/v1/sources/search',params={'query':'Private'})).json()['citations']==[]
            assert (await client.get('/api/v1/claims')).json()['claims']==[]
            assert (await client.get('/api/v1/object-events')).json()['events']==[]
            assert (await client.get('/api/v1/knowledge/changes')).json()['changes']==[]
    asyncio.run(check())


def test_exact_native_protected_seed_and_recovery_contract_over_signed_http(space_http, knowledge_http, monkeypatch):
    import importlib.util
    from pathlib import Path
    from fastapi.testclient import TestClient
    from czero_core.worker import Worker
    test_dir = Path(__file__).resolve().parents[1]
    with monkeypatch.context() as imports:
        imports.syspath_prepend(str(test_dir))
        spec = importlib.util.spec_from_file_location('native_spaces_probe', test_dir / 'oidc_probe.py')
        probe = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(probe)
    app,owner,member,*_=space_http[0]
    with TestClient(app,base_url=ORIGIN,headers={'Authorization':'Bearer '+owner}) as client:
        class Browser:
            def api(self,path,data=None,method=None,csrf=None):
                if '/versions' in path: Worker(space_http[0][4],app.state.jobs.registry).tick()
                response=client.request(method or 'GET',path,json=data)
                if path=='/api/v1/spaces' and method=='POST' and response.status_code==201:
                    space_http[1].append(response.json()['id'])
                return response.status_code,response.content,str(response.url)
            def upload(self,profile,content,*,filename,title,media_type,retain_original,space_id):
                response=client.post('/api/v1/sources/upload',params={'space_id':space_id},
                    data={'title':title,'media_type':media_type,'retain_original':'true' if retain_original else 'false'},
                    files={'file':(filename,content)})
                return response.status_code,response.content,str(response.url)
        browser=Browser();profile={'csrf_token':None}
        client.get('/api/v1/me',headers={'Authorization':'Bearer '+member})
        account=next(a for a in client.get('/api/v1/access/accounts').json()['accounts'] if a['username']=='member')
        assert client.put('/api/v1/access/accounts/'+account['id'],json={'role':'editor'}).status_code==204
        if client.get('/api/v1/object-types/fixture-inventory').status_code==404:
            probe.object_fixtures(browser,profile);space_http[2].extend(['fixture-inventory','fixture-projects'])
        expected=probe.seed_protected_space(browser,profile,account['id'])
        probe.verify_protected_space(browser,profile,expected,admin=True)
        # Independent signed Reader requests must resolve the same retained
        # identities while their current space grant caps application authority.
        client.headers['Authorization']='Bearer '+member
        probe.verify_protected_space(browser,profile,expected)
