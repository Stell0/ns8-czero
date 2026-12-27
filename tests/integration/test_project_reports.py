# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Real report membership/readback and delivery recovery; hosts are synthetic."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import timedelta
from uuid import uuid4
import pytest
from czero_core.current_content import ContentSuperseded
from czero_core.projects import ProjectConflict
from test_access import access
from test_projects import project
from test_sources import sources
from test_project_evidence import evidence,start,finding,result_data,save,page
from test_project_workflows import row


def publisher(evidence,worker='publisher',cycle='daily-report'):
    service,owner,*_=evidence
    run=service.claim_run(owner,'report_publication',worker,service.get(owner)['data']['version'],
        cycle_key=cycle,idempotency_key=uuid4().hex)['records'][0]['data']
    return {key:run[key] for key in ('run_id','lease_owner','fencing_generation')}


def completed(evidence,name='report-result'):
    service,owner,lease,_,source,_=evidence;attempt=start(evidence,name);_,chunks=source()
    result=row(save(evidence,attempt,result_data(finding(chunks[0]))),'result_v1')
    service.invocation(owner,lease,attempt['attempt_id'],'returned',result_reference=result['id'],idempotency_key=uuid4().hex)
    wiki=page(evidence,result_reference=result['id'])
    published=service.publish_result(owner,lease,result['id'],[wiki['content']['id']],idempotency_key=uuid4().hex)
    service.complete_research(owner,lease,attempt['attempt_id'],commit_references=[row(published,'result_publication_v1')['id']],idempotency_key=uuid4().hex)
    return service.get_record(owner,'result_v1','attempt:'+attempt['attempt_id'])


def prepare(evidence,lease,report_type='daily',**changes):
    service,owner,*_=evidence
    return row(service.prepare_report(owner,lease,report_type,idempotency_key=uuid4().hex,**changes),'report_v1')


def report_page(evidence,header,body):
    service,owner,_,knowledge,*_=evidence
    return knowledge.create_page(owner,'reports/'+uuid4().hex,'Daily research',body,
        metadata={'c0_project':{'project_id':str(service._space_id),'report_reference':header['id'],'language':header['data']['language']}},
        idempotency_key=uuid4().hex)


def member(evidence,lease,header,result,wiki,entry,*,draft_generation=None,**changes):
    service,owner,*_=evidence;body=wiki['content']['body'].encode();encoded=entry.encode();start_byte=body.index(encoded)
    values={'result_reference':result['id'],'disposition':'included','location':'main','wiki_revision_id':wiki['content']['id'],
        'start_byte':start_byte,'end_byte':start_byte+len(encoded),'reason':'','assessment_ref':'synthetic:substantive-entry',**changes}
    revision=values.pop('expected_revision',0)
    binding={'draft_generation':draft_generation} if draft_generation is not None else {}
    return row(service.set_report_member(owner,lease,header['id'],values,expected_revision=revision,
        idempotency_key=uuid4().hex,**binding),'report_member_v1')


def finalize(evidence,lease,header,wiki,*,draft_generation=None):
    service,owner,*_=evidence
    binding={'draft_generation':draft_generation} if draft_generation is not None else {}
    return service.finalize_report(owner,lease,header['id'],wiki['content']['id'],idempotency_key=uuid4().hex,**binding)


def saved_report(evidence):
    result=completed(evidence);lease=publisher(evidence);header=prepare(evidence,lease)
    entry='We learned that fabricated capacity constrains the synthetic manufacturing goal.'
    wiki=report_page(evidence,header,'# Daily findings\n\n'+entry)
    member(evidence,lease,header,result,wiki,entry)
    return lease,row(finalize(evidence,lease,header,wiki),'report_v1'),wiki


def advance_saved_report_page(knowledge, owner, wiki, change):
    body = wiki['content']['body']
    if change == 'body':
        body += '\n\nReplacement text for a synthetic report.'
    updated = knowledge.update_page(owner, wiki['id'], 'Updated daily research', body,
        metadata={**wiki['content']['metadata'], 'edit_note':'Synthetic revision'},
        expected_revision=wiki['revision'], idempotency_key=uuid4().hex)
    assert updated['revision'] == wiki['revision'] + 1
    assert (updated['content']['id'] == wiki['content']['id']) == (change == 'metadata')
    return updated


@pytest.mark.parametrize('change', ['body', 'metadata'])
def test_saved_main_report_pin_expires_on_wiki_advancement(evidence, change):
    service, owner, _, knowledge, *_ = evidence
    lease, saved, wiki = saved_report(evidence)
    assert service.get_report(owner)['report']['data']['wiki_revision_id'] == wiki['content']['id']
    advance_saved_report_page(knowledge, owner, wiki, change)
    with pytest.raises(ContentSuperseded, match='^content_superseded$'):
        service.get_report(owner, local_date=saved['data']['local_date'])
    with pytest.raises(ContentSuperseded, match='^content_superseded$'):
        service.observe_report_delivery(owner, lease, saved['id'], 'external_result', 'started',
            idempotency_key='expired-report-delivery')


@pytest.mark.parametrize('case', ['unknown', 'future_number', 'wrong_page', 'wrong_hash'])
def test_saved_main_report_pin_distinguishes_inconsistent_identities(evidence, case):
    import json
    from sqlalchemy import text

    service, owner, _, knowledge, *_ = evidence
    _, saved, wiki = saved_report(evidence)
    if case in ('wrong_page','wrong_hash'):
        advance_saved_report_page(knowledge, owner, wiki, 'metadata')
    field, value = {
        'unknown':('wiki_revision_id', str(uuid4())),
        'future_number':('wiki_revision', wiki['revision'] + 1),
        'wrong_page':('wiki_page_id', str(uuid4())),
        'wrong_hash':('content_hash', '0'*64),
    }[case]
    # Exercise readback of an inconsistent persisted report using synthetic data.
    with service.database.engine.begin() as connection:
        connection.execute(text("""UPDATE c0_objects SET data=data||jsonb_build_object(CAST(:field AS text),CAST(:value AS jsonb))
            WHERE space_id=:space AND id=:report"""),
            {'space':service._space_id, 'report':saved['id'], 'field':field, 'value':json.dumps(value)})
    if case == 'unknown':
        with pytest.raises(ProjectConflict):
            service.get_report(owner, local_date=saved['data']['local_date'])
    else:
        with pytest.raises(ValueError, match='^report_readback_mismatch$'):
            service.get_report(owner, local_date=saved['data']['local_date'])


def test_report_cannot_omit_completed_results_or_accept_unrelated_wiki(evidence):
    service,owner,_,knowledge,*_=evidence
    first=completed(evidence,'capacity-review');second=completed(evidence,'software-development')
    lease=publisher(evidence);header=prepare(evidence,lease)
    one='Capacity constraints changed the first approved synthetic investigation.'
    two='Development activity changed the second approved synthetic investigation.'
    wiki=report_page(evidence,header,'# Daily findings\n\n'+one)
    earlier=member(evidence,lease,header,first,wiki,one)
    with pytest.raises(ValueError,match='missing_completed'):finalize(evidence,lease,header,wiki)
    assert service.get_report(owner)['report'] is None # Draft is not the latest saved report.
    updated=knowledge.update_page(owner,wiki['id'],'Daily findings',wiki['content']['body']+'\n\n'+two,
        metadata=wiki['content']['metadata'],expected_revision=1,idempotency_key='complete-body')
    member(evidence,lease,header,first,updated,one,expected_revision=earlier['revision'])
    member(evidence,lease,header,second,updated,two)
    saved=row(finalize(evidence,lease,header,updated),'report_v1')
    view=service.get_report(owner)
    assert saved['data']['included_count']==2 and len(view['members'])==2 and not view['more']
    assert knowledge.get_page(owner,saved['data']['wiki_page_id'],revision=saved['data']['wiki_revision'])['content']['content_hash']==saved['data']['content_hash']
    assert saved['data']['saved_status']=='saved' and view['deliveries']==[]


def test_blocked_daily_run_can_save_a_report_without_false_monitoring_success(evidence):
    service,owner,_,_,_,_=evidence
    config=deepcopy(service.get(owner)['data']['manifest']);config['primary_topic_ids']=['anchor'];config['state']['initialized']=True
    service.configure(owner,config,expected_revision=1,authorization_ref='synthetic:primary',idempotency_key='primary')
    run=service.claim_run(owner,'daily','worker-one',2,idempotency_key='current-config')['records'][0]['data']
    lease={key:run[key] for key in ('run_id','lease_owner','fencing_generation')}
    cycle=row(service.monitor_begin(owner,lease,'anchor',idempotency_key='begin'),'monitor_cycle_v1')
    service.monitor_finish(owner,lease,cycle['data']['cycle_id'],'blocked',summary='Synthetic provider unavailable',idempotency_key='blocked')
    service.checkpoint_run(owner,lease,'monitoring','PARTIAL',summary='Primary search unavailable',idempotency_key='partial')
    report_lease=publisher(evidence);header=prepare(evidence,report_lease)
    wiki=report_page(evidence,header,'# Daily coverage\n\nPrimary monitoring could not be completed. No successful search or material conclusion is claimed.')
    saved=row(finalize(evidence,report_lease,header,wiki),'report_v1')
    assert saved['data']['monitoring_expected']==1 and saved['data']['monitoring_complete']==0
    assert saved['data']['coverage_complete'] is False and saved['data']['saved_status']=='saved'
    assert service.get_record(owner,'run_v1',run['run_id'])['data']['state']=='partial'
    assert service.list_records(owner,'monitor_watermark_v1')==[] and service.list_records(owner,'budget_v1')==[]


def test_saved_report_publication_retry_does_not_repeat_research_or_imply_notification(evidence):
    service,owner,*_=evidence;lease,header,wiki=saved_report(evidence);calls=[]
    def observe(state,**changes):return service.observe_report_delivery(owner,lease,header['id'],'external_result',state,
        observation_source='sdk_simulation',idempotency_key=uuid4().hex,**changes)
    assert observe('started')['status']=='QUEUED';calls.append('first-fake-host-call')
    assert observe('failed',external_reference='synthetic:host-failure',evidence_reference='synthetic:observed-failure')['status']=='BLOCKED'
    assert observe('started')['outcome']=='report_publication_retry_deferred'
    old=service.clock();service.clock=lambda:old+timedelta(seconds=31)
    second=observe('started');assert second['status']=='QUEUED';calls.append('second-fake-host-call')
    attempt=row(second,'report_delivery_v1')['data']
    assert observe('succeeded',report_version=attempt['report_version'],attempt_count=attempt['attempt_count'],
        external_reference='synthetic:published-result',evidence_reference='synthetic:publication-readback')['status']=='SAVED'
    view=service.get_report(owner)
    assert len(calls)==2 and [entry['data']['channel'] for entry in view['deliveries']]==['external_result']
    assert view['report']['data']['wiki_revision_id']==wiki['content']['id']
    assert service.get_record(owner,'budget_v1','2026-10-25')['data']['used']==1
    assert len(service.list_records(owner,'result_v1'))==1 and len(service.list_records(owner,'report_history_v1'))==1


def test_uncertain_publication_is_reconciled_after_fence_transfer(evidence):
    service,owner,*_=evidence;lease,header,_=saved_report(evidence)
    started=service.observe_report_delivery(owner,lease,header['id'],'external_result','started',idempotency_key='start')
    attempt=row(started,'report_delivery_v1')['data']
    old=service.clock();service.clock=lambda:old+timedelta(minutes=6)
    recovered=publisher(evidence,worker='recovery-worker')
    with pytest.raises(ProjectConflict):service.observe_report_delivery(owner,lease,header['id'],'external_result','succeeded',
        external_reference='synthetic:stored-host-result',evidence_reference='synthetic:readback',idempotency_key='stale')
    blocked=service.observe_report_delivery(owner,recovered,header['id'],'external_result','started',idempotency_key='no-second-call')
    assert blocked['outcome']=='report_publication_requires_reconciliation'
    saved=service.observe_report_delivery(owner,recovered,header['id'],'external_result','succeeded',
        report_version=attempt['report_version'],attempt_count=attempt['attempt_count'],
        external_reference='synthetic:stored-host-result',evidence_reference='synthetic:actual-reconciliation',idempotency_key='reconciled')
    assert row(saved,'report_delivery_v1')['data']['attempt_count']==1
    assert service.get_record(owner,'budget_v1','2026-10-25')['data']['used']==1


def test_concurrent_report_preparation_has_one_owner(evidence):
    service,owner,*_=evidence
    leases=[publisher(evidence,'publisher-'+str(index),'publication-'+str(index)) for index in range(2)]
    def prepare_one(lease):
        try:return service.prepare_report(owner,lease,'daily',idempotency_key=uuid4().hex)
        except ProjectConflict:return None
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(prepare_one,leases))
    assert sum(result is not None for result in results)==1
    assert len(service.list_records(owner,'report_v1'))==1


def test_new_completed_result_during_report_requires_visible_coverage(evidence):
    service,owner,*_=evidence
    first=completed(evidence,'first-subject');lease=publisher(evidence);header=prepare(evidence,lease)
    entry='We learned the first fabricated constraint and its project consequence.'
    wiki=report_page(evidence,header,'# Daily findings\n\n'+entry)
    member(evidence,lease,header,first,wiki,entry)
    completed(evidence,'second-subject')
    with pytest.raises(ValueError,match='missing_completed'):finalize(evidence,lease,header,wiki)
    assert service.list_records(owner,'report_history_v1')==[]


def test_deferred_completed_evidence_remains_due_in_next_report(evidence):
    service,owner,*_=evidence;result=completed(evidence);lease=publisher(evidence);header=prepare(evidence,lease)
    abandoned='This completed result appears only in an abandoned report draft.'
    old_wiki=report_page(evidence,header,'# Unsaved draft\n\n'+abandoned)
    member(evidence,lease,header,result,old_wiki,abandoned)
    header=prepare(evidence,lease,amend=True,expected_revision=header['revision'])
    entry='Completed capacity evidence is explicitly deferred until a contrary check is summarized.'
    wiki=report_page(evidence,header,'# Deferred findings\n\n'+entry)
    generation=header['data']['draft_generation']
    member(evidence,lease,header,result,wiki,entry,draft_generation=generation,disposition='deferred',reason='Contrary check summary pending')
    first=row(finalize(evidence,lease,header,wiki,draft_generation=generation),'report_v1')
    assert first['data']['deferred_count']==1 and first['data']['included_count']==0
    old=service.clock();service.clock=lambda:old+timedelta(days=1)
    service.claim_run(owner,'daily','next-day',1,idempotency_key='next-day')
    later=publisher(evidence,cycle='next-report');header=prepare(evidence,later)
    wiki=report_page(evidence,header,'# Next report\n\nNo completed evidence may silently disappear.')
    with pytest.raises(ValueError,match='missing_completed'):finalize(evidence,later,header,wiki)


def test_italian_appendix_utf8_proof_and_historical_result_are_preserved(evidence):
    service,owner,_,knowledge,*_=evidence;result=completed(evidence)
    config=deepcopy(service.get(owner)['data']['manifest']);config['language']='it'
    service.configure(owner,config,expected_revision=1,authorization_ref='synthetic:language',idempotency_key='italian')
    lease=publisher(evidence);header=prepare(evidence,lease)
    text='Abbiamo appreso che la capacità sintetica limita l’obiettivo: è un’ipotesi da verificare.'
    appendix=report_page(evidence,header,'# Appendice\n\n'+text)
    member(evidence,lease,header,result,appendix,text,location='appendix')
    wiki=report_page(evidence,header,'# Ricerca quotidiana\n\nLa nuova conoscenza e le prove sono conservate nell’[appendice](./wiki?page_id='+appendix['id']+'&revision=1).')
    saved=row(finalize(evidence,lease,header,wiki),'report_v1')
    knowledge.update_page(owner,appendix['id'],'Appendice aggiornata','# Revisione successiva\n\nLa vecchia prova rimane consultabile.',
        metadata=appendix['content']['metadata'],expected_revision=1,idempotency_key='later-appendix')
    view=service.get_report(owner)
    assert saved['data']['language']=='it' and view['members'][0]['data']['wiki_revision_id']==appendix['content']['id']
    with pytest.raises(ContentSuperseded):knowledge.get_page(owner,appendix['id'],revision=1)
    assert knowledge.get_page(owner,appendix['id'])['revision']==2


def test_other_project_cannot_read_or_publish_foreign_report(evidence,project):
    from czero_core.objects import ObjectNotFound
    service,owner,*_=evidence;_,header,_=saved_report(evidence)
    other,manifest=project[3]();other.initialize(owner,manifest,authorization_ref='synthetic:other',idempotency_key='other')
    lease=other.claim_run(owner,'report_publication','other-worker',1,cycle_key='other',idempotency_key='other-run')['records'][0]['data']
    lease={key:lease[key] for key in ('run_id','lease_owner','fencing_generation')}
    assert other.get_report(owner)['report'] is None
    with pytest.raises((ValueError,ObjectNotFound)):other.observe_report_delivery(owner,lease,header['id'],'external_result','started',idempotency_key='foreign')
    assert service.get_report(owner)['deliveries']==[] and other.list_records(owner,'report_v1')==[]


def test_daily_report_phase_requires_actual_saved_report_receipt(evidence):
    service,owner,lease,*_=evidence;_,header,_=saved_report(evidence)
    for phase in ('monitoring','research','evidence','synthesis'):
        service.checkpoint_run(owner,lease,phase,'SAVED',idempotency_key='phase-'+phase)
    with pytest.raises(ValueError,match='saved_report_required'):
        service.checkpoint_run(owner,lease,'report','SAVED',idempotency_key='no-report-reference')
    completed=service.checkpoint_run(owner,lease,'report','SAVED',references=[header['id']],idempotency_key='actual-report')
    assert row(completed,'run_v1')['data']['state']=='complete'
    assert service.get_report(owner)['deliveries']==[]


def test_scope_change_does_not_count_old_monitoring_as_current_report_coverage(evidence):
    from test_project_monitoring import begin,call,observe,finish
    service,owner,*_=evidence
    manifest=deepcopy(service.get(owner)['data']['manifest']);manifest['primary_topic_ids']=['anchor'];manifest['state']['initialized']=True
    service.configure(owner,manifest,expected_revision=1,authorization_ref='synthetic:primary',idempotency_key='primary')
    run=service.claim_run(owner,'daily','worker-one',2,idempotency_key='version-two')['records'][0]['data']
    lease={key:run[key] for key in ('run_id','lease_owner','fencing_generation')}
    cycle=begin(service,owner,lease);query=call(service,owner,lease,cycle);observe(service,owner,lease,query);finish(service,owner,lease,cycle)
    manifest['scope']+=' Changed authorized scope.'
    service.configure(owner,manifest,expected_revision=2,authorization_ref='synthetic:scope-change',idempotency_key='scope-change')
    service.claim_run(owner,'daily','worker-one',3,idempotency_key='version-three')
    report_lease=publisher(evidence);header=prepare(evidence,report_lease)
    wiki=report_page(evidence,header,'# Coverage\n\nThe earlier successful check does not cover the changed project scope.')
    saved=row(finalize(evidence,report_lease,header,wiki),'report_v1')['data']
    assert saved['monitoring_expected']==1 and saved['monitoring_complete']==0 and not saved['coverage_complete']


def test_amendment_fences_late_member_with_same_lease(evidence):
    service,owner,*_=evidence
    result=completed(evidence);lease=publisher(evidence);original=prepare(evidence,lease)
    entry='Fabricated capacity is relevant to the synthetic report.'
    wiki=report_page(evidence,original,entry)
    values={'result_reference':result['id'],'disposition':'included','location':'main',
        'wiki_revision_id':wiki['content']['id'],'start_byte':0,'end_byte':len(entry),
        'reason':'','assessment_ref':'synthetic:assessment'}
    committed=service.set_report_member(owner,lease,original['id'],values,idempotency_key='committed-member')
    amended=prepare(evidence,lease,amend=True,expected_revision=original['revision'])
    assert service.set_report_member(owner,lease,original['id'],values,idempotency_key='committed-member')==committed
    for generation in ({},{'draft_generation':original['data']['draft_generation']}):
        with pytest.raises(ProjectConflict):
            service.set_report_member(owner,lease,original['id'],values,idempotency_key='late-member',**generation)
    [stored]=service.list_records(owner,'report_member_v1')
    written=row(committed,'report_member_v1')
    assert (stored['id'],stored['revision'],stored['data'])==(written['id'],written['revision'],written['data'])
    generation=amended['data']['draft_generation']
    clock=service.clock();service.clock=lambda:clock+timedelta(minutes=6)
    takeover=publisher(evidence,worker='successor',cycle='new-publication-run')
    assert prepare(evidence,takeover)['data']['draft_generation']==generation
    saved=service.set_report_member(owner,takeover,original['id'],values,draft_generation=generation,
        idempotency_key='late-member')
    assert row(saved,'report_member_v1')['data']['draft_generation']==generation
    with pytest.raises(ProjectConflict):
        service.set_report_member(owner,takeover,original['id'],values,draft_generation=1,idempotency_key='late-member')


def test_amendment_fences_late_finalize_with_same_lease(evidence):
    service,owner,*_=evidence
    lease=publisher(evidence);original=prepare(evidence,lease)
    old_wiki=report_page(evidence,original,'# Original draft')
    amended=prepare(evidence,lease,amend=True,expected_revision=original['revision'])
    for generation in ({},{'draft_generation':original['data']['draft_generation']}):
        with pytest.raises(ProjectConflict):
            service.finalize_report(owner,lease,original['id'],old_wiki['content']['id'],idempotency_key='late-finalize',**generation)
    assert service.list_records(owner,'report_history_v1')==[]
    new_wiki=report_page(evidence,amended,'# Current draft')
    done=service.finalize_report(owner,lease,amended['id'],new_wiki['content']['id'],
        draft_generation=amended['data']['draft_generation'],idempotency_key='late-finalize')
    assert row(done,'report_v1')['data']['wiki_revision_id']==new_wiki['content']['id']


def test_closed_finalization_checks_workflow_context(evidence):
    service,owner,daily,*_=evidence
    lease,header,wiki=saved_report(evidence)
    with pytest.raises(ProjectConflict):
        finalize(evidence,daily,header,wiki)
    other=row(service.claim_run(owner,'manual_research','other-worker',1,cycle_key='other',
        idempotency_key='unrelated-run'),'run_v1')['data']
    other_lease={key:other[key] for key in ('run_id','lease_owner','fencing_generation')}
    with pytest.raises(ValueError,match='invalid_report_workflow'):
        finalize(evidence,other_lease,header,wiki)
    replacement=publisher(evidence,cycle='separate-verification-run')
    assert finalize(evidence,replacement,header,wiki)['outcome']=='report_already_verified'
    assert len(service.list_records(owner,'report_history_v1'))==1


@pytest.mark.parametrize('report_type',['daily','weekly'])
def test_report_checkpoint_requires_current_source_configuration(evidence,report_type):
    service,owner,*_=evidence
    def claim(version):
        run=row(service.claim_run(owner,report_type,'worker-one',version,idempotency_key='source-'+str(version)),'run_v1')['data']
        return {key:run[key] for key in ('run_id','lease_owner','fencing_generation')}
    original=claim(1)
    report_lease=publisher(evidence);header=prepare(evidence,report_lease,report_type)
    wiki=report_page(evidence,header,'# Report under the original configuration')
    first=row(finalize(evidence,report_lease,header,wiki),'report_v1')
    manifest=deepcopy(service.get(owner)['data']['manifest'])
    manifest['scope']+=' Additional synthetic scope.'
    service.configure(owner,manifest,expected_revision=1,authorization_ref='synthetic:scope',idempotency_key='new-config')
    current=claim(2)
    assert current['run_id']==original['run_id'] and current['fencing_generation']>original['fencing_generation']
    if report_type=='daily':
        for phase in ('monitoring','research','evidence','synthesis'):
            service.checkpoint_run(owner,current,phase,'SAVED',idempotency_key='recheck-'+phase)
    else:
        for phase,kinds in {'configuration':('configuration',),'references':('wiki','claims','documents','chunks','sources'),
                'queue':('queue','topics')}.items():
            references=[row(service.audit_step(owner,current,kind,idempotency_key='audit-'+kind),'audit_v1')['id'] for kind in kinds]
            service.checkpoint_run(owner,current,phase,'SAVED',references=references,idempotency_key='recheck-'+phase)
        service.checkpoint_run(owner,current,'archive','SAVED',idempotency_key='recheck-archive')
        review=row(service.semantic_select(owner,current,idempotency_key='semantic-select'),'semantic_round_v1')
        for reference in review['data']['selected_ids']:
            service.semantic_review(owner,current,reference,{'status':'reviewed','assessment':'Synthetic report review.',
                'assessment_ref':'synthetic:review','limitations':[],'citation_ids':[],'proposed_question':''},idempotency_key=uuid4().hex)
        service.checkpoint_run(owner,current,'semantic','SAVED',references=[review['id']],idempotency_key='recheck-semantic')

    def complete():
        return service.checkpoint_run(owner,current,'report','SAVED',references=[header['id']],idempotency_key='complete-report')
    with pytest.raises(ValueError,match='workflow_saved_report_required'):
        complete()
    assert service.get_report(owner,report_type)['report']['data']==first['data']
    report_lease=publisher(evidence)
    amended=prepare(evidence,report_lease,report_type,amend=True,expected_revision=first['revision'])
    new_wiki=report_page(evidence,amended,'# Report under the current configuration')
    done=service.finalize_report(owner,report_lease,amended['id'],new_wiki['content']['id'],
        draft_generation=amended['data']['draft_generation'],idempotency_key='finalize-current')
    assert row(done,'report_v1')['data']['source_config_version']==2
    assert row(complete(),'run_v1')['data']['state']=='complete'
    assert len(service.list_records(owner,'report_history_v1'))==2


@pytest.mark.parametrize('state',['succeeded','failed','uncertain'])
def test_late_outcome_does_not_change_latest_delivery_attempt(evidence,state):
    service,owner,*_=evidence;lease,header,_=saved_report(evidence)
    def observe(outcome,key,**changes):
        return service.observe_report_delivery(owner,lease,header['id'],'external_result',outcome,
            idempotency_key=key,**changes)
    first=row(observe('started','first-start'),'report_delivery_v1')['data']
    evidence_values={'external_reference':'synthetic:first-call','evidence_reference':'synthetic:first-observation'}
    failed=observe('failed','first-failure',**evidence_values)
    clock=service.clock();service.clock=lambda:clock+timedelta(seconds=31)
    second=observe('started','second-start')
    for identity in ({},{'report_version':first['report_version'],'attempt_count':first['attempt_count']}):
        with pytest.raises(ProjectConflict):
            observe(state,'late-outcome',**identity,**evidence_values)
    assert observe('failed','first-failure',**evidence_values)==failed
    assert observe('started','second-start')==second
    [stored]=service.get_report(owner)['deliveries']
    latest=row(second,'report_delivery_v1')
    assert (stored['id'],stored['revision'],stored['data'])==(latest['id'],latest['revision'],latest['data'])
    assert len(service.list_records(owner,'report_delivery_history_v1'))==3
    latest=latest['data']
    actual=observe('succeeded','second-success',report_version=latest['report_version'],attempt_count=latest['attempt_count'],
        external_reference='synthetic:second-call',evidence_reference='synthetic:second-observation')
    assert row(actual,'report_delivery_v1')['data']['attempt_count']==2


def test_external_outcome_requires_version_when_attempt_ordinals_overlap(evidence):
    service,owner,*_=evidence
    lease=publisher(evidence);original=prepare(evidence,lease)
    wiki=report_page(evidence,original,'# Initial report')
    first=row(finalize(evidence,lease,original,wiki),'report_v1')
    def observe(state,key,**values):
        return service.observe_report_delivery(owner,lease,original['id'],'external_result',state,idempotency_key=key,**values)
    initial=row(observe('started','v1-start'),'report_delivery_v1')['data']
    amended=prepare(evidence,lease,amend=True,expected_revision=first['revision'])
    wiki=report_page(evidence,amended,'# Amended report')
    finalize(evidence,lease,amended,wiki,draft_generation=amended['data']['draft_generation'])
    latest=row(observe('started','v2-start',report_version=2),'report_delivery_v1')
    assert latest['data']['attempt_count']==initial['attempt_count']==1
    values={'attempt_count':initial['attempt_count'],'external_reference':'synthetic:v1',
        'evidence_reference':'synthetic:v1-readback'}
    with pytest.raises(ProjectConflict):
        observe('succeeded','v1-readback',**values)
    assert row(observe('succeeded','v1-readback',report_version=initial['report_version'],**values),'report_delivery_v1')['data']['report_version']==1
    [stored]=service.get_report(owner)['deliveries']
    assert (stored['id'],stored['revision'],stored['data'])==(latest['id'],latest['revision'],latest['data'])
