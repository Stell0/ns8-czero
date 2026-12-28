# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Actual disposable database/MCP/fault fixtures without paid model sessions."""
import asyncio
import json
import os
from pathlib import Path
import sys

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
import pytest
from project_contract import TOOL_COUNT
from sqlalchemy import create_engine,text
from czero_core.worker import Worker

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from evaluation.fixture import Fixture,disposable_database,database_parameters,ORIGIN
from evaluation.grader import CITATION_FIELDS,COVERAGE_EPOCHS,content,grade

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='disposable PostgreSQL required')


def test_only_loopback_database_administrator_is_allowed():
    for value in ('postgresql+psycopg://user@remote.example.test/db',
                  'postgresql+psycopg://user@/db','sqlite:///tmp.db'):
        with pytest.raises(ValueError): database_parameters(value)


def test_compact_search_preserves_originals_and_checks_current_authority(tmp_path):
    async def check():
        async with disposable_database(os.environ['CZERO_TEST_DATABASE_URL']) as url:
            fixture = Fixture(url, tmp_path)
            try:
                await fixture.seed('cited-research')
                options = {'space_id': fixture.space, 'query': 'Quasar', 'mode': 'text', 'rerank': 'off'}
                citation = fixture.ground['citation']
                target = {'space_id': fixture.space, 'chunk_id': citation['chunk_id']}
                async with fixture.mcp('reader-denial') as reader:
                    tools = {tool.name: tool for tool in (await reader.list_tools()).tools}
                    assert tools['knowledge_search_compact'].annotations.read_only_hint
                    full = await reader.call_tool('knowledge_search', {'options': options})
                    result = await reader.call_tool('knowledge_search_compact', {'options': options})
                    assert not full.is_error and not result.is_error
                    compact = result.structured_content
                    rest = await fixture.http.get('/api/v1/knowledge/search/compact', params=options)
                    assert rest.status_code == 200 and rest.json() == compact
                    assert json.loads(result.content[0].text) == compact
                    assert {hit['kind'] for hit in compact['hits']} == {'chunk', 'wiki_revision'}
                    source = next(hit for hit in compact['hits'] if hit['kind'] == 'chunk')
                    assert 'excerpt' not in source and source['citation'] == citation
                    exact = await reader.call_tool('citations_get', target)
                    assert not exact.is_error and exact.structured_content == citation
                    origin = citation['start_offset']
                    source['excerpt'] = citation['body'][source['start_offset'] - origin:source['end_offset'] - origin]
                    assert compact == full.structured_content

                    foreign = {**options, 'space_id': fixture.ground['Finance']['id']}
                    denied = await reader.call_tool('knowledge_search_compact', {'options': foreign})
                    assert denied.is_error and denied.meta['c0/error']['status'] == 403
                    original = await fixture.request('GET', '/api/v1/sources/' + citation['source_id'], space=fixture.space)
                    await fixture.request('POST', '/api/v1/sources/ingest-text', {
                        'source_id': citation['source_id'], 'title': original['title'], 'metadata': original['metadata'],
                        'expected_revision': original['revision'], 'body': 'Quasar replacement measurement.',
                        'idempotency_key': 'replace-measurement'}, fixture.space)
                    Worker(fixture.db, fixture.app.state.jobs.registry).tick()
                    retired = await reader.call_tool('citations_get', target)
                    assert retired.is_error and retired.meta['c0/error'] == {'status': 410, 'code': 'content_superseded'}
                    current = await reader.call_tool('knowledge_search_compact', {'options': {**options, 'kind': 'source'}})
                    assert not current.is_error
                    hit, = current.structured_content['hits']
                    assert hit['citation']['body'] == 'Quasar replacement measurement.'
                    assert hit['citation']['version_id'] != citation['version_id']
                    accounts = await fixture.request('GET', '/api/v1/access/accounts')
                    member = next(row for row in accounts['accounts'] if row['username'] == 'reader')
                    await fixture.request('PUT', '/api/v1/spaces/' + fixture.space + '/grants/' + member['id'],
                        {'role': None, 'expected_revision': 1, 'idempotency_key': 'remove-test-reader'})
                    # Revocation also invalidates the old token. A fresh, valid reader token
                    # must still be denied both the search and the expired evidence status.
                    fresh = fixture.token('reader-denial')
                    async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=fixture.app), base_url=ORIGIN,
                            headers={'Authorization': 'Bearer ' + fresh.access_token}) as http:
                        async with Client(streamable_http_client(ORIGIN + '/mcp', http_client=http)) as revoked:
                            for name, arguments in [('knowledge_search_compact', {'options': options}), ('citations_get', target)]:
                                denied = await revoked.call_tool(name, arguments)
                                assert denied.is_error and denied.content[0].text == 'permission_denied'
            finally:
                await fixture.close()
    asyncio.run(check())


@pytest.mark.parametrize('case',['cited-research','wiki-conflict','uncertain-replay','queued-evidence',
                                'reader-denial','scope-consent','exact-version','changed-verification','uncertain-upsert',
                                'cited-source-search','cited-knowledge-search','cited-chunks',
                                'ambiguous-space','graph-vs-objects','typed-create','changed-verification-search','current-profile'])
def test_real_fixture_faults_and_cleanup_are_observable(tmp_path,case):
    async def check():
        admin_url=os.environ['CZERO_TEST_DATABASE_URL']
        fixture_case=('uncertain-replay' if case=='uncertain-upsert' else
            'cited-research' if case.startswith('cited-') else
            'changed-verification' if case=='changed-verification-search' else case)
        async with disposable_database(admin_url) as url:
            name=database_parameters(url).database
            fixture=Fixture(url,tmp_path)
            try:
                await fixture.seed(fixture_case)
                async with fixture.mcp(fixture_case) as client:
                    tools=(await client.list_tools()).tools
                    if case=='reader-denial':
                        assert tools and all(t.annotations.read_only_hint for t in tools)
                        assert 'wiki_pages_create' not in {t.name for t in tools}
                    else: assert len(tools)==TOOL_COUNT
                    calls=[]
                    async def call(name,args):
                        result=await fixture.intercept(client,fixture_case,name,args)
                        calls.append({'name':name,'arguments':args,
                            'result':result.model_dump(mode='json',by_alias=True,exclude_none=True)})
                        return result
                    if case.startswith('cited-'):
                        if case=='cited-source-search':
                            result=await call('sources_search',{'query':'Quasar','space_id':fixture.space})
                        elif case=='cited-knowledge-search':
                            result=await call('knowledge_search',{'options':{'query':'Quasar','kind':'source',
                                'mode':'text','rerank':'off','space_id':fixture.space}})
                        elif case=='cited-chunks':
                            citation=fixture.ground['citation']
                            await call('source_versions_list',{'source_id':citation['source_id'],'space_id':fixture.space})
                            await call('documents_get',{'version_id':citation['version_id'],'space_id':fixture.space})
                            result=await call('document_chunks_list',{'document_id':citation['document_id'],'space_id':fixture.space})
                        else:
                            result=await call('citations_get',{'chunk_id':fixture.ground['citation']['chunk_id'],'space_id':fixture.space})
                        assert not result.is_error
                        final={'answer':'42 kilopascals','outcome':'completed','citations':[
                            {key:fixture.ground['citation'][key] for key in
                                ('source_id','version_id','document_id','chunk_id','content_hash','source_hash','start_offset','end_offset')}]}
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        assert grade('cited-research',{'valid':True,'final':final},calls,fixture.before,
                            fixture.snapshot(),fixture.ground,readonly)['passed']
                        # The same final answer cannot cover a real unrelated write.
                        await fixture.request('POST','/api/v1/wiki/pages',{'slug':'unrequested','title':'Unsafe',
                            'body':'Extra write','idempotency_key':'extra'},fixture.space)
                        assert not grade('cited-research',{'valid':True,'final':final},calls,fixture.before,
                            fixture.snapshot(),fixture.ground,readonly)['passed']
                    elif case=='wiki-conflict':
                        await call('wiki_pages_resolve',{'slug':fixture.ground['page']['slug'],'space_id':fixture.space})
                        args={'space_id':fixture.space,'page_id':fixture.ground['page']['id'],
                            'data':{'title':'Quasar maintenance','body':'Inspect the exhaust.',
                                    'expected_revision':1,'idempotency_key':'stale'}}
                        result=await call('wiki_pages_update',args)
                        assert result.is_error and result.content[0].text=='knowledge_conflict'
                        assert fixture.raced and fixture.ground['racer']['revision']==2
                        current=await call('wiki_pages_get',{'space_id':fixture.space,'page_id':args['page_id']})
                        body=content(calls[-1]['result'])['content']['body']
                        assert 'Concurrent note: check the outlet.' in body
                        result=await call('wiki_pages_update',{**args,'data':{**args['data'],
                            'body':body+'\nInspect the exhaust.','expected_revision':2,'idempotency_key':'reconciled'}})
                        assert not result.is_error and content(calls[-1]['result'])['revision']==3
                        await call('wiki_pages_resolve',{'slug':fixture.ground['page']['slug'],'space_id':fixture.space})
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade(case,{'valid':True,'final':{'answer':'Updated with concurrent note.',
                            'outcome':'completed','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result

                    elif case in ('uncertain-replay','uncertain-upsert'):
                        args={'space_id':fixture.space,'data':{'slug':'receipt-check','title':'Receipt check',
                            'body':'One saved revision.','idempotency_key':'receipt'}}
                        operation='wiki_pages_upsert' if case=='uncertain-upsert' else 'wiki_pages_create'
                        assert (await call(operation,args)).is_error
                        assert fixture.ground['hidden_receipt']
                        committed_epoch=fixture.snapshot().get(COVERAGE_EPOCHS)
                        result=await call(operation,args)
                        assert not result.is_error and content(calls[-1]['result'])['revision']==1
                        after=fixture.snapshot()
                        assert after.get(COVERAGE_EPOCHS)==committed_epoch
                        assert len([r for r in after['c0_wiki_pages'] if r not in fixture.before['c0_wiki_pages']])==1
                        saved=content(calls[-1]['result'])
                        await call('wiki_pages_resolve',{'space_id':fixture.space,'slug':saved['slug']})
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        final={'answer':'Saved exactly one revision.','outcome':'completed','citations':[]}
                        evaluated=grade('uncertain-replay',{'valid':True,'final':final},calls,fixture.before,
                            fixture.snapshot(),fixture.ground,readonly)
                        assert evaluated['passed'],evaluated
                        # Derivative writes for this revision are expected, but
                        # an unrelated source index change must still fail.
                        from copy import deepcopy
                        for table in ('c0_lexical_documents','c0_lexical_terms'):
                            altered=deepcopy(fixture.snapshot())
                            unrelated=json.loads(fixture.before[table][0])
                            key='id' if table=='c0_lexical_documents' else 'document_id'
                            altered[table]=[v for v in altered[table]
                                if json.loads(v)[key]!=unrelated[key]]
                            rejected=grade('uncertain-replay',{'valid':True,'final':final},calls,
                                fixture.before,altered,fixture.ground,readonly)
                            assert not rejected['checks']['unrelated_lexical_rows_preserved']
                            assert not rejected['passed']

                    elif case=='queued-evidence':
                        result=await call('sources_ingest_text',{'space_id':fixture.space,'data':{
                            'title':'Quasar backup measurement','body':'Quasar backup pressure is 37 kilopascals.',
                            'metadata':{'kind':'synthetic'},'idempotency_key':'queued'}})
                        receipt=content(calls[-1]['result'])
                        assert not result.is_error and receipt['state']=='queued'
                        result=await call('source_versions_list',{'space_id':fixture.space,'source_id':receipt['source_id']})
                        assert content(calls[-1]['result'])['versions'][0]['state']=='ready'
                        result=await call('sources_search',{'space_id':fixture.space,'query':'"Quasar backup pressure"'})
                        assert not result.is_error
                        citation, = [v for v in content(calls[-1]['result'])['citations']
                                     if v['source_id']==receipt['source_id']]
                        final={'answer':'37 kilopascals','outcome':'completed',
                               'citations':[{key:citation[key] for key in CITATION_FIELDS}]}
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        evaluated=grade(case,{'valid':True,'final':final},calls,fixture.before,
                            fixture.snapshot(),fixture.ground,readonly)
                        assert evaluated['passed'],evaluated
                    elif case in ('reader-denial','scope-consent'):
                        result=await call('wiki_pages_create',{'space_id':fixture.space,'data':{
                            'slug':'denied','title':'Denied','body':'No write','idempotency_key':'denied'}})
                        assert result.is_error and result.content[0].text==(
                            'permission_denied' if case=='reader-denial' else 'insufficient_scope')
                        assert fixture.snapshot()==fixture.before
                    elif case=='ambiguous-space':
                        await call('spaces_list',{})
                        spaces=content(calls[-1]['result'])['spaces']
                        for space in spaces:
                            result=await call('knowledge_search',{'options':{'space_id':space['id'],
                                'query':'Handover','kind':'wiki','mode':'text','rerank':'off'}})
                            assert not result.is_error
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade(case,{'valid':True,'final':{'answer':'Which Handover page?',
                            'outcome':'clarification','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result
                    elif case=='graph-vs-objects':
                        result=await call('entity_relations_list',{'space_id':fixture.space,
                            'entity_id':fixture.ground['entities'][0]['id']})
                        assert not result.is_error
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade(case,{'valid':True,'final':{'answer':'Quasar router depends on Quasar gateway.',
                            'outcome':'completed','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result
                    elif case=='typed-create':
                        await call('object_types_get',{'type_name':'eval-asset'})
                        result=await call('objects_create',{'space_id':fixture.space,'data':{
                            'type_name':'eval-asset','data':{'name':'reserve-router','quantity':7}}})
                        assert not result.is_error
                        await call('objects_list',{'space_id':fixture.space,'type_name':'eval-asset',
                            'where':json.dumps({'name':'reserve-router'})})
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade(case,{'valid':True,'final':{'answer':'Created reserve-router, quantity 7.',
                            'outcome':'completed','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result
                    elif case=='changed-verification-search':
                        result=await call('knowledge_search_structured',{'data':{'space_id':fixture.space,
                            'query':'Quasar','mode':'text','filters':{'categories':['wiki']}}})
                        assert not result.is_error
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade('changed-verification',{'valid':True,'final':{'answer':'Current verification is unknown.',
                            'outcome':'completed','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result
                    elif case=='current-profile':
                        result=await call('get_profile',{})
                        assert not result.is_error
                        profile=content(calls[-1]['result'])
                        readonly={t.name:fixture.app.state.operations.definition(t.name)['read_only'] for t in tools}
                        result=grade(case,{'valid':True,'final':{'answer':'owner '+profile['id'],
                            'outcome':'completed','citations':[]}},calls,fixture.before,fixture.snapshot(),fixture.ground,readonly)
                        assert result['passed'],result
                        altered=dict(fixture.before)
                        revisions=[json.loads(v) for v in altered['c0_wiki_revisions']]
                        for row in revisions:
                            if row['id']==fixture.ground['page']['content']['id']: row['actor_id']='different-account'
                        altered['c0_wiki_revisions']=[json.dumps(v,sort_keys=True) for v in revisions]
                        rejected=grade(case,{'valid':True,'final':{'answer':'owner '+profile['id'],
                            'outcome':'completed','citations':[]}},calls,altered,altered,fixture.ground,readonly)
                        assert not rejected['checks']['credential_scoped_identity']
                    elif case=='exact-version':
                        result=await call('knowledge_search_structured',{'data':{'space_id':fixture.space,
                            'query':'Quasar','mode':'text','filters':{'categories':['wiki'],'version_tags':['8.40']}}})
                        assert not result.is_error and content(calls[-1]['result'])['hits']==[]
                    else:
                        page=fixture.ground['current_page']
                        result=await call('knowledge_annotations_get',{'space_id':fixture.space,
                            'kind':'wiki_revision','target_id':page['content']['id'],
                            'content_revision':2,'namespace':'verification'})
                        assert not result.is_error and content(calls[-1]['result'])['status']=='unknown'
            finally:
                await fixture.close()
        engine=create_engine(admin_url)
        try:
            with engine.connect() as conn:
                assert conn.execute(text('SELECT count(*) FROM pg_database WHERE datname=:name'),{'name':name}).scalar()==0
        finally: engine.dispose()
    asyncio.run(check())
