# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json,os
from types import SimpleNamespace
from uuid import UUID
import httpx2
import pytest
from sqlalchemy import event, text
from czero_core.current_content import ContentSuperseded
from czero_core.embeddings import EmbeddingStore
from czero_core.providers import SystemOneClient,ScorerSettings
from czero_core.retrieval import SearchService,SearchLimits
from czero_core.knowledge import KnowledgeService
from czero_core.structured import StructuredFilters, StructuredSearchService
from test_embeddings import indexed,search,wiki,sources,access
from test_sources import execute, upload
from test_spaces import create, spaces
from test_wiki import create_page,create_entity

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='isolated PostgreSQL required')


def configured(indexed,**kwargs):
    store,fixtures,_=indexed
    service=SearchService(store.database,fixtures[1][0].access,embedding_client=store.client,**kwargs)
    return service,fixtures[1]


@pytest.mark.parametrize(('mode', 'query', 'expected_batches'), [
    ('text', '"alpha evidence"', 1),
    ('semantic', '"alpha paraphrase"', 1),
    ('semantic', '"alpha evidence"', 1),
])
def test_search_batches_current_source_citations_in_rank_order(spaces, indexed, mode, query, expected_batches):
    store, (_, wiki, sources), _ = indexed
    service, _ = configured(indexed)
    space = UUID(create(spaces)['id'])
    service = service.in_space(space)
    actor = wiki[1]
    selected_sources = (sources[0].in_space(space), *sources[1:])
    selected_wiki = (wiki[0].in_space(space), *wiki[1:])
    page = create_page(selected_wiki, body='alpha evidence Wiki')
    marker = upload(sources, data=b'alpha evidence Shared only')
    execute(sources, 'source.extract', marker['id'])
    originals = {}
    for body in ('alpha evidence café ' * 220 + '東京', 'alpha evidence short source'):
        version = upload(selected_sources, data=body.encode())
        execute(selected_sources, 'source.extract', version['id'])
        document = selected_sources[0].document(actor, version['id'])
        originals[str(document['id'])] = body

    with store.database.engine.begin() as connection:
        store._index_batch(connection)
        ranked_lines = connection.execute(text('''SELECT id,'chunk' AS kind,
                ts_rank_cd(search_vector, websearch_to_tsquery('simple', :query)) AS score
            FROM c0_chunks WHERE space_id=:space
            UNION ALL
            SELECT id,'wiki_revision',ts_rank_cd(search_vector, websearch_to_tsquery('simple', :query))
            FROM c0_wiki_revisions WHERE id=:wiki ORDER BY score DESC,kind,id'''),
            {'space': space, 'query': query, 'wiki': page['content']['id']}).mappings().all()
        nearest = service.embeddings.nearest(connection, [1, 0, 0], kind='all')

    batches = []
    def observe(connection, cursor, statement, params, context, executemany):
        if 'c.id AS chunk_id' in statement:
            batches.append((params['space'], list(map(str, params['ids']))))

    event.listen(store.database.engine, 'before_cursor_execute', observe)
    try:
        result = service.search(actor, query, mode=mode)
        evidence_batches, batches = batches, []
        wiki_only = service.search(actor, query, mode=mode, kind='wiki')
    finally:
        event.remove(store.database.engine, 'before_cursor_execute', observe)

    assert result['retrieval_method'] == wiki_only['retrieval_method'] == mode
    assert not result['fallback_reasons']
    hits = result['hits']
    assert {h['kind'] for h in hits} == {'chunk', 'wiki_revision'}
    assert [h['id'] for h in wiki_only['hits']] == [page['content']['id']]
    source_hits = [h for h in hits if h['kind'] == 'chunk']
    assert len(source_hits) >= 3
    assert all(h['resource_id'] != str(marker['source_id']) for h in source_hits)
    if mode == 'text':
        expected = [(str(row['id']), row['score']) for row in ranked_lines if row['score'] > 0]
        assert result['lexical_strategy'] == 'websearch'
    else:
        expected = [(str(row['source_chunk_id'] or page['content']['id']), 1. - row['distance'])
                    for row in nearest]
    assert [h['id'] for h in hits] == [key for key, _ in expected]
    assert [h['score'] for h in hits] == pytest.approx([score for _, score in expected])
    for hit in source_hits:
        citation = selected_sources[0].citation(actor, hit['id'])
        assert hit['citation'] == {key: str(value) if isinstance(value, UUID) else value
                                   for key, value in citation.items()}
        original = originals[hit['citation']['document_id']]
        assert original[hit['start_offset']:hit['end_offset']] == hit['excerpt']
    assert any(h['start_offset'] > 0 for h in source_hits)
    assert not batches  # Wiki-only (or empty strict lexical) needs no source citations.
    lexical_ids = [str(row['id']) for row in ranked_lines if row['kind'] == 'chunk' and row['score'] > 0] if mode == 'text' else []
    semantic_ids = [h['id'] for h in source_hits] if mode == 'semantic' else []
    assert len(evidence_batches) == expected_batches, evidence_batches
    assert evidence_batches == [(space, ids) for ids in (lexical_ids, semantic_ids) if ids]


def test_semantic_paraphrase_hybrid_and_wiki_chunk_aggregation_keep_revision_identity(indexed):
    service,wiki=configured(indexed);store,_,_=indexed
    alpha=create_page(wiki,title='First',body='alpha '*1000)
    beta=create_page(wiki,title='Second',body='beta vehicle maintenance')
    with store.database.engine.begin() as c:store._index_batch(c)
    assert service.search(wiki[1],'automobile',mode='text')['hits']==[]
    result=service.search(wiki[1],'automobile',mode='semantic',limit=1)
    assert result['retrieval_method']=='semantic' and result['hits'][0]['id']==beta['content']['id']
    result=service.search(wiki[1],'alpha',mode='hybrid')
    assert result['retrieval_method']=='hybrid' and result['hits'][0]['id']==alpha['content']['id']
    assert len({h['id'] for h in result['hits']})==len(result['hits'])==2
    hit=result['hits'][0]
    assert alpha['content']['body'][hit['start_offset']:hit['end_offset']]==hit['excerpt']
    assert hit['wiki']['revision_id']==alpha['content']['id']


def test_embedding_missing_rate_limit_and_model_mismatch_preserve_text_results(indexed):
    service,wiki=configured(indexed);store,_,_=indexed
    create_page(wiki,body='alpha evidence')
    before=service.search(wiki[1],'alpha',mode='text')['hits']
    assert service.search(wiki[1],'alpha',mode='hybrid')['fallback_reason']=='embedding_index_not_ready'
    with store.database.engine.begin() as c:store._index_batch(c)
    for response,reason in [(httpx2.Response(429),'embedding_rate_limited'),
                            (httpx2.Response(200,json={'model':'wrong','data':[]}),'embedding_invalid_response')]:
        store.client._transport=httpx2.MockTransport(lambda _:response)
        fallback=service.search(wiki[1],'alpha',mode='hybrid')
        assert fallback['hits']==before and fallback['retrieval_method']=='text' and fallback['fallback_reason']==reason


@pytest.mark.parametrize('mode', ['semantic', 'hybrid'])
@pytest.mark.parametrize('structured', [False, True])
@pytest.mark.parametrize('scorer_mode', ['rerank', 'filter'])
def test_wiki_replacement_after_semantic_selection(indexed, monkeypatch, mode, structured, scorer_mode):
    store, _, _ = indexed
    recorded = []

    def score(query, candidates):
        assert store.database.engine.pool.checkedout() == 0
        recorded.extend(candidate['text'] for candidate in candidates)
        return {'scores': {candidate['id']: float('Replacement' in candidate['text']) for candidate in candidates},
                'usage': {}, 'truncated_candidates': 0}

    scorer = SimpleNamespace(score=score, settings=SimpleNamespace(threshold=.5))
    scorer_options = {'scorer': scorer, 'scorer_mode': scorer_mode}
    service, wiki = configured(indexed, **scorer_options)
    pages, actor, *_ = wiki
    page = create_page(wiki, body='Initial vehicle evidence')
    with store.database.engine.begin() as connection:
        store._index_batch(connection)
    if structured:
        service = StructuredSearchService(store.database, pages.access, embedding_client=store.client, **scorer_options)
        options = {'filters': StructuredFilters(categories=['wiki'])}
    else:
        options = {'kind': 'wiki'}
    query = 'automobile'
    assert service.search(actor, query, mode='text', rerank='off', **options)['hits'] == []
    assert service.search(actor, query, mode=mode, rerank='off', **options)['hits'][0]['id'] == page['content']['id']

    nearest = EmbeddingStore.nearest
    published = []

    def publish_after_selection(self, connection, *args, **kwargs):
        rows = nearest(self, connection, *args, **kwargs)
        if not published:
            assert rows and rows[0]['wiki_chunk_id'] is not None
            published.append(pages.update_page(actor, page['id'], page['title'], 'Replacement vehicle evidence',
                expected_revision=1, idempotency_key='semantic-replacement'))
        return rows

    monkeypatch.setattr(EmbeddingStore, 'nearest', publish_after_selection)
    with pytest.raises(ContentSuperseded):
        service.search(actor, query, mode=mode, **options)
    assert recorded == []

    with store.database.engine.begin() as connection:
        store._index_batch(connection)
    current = service.search(actor, query, mode=mode, **options)
    assert current['fallback_reasons'] == []
    assert current['retrieval_method'] == f'{mode}+{scorer_mode}'
    assert current['hits'][0]['id'] == published[0]['content']['id']
    assert current['hits'][0]['excerpt'] == 'Replacement vehicle evidence'
    assert recorded == [page['title'] + '\nReplacement vehicle evidence']


@pytest.mark.parametrize('model',['gpt-6-luna'])
def test_scorer_rerank_filter_and_outage_keep_ordinary_ranking(indexed,model):
    service,wiki=configured(indexed)
    create_page(wiki,title='Low',body='alpha')
    wanted=create_page(wiki,title='Wanted',body='alpha useful context')
    settings=ScorerSettings('https://score.example.test/v1/decisions',model,threshold=.7)
    def reply(request):
        body=json.loads(request.content)
        return httpx2.Response(200,json={'model':model,'answers':[
            {'name':'r'+str(i),'type':'predicate','probability':.9 if 'Wanted' in c['text'] else .1}
            for i,c in enumerate(json.loads(body['input'])['candidates'])]})
    service.scorer=SystemOneClient(settings,transport=httpx2.MockTransport(reply));service.scorer_mode='filter'
    ordinary=service.search(wiki[1],'alpha',mode='text',rerank='off')['hits']
    reranked=service.search(wiki[1],'alpha',mode='text',rerank='rerank')
    assert reranked['hits'][0]['id']==wanted['content']['id'] and reranked['scored_count']==2
    assert reranked['hits'][0]['relevance_score']==.9
    filtered=service.search(wiki[1],'alpha',mode='text',rerank='filter')
    assert [h['id'] for h in filtered['hits']]==[wanted['content']['id']]
    service.scorer._transport=httpx2.MockTransport(lambda _:httpx2.Response(503,text='untrusted secret body'))
    fallback=service.search(wiki[1],'alpha',mode='text',rerank='filter')
    assert fallback['hits']==ordinary and fallback['fallback_reason']=='systemone_unavailable'


def test_graph_context_uses_existing_bounded_current_role_service(indexed):
    service,wiki=configured(indexed)
    page=create_page(wiki,body='alpha linked evidence')
    root=create_entity(wiki,label='Inventory root');other=create_entity(wiki,label='Inventory leaf')
    knowledge=KnowledgeService(service.database,wiki[0].access)
    try:
        knowledge.link_entity(wiki[1],root['id'],'page',page['id'],idempotency_key='link')
        knowledge.add_relation(wiki[1],root['id'],other['id'],'related-to',idempotency_key='relation')
        result=service.search(wiki[1],'alpha',mode='text',graph_depth=1)
        assert result['retrieval_method']=='text+graph' and result['fallback_reason'] is None and len(result['graphs'])==1
        assert len(result['graphs'][0]['nodes'])==2 and len(result['graphs'][0]['references'])==1
    finally:
        with service.database.engine.begin() as c:
            c.execute(text('DELETE FROM c0_entity_links WHERE entity_id=:id'),{'id':root['id']})
            c.execute(text('DELETE FROM c0_relations WHERE source_id=:id'),{'id':root['id']})


def test_request_overrides_cannot_raise_caps_or_enable_disabled_scoring(indexed):
    service,wiki=configured(indexed,limits=SearchLimits(max_limit=1,candidates=4,graph_depth=0,scorer_candidates=1))
    create_page(wiki,body='alpha');create_page(wiki,body='alpha')
    assert len(service.search(wiki[1],'alpha',mode='text')['hits'])==1
    for options in ({'limit':2},{'graph_depth':1},{'rerank':'rerank'}):
        with pytest.raises(ValueError):service.search(wiki[1],'alpha',**options)


def test_revocation_during_scoring_is_denied_and_network_has_no_held_db_connection(indexed):
    from uuid import uuid4
    from czero_core.identity import Actor,Role,PermissionDenied
    from test_access import record_unadmitted,account_named
    service,wiki=configured(indexed);acl=wiki[0].access
    create_page(wiki,body='alpha')
    record_unadmitted(acl,uuid4(),'scored-reader');member=account_named(acl,wiki[1],'scored-reader')
    acl.set_role(wiki[1],member['id'],Role.READER)
    def reply(request):
        assert service.database.engine.pool.checkedout()==0
        acl.set_role(wiki[1],member['id'],None)
        body=json.loads(request.content)
        return httpx2.Response(200,json={'model':'gpt-6-luna','answers':[{'name':q['name'],'type':'predicate','probability':.9} for q in body['questions']]})
    service.scorer=SystemOneClient(ScorerSettings('https://score.example.test/v1/decisions','gpt-6-luna'),transport=httpx2.MockTransport(reply))
    service.scorer_mode='rerank'
    with pytest.raises(PermissionDenied):service.search(Actor(member['id'],Role.READER),'alpha',mode='text')


def test_graph_label_match_with_no_evidence_hits_handles_empty_uuid_filters(indexed):
    service,wiki=configured(indexed)
    root=create_entity(wiki,label='Unique graph entity')
    result=service.search(wiki[1],'Unique graph entity',mode='text',graph_depth=1)
    assert result['hits']==[] and result['fallback_reason'] is None
    assert result['graphs'][0]['root']==root['id']

@pytest.mark.parametrize('selection',['rerank','filter'])
def test_empty_candidates_complete_scoring_without_network(indexed,selection):
    service,wiki=configured(indexed)
    def unexpected(_):pytest.fail('Empty retrieval must not call the scorer')
    service.scorer=SystemOneClient(ScorerSettings('https://score.example.test/v1/decisions','gpt-6-luna'),transport=httpx2.MockTransport(unexpected))
    service.scorer_mode='filter'
    result=service.search(wiki[1],'nonexistentuniqueterm',mode='text',rerank=selection)
    assert result['hits']==[] and result['retrieval_method']=='text+'+selection
    assert result['scored_count']==0 and result['fallback_reason'] is None
