# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Space automation, real transaction boundaries and the external agent contract."""
from datetime import datetime, timezone
from itertools import product
from uuid import uuid4

import pytest
from sqlalchemy import text

from czero_core.identity import PermissionDenied
from czero_core.space_automation import SpaceAutomation, due
from czero_core.spaces import SpaceConflict, SpaceService
from test_access import access
from test_projects import project, initialize


@pytest.fixture
def space(project):
    projects, manifest, owner, _ = project
    now = datetime(2026, 10, 25, 10, tzinfo=timezone.utc)
    service = SpaceAutomation(projects.database,projects.access,clock=lambda:now).in_space(manifest['space_id'])
    yield service, owner
    with projects.database.engine.begin() as c:
        for table in ('c0_compilation_events','c0_compilation_runs','c0_compilation_policies'):
            c.execute(text('DELETE FROM '+table+' WHERE space_id=:space'),{'space':service._space_id})


def save(service, owner, view, key=None, convert=False):
    return service.update(owner,view['settings'],expected_revision=view['revision'],
        policy_revision=view['policy_revision'],project_revision=view['project_revision'],
        authorization_ref='test:authorized',convert_legacy=convert,idempotency_key=key or uuid4().hex)


def test_all_combinations_separate_policy_and_no_project(space):
    service, owner = space
    for wiki, research, report in product((False,True),repeat=3):
        view = service.get(owner)
        config = view['settings']
        config['purpose'] = 'Synthetic release notes'
        config['timezone'] = 'Europe/Rome'
        flags = {'wiki':wiki, 'research':research, 'report':report}
        for feature,enabled in flags.items():
            config[feature]['enabled'] = enabled
        saved = save(service,owner,view)
        assert saved['revision'] == view['revision']+1
        assert service.get(owner)['settings'] == config
        assert service._compiler().policy(owner)['data']['enabled'] is wiki
        assert set(item['feature'] for item in service.status(owner)['due']) == {k for k,v in flags.items() if v}
        result = SpaceService(service.database,service.access).get(owner,service._space_id)
        assert result['automation'] == {'legacy':False,**flags}
    assert [kind for kind,_ in due(config,'wiki',service.clock(),since=service.clock())] == ['daily','weekly']


def test_replay_conflict_shared_and_stale_policy(space):
    service,owner = space
    view = service.get(owner)
    assert save(service,owner,view,'same') == save(service,owner,view,'same')
    with pytest.raises(SpaceConflict):
        save(service,owner,view)
    view = service.get(owner)
    view['settings']['timezone'] = 'Invalid/Zone'
    with pytest.raises(ValueError):
        save(service,owner,view)
    assert service.get(owner)['revision'] == 1
    with service.database.engine.connect() as c:
        shared = SpaceService.shared_id(c)
    with pytest.raises(PermissionDenied):
        service.in_space(shared).get(owner)
    with pytest.raises(PermissionDenied):
        service.in_space(uuid4()).get(owner)


def test_research_fencing_replay_and_concurrent_prompt_change(space):
    service,owner = space
    view = service.get(owner)
    view['settings']['purpose'] = 'Test'
    view['settings']['research']['enabled'] = True
    saved = save(service,owner,view)
    data = {'revision':saved['revision'],'policy_revision':saved['policy_revision'],'feature':'research',
        'local_day':'2026-10-25','action':'claim','generation':0,'lease_owner':'first','chunk_ids':[]}
    def run(key, **overrides):
        return service.run(owner,{**data,**overrides},idempotency_key=key)
    assert run('claim') == run('claim')
    assert service.status(owner)['due'] == []
    with pytest.raises(SpaceConflict):
        run('competing',lease_owner='next',generation=1)
    with pytest.raises(SpaceConflict):
        run('wrong-evidence',action='complete',generation=1,chunk_ids=[str(uuid4())])
    service.clock = lambda:datetime(2026,10,25,11,tzinfo=timezone.utc)
    assert service.status(owner)['cycles'][0]['state']=='partial'
    assert service.status(owner)['due'][0]['feature']=='research'
    assert run('resume',lease_owner='next',generation=1)['generation']==2
    with pytest.raises(SpaceConflict):
        run('claim')
    with pytest.raises(SpaceConflict):
        run('old',action='complete',generation=1)
    assert run('finish',lease_owner='next',generation=2,action='complete')['state']=='complete'
    assert service.status(owner)['due'] == []
    view = service.get(owner)
    view['settings']['research']['prompt'] = 'Read new material only'
    save(service,owner,view)
    with pytest.raises(SpaceConflict):
        run('stale')


def test_draft_does_not_capture_wiki_or_schedule(project, space):
    service,owner = space
    initialize(project)
    view = service.get(owner)
    assert not view['legacy'] and not view['legacy_schedule']
    view['settings']['wiki']['enabled'] = True
    saved = save(service,owner,view)
    claim = service._compiler().claim_run(owner,{'policy_revision':saved['policy_revision'],'kind':'daily',
        'cycle_key':'2026-10-25','lease_owner':'wiki'},idempotency_key='draft-claim')
    assert claim['lease']['run_id']
    assert project[0].get(owner)['data']['version']==1


def test_disabled_space_does_not_lock_draft_project(project,space):
    service,owner = space
    initialize(project)
    save(service,owner,service.get(owner))
    manifest = project[1]
    manifest['connector_ids']=['manual-source']
    project[0].configure(owner,manifest,expected_revision=1,authorization_ref='test',idempotency_key='edit')
    assert project[0].get(owner)['data']['manifest']['connector_ids']==['manual-source']


def test_existing_project_requires_explicit_conversion_and_disabled_schedule(project,space):
    service,owner = space
    project[1]['schedule']['enabled'] = True
    initialize(project)
    view = service.get(owner)
    assert view['legacy']
    with pytest.raises(SpaceConflict):
        save(service,owner,view,convert=True)
    project[1]['schedule']['enabled'] = False
    project[0].configure(owner,project[1],expected_revision=1,authorization_ref='test',idempotency_key='disable')
    assert project[0].get(owner)['data']['version']==2
    from czero_core.projects import ProjectConflict
    project[0].claim_run(owner,'daily','original',2,idempotency_key='previous')
    view=service.get(owner)
    assert view['legacy']
    with pytest.raises(SpaceConflict):
        save(service,owner,view)
    # The previous lease remains live on the project clock. The space clock is later.
    save(service,owner,view,convert=True)
    assert not service.get(owner)['legacy']
    assert project[0].get(owner)['data']['version']==2
    with pytest.raises(ProjectConflict):
        project[0].claim_run(owner,'daily','another',2,idempotency_key='replacement')


def test_dst_fold_and_gap():
    settings = {'timezone':'Europe/Rome','research':{'time':'02:30','frequency':'daily','weekday':'sunday'}}
    utc = timezone.utc
    def occurrences(month,day,hour,minute):
        now=datetime(2026,month,day,hour,minute,tzinfo=utc)
        return list(due(settings,'research',now,since=now.replace(hour=0,minute=0)))
    assert not occurrences(3,29,1,29)
    assert occurrences(3,29,1,30)==[('daily','2026-03-29')]
    assert occurrences(10,25,0,30)==occurrences(10,25,1,30)==[('daily','2026-10-25')]


def test_conversion_preserves_scope_clock_limits_and_manual_configuration(project,space):
    service,owner = space
    projects,manifest,_,_ = project
    manifest.update(timezone='Europe/Rome',exclusions=['Private notes','Drafts'])
    manifest['schedule'].update(daily_local_time='07:00',weekly_day='monday',weekly_local_time='08:15')
    manifest['research']['max_attempts'] = 2
    manifest['maintenance'].update(max_inventory=1,semantic_pages_per_week=3)
    initialize(project)
    projects.claim_run(owner,'daily','host',1,idempotency_key='previous')
    view = service.get(owner)
    assert view['legacy']
    config = view['settings']
    assert all(term in config['scope'] for term in (manifest['scope'],'Private notes','Drafts'))
    assert config['timezone'] == 'Europe/Rome'
    assert config['wiki']['time'] == config['research']['time'] == '07:00'
    assert config['wiki']['weekday'] == config['report']['weekday'] == 'monday'
    assert config['wiki']['weekly_time'] == config['report']['time'] == '08:15'
    config['wiki']['enabled'] = True
    saved = save(service,owner,view,convert=True)
    assert service.get(owner)['settings'] == config
    # A subsequent settings save must keep the original inventory ceiling.
    saved = save(service,owner,service.get(owner))
    compiler = service._compiler()
    policy = compiler.policy(owner)['data']
    assert (policy['daily_model_requests'],policy['weekly_pages'],policy['max_attempts']) == (5,3,2)
    run=compiler.claim_run(owner,{'policy_revision':saved['policy_revision'],'kind':'daily',
        'cycle_key':'2026-10-25','lease_owner':'wiki'},idempotency_key='converted')
    assert run['run']['data']['policy']['daily_model_requests']==5
    with projects.database.engine.begin() as c:
        c.execute(text("""UPDATE c0_compilation_runs SET data=jsonb_set(data,'{inventory_scanned}','1')
            WHERE id=:id"""),{'id':run['run']['id']})
    status=compiler.discover(owner,{'lease':run['lease'],'expected_revision':run['run']['revision'],'limit':5},
                             idempotency_key='inventory')
    assert status['outcome']=='deferred_project_inventory'
    manifest['research']['normal_daily_attempts']=4
    projects.configure(owner,manifest,expected_revision=1,authorization_ref='test',idempotency_key='manual')
    assert projects.get(owner)['data']['version']==2
    manifest['schedule']['enabled']=True
    from czero_core.projects import ProjectConflict
    with pytest.raises(ProjectConflict, match='space_automation_controls_schedule'):
        projects.configure(owner,manifest,expected_revision=2,authorization_ref='test',idempotency_key='parallel')


def test_late_weekly_claim_and_partial_resume_after_midnight(space):
    service,owner=space
    service.clock=lambda:datetime(2026,10,25,23,40,tzinfo=timezone.utc)
    view=service.get(owner)
    view['settings']['purpose']='Synthetic'
    view['settings']['report'].update(enabled=True,time='23:50')
    view['settings']['wiki'].update(enabled=True,time='23:50',weekly_time='23:55')
    saved=save(service,owner,view)
    assert service.status(owner)['due']==[]
    day='2026-10-25'
    service.clock=lambda:datetime(2026,10,26,0,3,tzinfo=timezone.utc)
    assert [(r['feature'],r['local_day']) for r in service.status(owner)['due']]==[
        ('wiki',day),('wiki',day),('report',day)]
    data={'revision':saved['revision'],'policy_revision':saved['policy_revision'],'feature':'report',
          'local_day':day,'lease_owner':'late','action':'claim','generation':0,'chunk_ids':[]}
    def run(**changes):
        return service.run(owner,{**data,**changes},idempotency_key=uuid4().hex)
    assert run()['state']=='running'
    assert run(generation=1,action='partial')['state']=='partial'
    assert run(generation=1)['generation']==2
    assert run(generation=2,action='complete')['state']=='complete'
    assert not any(r['feature']=='report' for r in service.status(owner)['due'])
    compiler=service._compiler()
    assert compiler.claim_run(owner,{'policy_revision':saved['policy_revision'],'kind':'weekly',
        'cycle_key':day,'lease_owner':'wiki'},idempotency_key='late')['lease']
    with pytest.raises(ValueError):
        compiler.claim_run(owner,{'policy_revision':saved['policy_revision'],'kind':'weekly',
            'cycle_key':'2026-10-24','lease_owner':'wiki'},idempotency_key='wrong-day')
    service.clock=lambda:datetime(2026,11,3,0,3,tzinfo=timezone.utc)
    compiler=service._compiler()  # Capture the advanced clock for the same boundary.
    assert all(r['local_day']>day for r in service.status(owner)['due'])
    with pytest.raises(ValueError,match='current_compilation_cycle_required'):
        compiler.claim_run(owner,{'policy_revision':saved['policy_revision'],'kind':'daily',
            'cycle_key':day,'lease_owner':'wiki'},idempotency_key='expired')
