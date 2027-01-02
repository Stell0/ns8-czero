# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real native access fixtures; browser UI performs all reviewed mutations."""
import json
import secrets
import re
import sys
from urllib.parse import urlencode

from oidc_fixture import STATE, command
from oidc_probe import Browser
from oauth_fixture import flow_suffix, issue, registered
from renewal_fixture import public_refresh
from workspace_access_evidence import validate_measurement

URL='https://cdn.jsdelivr.net/gh/Stell0/ns8-czero@test-workspace-client-v1/tests/fixtures/workspace-client.json'
NAME='C0 disposable access browser'
DIGEST='8f2cafd1a4bfd3c7469bd0f9f59c0c5281c4c26464966ec36c7a43d161337d5b'
PATH=STATE/'workspace-access.json'


def checked(browser,path,data=None,method=None,csrf=None,status=200):
    code,body,_=browser.api(path,data,method,csrf)
    if code != status:
        raise AssertionError('Native access HTTP boundary failed')
    return json.loads(body) if body else None


def connection_status(browser,pair):
    return browser.request('/api/v1/profile',headers={'Authorization':'Bearer '+pair['access_token']})[0]


def connection_ids(admin, account_id, client_id):
    identifiers = set()
    offset = 0
    while True:
        page = checked(admin, f'/api/v1/access/accounts/{account_id}/applications?limit=50&offset={offset}')
        entries = page['applications']
        identifiers.update(row['id'] for row in entries
                           if row['kind'] == 'connection' and row['client_id'] == client_id)
        if not page['has_more']:
            return identifiers
        if not entries:
            raise AssertionError('Native connection listing did not advance')
        offset += len(entries)


def issue_connection(admin, browser, profile, account_id, client):
    before = connection_ids(admin, account_id, client['client_id'])
    pair = issue(browser, profile, client)
    after = connection_ids(admin, account_id, client['client_id'])
    added = after - before
    if not before <= after or len(added) != 1:
        raise AssertionError('Native consent did not identify one new connection')
    return {'id': added.pop(), 'pair': pair}


def measure_disconnect(browser, client, selected, sibling, other):
    pairs = {'selected': selected, 'sibling': sibling, 'other': other}
    proof = {'phase': 'disconnected'}
    for label, pair in pairs.items():
        proof[label + '_status'] = connection_status(browser, pair)
    renewed = {}
    for label, pair in pairs.items():
        proof[label + '_refresh_status'], renewed[label] = public_refresh(browser, client, pair)
    validate_measurement(proof)
    rejected = renewed['selected']
    if not isinstance(rejected, dict) or rejected.get('error') != 'invalid_grant':
        raise AssertionError('Selected native connection renewal gave an unexpected error')
    for label in ('sibling', 'other'):
        replacement = renewed[label]
        if (not isinstance(replacement, dict) or any(
                type(replacement.get(field)) is not str or not replacement[field].strip()
                or replacement[field] == pairs[label][field] for field in ('access_token', 'refresh_token'))
                or connection_status(browser, replacement) != 200):
            raise AssertionError('Native control connection did not retain usable renewal')
    return proof, renewed['sibling'], renewed['other']


def run(module_id,phase):
    if phase == 'selectors':
        value = json.loads(PATH.read_text())
        selection = {key: value[key] for key in ('member_id', 'request_id')}
        if 'member_connections' in value:
            selection['selected_connection_id'] = value['member_connections']['selected']['id']
        print(json.dumps(selection))
        return
    proof={'phase':phase}
    personas=json.loads((STATE/'personas.json').read_text());origin='https://'+personas['host']
    admin=Browser(origin);owner=admin.login('c0owner',personas['password'])
    rows=checked(admin,'/api/v1/access/workspace')['accounts']
    member=next(a for a in rows if a['username']=='c0member')
    if phase=='prepare':
        if member['role']!='reader' or member['blocked']:
            checked(admin,'/api/v1/access/accounts/'+member['id'],{'role':'reader','expected_revision':member['access_revision']},'PUT',owner['csrf_token'],204)
        user=Browser(origin);profile=user.login('c0member',personas['password'])
        assert profile['role']=='reader'
        public = {'client_id':URL,'redirect_uris':['https://client.example.test/callback']}
        pair = issue(user,profile,public,self_service=True)
        assert pair['scope']=='c0:read' and connection_status(user,pair)==200
        opened=checked(admin,'/api/v1/spaces',{'name':'Default Read '+secrets.token_hex(4),
            'readable_by_all':True,'idempotency_key':secrets.token_hex(16)},'POST',owner['csrf_token'],201)
        status,body,_=user.request('/api/v1/spaces/'+opened['id'],headers={'Authorization':'Bearer '+pair['access_token']})
        assert status==200 and json.loads(body)['role']=='reader'
        page=checked(admin,'/api/v1/wiki/pages/upsert?space_id='+opened['id'],
            {'slug':'default-read','title':'Shared documentation','body':'Documentation available after sign-in.',
             'idempotency_key':secrets.token_hex(16)},'POST',owner['csrf_token'])
        status,body,_=user.request('/api/v1/wiki/pages/'+page['id']+'?space_id='+opened['id'],
            headers={'Authorization':'Bearer '+pair['access_token']})
        assert status==200 and json.loads(body)['content']['body']==page['content']['body']
        proof.update(self_service_read=True,default_space_read=True)
        raw={'client_id':URL,'redirect_uri':'https://client.example.test/callback','response_type':'code',
             'code_challenge_method':'S256','code_challenge':'a'*43,'state':secrets.token_urlsafe(32),
             'scope':'c0:write','resource':origin+'/mcp'}
        status, _, page = user.request('/oauth/authorize?'+urlencode(raw))
        assert status == 200
        flow = flow_suffix(user, page)
        pending=checked(user,'/oauth/connect/request' + flow,{},'POST',profile['csrf_token'])
        assert pending['approved'] is True and pending['allowed_scopes']==['c0:read'], 'Self-service changed the application permission ceiling'
        request=checked(admin,'/api/v1/access/accounts/'+member['id']+'/applications')['applications'][0]
        proof.update(fresh_reader=profile['role']=='reader',pending_request=request['kind']=='request')
        value={'member_id':member['id'],'request_id':request['id'],'application_name':NAME,'public_space':opened['id']}
        PATH.write_text(json.dumps(value));PATH.chmod(0o600)
        user.logout(profile)
    else:
        value=json.loads(PATH.read_text())
        if phase=='blocked_after_restart':
            assert checked(admin,'/api/v1/spaces/'+value['public_space'])['readable_by_all'] is True
            proof['public_space_preserved']=True
        if phase=='approved':
            clients=checked(admin,'/api/v1/oauth/cimd')['clients']
            app=next(c for c in clients if c['metadata_url']==URL)
            assert app['client_name']==NAME and app['allowed_scopes']==['c0:read','c0:write'] and app['enabled']
            assert app['metadata_digest']==DIGEST,'Native approval differs from fixed public metadata'
            proof.update(allowed_scopes=app['allowed_scopes'],user_role=member['role'],metadata_verified=app['metadata_digest']==DIGEST)
            assert member['role']=='reader' and not member['blocked']
            value['approved_client']=app
            # A fresh independent pending request for Decline; existing approval stays.
            user=Browser(origin);profile=user.login('c0member',personas['password'])
            raw={'client_id':URL,'redirect_uri':'https://client.example.test/callback','response_type':'code',
                 'code_challenge_method':'S256','code_challenge':'b'*43,'scope':'c0:admin',
                 'resource':origin+'/mcp'}
            status, _, page = user.request('/oauth/authorize?'+urlencode(raw))
            assert status == 200
            flow = flow_suffix(user, page)
            checked(user,'/oauth/connect/request' + flow,{},'POST',profile['csrf_token'])
            user.logout(profile)
        elif phase=='declined':
            requests=[a for a in checked(admin,'/api/v1/access/accounts/'+member['id']+'/applications')['applications'] if a['kind']=='request']
            assert len(requests)==1,'Decline affected a sibling pending request'
            assert requests[0]['id']==value['request_id'],'Decline removed the wrong request'
            # The original handoff is no longer needed; cancel through the same public boundary.
            checked(admin,'/api/v1/access/requests/'+requests[0]['id'],None,'DELETE',owner['csrf_token'],204)
            client=registered(admin,owner,client_name='Access isolation '+secrets.token_hex(4))
            user=Browser(origin);profile=user.login('c0member',personas['password'])
            selected = issue_connection(admin, user, profile, member['id'], client)
            sibling = issue_connection(admin, user, profile, member['id'], client)
            other=issue(admin,owner,client)
            connections = {'selected': selected, 'sibling': sibling}
            if any(connection_status(user, pair) != 200 for pair in (selected['pair'], sibling['pair'], other)):
                raise AssertionError('Native consent controls are not independently usable')
            value.update(client=client, member_connections=connections, owner_pair=other)
            proof.update(remaining_requests=len(requests), consented_connections=len(connections))
        elif phase=='disconnected':
            connections = value['member_connections']
            selected, sibling = connections['selected'], connections['sibling']
            if connection_ids(admin, member['id'], value['client']['client_id']) != {sibling['id']}:
                raise AssertionError('Native disconnect changed the wrong connection rows')
            if member['role'] != 'reader' or member['blocked']:
                raise AssertionError('Native disconnect changed the member role')
            proof, sibling['pair'], value['owner_pair'] = measure_disconnect(
                Browser(origin), value['client'], selected['pair'], sibling['pair'], value['owner_pair'])
            value['disconnected']=True
        elif phase in ('blocked','blocked_after_restart'):
            assert member['blocked'] and member['role'] is None
            user=Browser(origin)
            statuses=[connection_status(user,c['pair']) for c in value['member_connections'].values()]
            other_status=connection_status(user,value['owner_pair'])
            assert statuses==[401,401] and other_status==200
            for _ in range(2):Browser(origin).login('c0member',personas['password'],expected=403)
            invocation=command(['runagent','-m',module_id,'systemctl','--user','show','czero.service','--property=InvocationID','--value']).strip()
            assert re.fullmatch(r'[0-9a-f]{32}',invocation) and invocation!='0'*32,'Native application invocation missing'
            if phase=='blocked':value['application_invocation']=invocation
            else:
                assert invocation!=value['application_invocation'],'Native application did not restart'
                proof['restart_changed']=True
            value['blocked']=True
            proof.update(member_statuses=statuses,other_status=other_status,blocked_signins=2,blocked=member['blocked'])
        elif phase=='unblocked':
            assert member['role']=='reader' and not member['blocked']
            user=Browser(origin);profile=user.login('c0member',personas['password'])
            statuses=[connection_status(user,c['pair']) for c in value['member_connections'].values()]
            assert statuses==[401,401]
            assert profile['role']=='reader'
            disabled=checked(admin,'/api/v1/oauth/clients/'+value['client']['client_id'],{'enabled':False,'expected_revision':value['client']['revision']},'PUT',owner['csrf_token'])
            app=value['approved_client']
            disabled_app=checked(admin,'/api/v1/oauth/clients/'+app['client_id'],{'enabled':False,'expected_revision':app['revision']},'PUT',owner['csrf_token'])
            assert disabled['enabled'] is False and disabled_app['enabled'] is False
            user.logout(profile)
            value['unblocked']=True
            proof.update(user_role=profile['role'],member_statuses=statuses,fresh_login=profile['role']=='reader',clients_disabled=not disabled['enabled'] and not disabled_app['enabled'])
        elif phase in ('editor_permissions','manage_permissions','reader_permissions'):
            expected={'editor_permissions':'editor','manage_permissions':'admin','reader_permissions':'reader'}[phase]
            assert member['role']==expected and not member['blocked']
            user=Browser(origin);profile=user.login('c0member',personas['password'])
            assert profile['role']==expected and profile['is_owner'] is False
            status=user.api('/api/v1/access/workspace')[0]
            assert status==(200 if expected=='admin' else 403)
            proof.update(user_role=profile['role'],workspace_status=status)
            user.logout(profile)
        else:raise ValueError('invalid_phase')
        PATH.write_text(json.dumps(value));PATH.chmod(0o600)
    if phase!='declined':admin.logout(owner)
    print('C0 workspace access: '+json.dumps(proof,sort_keys=True))


if __name__=='__main__':run(*sys.argv[1:])
