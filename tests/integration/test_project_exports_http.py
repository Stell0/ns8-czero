# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
import os
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
import pytest
from c0_ingest.errors import C0Error
from c0_projects.exporting import export_project,verify_export
from c0_projects.model import Item,sha
from c0_projects.publish import parts,sync_part,save_snapshot
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_mcp_http import RESOURCE, transport
from test_spaces_http import create_space, space_http
from test_auth_http import application, ORIGIN
from test_project_ingestion_http import setup
from test_project_exports import replace_export_text


pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.mark.parametrize('kind', ['document_text', 'wiki_text'])
@pytest.mark.parametrize('mode', ['auto', 'legacy'])
def test_exact_export_http_and_mcp_distinguish_retired_text(space_http, transport, tmp_path, monkeypatch, kind, mode):
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client

    from czero_core.identity import Role
    from czero_core.spaces import SpaceService

    async def check():
        app, child, _, _, _, issue, owner_token, member_token = transport
        monkeypatch.setattr(app.state.sources.originals, 'root', tmp_path / 'originals')
        access = app.state.auth.access
        access.admit_readers = True
        owner = access.resolve(app.state.auth.oidc.verify_access_token(owner_token))
        reader_identity = app.state.auth.oidc.verify_access_token(member_token)
        reader = access.resolve(reader_identity)
        spaces = SpaceService(access.database, access)
        endpoint = '/api/v1/project/export'
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner_token}) as rest:
            selected = (await create_space(rest, space_http))['id']
            other = (await create_space(rest, space_http))['id']
            for project_space in (selected, other):
                response = await rest.post('/api/v1/project/initialize', params={'space_id':project_space},
                    json={'manifest':{'project_id':project_space, 'space_id':project_space,
                        'name':'Export fixture', 'purpose':'Exact fragments', 'scope':'Synthetic only'},
                        'authorization_ref':'synthetic:export', 'idempotency_key':uuid4().hex})
                assert response.status_code == 200
                spaces.set_grant(owner, project_space, reader.user_id, Role.READER,
                    expected_revision=0, idempotency_key=uuid4().hex)
            source_fixture = (app.state.sources.in_space(selected), owner, app.state.jobs.registry, [])
            old, current, body = replace_export_text(kind, owner, app.state.knowledge.in_space(selected), source_fixture)
            read = issue(reader_identity, {'c0:read'})
            rest.headers['Authorization'] = 'Bearer '+read.access_token

            cases = [
                ({'space_id':selected, 'resource_id':current, 'after':'8'}, 200, None),
                ({'space_id':selected, 'resource_id':current, 'after':str(len(body)+1)}, 422, 'invalid_project_request'),
                ({'space_id':selected, 'resource_id':str(uuid4())}, 422, 'invalid_project_request'),
                ({'space_id':other, 'resource_id':old}, 422, 'invalid_project_request'),
                ({'space_id':selected, 'resource_id':old}, 410, 'content_superseded'),
            ]
            async with child.router.lifespan_context(child):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization':'Bearer '+read.access_token}) as wire:
                    async with Client(streamable_http_client(RESOURCE, http_client=wire), mode=mode) as sdk:
                        for arguments, status, code in cases:
                            arguments = {**arguments, 'kind':kind}
                            response = await rest.get(endpoint, params=arguments)
                            result = await sdk.call_tool('project_export_get', arguments)
                            if code is None:
                                assert response.status_code == status
                                assert not result.is_error and result.structured_content == response.json()
                                assert result.structured_content['rows'][0]['body'] == body[8:]
                            else:
                                assert result.is_error
                                assert (response.status_code, response.json(), result.meta['c0/error']) == (
                                    status, {'detail':code}, {'code':code, 'status':status})
                    spaces.set_grant(owner, selected, reader.user_id, None,
                        expected_revision=1, idempotency_key=uuid4().hex)
                    denied = {'space_id':selected, 'kind':kind, 'resource_id':old}
                    response = await rest.get(endpoint, params=denied)
                    assert response.status_code == 401 and response.json() == {'detail':'invalid_token'}
                    renewed = issue(reader_identity, {'c0:read'})
                    rest.headers['Authorization'] = wire.headers['Authorization'] = 'Bearer '+renewed.access_token
                    response = await rest.get(endpoint, params=denied)
                    assert response.status_code == 403 and response.json() == {'detail':'forbidden'}
                    async with Client(streamable_http_client(RESOURCE, http_client=wire), mode=mode) as sdk:
                        result = await sdk.call_tool('project_export_get', denied)
                        assert result.is_error and result.meta['c0/error'] == {'code':'permission_denied', 'status':403}

    asyncio.run(check())


def test_actual_sdk_export_is_deterministic_private_and_detects_tampering(sample_connection,knowledge_http,tmp_path):
    config,_=sample_connection;client,definition=setup(config)
    def call(name,**values):return client.call(name,data={**values,'idempotency_key':uuid4().hex})
    try:
        item=Item('documents','export.md','Original export evidence',b'Original retained evidence.')
        receipt=sync_part(client,next(parts(item)),tmp_path/'source.json',definition_hash=sha(definition),attempts=4,seconds=0)
        save_snapshot(client,item,[receipt])
        document=client.call('documents_get',version_id=receipt['version_id'])
        chunk=client.call('document_chunks_list',document_id=document['id'])['chunks'][0]
        entity=call('entities_create',kind='concept',label='Synthetic export anchor',aliases=['Export alias'])
        claim=call('claims_create',entity_id=entity['id'],predicate='supports',value={'synthetic':True},evidence_chunk_ids=[chunk['id']])
        wiki=call('wiki_pages_create',slug='export/learning',title='Export learning',body='# Original Markdown\n\nA retained learning.',metadata={})
        before=client.writes
        one=export_project(client,tmp_path/'one');two=export_project(client,tmp_path/'two')
        assert one['status']==two['status']=='VALIDATED' and one['manifest_hash']==two['manifest_hash']
        assert client.writes==before and one['writes_c0']==0
        assert (tmp_path/'one').stat().st_mode&0o777==0o700
        assert all(path.stat().st_mode&0o777==0o600 for path in (tmp_path/'one').rglob('*') if path.is_file())
        saved=tmp_path/'one/wiki'/wiki['id']/'revisions/1.md'
        assert saved.read_text()=='# Original Markdown\n\nA retained learning.'
        assert verify_export(tmp_path/'one')['status']=='VALIDATED'
        saved.write_text('Changed outside C0')
        with pytest.raises(C0Error):verify_export(tmp_path/'one')
        with pytest.raises(FileExistsError):export_project(client,tmp_path/'two')
    finally:client.close()


def test_export_detects_concurrent_changes_and_keeps_a_partial_receipt(sample_connection,knowledge_http,tmp_path,monkeypatch):
    config,_=sample_connection;client,_=setup(config);original=client.call;changed=[]
    def changing(name,**arguments):
        if name=='project_export_get' and arguments['kind']=='entities' and not changed:
            changed.append(True);original('wiki_pages_create',data={'slug':'concurrent/export','title':'Concurrent edit',
                'body':'# A real concurrent synthetic write','metadata':{},'idempotency_key':uuid4().hex})
        return original(name,**arguments)
    try:
        monkeypatch.setattr(client,'call',changing)
        result=export_project(client,tmp_path/'partial')
        assert result['status']=='PARTIAL' and (tmp_path/'partial/partial.json').is_file()
        assert not (tmp_path/'partial/manifest.sha256').exists()
        monkeypatch.setattr(client,'call',original)
        assert export_project(client,tmp_path/'recovered')['status']=='VALIDATED'
    finally:client.close()
