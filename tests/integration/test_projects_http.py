# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from dataclasses import replace
import os
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
import pytest
from c0_ingest.errors import C0Error
from c0_projects.model import Item, sha
from c0_projects.publish import parts, sync_part
from czero_core.identity import Role
from test_auth_http import application, ORIGIN
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_project_ingestion_http import setup as setup_ingestion
from test_spaces_http import space_http, create_space
from test_mcp_http import transport

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def test_projects_use_explicit_protected_selection_and_actual_signed_http(space_http):
    async def check():
        app, owner, member, *_ = space_http[0]
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as client:
            space = await create_space(client, space_http)
            selector = {'space_id': space['id']}
            values = {'manifest': {'project_id': space['id'], 'space_id': space['id'], 'name': 'Synthetic project',
                'purpose': 'Test research', 'scope': 'Fabricated records only'},
                'authorization_ref': 'synthetic-user-turn:setup', 'idempotency_key': 'setup'}
            assert (await client.post('/api/v1/project/initialize', json=values)).status_code == 422
            first = await client.post('/api/v1/project/initialize', params=selector, json=values)
            assert first.status_code == 200, first.text
            assert (await client.post('/api/v1/project/initialize', params=selector, json=values)).json() == first.json()
            stored = await client.get('/api/v1/project', params=selector)
            assert stored.status_code == 200 and stored.json() == first.json()
            assert stored.headers['cache-control'] == 'no-store'
            assert (await client.get('/api/v1/project', params={'space_id': str(uuid4())})).status_code == 403
            duplicate = '/api/v1/project?space_id=' + space['id'] + '&space_id=' + space['id']
            assert (await client.get(duplicate)).status_code == 422
            client.headers['Authorization'] = 'Bearer ' + member
            assert (await client.get('/api/v1/project', params=selector)).status_code == 403
            client.headers['Authorization'] = 'Bearer ' + owner

            other = await create_space(client, space_http)
            other_selector = {'space_id': other['id']}
            other_project = await client.post('/api/v1/project/initialize', params=other_selector, json={
                **values, 'manifest': {**values['manifest'], **other_selector,
                    'project_id': other['id'], 'name': 'Other synthetic project'}})
            assert other_project.status_code == 200
            assert (await client.get('/api/v1/project', params=other_selector)).json() == other_project.json()

            access = app.state.auth.access
            owner_actor = access.resolve(app.state.auth.oidc.verify_access_token(owner))
            account = next(row for row in access.list_accounts(owner_actor) if row['username'] == 'member')
            access.set_role(owner_actor, account['id'], Role.READER)
            reader = access.resolve(app.state.auth.oidc.verify_access_token(member))
            app.state.spaces.set_grant(owner_actor, space['id'], reader.user_id, Role.READER,
                expected_revision=0, idempotency_key='grant-project-reader')
            client.headers['Authorization'] = 'Bearer ' + member
            granted = await client.get('/api/v1/project', params=selector)
            assert granted.status_code == 200 and granted.json() == first.json()
            assert granted.json()['data']['manifest']['project_id'] == space['id']
            denied = await client.get('/api/v1/project', params=other_selector)
            assert denied.status_code == 403 and denied.json() == {'detail': 'forbidden'}

            client.headers['Authorization'] = 'Bearer ' + owner
            record_id = first.json()['id']
            forbidden = await client.put('/api/v1/objects/' + record_id, params=selector,
                json={'data': first.json()['data'], 'expected_revision': 1})
            assert forbidden.status_code == 403
            history = await client.get('/api/v1/project/records', params={**selector, 'kind': 'config_v1'})
            assert len(history.json()['objects']) == 1
            schemas = (await client.get('/openapi.json')).json()
            assert schemas['paths']['/api/v1/project']['get']['x-c0-operation']['required_scope'] == 'c0:read'
            assert schemas['paths']['/api/v1/project/initialize']['post']['x-c0-operation']['required_scope'] == 'c0:admin'
    asyncio.run(check())


@pytest.mark.parametrize('mode', ['auto', 'legacy'])
def test_actual_sdk_reads_project_and_rejects_missing_or_foreign_space(space_http, transport, mode):
    import json
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    from test_mcp_http import RESOURCE
    async def check():
        app, child, _, _, pair, _, owner_token, _ = transport
        assert app is space_http[0][0]
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                headers={'Authorization':'Bearer ' + owner_token}) as http:
            space = await create_space(http, space_http)
            payload = {'manifest': {'project_id':space['id'], 'space_id':space['id'], 'name':'SDK synthetic project',
                'purpose':'SDK contract', 'scope':'Synthetic records only'}, 'authorization_ref':'synthetic setup', 'idempotency_key':'sdk-setup'}
            expected = await http.post('/api/v1/project/initialize',params={'space_id':space['id']},json=payload)
            assert expected.status_code == 200
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization':'Bearer ' + pair.access_token}) as http:
                async with Client(streamable_http_client(RESOURCE,http_client=http), mode=mode) as sdk:
                    tools={tool.name:tool for tool in (await sdk.list_tools()).tools}
                    def nested(name,field):
                        schema=tools[name].input_schema;data=schema['properties']['data']
                        if '$ref' in data:data=schema['$defs'][data['$ref'].split('/')[-1]]
                        return data['properties'][field]
                    event=nested('project_event_set','data')
                    assert set(event['required'])=={'event_id','topic_id','title','start_time','timezone','source_reference'}
                    assert event['properties']['recurrence']['additionalProperties'] is False
                    assert set(nested('project_audit_step','lease')['required'])=={'run_id','lease_owner','fencing_generation'}
                    topic_schema=nested('project_topic_set','topic')
                    assert set(topic_schema['required'])=={'topic_id','label','classification'}
                    assert 'authorized_by' not in topic_schema['properties']
                    result_schema=nested('project_result_save','data')
                    assert 'findings' in result_schema['required'] and 'statement' in result_schema['properties']['findings']['items']['required']
                    manifest=nested('project_initialize','manifest')
                    assert set(manifest['required'])=={'project_id','space_id','name','purpose','scope'}
                    saved = await sdk.call_tool('project_get', {'space_id':space['id']})
                    assert not saved.is_error and saved.structured_content == expected.json()
                    assert json.loads(saved.content[0].text) == expected.json()
                    assert (await sdk.call_tool('project_get', {})).is_error
                    assert (await sdk.call_tool('project_get', {'space_id':str(uuid4())})).is_error
    asyncio.run(check())


@pytest.mark.parametrize('mode',['auto','legacy'])
def test_actual_sdk_project_workflow_receipts_and_conflict_codes(space_http,transport,mode):
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client
    from test_mcp_http import RESOURCE
    from test_project_workflows import candidate
    async def check():
        app,child,_,_,pair,_,owner_token,_=transport
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner_token}) as rest:
            space=await create_space(rest,space_http)
            payload={'manifest':{'project_id':space['id'],'space_id':space['id'],'name':'Workflow SDK',
                'purpose':'Synthetic concurrency','scope':'Fabricated only'},'authorization_ref':'synthetic:user','idempotency_key':'sdk-init'}
            assert (await rest.post('/api/v1/project/initialize',params={'space_id':space['id']},json=payload)).status_code==200
            assert (await rest.post('/api/v1/project/topics',params={'space_id':space['id']},json={'topic':{
                'topic_id':'anchor','label':'Synthetic anchor','classification':'user','authorization_ref':'synthetic:user'},
                'idempotency_key':'sdk-anchor'})).status_code==200
        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app),base_url=ORIGIN,
                    headers={'Authorization':'Bearer '+pair.access_token}) as http:
                async with Client(streamable_http_client(RESOURCE,http_client=http),mode=mode) as sdk:
                    async def call(name,**values):return await sdk.call_tool(name,{'space_id':space['id'],**values})
                    claimed=await call('project_run_claim',data={'workflow_type':'daily','lease_owner':'sdk-one',
                        'config_version':1,'idempotency_key':'sdk-claim'})
                    assert not claimed.is_error and claimed.structured_content['status']=='SAVED'
                    run=claimed.structured_content['records'][0]['data']
                    lease={k:run[k] for k in ('run_id','lease_owner','fencing_generation')}
                    competing=await call('project_run_claim',data={'workflow_type':'daily','lease_owner':'sdk-two',
                        'config_version':1,'idempotency_key':'sdk-competing'})
                    assert competing.is_error and competing.content[0].text=='project_conflict'
                    assert competing.meta['c0/error']=={'code':'project_conflict','status':409}
                    admitted=await call('project_queue_admit',data={'candidate':candidate('sdk-investigation'),'idempotency_key':'sdk-admit'})
                    assert not admitted.is_error and admitted.structured_content['status']=='QUEUED'
                    reserved=await call('project_attempt_reserve',data={'lease':lease,'idempotency_key':'sdk-reserve'})
                    assert not reserved.is_error and reserved.structured_content['status']=='SAVED'
                    assert reserved==await call('project_attempt_reserve',data={'lease':lease,'idempotency_key':'sdk-reserve'})
                    missing=await call('project_record_get',kind='queue_v1',identity='unknown')
                    assert missing.is_error and missing.meta['c0/error']=={'code':'project_not_found','status':404}
                    invalid=await call('project_attempt_reserve',data={'lease':{**lease,'fencing_generation':0},'idempotency_key':'sdk-invalid'})
                    assert invalid.is_error and invalid.meta['c0/error']=={'code':'invalid_project_request','status':422}
    asyncio.run(check())


@pytest.fixture
def project_snapshot_client(sample_connection):
    config, _ = sample_connection
    client, definition = setup_ingestion(config)
    try:
        yield client, sha(definition)
    finally:
        client.close()


def stage_snapshot(client, definition_hash, journal, item, *, expected_revision, second_media_type=None):
    first, second = parts(item, limit=12)
    if second_media_type is not None:
        second = replace(second, item=replace(second.item, media_type=second_media_type))
    receipts = [
        sync_part(client, part, journal, definition_hash=definition_hash, attempts=4, seconds=0)
        for part in (first, second)
    ]
    return {
        'connector_id': item.connector_id,
        'external_id': item.external_id,
        'content_hash': item.content_hash,
        'part_receipt_ids': [receipt['receipt_id'] for receipt in receipts],
        'expected_revision': expected_revision,
        'idempotency_key': uuid4().hex,
    }, [receipt['version_id'] for receipt in receipts]


def test_mixed_media_replacement_preserves_current_snapshot(project_snapshot_client, tmp_path):
    client, definition_hash = project_snapshot_client
    journal = tmp_path / 'publication.json'
    item = Item('documents', 'mixed-media.md', 'Synthetic original',
                b'First part.\nOld ending.\n', 'text/markdown')
    request, versions = stage_snapshot(client, definition_hash, journal, item, expected_revision=0)
    saved = client.call('project_source_snapshot_set', data=request)
    original = client.call('source_documents_get', logical_document_id=saved['id'])
    assert original['body'] == 'First part.\nOld ending.\n'

    replacement = replace(item, content=b'Replacement\nNew ending.\n')
    mixed, _ = stage_snapshot(client, definition_hash, journal, replacement,
                              expected_revision=saved['revision'], second_media_type='text/plain')
    with pytest.raises(C0Error) as rejected:
        client.call('project_source_snapshot_set', data=mixed)
    assert rejected.value.code == 'invalid_project_request'

    assert client.call('objects_get', object_id=saved['id']) == saved
    memberships = client.call('project_records_list', kind='source_part_v1')['objects']
    assert {part['id'] for part in memberships} == set(saved['data']['part_receipt_ids'])
    assert client.call('source_documents_get', logical_document_id=saved['id'],
                       revision_id=original['revision_id']) == original
    for version, body in zip(versions, ('First part.\n', 'Old ending.\n')):
        assert client.call('documents_get', version_id=version)['body'] == body
    assert client.call('project_source_snapshot_set', data=request) == saved


@pytest.mark.parametrize('media_type', ['text/plain', 'text/markdown'])
def test_homogeneous_replacement_keeps_reused_part_and_retires_obsolete_part(
    project_snapshot_client, tmp_path, media_type
):
    client, definition_hash = project_snapshot_client
    journal = tmp_path / 'publication.json'
    item = Item('documents', 'homogeneous', 'Synthetic original',
                b'First part.\nOld ending.\n', media_type)
    request, previous_versions = stage_snapshot(client, definition_hash, journal, item, expected_revision=0)
    saved = client.call('project_source_snapshot_set', data=request)
    replacement = replace(item, content=b'First part.\nNew ending.\n')
    update, current_versions = stage_snapshot(client, definition_hash, journal, replacement,
                                              expected_revision=saved['revision'])
    current = client.call('project_source_snapshot_set', data=update)

    assert current['id'] == saved['id']
    assert current['revision'] == saved['revision'] + 1
    full = client.call('source_documents_get', logical_document_id=current['id'])
    assert full['state'] == 'ready'
    assert full['media_type'] == media_type
    assert full['body'] == 'First part.\nNew ending.\n'
    assert [part['version_id'] for part in full['parts']] == current_versions
    assert current_versions[0] == previous_versions[0]
    assert client.call('documents_get', version_id=previous_versions[0])['body'] == 'First part.\n'
    with pytest.raises(C0Error, match='content_superseded'):
        client.call('documents_get', version_id=previous_versions[1])
    assert client.call('project_source_snapshot_set', data=update) == current
