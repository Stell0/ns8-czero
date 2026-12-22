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
    assert [kind for kind,_ in due(config,'wiki',service.clock())] == ['daily','weekly']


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
    assert not list(due(settings,'research',datetime(2026,3,29,1,29,tzinfo=utc)))
    assert list(due(settings,'research',datetime(2026,3,29,1,30,tzinfo=utc))) == [('daily','2026-03-29')]
    assert list(due(settings,'research',datetime(2026,10,25,0,30,tzinfo=utc))) == list(
        due(settings,'research',datetime(2026,10,25,1,30,tzinfo=utc))) == [('daily','2026-10-25')]
