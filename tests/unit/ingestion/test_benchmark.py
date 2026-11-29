# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import copy
import hashlib
import json
import pytest
from c0_ingest.client import C0
from c0_ingest.errors import C0Error
from c0_benchmark import (check_corpus,comparator_result,effective,experiment,metrics,
                          normalize,percentile,snapshot,summarize,validate_questions)


def question():
    return {'id':'q1','text':'How to configure?', 'language':'en','answerability':'answerable',
        'products':['Product'],'versions':['8'],'split':'held_out','confidence':'provisional',
        'label_provenance':'Analyst read the original and retained body before retrieval',
        'relevant':[{'url':'a','content_hash':'hash-a','passages':[['alpha','alternative alpha'],['beta']]},
                    {'url':'b','content_hash':'hash-b','passages':[['gamma']]}]}


def test_hand_computable_multiple_documents_duplicates_missing_and_evidence():
    chunks=[{'url':'x','body':'noise'},{'url':'a','body':'alpha'}, {'url':'a','body':'beta'},{'url':'b','body':'gamma'}]
    docs=[{'url':u,'product':'Product','version':'8'} for u in ('x','a','b')]
    m=metrics(question(),chunks,docs)
    assert m['hit_at_1']==0 and m['hit_at_5']==m['hit_at_10']==1
    assert m['recall_at_5']==m['recall_at_10']==1 and m['mrr_at_10']==.5
    assert m['duplicate_document_rate']==.25 and m['evidence_coverage']==1 and m['complete_evidence']==1
    m=metrics(question(),chunks[:2],docs[:2])
    assert m['recall_at_5']==.5 and m['evidence_coverage']==pytest.approx(1/3)
    m=metrics(question(),[],[])
    assert m['recall_at_10']==m['mrr_at_10']==0 and m['duplicate_document_rate']==0


def test_unanswerable_excludes_recall_and_metadata_errors_are_not_abstention():
    q={**question(),'answerability':'unanswerable','relevant':[]}
    m=metrics(q,[{'url':'x','body':'noise'}],[{'url':'x','product':'Other','version':'14'}])
    assert m['recall_at_5'] is None and m['mrr_at_10'] is None
    assert m['wrong_product_hits']==m['wrong_version_hits']==m['returned_documents']==1


def test_normalization_deduplicates_parent_and_rejects_old_or_foreign_evidence():
    source={'s':{'id':'parent','url':'a','version_id':'v'}}
    hit={'kind':'chunk','id':'c1','citation':{'source_id':'s','version_id':'v','body':'alpha'}}
    chunks,docs=normalize({'hits':[hit,{**hit,'id':'c2'}]},source)
    assert len(chunks)==2 and len(docs)==1 and docs[0]['rank']==1
    for changed in ({'source_id':'foreign'},{'version_id':'old'}):
        with pytest.raises(C0Error,match='outside_corpus'):
            normalize({'hits':[{**hit,'citation':{**hit['citation'],**changed}}]},source)
    with pytest.raises(C0Error,match='unexpected_hit_kind'):normalize({'hits':[{'kind':'wiki_revision'}]},source)


def test_supporting_passages_add_evidence_without_inflating_document_rank_or_duplicates():
    source={'s':{'id':'parent','url':'a','version_id':'v'}}
    primary={'kind':'chunk','id':'c1','citation':{'source_id':'s','version_id':'v','body':'alpha'}}
    support={'kind':'chunk','id':'c2','citation':{'source_id':'s','version_id':'v','body':'beta'}}
    chunks,docs=normalize({'hits':[{**primary,'supporting_passages':[support]}]},source)
    assert len(chunks)==2 and len(docs)==1 and docs[0]['rank']==1
    assert chunks[1]['supporting'] and chunks[1]['body']=='beta'
    q=question();q['relevant']=q['relevant'][:1]
    m=metrics(q,chunks,[{**docs[0],'product':'Product','version':'8'}])
    assert m['complete_evidence']==1 and m['duplicate_document_rate']==0
    bad={**support,'citation':{**support['citation'],'version_id':'expired'}}
    with pytest.raises(C0Error,match='outside_corpus'):
        normalize({'hits':[{**primary,'supporting_passages':[bad]}]},source)


def test_labels_require_current_hashes_and_actual_passages():
    manifest={'documents':[{'url':u,'content_hash':'hash-'+u} for u in ('a','b')]}
    bodies={'a':'alpha alternative alpha beta','b':'gamma'}
    validate_questions([question()],manifest,bodies)
    for field,value in [('content_hash','old'),('passages',[['invented']])]:
        q=question();q['relevant'][0][field]=value
        with pytest.raises(ValueError):validate_questions([q],manifest,bodies)
    with pytest.raises(ValueError,match='question_schema'):validate_questions([question(),question()],manifest,bodies)


def test_drift_fallback_and_percentile():
    check_corpus({'hash':'same'},{'hash':'same'})
    with pytest.raises(C0Error,match='corpus_drift'):check_corpus({'hash':'old'},{'hash':'new'})
    assert effective({'retrieval_method':'hybrid+rerank','fallback_reason':None},'hybrid','rerank')
    assert not effective({'retrieval_method':'text','fallback_reason':'provider_unavailable'},'semantic','off')
    assert not effective({'retrieval_method':'text','fallback_reason':None},'semantic','off')
    assert percentile(list(range(1,21)),.95)==19 and percentile([], .5) is None


def test_repeat_timings_do_not_inflate_quality_n_or_count_fallback():
    row={'status':'measured','answerability':'answerable','split':'held_out','repetition':0,'latency_ms':10,
         'metrics':metrics(question(),[],[])}
    result=summarize([row,{**row,'repetition':1,'latency_ms':20},{**row,'status':'fallback'}])
    assert result['all/answerable']['questions']==1 and result['all/answerable']['latency_samples']==2
    assert result['all/answerable']['p95_ms']==20 and result['development/answerable']['questions']==0


def test_comparator_requires_exact_corpus_and_hashes():
    corpus={'hash':'frozen','documents':[{'id':'a','url':'a','content_hash':'hash-a'}]}
    response={'corpus_hash':'frozen','question_id':'q1','hits':[{'url':'a','content_hash':'hash-a','chunk_id':'c','body':'alpha'}]}
    assert comparator_result(response,corpus,'q1')[1][0]['id']=='a'
    bad=copy.deepcopy(response);bad['hits'][0]['content_hash']='different'
    with pytest.raises(C0Error,match='comparator_corpus_mismatch'):comparator_result(bad,corpus,'q1')
    with pytest.raises(C0Error,match='binding_mismatch'):comparator_result(response,corpus,'q2')


def test_authorization_failure_is_not_a_zero_hit_or_text_fallback(tmp_path,monkeypatch):
    import c0_benchmark as benchmark
    manifest={'documents':[],'hash':'empty'}
    monkeypatch.setattr(benchmark,'snapshot',lambda c:(manifest,{},{}))
    monkeypatch.setattr(benchmark,'validate_questions',lambda *args:None)
    class Client:
        def call(self,name,**kwargs):
            if name=='knowledge_index_status':return {'configured':False}
            raise C0Error('permission_denied')
    config={'modes':[{'mode':'text','rerank':'off'}],'repetitions':1,'limit':10,'max_queries':1}
    with pytest.raises(C0Error,match='permission_denied'):experiment(Client(),config,[question()],manifest,tmp_path)
    import json
    assert json.loads((tmp_path/'status.json').read_text())['comparison_valid'] is False


def test_unconfigured_modes_are_unavailable_without_provider_calls(tmp_path,monkeypatch):
    import c0_benchmark as benchmark
    manifest={'documents':[],'hash':'empty'}
    monkeypatch.setattr(benchmark,'snapshot',lambda c:(manifest,{},{}))
    monkeypatch.setattr(benchmark,'validate_questions',lambda *args:None)
    class Client:
        def call(self,name,**kwargs):
            assert name=='knowledge_index_status';return {'configured':False}
    config={'modes':[{'mode':'semantic','rerank':'off'}],'repetitions':1,'limit':10,'max_queries':1}
    result=experiment(Client(),config,[question()],manifest,tmp_path)
    assert result['query_calls']==0 and result['modes']['semantic+off']['status']=='unavailable'


def test_text_fallback_never_becomes_a_successful_semantic_experiment(tmp_path,monkeypatch):
    import c0_benchmark as benchmark
    manifest={'documents':[],'hash':'empty'}
    monkeypatch.setattr(benchmark,'snapshot',lambda c:(manifest,{},{}))
    monkeypatch.setattr(benchmark,'validate_questions',lambda *args:None)
    class Client:
        def call(self,name,**kwargs):
            if name=='knowledge_index_status':return {'configured':True}
            return {'hits':[],'retrieval_method':'text','fallback_reason':'provider_unavailable'}
    config={'modes':[{'mode':'semantic','rerank':'off'}],'repetitions':1,'limit':10,'max_queries':1}
    result=experiment(Client(),config,[question()],manifest,tmp_path)
    mode=result['modes']['semantic+off']
    assert mode['status']=='fallback_only' and mode['fallback_samples']==1
    assert mode['results']['all/answerable']['questions']==0


def test_relaxed_lexical_strategy_remains_text_and_is_recorded(tmp_path,monkeypatch):
    import json
    import c0_benchmark as benchmark
    manifest={'documents':[],'hash':'empty'}
    monkeypatch.setattr(benchmark,'snapshot',lambda c:(manifest,{},{}))
    monkeypatch.setattr(benchmark,'validate_questions',lambda *args:None)
    class Client:
        def call(self,name,**kwargs):
            if name=='knowledge_index_status':return {'configured':False}
            return {'hits':[],'retrieval_method':'text','lexical_strategy':'relaxed','fallback_reason':None}
    config={'modes':[{'mode':'text','rerank':'off'}],'repetitions':1,'limit':10,'max_queries':1}
    result=experiment(Client(),config,[question()],manifest,tmp_path)
    row=json.loads((tmp_path/'rankings.json').read_text())[0]
    assert row['lexical_strategy']=='relaxed' and row['effective_method']=='text' and row['status']=='measured'
    assert result['modes']['text+off']['status']=='measured'


def test_snapshot_detects_physical_provenance_changes_without_body_drift():
    class Client:
        source={'id':'s','revision':1,'metadata':{'provenance':{'product':'Product','product_version':'8'},
                                               'unrelated_private_field':'omit-me'}}
        def listing(self,name,field):
            return [self.source] if name=='sources_list' else [{'id':'s'}]
        def call(self,name,**kwargs):
            assert name=='source_documents_get'
            return {'id':'s','revision_id':'v','state':'ready','body':'body',
                'text_hash':hashlib.sha256(b'body').hexdigest(),'multipart':False,
                'metadata':{'canonical_url':'https://example.org/manual',
                            'provenance':{'product':'Product','product_version':'8'}}}
    client=Client();before=snapshot(client)[0]
    assert before['documents'][0]['lexical_contexts']==[
        {'source_id':'s','source_revision':1,'product':'Product','version':'8'}]
    assert 'omit-me' not in str(before)
    client.source={**client.source,'revision':2,'metadata':{'provenance':{'product':'Other','product_version':'9'}}}
    after=snapshot(client)[0]
    assert before['documents'][0]['content_hash']==after['documents'][0]['content_hash']
    with pytest.raises(C0Error,match='corpus_drift'):check_corpus(before,after)


@pytest.fixture
def benchmark_corpus():
    def document(identifier, body, parts=()):
        return {'id': identifier, 'state': 'ready', 'body': body, 'revision_id': f'{identifier}-v1',
                'text_hash': hashlib.sha256(body.encode()).hexdigest(), 'multipart': bool(parts),
                'parts': [{'source_id': key, 'version_id': f'{key}-v1'} for key in parts],
                'metadata': {'canonical_url': f'https://example.org/{identifier}'}, 'deleted': False}

    class Client:
        listing = C0.listing

        def __init__(self):
            self.documents = {'standalone': document('standalone', 'alpha'),
                              'parent': document('parent', 'beta gamma', ('part-1', 'part-2'))}
            self.physical = [self.part(key) for key in ('standalone', 'part-1', 'part-2')]
            self.physical.append({**self.part('archived'), 'deleted': True})
            self.part_details = {}
            self.search_calls = 0
            self.add_part_after_search = False

        def shrink(self):
            parent = document('parent', 'beta', ('part-1',))
            self.documents['parent'] = {**parent, 'revision_id': 'parent-v2'}
            self.part_details['part-2'] = self.documents['parent']

        @staticmethod
        def part(identifier):
            return {'id': identifier, 'revision': 1, 'deleted': False,
                    'metadata': {'parent_external_id': 'parent'} if identifier.startswith('part-') else {}}

        def call(self, name, **kwargs):
            if name == 'sources_list':
                return {'sources': [row for row in self.physical if kwargs.get('include_deleted') or not row['deleted']]}
            if name == 'source_documents_list':
                return {'documents': [{'id': key} for key in self.documents]}
            if name == 'source_documents_get':
                identifier = kwargs['logical_document_id']
                if identifier in self.documents:
                    return self.documents[identifier]
                if identifier in self.part_details:
                    return self.part_details[identifier]
                raise C0Error('source_not_found', code='source_not_found')
            if name == 'knowledge_index_status':
                return {'configured': False}
            assert name == 'knowledge_search'
            self.search_calls += 1
            if self.add_part_after_search:
                self.physical.append(self.part('part-3'))
            return {'retrieval_method': 'text', 'hits': [{'kind': 'chunk', 'id': 'chunk-1',
                    'citation': {'source_id': 'part-1', 'version_id': 'part-1-v1', 'body': 'beta'}}]}

    return Client()


def test_snapshot_accepts_complete_corpus_with_archived_source_excluded(benchmark_corpus):
    assert 'archived' in {row['id'] for row in benchmark_corpus.listing('sources_list', 'sources', include_deleted=True)}
    manifest, bodies, sources = snapshot(benchmark_corpus)
    assert [row['id'] for row in manifest['documents']] == ['parent', 'standalone']
    assert bodies == {'https://example.org/standalone': 'alpha', 'https://example.org/parent': 'beta gamma'}
    assert {key: row['id'] for key, row in sources.items()} == {
        'standalone': 'standalone', 'part-1': 'parent', 'part-2': 'parent'}


def test_snapshot_still_rejects_visible_incomplete_document(benchmark_corpus):
    benchmark_corpus.documents['parent'].update(state='incomplete', body=None)
    with pytest.raises(C0Error, match='benchmark_incomplete_document'):
        snapshot(benchmark_corpus)


def test_snapshot_resolves_removed_part_to_current_shortened_parent(benchmark_corpus):
    before, _, _ = snapshot(benchmark_corpus)
    benchmark_corpus.shrink()

    manifest, bodies, sources = snapshot(benchmark_corpus)

    shortened = next(row for row in manifest['documents'] if row['id'] == 'parent')
    assert shortened['revision_id'] == 'parent-v2' and bodies['https://example.org/parent'] == 'beta'
    assert set(sources) == {'standalone', 'part-1'}
    with pytest.raises(C0Error, match='benchmark_corpus_drift'):
        check_corpus(before, manifest)


def test_snapshot_rejects_removed_part_when_it_starts_staging_again(benchmark_corpus):
    benchmark_corpus.shrink()
    snapshot(benchmark_corpus)
    benchmark_corpus.part_details['part-2'] = {
        'id': 'part-2', 'revision_id': 'part-2-staged', 'state': 'incomplete',
        'multipart': False, 'deleted': False, 'parts': [], 'body': None}

    with pytest.raises(C0Error, match='benchmark_unmapped_source'):
        snapshot(benchmark_corpus)


@pytest.mark.parametrize('changed', [
    {'revision_id': 'parent-v3'}, {'deleted': True}, {'id': 'unlisted'},
    {'parts': [{'source_id': 'part-2', 'version_id': 'part-2-v1'}]},
], ids=['moved-generation', 'archived-parent', 'unlisted-parent', 'still-member'])
def test_snapshot_requires_exact_live_shortened_parent_membership(benchmark_corpus, changed):
    benchmark_corpus.shrink()
    benchmark_corpus.part_details['part-2'] = {**benchmark_corpus.part_details['part-2'], **changed}

    with pytest.raises(C0Error, match='benchmark_unmapped_source'):
        snapshot(benchmark_corpus)


@pytest.mark.parametrize('after_search', [False, True], ids=['initial', 'after-search'])
def test_experiment_rejects_unmapped_active_part(benchmark_corpus, tmp_path, after_search):
    manifest, _, _ = snapshot(benchmark_corpus)
    if after_search:
        benchmark_corpus.add_part_after_search = True
    else:
        benchmark_corpus.physical.append(benchmark_corpus.part('part-3'))
    q = {**question(), 'relevant': [{'url': 'https://example.org/parent',
         'content_hash': hashlib.sha256(b'beta gamma').hexdigest(), 'passages': [['beta']]}]}
    config = {'modes': [{'mode': 'text', 'rerank': 'off'}], 'repetitions': 1, 'limit': 10, 'max_queries': 1}

    with pytest.raises(C0Error, match='benchmark_unmapped_source'):
        experiment(benchmark_corpus, config, [q], manifest, tmp_path)

    assert benchmark_corpus.search_calls == int(after_search)
    assert not (tmp_path / 'summary.json').exists()
    if after_search:
        assert json.loads((tmp_path / 'status.json').read_text()) == {
            'status': 'invalid_or_blocked', 'comparison_valid': False}
