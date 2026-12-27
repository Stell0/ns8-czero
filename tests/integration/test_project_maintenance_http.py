# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Synthetic weekly agent through actual signed OAuth, SDK and PostgreSQL."""
import asyncio
import json
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
import pytest
from c0_ingest.errors import C0Error
from c0_ingest.sources import submit_text
from c0_projects.maintenance import check_release
from czero_core.current_content import ContentSuperseded
from czero_core.spaces import SpaceService
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_mcp_http import transport
from test_spaces_http import space_http
from test_auth_http import application, ORIGIN
from test_project_ingestion_http import setup


@pytest.fixture
def retired_release_metadata(sample_connection, knowledge_http, monkeypatch):
    projects = knowledge_http[0].state.projects
    fixture_now = projects.clock()
    monkeypatch.setattr(projects, 'clock', lambda: fixture_now)
    config, _ = sample_connection
    client, _ = setup(config)
    try:
        version = client.call('project_get')['data']['version']
        run = client.call('project_run_claim', data={
            'workflow_type': 'weekly', 'lease_owner': 'release-fixture',
            'config_version': version, 'idempotency_key': 'release-fixture-claim',
        })['records'][0]['data']
        plan = {'lease': {key: run[key] for key in ('run_id', 'lease_owner', 'fencing_generation')},
                'repository': 'Kabutojira/WikiPlant', 'installed_version': '0.1.0'}

        def metadata(release):
            return {'repository': plan['repository'], 'complete': True, 'fresh': True, 'releases': [
                {'version': release, 'release_id': release, 'source_commit': 'b' * 40},
            ]}

        old = check_release(client, plan, collector=lambda _: metadata('v0.2.0'))
        current = check_release(client, plan, collector=lambda _: metadata('v0.3.0'))
        assert old['status'] == current['status'] == 'SAVED'
        old_id = next(row['data']['metadata_version_id'] for row in old['records']
                      if row['type_name'].endswith('release_check_v1'))
        current_id = next(row['data']['metadata_version_id'] for row in current['records']
                          if row['type_name'].endswith('release_check_v1'))
        assert old_id != current_id
        with pytest.raises(C0Error) as retired:
            client.call('documents_get', version_id=old_id)
        assert retired.value.code == 'content_superseded'
        yield client, plan, old_id, current_id
    finally:
        client.close()


def test_core_release_observation_rejects_retired_exact_metadata(retired_release_metadata, knowledge_http, space_http):
    client, plan, old_id, _ = retired_release_metadata
    app, owner_token, *_ = knowledge_http
    auth = app.state.auth
    owner = auth.access.resolve(auth.oidc.verify_access_token(owner_token))
    project = app.state.projects.in_space(client.space_id)
    with pytest.raises(ContentSuperseded):
        project.observe_release(owner, **plan, metadata_version_id=old_id, idempotency_key='delayed-core-observation')

    spaces = SpaceService(project.database, auth.access)
    foreign_id = spaces.create(owner, 'Foreign project ' + uuid4().hex, idempotency_key=uuid4().hex)['id']
    space_http[1].append(foreign_id)
    foreign = app.state.projects.in_space(foreign_id)
    foreign.initialize(owner, {'space_id': foreign_id, 'project_id': foreign_id, 'name': 'Foreign project',
                                'purpose': 'Synthetic release check', 'scope': 'Synthetic fixtures only'},
                       authorization_ref='synthetic setup', idempotency_key='foreign-project-setup')
    config_version = foreign.get(owner)['data']['version']
    run = foreign.claim_run(owner, 'weekly', 'release-fixture', config_version,
                            idempotency_key='foreign-release-claim')['records'][0]['data']
    foreign_plan = {**plan, 'lease': {key: run[key] for key in plan['lease']}}
    with pytest.raises(ValueError, match='^release_metadata_not_ready_or_bound$'):
        foreign.observe_release(owner, **foreign_plan, metadata_version_id=old_id,
                                idempotency_key='foreign-core-observation')


def test_rest_release_observation_distinguishes_retired_metadata(retired_release_metadata, knowledge_http):
    client, plan, old_id, current_id = retired_release_metadata
    app, owner, member, *_ = knowledge_http
    pending = submit_text(client, body=json.dumps({'repository': plan['repository']}), title='Unready metadata fixture',
                          metadata={'source_type': 'workflow_release_metadata', 'repository': plan['repository']},
                          external_key='unready-release-fixture')
    assert pending['state'] == 'queued'

    async def check():
        path = '/api/v1/project/maintenance/releases'
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as rest:
            selected = {'space_id': client.space_id}
            observation = {**plan, 'metadata_version_id': old_id, 'idempotency_key': 'delayed-rest-observation'}
            for values in ({'metadata_version_id': str(uuid4())}, {'metadata_version_id': pending['id']},
                           {'metadata_version_id': current_id, 'repository': 'Stell0/ns8-czero'}):
                rejected = await rest.post(path, params=selected, json={**observation, **values})
                assert rejected.status_code == 422 and rejected.json() == {'detail': 'invalid_project_request'}
            denied = await rest.post(path, params=selected, json=observation,
                                     headers={'Authorization': 'Bearer ' + member})
            assert denied.status_code == 403 and denied.json() == {'detail': 'forbidden'}
            wrong_space = await rest.post(path, params={'space_id': str(uuid4())}, json=observation)
            assert wrong_space.status_code == 403 and wrong_space.json() == {'detail': 'forbidden'}
            retired = await rest.post(path, params=selected, json=observation)
            assert retired.status_code == 410 and retired.json() == {'detail': 'content_superseded'}

    asyncio.run(check())


def test_mcp_release_observation_recovers_with_current_metadata(retired_release_metadata):
    client, plan, old_id, current_id = retired_release_metadata
    operation = 'project_release_observe'
    with pytest.raises(C0Error) as retired:
        client.call(operation, data={**plan, 'metadata_version_id': old_id, 'idempotency_key': 'delayed-mcp-observation'})
    assert retired.value.code == 'content_superseded'
    data = {**plan, 'metadata_version_id': current_id, 'idempotency_key': 'reconciled-mcp-observation'}
    saved = client.call(operation, data=data)
    assert saved['status'] == 'SAVED'
    summary = next(row['data'] for row in saved['records'] if row['type_name'].endswith('release_check_v1'))
    assert summary['metadata_version_id'] == current_id and summary['attempts'] == 3
    assert client.call(operation, data=data) == saved
    assert len(client.call('project_records_list', kind='release_check_history_v1')['objects']) == 3


def test_weekly_agent_checkpoints_review_and_release_readback(sample_connection,knowledge_http):
    config,_=sample_connection;client,_=setup(config)
    def call(name,**values):return client.call(name,data={**values,'idempotency_key':uuid4().hex})
    try:
        call('project_topic_set',topic={'topic_id':'anchor','label':'Synthetic anchor','classification':'user','authorization_ref':'synthetic:user'})
        wiki=call('wiki_pages_create',slug='weekly/synthetic',title='Synthetic weekly page',body='# Original\n\nSynthetic fixture only.',metadata={})
        run=call('project_run_claim',workflow_type='weekly',lease_owner='fake-weekly-agent',config_version=2)['records'][0]['data']
        lease={key:run[key] for key in ('run_id','lease_owner','fencing_generation')}
        with pytest.raises(C0Error):call('project_run_checkpoint',lease=lease,phase='configuration',status='SAVED',references=[],summary='Cannot skip inspection')
        for phase,kinds in (('configuration',('configuration',)),('references',('wiki','claims','documents','chunks','sources')),('queue',('queue','topics'))):
            references=[]
            for kind in kinds:
                response=call('project_audit_step',lease=lease,kind=kind,limit=10)
                assert response['status']=='SAVED'
                references.extend(row['id'] for row in response['records'] if row['type_name'].endswith('audit_v1'))
            call('project_run_checkpoint',lease=lease,phase=phase,status='SAVED',references=references,summary='Actual bounded structural inspection')
        call('project_run_checkpoint',lease=lease,phase='archive',status='SAVED',references=[],summary='No peripheral topics eligible')
        selection=call('project_semantic_select',lease=lease)
        header=next(row for row in selection['records'] if row['type_name'].endswith('semantic_round_v1'))
        selected=client.call('project_records_list',kind='semantic_selection_v1')['objects'][0]
        assert selected['data']['wiki_revision_id']==wiki['content']['id']
        call('project_semantic_review',lease=lease,selection_reference=selected['id'],data={'status':'reviewed',
            'assessment':'The actual synthetic revision was inspected.','assessment_ref':'synthetic:assessment',
            'limitations':['Fake agent, no real semantic provider.'],'citation_ids':[],'proposed_question':''})
        call('project_run_checkpoint',lease=lease,phase='semantic',status='SAVED',references=[header['id']],summary='One selected revision inspected')
        plan={'lease':lease,'repository':'Kabutojira/WikiPlant','installed_version':'0.1.0'}
        metadata={'repository':plan['repository'],'complete':True,'fresh':True,'releases':[
            {'version':'v0.2.0','release_id':'17','source_commit':'b'*40}]}
        observed=check_release(client,plan,collector=lambda _:metadata)
        release=next(row for row in observed['records'] if row['type_name'].endswith('release_check_v1'))
        assert release['data']['status']=='available'
        again=check_release(client,plan,collector=lambda _:metadata)
        assert next(row for row in again['records'] if row['type_name'].endswith('release_check_v1'))['id']==release['id']
        document=client.call('documents_get',version_id=release['data']['metadata_version_id'])
        source=next(row for row in client.call('sources_list')['sources'] if row['metadata'].get('source_type')=='workflow_release_metadata')
        versions=client.call('source_versions_list',source_id=source['id'])['versions']
        assert document['version_id']==release['data']['metadata_version_id']
        assert len(versions)==1 and versions[0]['state']=='ready'
        diagnostics=client.call('project_diagnostics_get')
        assert diagnostics['last_successful_runs']['weekly'] is None and not diagnostics['external_execution_verified']
        assert client.call('project_records_list',kind='budget_v1')['objects']==[]
    finally:client.close()
