# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Exact source references use selected-space authority and retirement state."""
import asyncio
from io import BytesIO
import os
from uuid import uuid4

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
import pytest
from sqlalchemy import text

from czero_core.identity import PermissionDenied, Role
from czero_core.sources import SourceNotFound
from test_auth_http import ORIGIN, application
from test_mcp_http import RESOURCE, transport
from test_spaces_http import space_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.fixture
def reference_generations(transport, space_http, monkeypatch, tmp_path):
    app, _, _, _, _, _, owner_token, member_token = transport
    access, spaces = app.state.auth.access, app.state.spaces
    owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
    member_identity = app.state.auth.oidc.verify_access_token(member_token)
    with pytest.raises(PermissionDenied):
        access.resolve(member_identity)
    member = next(row for row in access.list_accounts(owner) if row['username'] == 'member')
    access.set_role(owner, member['id'], Role.READER)

    for label in ('Typed evidence', 'Other evidence'):
        space = spaces.create(owner, label + ' ' + uuid4().hex, idempotency_key=uuid4().hex)
        space_http[1].append(space['id'])
    selected, other = space_http[1]
    source = app.state.sources.in_space(selected)
    monkeypatch.setattr(source.originals, 'root', tmp_path / 'sources')

    def publish(body, **replacement):
        version = source.ingest(owner, BytesIO(body.encode()), title='Typed reference fixture',
            filename='evidence.txt', media_type='text/plain', **replacement)
        with source.database.engine.begin() as connection:
            extraction = app.state.jobs.registry.get('source.extract').execute(connection, {'version_id': str(version['id'])})
        assert extraction['state'] == 'ready'
        document = extraction['document_id']
        chunk, = source.chunks(owner, document)
        return version, {'document': document, 'chunk': str(chunk['id'])}

    original, retired = publish('Old generation.')
    version, current = publish('Current generation.', source_id=original['source_id'], expected_revision=1)
    with source.database.engine.connect() as connection:
        actual = connection.execute(text('''SELECT kind,id FROM c0_content_tombstones
            WHERE space_id=:space AND resource_id=:source AND kind IN ('chunk','document')'''),
            {'space': selected, 'source': original['source_id']})
        assert {kind: str(key) for kind, key in actual} == retired
    return selected, other, retired, current, str(version['id'])


def expected_cases(kind, fixture):
    selected, other, retired, current, version_id = fixture
    exact = {'space_id': selected, 'kind': kind, 'type_name': kind, 'resource_id': current[kind]}
    expired = {**exact, 'resource_id': retired[kind]}
    unknown = {**exact, 'resource_id': str(uuid4())}
    return [
        (exact, 200, version_id, False),
        ({**exact, 'type_name': 'source'}, 422, 'reference_type_mismatch', False),
        ({**exact, 'kind': 'unregistered'}, 422, 'unknown_reference_kind', False),
        (unknown, 404, 'object_not_found', False),
        ({**expired, 'space_id': other}, 404, 'object_not_found', False),
        ({**expired, 'kind': 'source', 'type_name': 'source'}, 404, 'object_not_found', False),
        (expired, 403, 'permission_denied', True),
        (unknown, 403, 'permission_denied', True),
        (expired, 410, 'content_superseded', False),
        ({**unknown, 'type_name': 'source'}, 404, 'object_not_found', False),
        ({**expired, 'type_name': 'source'}, 404, 'object_not_found', False),
    ]


def assert_current(result, case, version_id):
    assert result['id'] == case['resource_id']
    assert result['kind'] == result['type_name'] == case['kind']
    assert result['data']['version_id'] == version_id
    if case['kind'] == 'chunk':
        assert result['data']['body'] == 'Current generation.'
    else:
        assert result['data']['characters'] == len('Current generation.')


@pytest.mark.parametrize('kind', ['chunk', 'document'])
def test_exact_typed_source_reference_rest(transport, reference_generations, kind):
    app, _, _, _, _, _, owner_token, member_token = transport

    async def check():
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN) as http:
            for case, status, code_or_version, denied in expected_cases(kind, reference_generations):
                path = f"/api/v1/references/{case['kind']}/{case['resource_id']}"
                params = {name: case[name] for name in ('space_id', 'type_name')}
                headers = {'Authorization': 'Bearer ' + (member_token if denied else owner_token)}
                response = await http.get(path, params=params, headers=headers)
                if status == 200:
                    assert response.status_code == status
                    assert_current(response.json(), case, code_or_version)
                else:
                    detail = 'forbidden' if denied else code_or_version
                    assert (response.status_code, response.json()) == (status, {'detail': detail})
            schema = (await http.get('/openapi.json')).json()
            responses = schema['paths']['/api/v1/references/{kind}/{resource_id}']['get']['responses']
            assert responses['200']['content']['application/json']['schema']['$ref'].endswith('/ReferenceView')
            assert responses['410']['content']['application/json']['example'] == {'detail': 'content_superseded'}

    asyncio.run(check())


@pytest.mark.parametrize('kind', ['chunk', 'document'])
@pytest.mark.parametrize('mode', ['auto', 'legacy'])
def test_exact_typed_source_reference_mcp(transport, reference_generations, kind, mode):
    app, child, _, _, owner, issue, _, member_token = transport
    member = issue(app.state.auth.oidc.verify_access_token(member_token), {'c0:read'})

    async def check():
        async with child.router.lifespan_context(child):
            for pair, denied in ((member, True), (owner, False)):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization': 'Bearer ' + pair.access_token}) as http:
                    async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as sdk:
                        for case, status, code_or_version, denied_case in expected_cases(kind, reference_generations):
                            if denied != denied_case:
                                continue
                            result = await sdk.call_tool('references_get', case)
                            if status == 200:
                                assert not result.is_error
                                assert_current(result.structured_content, case, code_or_version)
                            else:
                                assert result.is_error
                                assert result.content[0].text == code_or_version
                                assert result.structured_content is None
                                if not denied:
                                    assert result.meta['c0/error'] == {'code': code_or_version, 'status': status}

    asyncio.run(check())


def test_staged_document_reference_hides_metadata_until_publication(transport, space_http, monkeypatch, tmp_path):
    app, child, _, _, _, issue, owner_token, member_token = transport
    access, spaces = app.state.auth.access, app.state.spaces
    owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
    member_identity = app.state.auth.oidc.verify_access_token(member_token)
    with pytest.raises(PermissionDenied):
        access.resolve(member_identity)
    member_id = next(row['id'] for row in access.list_accounts(owner) if row['username'] == 'member')
    access.set_role(owner, member_id, Role.EDITOR)
    selected = spaces.create(owner, 'Staged reference ' + uuid4().hex, idempotency_key=uuid4().hex)
    space_http[1].append(selected['id'])
    spaces.set_grant(owner, selected['id'], member_id, Role.READER,
                     expected_revision=0, idempotency_key=uuid4().hex)
    source = app.state.sources.in_space(selected['id'])
    monkeypatch.setattr(source.originals, 'root', tmp_path / 'sources')
    body = 'Synthetic staged body.'
    version = source.ingest(owner, BytesIO(body.encode()), title='Staged fixture',
                            filename='staged.txt', media_type='text/plain',
                            metadata={'parent_external_id': 'synthetic-parent'})
    with source.database.engine.begin() as connection:
        extracted = app.state.jobs.registry.get('source.extract').execute(
            connection, {'version_id': str(version['id'])})
    assert extracted['state'] == 'ready'
    with source.database.engine.connect() as connection:
        assert connection.execute(text('SELECT current_version_id FROM c0_sources WHERE id=:id'),
                                  {'id': version['source_id']}).scalar_one() is None
    with pytest.raises(SourceNotFound):
        source.document(access.resolve(member_identity), version['id'])

    case = {'space_id': selected['id'], 'kind': 'document', 'type_name': 'document',
            'resource_id': extracted['document_id']}
    path = f"/api/v1/references/document/{case['resource_id']}"

    async def check():
        async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN) as http:
            reader = await http.get(path, params={'space_id': selected['id'], 'type_name': 'document'},
                                    headers={'Authorization': 'Bearer ' + member_token})
            owner_result = await http.get(path, params={'space_id': selected['id'], 'type_name': 'document'},
                                          headers={'Authorization': 'Bearer ' + owner_token})
            assert owner_result.status_code == 200
            assert owner_result.json()['data']['version_id'] == str(version['id'])
            assert owner_result.json()['data']['characters'] == len(body)
            spaces.set_grant(owner, selected['id'], member_id, Role.EDITOR,
                             expected_revision=1, idempotency_key=uuid4().hex)
            editor = await http.get(path, params={'space_id': selected['id'], 'type_name': 'document'},
                                    headers={'Authorization': 'Bearer ' + member_token})
            assert editor.status_code == 200 and editor.json()['data'] == owner_result.json()['data']
            delegated = issue(member_identity, {'c0:read'})
            async with child.router.lifespan_context(child):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization': 'Bearer ' + delegated.access_token}) as client:
                    async with Client(streamable_http_client(RESOURCE, http_client=client), mode='auto') as sdk:
                        scoped = await sdk.call_tool('references_get', case)
            assert (reader.status_code, scoped.is_error) == (404, True)
            assert reader.json() == {'detail': 'object_not_found'}
            assert scoped.content[0].text == 'object_not_found'
            assert scoped.structured_content is None
            assert scoped.meta['c0/error'] == {'code': 'object_not_found', 'status': 404}
            with source.database.engine.begin() as connection:
                from czero_core.current_content import publish_versions
                publish_versions(connection, [version['id']])
            spaces.set_grant(owner, selected['id'], member_id, Role.READER,
                             expected_revision=2, idempotency_key=uuid4().hex)
            current = await http.get(path, params={'space_id': selected['id'], 'type_name': 'document'},
                                     headers={'Authorization': 'Bearer ' + member_token})
            assert current.status_code == 200
            assert current.json()['data'] == owner_result.json()['data']

    asyncio.run(check())
