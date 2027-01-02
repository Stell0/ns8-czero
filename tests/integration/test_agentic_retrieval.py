# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real protected-space, worker, SDK and current-generation semantic contracts."""
import asyncio
from contextlib import contextmanager, nullcontext
from copy import deepcopy
import json
import os
from pathlib import Path
import sys

import pytest
from czero_core.worker import Worker

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests')]
from agentic_retrieval.fixture import paired_fixture
from agentic_retrieval.layer import maintain,verify,validate_plan
from agentic_retrieval.runner import ReadBoundary
from c0_ingest.client import C0
from c0_ingest.errors import C0Error

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='disposable PostgreSQL required')


def test_paired_fixture_isolates_mcp_tool_counts(tmp_path, monkeypatch):
    from czero_app import mcp_metrics

    # Match full-suite collection and redirect shared writes before the fixture can import main.
    monkeypatch.setenv('CZERO_MODULE_ID', 'czero99')
    shared_path = tmp_path / 'shared-tool-counts.json'
    shared_snapshot = b'{"success": 17, "error": 3}\n'
    shared_path.write_bytes(shared_snapshot)
    monkeypatch.setattr(mcp_metrics, 'METRICS_FILE', shared_path)

    async def check():
        admin = os.environ['CZERO_TEST_DATABASE_URL']
        sources = json.loads((ROOT / 'tests/evaluation/agentic_sources.json').read_text())[:1]
        async with paired_fixture(admin, tmp_path, sources) as (raw, enriched, _):
            for fixture, successes in ((raw, 1), (enriched, 2)):
                async with fixture.mcp('reader-denial') as client:
                    for _ in range(successes):
                        result = await client.call_tool('sources_search', {
                            'space_id': fixture.space, 'query': sources[0]['product'],
                        })
                        assert not result.is_error
            assert mcp_metrics.METRICS_FILE == shared_path

        assert shared_path.read_bytes() == shared_snapshot
        for arm, successes in (('raw', 1), ('enriched', 2)):
            snapshot = tmp_path / arm / 'tool-counts.json'
            assert json.loads(snapshot.read_text()) == {'success': successes, 'error': 0}

    asyncio.run(check())


def test_paired_real_sources_readonly_semantics_idempotency_and_expired_support(tmp_path):
    async def check():
        sources=json.loads((ROOT/'tests/evaluation/agentic_sources.json').read_text())
        async with paired_fixture(os.environ['CZERO_TEST_DATABASE_URL'],tmp_path,sources) as (a,b,corpus):
            d=next(d for d in corpus if d['version']=='2' and d['product']=='Orion');c=d['chunks'][0]
            plan={'namespace':'integration-layer','records':[{'key':'navigation','title':'Orion connections',
                'synthesis':'Read the original connection settings.','classification':'extracted',
                'evidence':[{'document_id':d['id'],'generation':d['generation'],'content_hash':d['content_hash'],
                            'quote':c['body'],'chunk_id':c['chunk_id']}]}]}
            state=tmp_path/'managed.json'
            dry=await maintain(b.api_call,b.space,corpus,plan,state)
            assert not state.exists() and not dry['applied']
            await maintain(b.api_call,b.space,corpus,plan,state,apply=True)
            first=json.loads(state.read_text())
            again=await maintain(b.api_call,b.space,corpus,plan,state,apply=True)
            assert again['records'][0]['action']=='unchanged'
            assert json.loads(state.read_text())==first
            assert await a.corpus()==await b.corpus()==corpus
            state_before=state.read_bytes()
            async with b.mcp('reader-denial') as client:
                async def read(name,arguments):
                    result=await client.call_tool(name,arguments)
                    return C0.decode(name,result.model_dump(mode='json',by_alias=True,exclude_none=True))
                assert (await verify(read,b.space,corpus,plan,state))['verified_current']==1
            assert state.read_bytes()==state_before
            saved=first['records']['navigation']
            page=await b.api_call('wiki_pages_get',{'page_id':saved['id'],'space_id':b.space})
            target={'kind':'wiki_revision','target_id':page['content']['id'],
                    'content_revision':page['revision'],'namespace':'verification','space_id':b.space}
            annotation=await b.api_call('knowledge_annotations_get',target)
            authored=await b.api_call('knowledge_annotations_update',{**target,'data':{
                'value':{**annotation['value'],'status':'verified'},
                'expected_revision':annotation['revision'],'idempotency_key':'analyst-verification'}})
            with pytest.raises(RuntimeError,match='annotation_edit'):
                await maintain(b.api_call,b.space,corpus,plan,state,apply=True)
            with pytest.raises(RuntimeError,match='annotation_edit'):
                await verify(b.api_call,b.space,corpus,plan,state)
            assert state.read_bytes()==state_before and await b.api_call('knowledge_annotations_get',target)==authored
            async with b.mcp('reader-denial') as client:
                tools=(await client.list_tools()).tools
                assert all(t.annotations.read_only_hint for t in tools)
                assert 'wiki_pages_create' not in {t.name for t in tools}
                boundary=ReadBoundary(client,tools,b.space)
                result=await boundary.call('knowledge_search',{'options':{'space_id':b.space,'query':'Orion','mode':'text','rerank':'off'}})
                assert not result.is_error
            # A real supported source replacement retires old exact evidence.
            await b.request('POST','/api/v1/sources/ingest-text',{'source_id':d['id'],'title':'Changed manual',
                'body':'Orion 2 now requires a newly documented procedure.',
                'metadata':{'canonical_url':d['url'],'provenance':{'product':d['product'],'product_version':d['version'],'language':d['language']}},
                'expected_revision':1,'idempotency_key':'replacement'},b.space)
            Worker(b.db,b.app.state.jobs.registry).tick()
            with pytest.raises(C0Error,match='content_superseded'):
                await verify(b.api_call,b.space,corpus,plan,state)
            saved=first['records']['navigation']
            page=await b.api_call('wiki_pages_get',{'page_id':saved['id'],'space_id':b.space})
            annotation=await b.api_call('knowledge_annotations_get',{'kind':'wiki_revision','target_id':page['content']['id'],
                 'content_revision':page['revision'],'namespace':'verification','space_id':b.space})
            assert annotation['status']=='stale'
            assert await a.corpus()==corpus and await b.corpus()!=corpus
    asyncio.run(check())


@contextmanager
def finalized_pair(admin, checkpoint):
    from agentic_retrieval.fixture import cleanup_pair

    try:
        yield
    finally:
        if checkpoint.exists():
            cleanup_pair(admin, checkpoint)


@pytest.mark.parametrize('fail_body', [False, True], ids=['resume', 'assertion-failure'])
def test_retained_pair_resumes_exact_ids_and_ownership_checked_cleanup(tmp_path, fail_body):
    from agentic_retrieval.fixture import owned_binding
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    async def check():
        admin=os.environ['CZERO_TEST_DATABASE_URL'];checkpoint=tmp_path/'binding.json'
        sources=json.loads((ROOT/'tests/evaluation/agentic_sources.json').read_text())[:1]
        outcome = pytest.raises(AssertionError, match='synthetic assertion after checkpoint') if fail_body else nullcontext()
        with outcome, finalized_pair(admin, checkpoint):
            async with paired_fixture(admin,tmp_path/'fixture',sources,checkpoint=checkpoint) as (a,b,corpus):
                frozen=deepcopy(corpus);space=a.space
            assert checkpoint.stat().st_mode & 0o077==0
            binding=json.loads(checkpoint.read_text())
            owned_binding(admin, binding)
            names = {make_url(binding[key]).database for key in ('a_url', 'b_url')}
            assert len(names) == 2
            with pytest.raises(ValueError,match='ownership'):
                owned_binding(admin, {**binding, 'nonce':'incorrect'})
            assert not fail_body, 'synthetic assertion after checkpoint'
            async with paired_fixture(admin,tmp_path/'fixture',sources,checkpoint=checkpoint) as (a,b,corpus):
                assert corpus==frozen and a.space==b.space==space
                async with a.mcp('reader-denial') as client:
                    assert not (await client.call_tool('sources_search',{'space_id':space,'query':'Orion'})).is_error
        assert not checkpoint.exists()
        engine = create_engine(admin, hide_parameters=True)
        try:
            with engine.connect() as connection:
                remaining = connection.execute(
                    text('SELECT datname FROM pg_database WHERE datname=ANY(CAST(:names AS text[]))'),
                    {'names': sorted(names)}).scalars().all()
                assert not remaining
        finally:
            engine.dispose()
    asyncio.run(check())


@pytest.mark.parametrize('single_count,large_part',[(0,False),(101,False),(0,True)])
def test_full_inventory_and_multipart_import_keep_parent_evidence_in_both_arms(tmp_path,single_count,large_part):
    from agentic_retrieval.protocol import body_hash,grade
    async def check():
        single=json.loads((ROOT/'tests/evaluation/agentic_sources.json').read_text())[0]
        sources=[{**single,'key':'document-'+str(i),'url':single['url']+'/'+str(i)} for i in range(single_count)]
        first='First café prerequisite.\n';second='Second procedure uses port 7443.\n'
        if large_part:first+=''.join('Additional prerequisite detail '+str(i)+' café.\n' for i in range(4000))
        body=first+second;cut=len(first.encode())
        sources.append({**single,'id':'external-parent','url':single['url']+'/multipart','body':body,
            'parts':[{'start_byte':0,'end_byte':cut},{'start_byte':cut,'end_byte':len(body.encode())}]})
        async with paired_fixture(os.environ['CZERO_TEST_DATABASE_URL'],tmp_path,sources) as (a,b,corpus):
            assert len(corpus)==single_count+1 and await a.corpus()==await b.corpus()==corpus
            parent=next(d for d in corpus if d['url'].endswith('/multipart'))
            assert parent['body']==body and len(parent['parts'])==2
            assert parent['generation'] not in {c['version_id'] for c in parent['chunks']}
            assert len({c['source_id'] for c in parent['chunks']})==2
            evidence=[{'document_id':parent['id'],'url':parent['url'],'generation':parent['generation'],
                'content_hash':body_hash(body),'quote':text} for text in ('First café prerequisite.','Second procedure uses port 7443.')]
            question={'answerability':'answerable','products':[],'versions':[],'evidence_sets':[[[e] for e in evidence]]}
            calls=[]
            async with a.mcp('reader-denial') as client:
                for c in parent['chunks']:
                    result=await client.call_tool('citations_get',{'chunk_id':c['chunk_id'],'space_id':a.space})
                    calls.append({'name':'citations_get','result':result.model_dump(mode='json',by_alias=True)})
            packet={'outcome':'completed','citations':[{k:c[k] for k in ('source_id','version_id','document_id','chunk_id',
                'content_hash','source_hash','start_offset','end_offset')} for c in parent['chunks']]}
            assert grade(question,packet,calls,corpus)['complete_evidence'] is True
    asyncio.run(check())
