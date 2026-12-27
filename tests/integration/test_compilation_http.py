# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
import json
import os
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
import httpx2
import pytest
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy import text

from czero_core.compilation_schema import defaults
from czero_core.identity import PermissionDenied, Role
from czero_core.operations import ScopeDenied
from test_auth_http import application, ORIGIN
from test_knowledge_http import knowledge_http
from test_mcp_http import transport


def test_rest_compilation_rechecks_revoked_bearer_as_401(transport, monkeypatch):
    app, _, grants, client, pair, _, owner, _ = transport
    service = app.state.compilation
    in_space = service.in_space
    def revoke_before_query(space_id):
        grants.revoke(pair.access_token, client['client_id'], resource=grants.resource)
        return in_space(space_id)

    async def check():
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as http:
            spaces = await http.get('/api/v1/spaces', headers={'Authorization':'Bearer ' + owner})
            params = {'space_id':spaces.json()['spaces'][0]['id']}
            headers = {'Authorization':'Bearer ' + pair.access_token}
            path = '/api/v1/compilation/status'
            assert (await http.get(path, params=params, headers=headers)).status_code == 200
            monkeypatch.setattr(service, 'in_space', revoke_before_query)
            response = await http.get(path, params=params, headers=headers)
            assert response.status_code == 401 and response.json()['detail'] == 'invalid_token'
            assert response.headers['www-authenticate'] == 'Bearer'
    asyncio.run(check())


def test_rest_and_both_mcp_modes_use_core_policy_and_fixed_errors(knowledge_http, transport):
    app, owner, _, _, database, _ = knowledge_http
    async def check():
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization': 'Bearer ' + owner}) as http:
            space = (await http.get('/api/v1/spaces')).json()['spaces'][0]['id']
            path = '/api/v1/compilation'
            assert (await http.get(path + '/policy')).status_code == 422
            disabled = await http.get(path + '/policy', params={'space_id': space})
            assert disabled.status_code == 200 and disabled.json()['revision'] == 0
            invalid = await http.put(path + '/policy', params={'space_id': space},
                json={'data': {'query': 'PRIVATE-MUST-NOT-ECHO'}, 'expected_revision': 0, 'idempotency_key': 'bad'})
            assert invalid.status_code == 422 and 'PRIVATE-MUST-NOT-ECHO' not in invalid.text
            saved = await http.put(path + '/policy', params={'space_id': space},
                json={'data': defaults(), 'expected_revision': 0, 'idempotency_key': 'disabled'})
            assert saved.status_code == 200 and saved.json()['policy']['revision'] == 1
            child = app.state.mcp_app
            async with child.router.lifespan_context(child):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization': 'Bearer ' + transport[4].access_token}) as wire:
                    for mode in ('auto', 'legacy'):
                        async with Client(streamable_http_client(ORIGIN + '/mcp', http_client=wire), mode=mode) as client:
                            tools = (await client.list_tools()).tools
                            selected = [t for t in tools if t.name.startswith('compilation_')]
                            assert len(selected) == 20
                            assert all(not t.annotations.open_world_hint for t in selected)
                            match = next(t for t in selected if t.name == 'compilation_proposal_match')
                            assert match.annotations.read_only_hint and match.annotations.idempotent_hint
                            result = await client.call_tool('compilation_policy_get', {'space_id': space})
                            assert not result.is_error and result.structured_content['revision'] == 1
                            denied = await client.call_tool('compilation_run_claim', {'space_id': space,
                                'data': {'data': {'kind': 'manual', 'cycle_key': 'test', 'lease_owner': 'runner', 'policy_revision': 1},
                                    'idempotency_key': uuid4().hex}})
                            assert denied.is_error and 'compilation_disabled' in str(denied.content)
                            foreign = await client.call_tool('compilation_status_get', {'space_id': str(uuid4())})
                            assert foreign.is_error and 'permission_denied' in str(foreign.content)
    try:
        asyncio.run(check())
    finally:
        with database.engine.begin() as c:
            c.execute(text('DELETE FROM c0_compilation_events'))
            c.execute(text('DELETE FROM c0_compilation_policies'))


def run_claim_payload():
    return {'data': {'kind':'manual', 'cycle_key':'test', 'lease_owner':'runner', 'policy_revision':1},
        'idempotency_key':uuid4().hex}


def test_compilation_editor_catalog_matches_core_read_and_write_scopes(transport):
    app, child, _, _, _, issue, owner_token, _ = transport
    identity = app.state.auth.oidc.verify_access_token(owner_token)
    write = issue(identity, {'c0:write'}).access_token
    both = issue(identity, {'c0:write', 'c0:read'}).access_token
    name = 'compilation_run_claim'
    path = '/api/v1/compilation/runs/claim'

    async def check():
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as rest:
            owner = {'Authorization':'Bearer '+owner_token}
            space = (await rest.get('/api/v1/spaces', headers=owner)).json()['spaces'][0]['id']
            openapi = (await rest.get('/openapi.json')).json()
            definitions = [op['x-c0-operation'] for routes in openapi['paths'].values()
                for op in routes.values() if 'x-c0-operation' in op]
            editors = {op['name'] for op in definitions
                if op['name'].startswith('compilation_') and op['minimum_role'] == Role.EDITOR.value}
            assert name in editors
            for token in (write, both):
                headers = {'Authorization':'Bearer '+token}
                result = await rest.get('/agents/capabilities.json', headers=headers)
                eligible = {entry['name'] for entry in result.json()['operations']}
                assert eligible & editors == (editors if token == both else set())
                denied = await rest.post(path, params={'space_id':space}, json=run_claim_payload(), headers=headers)
                assert denied.status_code == 403
                assert denied.json()['detail'] == ('compilation_disabled' if token == both else 'forbidden')

        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer '+write}) as wire:
                async with Client(streamable_http_client(ORIGIN+'/mcp', http_client=wire)) as mcp:
                    eligible = json.loads((await mcp.read_resource('c0://capabilities')).contents[0].text)
                    assert not ({entry['name'] for entry in eligible['operations']} & editors)
                    registered = {t.name:t for t in (await mcp.list_tools()).tools}
                    for editor in editors:
                        assert registered[editor].meta['securitySchemes'] == [
                            {'type':'oauth2', 'scopes':['c0:write', 'c0:read']}]
                    denied = await mcp.call_tool(name, {'space_id':space, 'data':run_claim_payload()})
                    assert denied.is_error and denied.content[0].text == 'insufficient_scope'
                    assert 'scope="c0:read"' in denied.meta['mcp/www_authenticate'][0]
        assert all(op['required_scopes'] == ['c0:write', 'c0:read'] for op in definitions if op['name'] in editors)

    asyncio.run(check())


@pytest.mark.parametrize('missing_scope', [False, True])
def test_compilation_late_transaction_denials_keep_transport_semantics(transport, monkeypatch, missing_scope):
    app, child, _, _, pair, _, owner_token, _ = transport
    service = type(app.state.compilation)
    authorize = service._authorize

    def deny(self, connection, actor, minimum=Role.READER):
        current = authorize(self, connection, actor, minimum)
        if minimum == Role.EDITOR:
            if missing_scope:
                raise ScopeDenied('c0:read')
            raise PermissionDenied()
        return current

    async def check():
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN) as rest:
            headers = {'Authorization':'Bearer '+owner_token}
            space = (await rest.get('/api/v1/spaces', headers=headers)).json()['spaces'][0]['id']
            actor = app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
            key = app.state.api_keys.create(actor, name='Late compilation denial',
                scopes={'c0:write', 'c0:read'}, space_ids=[space], lifetime_days=1)
            monkeypatch.setattr(service, '_authorize', deny)
            for credential in (pair.access_token, key['key']):
                denied = await rest.post('/api/v1/compilation/runs/claim', params={'space_id':space},
                    headers={'Authorization':'Bearer '+credential}, json=run_claim_payload())
                assert denied.status_code == 403 and denied.json()['detail'] == 'forbidden'
                assert 'www-authenticate' not in denied.headers

        async with child.router.lifespan_context(child):
            for credential in (pair.access_token, key['key']):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization':'Bearer '+credential}) as wire:
                    async with Client(streamable_http_client(ORIGIN+'/mcp', http_client=wire)) as mcp:
                        denied = await mcp.call_tool('compilation_run_claim',
                            {'space_id':space, 'data':run_claim_payload()})
                        assert denied.is_error
                        assert denied.content[0].text == ('insufficient_scope' if missing_scope else 'permission_denied')
                        challenge = (denied.meta or {}).get('mcp/www_authenticate')
                        if missing_scope and credential == pair.access_token:
                            assert 'scope="c0:read"' in challenge[0]
                        else:
                            assert challenge is None

    asyncio.run(check())


def test_legacy_mount_sanitizes_invalid_inputs(knowledge_http):
    from pathlib import Path
    from czero_app.main import create_app
    app, owner, _, _, database, _ = knowledge_http
    legacy = create_app('czero900', Path(__file__).parents[2]/'app/frontend/dist',
        '/czero/czero900', database, auth=app.state.auth)
    async def check():
        async with AsyncClient(transport=ASGITransport(app=legacy), base_url=ORIGIN,
                headers={'Authorization': 'Bearer '+owner}) as http:
            response = await http.put('/czero/czero900/api/v1/compilation/policy',
                params={'space_id': str(uuid4())}, json={'unrecognized': 'PRIVATE-DO-NOT-ECHO'})
            assert response.status_code == 422
            assert response.json() == {'detail': 'invalid_compilation_request'}
    asyncio.run(check())


@pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')
@pytest.mark.parametrize('operation', ['plans/validate', 'apply'])
def test_exact_retired_dedup_candidate_returns_410_without_publication(tmp_path, operation):
    from evaluation.fixture import Fixture, disposable_database
    from czero_core.compilation_content import record_binding
    from czero_core.compilation_plans import plan_hash
    from test_compilation_plans import candidate

    async def check():
        async with disposable_database(os.environ['CZERO_TEST_DATABASE_URL']) as url:
            fixture = Fixture(url, tmp_path)
            try:
                space = (await fixture.request('POST', '/api/v1/spaces',
                    {'name': 'Synthetic compilation evidence','idempotency_key': 'space'}))['id']
                foreign = (await fixture.request('POST', '/api/v1/spaces',
                    {'name': 'Independent synthetic evidence','idempotency_key': 'foreign-space'}))['id']
                service = fixture.app.state.compilation.in_space(space)
                sources = (fixture.app.state.sources.in_space(space), fixture.owner, fixture.app.state.jobs.registry, [])
                data, _ = candidate((service, fixture.owner, None, sources, None))
                page_path = '/api/v1/wiki/pages'

                async def wiki_candidate(selected, slug):
                    page = await fixture.request('POST', page_path, {'slug': slug, 'title': 'Authored maintenance note',
                        'body': 'The earlier policy was current.','idempotency_key': slug}, selected)
                    return record_binding('page', page)

                async def replace(selected, old):
                    page = await fixture.request('PUT', page_path + '/' + old['id'], {'title': 'Authored maintenance note',
                        'body': 'The current note has different content.', 'expected_revision': old['revision'],
                        'idempotency_key': 'replace-' + old['id']}, selected)
                    return record_binding('page', page)

                def bind(binding):
                    data['plan']['dedup_decisions'] = [{'operation_index': 0, 'candidate': binding,
                        'comparison': 'distinct', 'rationale': 'different_concept'}]

                old = await wiki_candidate(space, 'candidate')
                bind(old)
                valid = await fixture.http.post('/api/v1/compilation/plans/validate', params={'space_id': space}, json={'data': data})
                assert valid.status_code == 200 and valid.json()['plan_hash'] == plan_hash(data['plan'])
                live = await replace(space, old)
                other = await wiki_candidate(space, 'different-page')
                foreign_old = await wiki_candidate(foreign, 'foreign-candidate')
                await replace(foreign, foreign_old)
                assert old['content_id'] != live['content_id']

                denied = {'Authorization': 'Bearer ' + fixture.native['reader']}
                assert (await fixture.http.get('/api/v1/me', headers=denied)).status_code == 403
                accounts = await fixture.request('GET', '/api/v1/access/accounts')
                member = next(account for account in accounts['accounts'] if account['username'] == 'reader')
                await fixture.request('PUT', '/api/v1/access/accounts/' + member['id'], {'role': 'editor'})
                admitted = await fixture.http.get('/api/v1/me', headers=denied)
                assert admitted.status_code == 200 and admitted.json()['role'] == 'editor'

                async def submit(binding, headers=None):
                    bind(binding)
                    payload = {'data': data}
                    if operation == 'apply':
                        digest = plan_hash(data['plan'])
                        payload = {'data': {**data, 'plan_hash': digest,
                            'approval': {'plan_hash': digest, 'reference': 'synthetic:review'}},
                            'idempotency_key': uuid4().hex}
                    return await fixture.http.post('/api/v1/compilation/' + operation,
                        params={'space_id': space}, headers=headers, json=payload)

                before = fixture.snapshot()
                controls = [
                    ({**live, 'record_hash': '0'*64}, None, 409, 'compilation_conflict'),
                    ({**live, 'content_id': None, 'content_hash': None}, None, 409, 'compilation_conflict'),
                    ({**old, 'id': other['id']}, None, 409, 'compilation_conflict'),
                    ({**old, 'revision': live['revision']}, None, 409, 'compilation_conflict'),
                    ({**old, 'content_hash': live['content_hash']}, None, 409, 'compilation_conflict'),
                    (foreign_old, None, 404, 'compilation_not_found'),
                    (old, denied, 403, 'forbidden'),
                    (old, None, 410, 'content_superseded'),
                ]
                for binding, headers, status, detail in controls:
                    result = await submit(binding, headers)
                    assert fixture.snapshot() == before
                    assert (result.status_code, result.json()) == (status, {'detail': detail})
            finally:
                await fixture.close()
    asyncio.run(check())
