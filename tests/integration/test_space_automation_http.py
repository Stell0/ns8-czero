# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Test the complete signed settings workflow over REST and MCP."""
import asyncio
from uuid import uuid4

import httpx2
from httpx import ASGITransport, AsyncClient
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from sqlalchemy import text

from test_auth_http import application, ORIGIN
from test_mcp_http import transport, RESOURCE
from test_spaces_http import space_http, create_space


def test_signed_space_settings_and_wiki_identity(space_http,transport):
    app, child, _, _, pair, _, owner_token, member_token = transport
    async def check():
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                headers={'Authorization':'Bearer '+owner_token}) as rest:
            space = (await create_space(rest,space_http))['id']
            params = {'space_id':space}
            url = '/api/v1/space/automation'
            assert (await rest.get(url)).status_code == 422
            denied = await rest.get(url,params=params,headers={'Authorization':'Bearer '+member_token})
            assert denied.status_code == 403
            invalid = await rest.put(url,params=params,json={'settings':'PRIVATE-INSTRUCTIONS'})
            assert invalid.status_code == 422 and 'PRIVATE-INSTRUCTIONS' not in invalid.text
            config = (await rest.get(url,params=params)).json()
            assert config['revision']==0 and config['project_revision']==0
            settings = config['settings']
            settings['purpose'] = 'Synthetic test'
            settings['report']['enabled'] = True
            settings['report'].update(time='00:00',frequency='daily')
            update = {'expected_revision':0,'policy_revision':0,'project_revision':0,'settings':settings,
                      'authorization_ref':'synthetic:test','idempotency_key':uuid4().hex}
            async with child.router.lifespan_context(child):
                async with httpx2.AsyncClient(transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                        headers={'Authorization':'Bearer '+pair.access_token}) as wire:
                    async with Client(streamable_http_client(RESOURCE,http_client=wire)) as client:
                        async def call(name,**arguments):
                            result = await client.call_tool(name,{**params,**arguments})
                            assert not result.is_error, result.meta
                            return result.structured_content
                        saved = await call('space_automation_update',data=update)
                        assert saved['revision']==1 and saved['space_id']==space
                        assert (await rest.put(url,params=params,json=update)).json()==saved
                        assert (await call('space_automation_get'))['settings']==settings
                        assert (await call('spaces_get'))['automation']['report']
                        # Manual project configuration stays available, but two
                        # schedulers must never own automatic work concurrently.
                        manual={'manifest':{'project_id':space,'space_id':space,'name':'Manual',
                            'purpose':'Test research','scope':'Synthetic records only'},
                            'authorization_ref':'manual:test','idempotency_key':uuid4().hex}
                        created=await call('project_initialize',data=manual)
                        manifest=created['data']['manifest']
                        manifest['research']['normal_daily_attempts']=3
                        manual.update(manifest=manifest,expected_revision=1,idempotency_key=uuid4().hex)
                        assert (await call('project_configure',data=manual))['revision']==2
                        manifest['schedule']['enabled']=True
                        manual.update(expected_revision=2,idempotency_key=uuid4().hex)
                        conflict=await client.call_tool('project_configure',{**params,'data':manual})
                        assert conflict.is_error and conflict.meta['c0/error']=={
                            'code':'space_automation_controls_schedule','status':409}
                        state = await call('space_automation_status_get')
                        assert len(state['due'])==1 and state['due'][0]['feature']=='report'
                        data = {'revision':1,'policy_revision':state['policy_revision'],'feature':'report',
                                'action':'claim','local_day':state['due'][0]['local_day'],'lease_owner':'assistant',
                                'generation':0,'idempotency_key':uuid4().hex}
                        run = await call('space_automation_run',data=data)
                        data.update(action='complete',generation=run['generation'],idempotency_key=uuid4().hex)
                        await call('space_automation_run',data=data)
                        assert not (await call('space_automation_status_get'))['due']
                        page = await call('wiki_pages_upsert',data={'slug':'sample','title':'Example',
                            'body':'Synthetic','idempotency_key':uuid4().hex})
                        assert page['space_id']==space
                        assert (await call('wiki_pages_list'))['pages'][0]['space_id']==space
                        assert (await call('wiki_pages_get',page_id=page['id']))['space_id']==space
    try:
        asyncio.run(check())
    finally:
        with space_http[0][4].engine.begin() as c:
            for space in space_http[1]:
                c.execute(text('DELETE FROM c0_compilation_policies WHERE space_id=:space'),{'space':space})
