# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""No model: independent review bindings, incomplete denominators and failure retention."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'scripts'),str(ROOT/'tests')]
from agentic_retrieval.audit import answer_audit
from agentic_retrieval.compiler import review_plan
from agentic_retrieval.protocol import Budget,digest
from test_agentic_retrieval_protocol import fixture


def record_attempt(output, name, status):
    budget = Budget(output/'ledger.json',{'sessions':25,'tokens':100000,'seconds':1000,'episode_tokens':1000})
    assert budget.reserve(name)
    if status != 'started':
        budget.finish(name,{},status)


def save_episode(output, name, row, *, record=True):
    if record:
        record_attempt(output,name,row['status'])
    destination = output/name
    destination.mkdir()
    (destination/'episode.json').write_text(json.dumps(row))
    return destination


def study(tmp_path, arm='enriched', protocol=None):
    corpus,question,plan = fixture()
    question = {**question,'id':'question-enriched-a','split':'development'}
    questions = [question,{**question,'id':'question-b','split':'sealed'}]
    if protocol is None:
        protocol = {'version':1,'config':{'mode':'optimize','rounds':2,'repetitions':2},'exploratory':False}
    frozen = {'corpus':digest(corpus),'questions':digest(questions),'protocol':digest(protocol)}
    final = {'answer':'Orion uses port 7443.','outcome':'completed',
        'parts':[{'statement':'Orion uses port 7443.','chunk_ids':['c']}], 'citations':[]}
    row = {'status':'measured','question_id':question['id'],'answerability':question['answerability'],
        'language':question['language'],
        'grade':{'observed_original_chunks':['c'],'invalid_citations':0,'product_errors':0,'version_errors':0},
        'runner':{'final':final}}
    values = {'corpus':corpus,'questions':questions,'freeze':frozen,'protocol':protocol}
    for name,value in values.items():(tmp_path/(name+'.json')).write_text(json.dumps(value))
    destination = save_episode(tmp_path,f'development-0-{arm}-{question["id"]}-0',row)
    reviews = {'freeze_hash':digest(frozen),'provenance':'Source-based independent fixture analyst',
        'independent_of_producer':True,'episodes':[{'episode':destination.name,'episode_hash':digest(row),
            'all_assertions_reviewed':True,'correct':True,'rationale':'Exact current original states the port.',
            'assertions':[{'text':'Orion uses port 7443.','verdict':'supported','chunk_ids':['c']}]}]}
    return corpus,plan,row,reviews,destination


def run_answer_audit(output, reviews):
    review_path = output/'answer-reviews.json'
    review_path.write_text(json.dumps(reviews))
    return subprocess.run([sys.executable,str(ROOT/'scripts/evaluate-agentic-retrieval.py'),
        'answer-audit',str(output),'--reviews',str(review_path)],capture_output=True,text=True)


def test_independent_answer_audit_is_distinct_from_evidence_and_retains_missing_failures(tmp_path):
    _,_,row,reviews,_ = study(tmp_path)
    save_episode(tmp_path,'development-1-raw-question-enriched-a-0',row)
    unknown = save_episode(tmp_path,'development-1-enriched-question-enriched-a-1',row)
    reviews['episodes'].append({**reviews['episodes'][0],'episode':unknown.name,'correct':None})
    save_episode(tmp_path,'sealed-1-raw-question-b-0',{'status':'runner_failure',
        'question_id':'question-b','language':'en','answerability':'answerable','failure':'budget_exhausted'})
    record_attempt(tmp_path,'builder-initial-layer-builder-0','completed')
    record_attempt(tmp_path,'builder-question-builder-0','builder_failure')
    record_attempt(tmp_path,'development-0-raw-question-enriched-a-0','started')
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode == 0, completed.stderr
    result = json.loads((tmp_path/'answer-audit.json').read_text())
    assert json.loads(completed.stdout) == result['summary']
    assert result['summary']['episodes'] == 4 and result['summary']['runner_failures'] == 1
    assert result['summary']['reviewed'] == 2 and result['summary']['unreviewed'] == 1
    assert result['summary']['unknown'] == 1
    assert result['summary']['accuracy'] == 1 and result['summary']['accuracy_n'] == 1
    assert result['summary']['answerable_accuracy_n'] == 1
    assert result['arms']['raw']['accuracy'] is None and result['arms']['raw']['runner_failures'] == 1
    assert result['arms']['enriched']['reviewed_assertions'] == 2
    assert result['monetary_cost'] is None and 'not independent human' in result['judgment']
    assert 'Orion uses port' not in json.dumps(result)


@pytest.mark.parametrize(('name','fields','record'),[
    ('development-0-raw-other-question-0',{'question_id':'other-question'},True),
    ('development-0-raw-question-enriched-a-0',{'answerability':'unanswerable'},True),
    ('development-0-raw-question-enriched-a-0',{'language':'fr'},True),
    ('sealed-0-raw-question-enriched-a-0',{'status':'runner_failure'},True),
    ('unrelated-directory',{'status':'runner_failure'},True),
    ('development-0-third-question-enriched-a-0',{},True),
    ('development-2-raw-question-enriched-a-0',{},True),
    ('development-0-raw-question-enriched-a-2',{},True),
    ('development-00-raw-question-enriched-a-0',{},True),
    ('development-0-raw-question-enriched-a-0',{},False),
],ids=['unknown-question','answerability','language','split','unrelated-directory',
       'arm','round','repetition','noncanonical-round','unrecorded'])
def test_answer_audit_rejects_inconsistent_study_episodes(tmp_path,name,fields,record):
    _,_,row,reviews,_ = study(tmp_path)
    row.update(fields)
    save_episode(tmp_path,name,row,record=record)
    if 'question_id' in fields:
        reviews['episodes'].append({**reviews['episodes'][0],'episode':name,'episode_hash':digest(row)})
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode != 0, completed.stdout
    assert 'audit_episode_outside_frozen_study' in completed.stderr
    assert not (tmp_path/'answer-audit.json').exists()


@pytest.mark.parametrize('status',['measured','runner_failure'])
def test_answer_audit_rejects_missing_completed_episode_artifact(tmp_path,status):
    _,_,row,reviews,_ = study(tmp_path)
    name = 'development-0-raw-question-enriched-a-0'
    record_attempt(tmp_path,name,status)
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode != 0, completed.stdout
    assert 'audit_completed_episode_missing' in completed.stderr
    assert not (tmp_path/'answer-audit.json').exists()

    save_episode(tmp_path,name,{**row,'status':status},record=False)
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    assert result['episodes'] == 2 and result['runner_failures'] == (status == 'runner_failure')


def test_answer_audit_accepts_round_one_from_historical_protocol(tmp_path):
    protocol = {'version':1,'config':{'rounds':2,'repetitions':2}}
    _,_,row,reviews,_ = study(tmp_path,protocol=protocol)
    save_episode(tmp_path,'development-1-raw-question-enriched-a-1',row)
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode == 0, completed.stderr
    result = json.loads(completed.stdout)
    assert result['episodes'] == 2 and result['unreviewed'] == 1


@pytest.mark.parametrize('protocol',[
    {'version':1,'config':{'mode':None,'rounds':2,'repetitions':2},'exploratory':False},
    {'version':1,'config':{'mode':'optimize','rounds':2,'repetitions':2},'exploratory':None},
],ids=['mode','exploratory'])
def test_answer_audit_rejects_explicit_invalid_protocol_values(tmp_path,protocol):
    _,_,_,reviews,_ = study(tmp_path,protocol=protocol)
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode != 0, completed.stdout
    assert 'audit_invalid_study_protocol' in completed.stderr
    assert not (tmp_path/'answer-audit.json').exists()


@pytest.mark.parametrize('entry',[None,{}, {'status':'unknown'}])
def test_answer_audit_rejects_malformed_ledger_entry(tmp_path,entry):
    _,_,_,reviews,_ = study(tmp_path)
    path = tmp_path/'ledger.json'
    ledger = json.loads(path.read_text())
    ledger['episodes']['development-0-raw-question-enriched-a-0'] = entry
    path.write_text(json.dumps(ledger))
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode != 0, completed.stdout
    assert 'audit_invalid_study_ledger' in completed.stderr
    assert not (tmp_path/'answer-audit.json').exists()


def test_answer_audit_rejects_duplicate_ledger_identity(tmp_path):
    _,_,_,reviews,_ = study(tmp_path)
    name = 'development-0-raw-question-enriched-a-0'
    record_attempt(tmp_path,name,'started')
    path = tmp_path/'ledger.json'
    key = json.dumps(name)
    path.write_text(path.read_text().replace(f'{key}:',f'{key}: {{"status":"runner_failure"}}, {key}:',1))
    completed = run_answer_audit(tmp_path,reviews)
    assert completed.returncode != 0, completed.stdout
    assert 'audit_invalid_study_ledger' in completed.stderr
    assert not (tmp_path/'answer-audit.json').exists()


@pytest.mark.parametrize('fault',[
    'freeze','question','protocol','episode','producer','duplicate','missing','incomplete',
    'unobserved','no-support','invented-text','empty','wrong-verdict','unsupported-correct','uncertain-correct'])
def test_answer_audit_fails_closed_on_unbound_or_unsupported_judgments(tmp_path,fault):
    _,_,row,reviews,path = study(tmp_path);review = reviews['episodes'][0];assertion = review['assertions'][0]
    if fault == 'freeze':reviews['freeze_hash'] = 'changed'
    elif fault == 'question':(tmp_path/'questions.json').write_text('[]')
    elif fault == 'protocol':(tmp_path/'protocol.json').write_text('{}')
    elif fault == 'episode':row['runner']['final']['answer'] = 'changed';(path/'episode.json').write_text(json.dumps(row))
    elif fault == 'producer':reviews['independent_of_producer'] = False
    elif fault == 'duplicate':reviews['episodes'].append(deepcopy(review))
    elif fault == 'missing':review['episode'] = 'not-an-episode'
    elif fault == 'incomplete':review['all_assertions_reviewed'] = False
    elif fault == 'unobserved':assertion['chunk_ids'] = ['unknown']
    elif fault == 'no-support':assertion['chunk_ids'] = []
    elif fault == 'invented-text':assertion['text'] = 'An assertion absent from the answer'
    elif fault == 'empty':review['assertions'] = []
    elif fault == 'wrong-verdict':assertion['verdict'] = 'automatically_verified'
    elif fault == 'unsupported-correct':assertion['verdict'] = 'unsupported'
    elif fault == 'uncertain-correct':assertion['verdict'] = 'uncertain'
    with pytest.raises(ValueError):answer_audit(tmp_path,reviews)


@pytest.mark.parametrize('verdict,correct',[('unsupported',False),('uncertain',None)])
def test_wrong_and_unknown_answers_are_reported_without_becoming_correct(tmp_path,verdict,correct):
    _,_,_,reviews,_ = study(tmp_path)
    reviews['episodes'][0]['correct'] = correct
    reviews['episodes'][0]['assertions'][0]['verdict'] = verdict
    result = answer_audit(tmp_path,reviews)['summary']
    assert result['unsupported_assertions'] == (verdict == 'unsupported')
    assert result['uncertain_assertions'] == (verdict == 'uncertain')
    assert result['accuracy'] == (0 if correct is False else None)
    assert result['unknown'] == (correct is None)


def test_source_plan_review_binds_exact_complete_records_without_question_inputs():
    corpus,_,plan = fixture()
    review = {'corpus_hash':digest(corpus),'plan_hash':digest(plan),'provenance':'source-based analyst',
        'records':[{'key':r['key'],'source_supported':True,'uncertainty_preserved':True} for r in plan['records']]}
    review_plan(review,corpus,plan)
    for field in ('corpus_hash','plan_hash'):
        bad = {**review,field:'changed'}
        with pytest.raises(ValueError,match='review_missing_or_changed'):review_plan(bad,corpus,plan)
    bad = {**review,'records':[]}
    with pytest.raises(ValueError,match='review_incomplete'):review_plan(bad,corpus,plan)
    with pytest.raises(ValueError):review_plan({**review,'questions':['forbidden']},corpus,plan)


def test_measured_citation_denominator_and_observed_model_events_stay_separate():
    from agentic_retrieval.protocol import summary
    row = {'status':'measured','answerability':'answerable','grade':{'complete_evidence':False,
        'passage_coverage':0,'invalid_citations':1,'product_errors':0,'version_errors':0,
        'rankings':{k:0 for k in ('hit_at_1','hit_at_5','hit_at_10','recall_at_5','recall_at_10','mrr_at_10','duplicate_document_rate')}},
        'runner':{'calls':2,'context_bytes':100,'elapsed_seconds':1,'usage_events':3,
            'final':{'citations':[{},{}]}}}
    result = summary([row])
    assert result['submitted_citations'] == 2 and result['citation_validity'] == .5
    assert result['model_usage_events'] == 3 and result['calls']['mean'] == 2
    row['runner']['final']['citations'] = [];row['grade']['invalid_citations'] = 0
    assert summary([row])['citation_validity'] is None


@pytest.mark.parametrize('identifier',['../escape','nested/question','..\\escape','.', '..', ' ', 'a'*161, 'bad\x00id', 42])
def test_model_question_id_cannot_escape_private_episode_workspace(identifier):
    from agentic_retrieval.protocol import validate_questions
    corpus,question,_ = fixture();question['id'] = identifier
    with pytest.raises(ValueError,match='invalid_question_identity'):
        validate_questions([question],corpus)


def test_audit_arm_comes_from_episode_prefix_not_model_question_id(tmp_path):
    _,_,_,reviews,_ = study(tmp_path,arm='raw')
    result = answer_audit(tmp_path,reviews)
    assert result['arms']['raw']['reviewed'] == 1 and result['arms']['enriched']['episodes'] == 0


def test_prose_review_does_not_hide_invalid_packet_fields(tmp_path):
    _,_,row,reviews,path = study(tmp_path)
    row['grade']['product_errors'] = 1
    (path/'episode.json').write_text(json.dumps(row))
    review = reviews['episodes'][0];review.update(episode_hash=digest(row),correct=False,content_correct=True)
    result = answer_audit(tmp_path,reviews)['summary']
    assert result['accuracy'] == 0 and result['content_accuracy'] == 1
    assert result['unsupported_assertions'] == 0
    review['assertions'][0]['verdict'] = 'unsupported'
    with pytest.raises(ValueError,match='content_review_conflicts'):
        answer_audit(tmp_path,reviews)


def test_legacy_review_without_prose_judgment_remains_unreviewed_for_that_metric(tmp_path):
    _,_,_,reviews,_ = study(tmp_path)
    result = answer_audit(tmp_path,reviews)['summary']
    assert result['content_accuracy'] is None and result['content_accuracy_n'] == 0
    assert result['content_unreviewed'] == 1
