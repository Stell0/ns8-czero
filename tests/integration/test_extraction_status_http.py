# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
from urllib.parse import parse_qs,urlsplit
from uuid import UUID,uuid4
import os
import pytest
from httpx import ASGITransport,AsyncClient
from sqlalchemy import text
from czero_core.extraction_queue import ExtractionQueue
from czero_core.worker import Worker
from test_auth_http import application,ORIGIN
from test_sources_http import source_http
from test_pdf_unit_pipeline import FIXTURES
from test_mcp_http import transport
from test_knowledge_http import knowledge_http

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='disposable PostgreSQL required')


def test_reindex_post_rejects_nonretained_original_before_cleanup(source_http):
    async def check():
        application, created = source_http
        app, owner, *_ = application
        actor = app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(owner))
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                               headers={'Authorization':'Bearer '+owner}) as client:
            response = await client.post('/api/v1/sources/upload',
                data={'title':'Temporary source','media_type':'text/plain'},
                files={'file':('temporary.txt',b'Temporary original')})
            assert response.status_code == 202
            version = response.json();created.append(version['source_id'])
            with app.state.sources.database.engine.begin() as connection:
                assert app.state.jobs.registry.get('source.extract').execute(connection,
                    {'version_id':version['id']})['state'] == 'ready'
            assert app.state.sources.versions(actor,version['source_id'])[0]['original_present']
            denied = await client.post('/api/v1/sources/'+version['source_id']+'/reindex',
                json={'expected_revision':1,'idempotency_key':uuid4().hex})
            assert denied.status_code == 422
            assert denied.json() == {'detail':'original_unavailable'}
    asyncio.run(check())


def test_archived_source_has_no_extraction_diagnostics(source_http):
    async def check():
        fixture,created=source_http
        app,owner,*_=fixture
        actor=app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(owner))
        queue=ExtractionQueue(app.state.sources.database,app.state.auth.access,app.state.sources.originals,enabled=True)
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN,
                               headers={'Authorization':'Bearer '+owner}) as client:
            runs=[]
            for title in ('Live source','Source to archive'):
                response=await client.post('/api/v1/sources/upload',data={'title':title,'media_type':'text/plain'},
                    files={'file':('fixture.txt',title.encode())})
                assert response.status_code==202
                version=response.json();created.append(version['source_id'])
                runs.append(queue.enqueue(actor,version['id'],expected_generation=1))
            live,archived=runs
            list_path='/api/v1/extraction-runs'
            archived_path=f"{list_path}/{archived['id']}"
            space={'space_id':str(archived['space_id'])}
            page={**space,'limit':1}
            before=await client.get(list_path,params=page)
            assert before.status_code==200
            assert [run['id'] for run in before.json()['runs']]==[str(archived['id'])]

            cancellation={'expected_revision':archived['revision']}
            cancelled=await client.post(archived_path+'/cancel',params=space,json=cancellation)
            assert cancelled.status_code==200 and cancelled.json()['error_code']=='cancelled'
            replay=await client.post(archived_path+'/cancel',params=space,json=cancellation)
            assert replay.status_code==200 and replay.json()==cancelled.json()
            deletion=await client.delete('/api/v1/sources/'+version['source_id'],params={**space,'expected_revision':1})
            assert deletion.status_code==200 and deletion.json()['deleted']

            after=await client.get(list_path,params=page)
            assert after.status_code==200
            assert [run['id'] for run in after.json()['runs']]==[str(live['id'])]
            next_page=await client.get(list_path,params={**page,'offset':1})
            assert next_page.status_code==200 and next_page.json()['runs']==[]
            retired_detail=await client.get(archived_path+'/units',params=space)
            assert retired_detail.status_code==404
            assert retired_detail.json()=={'detail':'source_not_found'}
            retired_cancel=await client.post(archived_path+'/cancel',params=space,json=cancellation)
            assert retired_cancel.status_code==404
            assert retired_cancel.json()=={'detail':'source_not_found'}
            current_detail=await client.get(f"{list_path}/{live['id']}/units",params=space)
            assert current_detail.status_code==200 and len(current_detail.json()['units'])==1
    asyncio.run(check())


def test_actual_reader_editor_admin_cookie_csrf_and_recovery(source_http):
    async def check():
        fixture,created=source_http
        app,owner,member,*_=fixture
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN) as client:
            assert (await client.get('/api/v1/extraction-runs')).status_code==401
            client.headers['Authorization']='Bearer '+owner
            response=await client.post('/api/v1/sources/upload',data={'title':'Metadata only','media_type':'application/pdf','retain_original':'true'},
                files={'file':('scan.pdf',(FIXTURES/'blank-pages.pdf').read_bytes())})
            assert response.status_code==202
            version=response.json();created.append(version['source_id'])
            actor=app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(owner))
            q=ExtractionQueue(app.state.sources.database,app.state.auth.access,app.state.sources.originals,enabled=True)
            run=q.enqueue(actor,version['id'],expected_generation=1)
            claim=q.claim();assert q.fail(claim,'invalid_file')
            current=(await client.get('/api/v1/sources/'+version['source_id']+'/extraction')).json()
            assert current['state']=='failed' and current['run']['completed']==0
            units=await client.get('/api/v1/extraction-runs/'+str(run['id'])+'/units?limit=1')
            assert units.status_code==200 and len(units.json()['units'])==1
            serialized=units.text
            for private in ('body','lease_token','manifest_sha256','original_sha256','filename','credential'):
                assert '"'+private+'"' not in serialized
            assert (await client.get('/api/v1/extraction-runs/'+str(run['id'])+'/units?limit=101')).status_code==422
            # A real cookie action preserves the original native run authority.
            client.headers.pop('Authorization')
            start=await client.get('/auth/login');state=parse_qs(urlsplit(start.headers['location']).query)['state'][0]
            assert (await client.get('/auth/callback',params={'state':state,'code':'fixture-only'})).status_code==302
            profile=(await client.get('/api/v1/me')).json()
            path='/api/v1/extraction-runs/'+str(run['id'])+'/retry'
            payload={'expected_revision':current['run']['revision'],'idempotency_key':uuid4().hex}
            assert (await client.post(path,json=payload)).status_code==403
            headers={'X-C0-CSRF':profile['csrf_token'],'Origin':ORIGIN}
            result=await client.post(path,json=payload,headers=headers)
            assert result.status_code==200 and result.json()['retried_units']==1
            assert (await client.post(path,json=payload,headers=headers)).json()==result.json()
            assert (await client.post(path,json={**payload,'private':'RAW-PRIVATE-TEST'},headers=headers)).status_code==422
            assert 'RAW-PRIVATE-TEST' not in (await client.post(path,json={'expected_revision':'RAW-PRIVATE-TEST'},headers=headers)).text
            # Use two browsers so bearer precedence cannot mask the member cookie.
            client.headers['Authorization']='Bearer '+owner
            member_headers={'Authorization':'Bearer '+member}
            assert (await client.get('/api/v1/me',headers=member_headers)).status_code==403
            accounts=(await client.get('/api/v1/access/accounts')).json()['accounts']
            account=next(a for a in accounts if a['username']=='member')
            account_path='/api/v1/access/accounts/'+account['id']
            assert (await client.put(account_path,json={'role':'admin'})).status_code==204
            summary_path='/api/v1/sources/'+version['source_id']+'/extraction'
            units_path='/api/v1/extraction-runs/'+str(run['id'])+'/units'
            async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN) as browser:
                start=await browser.get('/auth/login')
                state=parse_qs(urlsplit(start.headers['location']).query)['state'][0]
                signed=await browser.get('/auth/callback',params={'state':state,'code':'unit-only-forbidden-code'})
                assert signed.status_code==302
                member_profile=(await browser.get('/api/v1/me')).json()
                assert member_profile['id']==account['id'] and member_profile['role']=='admin'
                assert 'Authorization' not in browser.headers
                cookie=browser.cookies['c0_session']
                assert (await browser.get('/api/v1/extraction-runs')).status_code==200
                assert (await browser.get(units_path)).status_code==200
                assert (await client.put(account_path,json={'role':'reader'})).status_code==204
                assert (await browser.get('/api/v1/extraction-runs')).status_code==403
                assert (await browser.get(units_path)).status_code==403
                assert (await browser.get(summary_path)).status_code==200
                assert (await browser.get('/api/v1/me')).json()['role']=='reader'
                assert browser.cookies['c0_session']==cookie
            client.headers['Authorization']='Bearer '+member
            assert (await client.get(summary_path)).status_code==200
            assert (await client.get('/api/v1/extraction-runs')).status_code==403
            assert (await client.get('/api/v1/extraction-runs/'+str(run['id'])+'/units')).status_code==403
            assert (await client.post(path,json=payload)).status_code==403
            assert (await client.post('/api/v1/sources/'+version['source_id']+'/reindex',json={'expected_revision':1,'idempotency_key':uuid4().hex})).status_code==403
    asyncio.run(check())


@pytest.mark.parametrize('abandoned', [False, True], ids=['retryable', 'retired-by-sweep'])
def test_expired_extraction_http_restarts_from_retained_original(source_http, abandoned):
    from czero_core.pdf_units import extract_page_isolated
    from test_pdf_unit_pipeline import drain

    async def check():
        fixture, created = source_http
        app, owner, member, _, database, _ = fixture
        access = app.state.auth.access
        owner_actor = access.resolve(app.state.auth.oidc.verify_access_token(owner))
        queue = ExtractionQueue(database, access, app.state.sources.originals, enabled=True)
        member_headers = {'Authorization': 'Bearer ' + member}
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as client:
            assert (await client.get('/api/v1/me', headers=member_headers)).status_code == 403
            accounts = (await client.get('/api/v1/access/accounts')).json()['accounts']
            account = next(item for item in accounts if item['username'] == 'member')
            member_path = '/api/v1/access/accounts/' + account['id']
            assert (await client.put(member_path, json={'role': 'editor'})).status_code == 204
            previous_body = 'Previously published evidence'
            previous_upload = await client.post('/api/v1/sources/upload', headers=member_headers,
                data={'title': 'Expired recovery', 'media_type': 'text/plain', 'retain_original': 'true'},
                files={'file': ('current.txt', previous_body.encode())})
            assert previous_upload.status_code == 202
            previous = previous_upload.json()
            created.append(previous['source_id'])
            with database.engine.begin() as connection:
                assert app.state.jobs.registry.get('source.extract').execute(
                    connection, {'version_id': previous['id']})['state'] == 'ready'
            source = (await client.get(f"/api/v1/sources/{previous['source_id']}",
                                      headers=member_headers)).json()
            uploaded = await client.post('/api/v1/sources/upload', headers=member_headers,
                data={'title': 'Expired recovery', 'media_type': 'application/pdf', 'retain_original': 'true',
                      'source_id': previous['source_id'], 'expected_revision': str(source['revision'])},
                files={'file': ('fixture.pdf', (FIXTURES / 'blank-pages.pdf').read_bytes())})
            assert uploaded.status_code == 202
            version = uploaded.json()
            actor = access.resolve(app.state.auth.oidc.verify_access_token(member))
            run = queue.enqueue(actor, version['id'], expected_generation=1)
            claim = queue.claim()
            assert queue.complete(claim, extract_page_isolated(queue.originals.check(claim.original), claim.ordinal))
            with database.engine.begin() as connection:
                connection.execute(text("UPDATE c0_extraction_runs SET expires_at=now()-interval '1 second' WHERE id=:id"),
                                   {'id': run['id']})
                if abandoned:
                    connection.execute(text("UPDATE c0_source_versions SET created_at=now()-interval '25 hours' WHERE id=:id"),
                                       {'id': version['id']})
            space = {'space_id': str(run['space_id'])}
            diagnostics = '/api/v1/ingestion-diagnostics'
            progress_path = f"/api/v1/sources/{version['source_id']}/extraction"
            retry_path = f"/api/v1/source-versions/{version['id']}/retry"
            previous_document = f"/api/v1/source-versions/{previous['id']}/document"
            worker = Worker(database, app.state.jobs.registry)
            if abandoned:
                before = (await client.get(progress_path, params=space, headers=member_headers)).json()
                assert before['version_id'] == version['id'] and before['can_retry_version']
                staged_original = queue.originals.path(UUID(version['id']))
                worker.tick(max_jobs=1)
                assert staged_original.is_file()
                retired = await client.post(retry_path, params=space, headers=member_headers,
                                            json={'expected_generation': 1})
                assert retired.status_code == 410 and retired.json()['detail'] == 'content_superseded'
                progress = (await client.get(progress_path, params=space, headers=member_headers)).json()
                assert progress['version_id'] == previous['id'] and progress['state'] == 'ready'
                assert 'can_retry_version' not in progress
                worker.tick(max_jobs=1)
                assert not staged_original.exists()
                current = await client.get(previous_document, params=space, headers=member_headers)
                assert current.status_code == 200 and current.json()['body'] == previous_body
                return
            worker.tick(max_jobs=1)
            found = (await client.get(diagnostics, params=space, headers=member_headers)).json()['items']
            item = next(row for row in found if row['source_id'] == version['source_id'])
            assert item['state'] == 'expired' and item['original'] == 'present'
            assert item['next_step'] == 'retry_version'
            progress = (await client.get(progress_path, params=space, headers=member_headers)).json()
            assert progress['error_code'] == 'staging_expired' and progress['can_retry_version']
            assert progress['current_available']
            assert not progress['run']['completed'] and not progress['run']['failed']
            current = await client.get(previous_document, params=space, headers=member_headers)
            assert current.status_code == 200 and current.json()['body'] == previous_body
            selective = await client.post(f"/api/v1/extraction-runs/{run['id']}/retry", params=space,
                headers=member_headers, json={'expected_revision': progress['run']['revision'],
                                              'idempotency_key': uuid4().hex})
            assert selective.status_code == 422 and selective.json()['detail'] == 'staging_expired'
            restarted = await client.post(retry_path, params=space,
                                          headers=member_headers, json={'expected_generation': 1})
            assert restarted.status_code == 202 and restarted.json()['generation'] == 2
            stale = await client.post(retry_path, params=space,
                                      headers=member_headers, json={'expected_generation': 1})
            assert stale.status_code == 409
            next_run = queue.enqueue(actor, version['id'], expected_generation=2)
            assert next_run['id'] != run['id'] and not next_run['succeeded']
            with database.engine.connect() as connection:
                units = connection.execute(text(
                    'SELECT id,run_id,body IS NOT NULL AS has_result FROM c0_extraction_units '
                    'WHERE run_id IN (:old,:new)'),
                    {'old': run['id'], 'new': next_run['id']}).mappings().all()
                old_ids = {row['id'] for row in units if row['run_id'] == run['id']}
                new_ids = {row['id'] for row in units if row['run_id'] == next_run['id']}
                assert len(old_ids) == len(new_ids) == run['expected_units']
                assert old_ids.isdisjoint(new_ids)
                assert not any(row['has_result'] for row in units)
            drain(queue)
            assert queue.status(owner_actor, next_run['id'])['state'] == 'ready'
            retired = await client.get(previous_document, params=space, headers=member_headers)
            assert retired.status_code == 410 and retired.json()['detail'] == 'content_superseded'
            previous_original = f"/api/v1/source-versions/{previous['id']}/original"
            assert (await client.get(previous_original, params=space, headers=member_headers)).status_code == 410
            with database.engine.begin() as connection:
                app.state.jobs.registry.get('source.cleanup').execute(connection, {'version_id': str(UUID(int=0))})
            assert not queue.originals.path(UUID(previous['id'])).exists()
    asyncio.run(check())


def test_delegated_scopes_never_inherit_native_admin_authority(transport,source_http):
    from test_document_context_http import seed
    app,_,_,_,_,issue,owner_token,_=transport
    _,version=seed(app,owner_token,source_http[1])
    identity=app.state.auth.oidc.verify_access_token(owner_token)
    read=issue(identity,{'c0:read'})
    write=issue(identity,{'c0:write'})
    admin=issue(identity,{'c0:read','c0:write','c0:admin'})
    async def check():
        async with AsyncClient(transport=ASGITransport(app=app),base_url=ORIGIN) as http:
            http.headers['Authorization']='Bearer '+read.access_token
            assert (await http.get('/api/v1/sources/'+str(version['source_id'])+'/extraction')).status_code==200
            assert (await http.get('/api/v1/extraction-runs')).status_code==403
            path='/api/v1/sources/'+str(version['source_id'])+'/reindex'
            payload={'expected_revision':1,'idempotency_key':uuid4().hex}
            assert (await http.post(path,json=payload)).status_code==403
            http.headers['Authorization']='Bearer '+write.access_token
            assert (await http.get('/api/v1/sources/'+str(version['source_id'])+'/extraction')).status_code==403
            assert (await http.get('/api/v1/extraction-runs')).status_code==403
            http.headers['Authorization']='Bearer '+admin.access_token
            runs=await http.get('/api/v1/extraction-runs');assert runs.status_code==200
            run=runs.json()['runs'][0]
            units_path='/api/v1/extraction-runs/'+run['id']+'/units'
            assert (await http.get(units_path)).status_code==200
            empty=await http.get(units_path,params={'offset':10000})
            assert empty.status_code==200 and empty.json()['units']==[]
            assert empty.json()['run']['id']==run['id']
            http.headers['Authorization']='Bearer '+read.access_token
            diagnostics={'space_id':run['space_id']}
            assert (await http.get('/api/v1/ingestion-diagnostics',params=diagnostics)).status_code==200
            assert (await http.get(units_path)).status_code==403
            http.headers['Authorization']='Bearer '+write.access_token
            assert (await http.get('/api/v1/ingestion-diagnostics',params=diagnostics)).status_code==403
            assert (await http.post(path,json=payload)).status_code==202
    asyncio.run(check())


def test_reader_duplicate_flags_follow_published_bytes(source_http):
    async def check():
        fixture, created = source_http
        app, owner, member, _, database, _ = fixture
        worker = Worker(database, app.state.jobs.registry)
        duplicate = b'Matching published text.'
        reader = {'Authorization': 'Bearer ' + member}
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as client:
            assert (await client.get('/api/v1/me', headers=reader)).status_code == 403
            accounts = (await client.get('/api/v1/access/accounts')).json()['accounts']
            account = next(account for account in accounts if account['username'] == 'member')
            role = await client.put('/api/v1/access/accounts/' + account['id'], json={'role': 'reader'})
            assert role.status_code == 204
            assert (await client.get('/api/v1/me', headers=reader)).json()['role'] == 'reader'
            spaces = (await client.get('/api/v1/spaces', headers=reader)).json()['spaces']
            space = {'space_id': next(row['id'] for row in spaces if row['shared'])}

            async def upload(title, data, source=None):
                fields = {'title': title, 'media_type': 'text/plain'}
                if source:
                    fields.update(source_id=source, expected_revision='1')
                result = await client.post('/api/v1/sources/upload', params=space, data=fields,
                                           files={'file': ('fixture.txt', data)})
                assert result.status_code == 202
                version = result.json()
                if source is None:
                    created.append(version['source_id'])
                return version

            first = await upload('A - Matching', duplicate)
            second = await upload('B - Matching', duplicate)
            third = await upload('C - Unique', b'Unique published text.')
            assert worker.tick() >= 3

            async def diagnostics(**page):
                response = await client.get('/api/v1/ingestion-diagnostics', params={**space, **page}, headers=reader)
                assert response.status_code == 200
                return {row['source_id']: row for row in response.json()['items']}

            initial = await diagnostics()
            assert [initial[v['source_id']]['possible_duplicate'] for v in (first, second, third)] == [True, True, False]
            assert not (await diagnostics(limit=1))[first['source_id']]['possible_duplicate']

            await upload('B - Matching', b'\xff', second['source_id'])
            assert worker.tick() >= 1
            new_first = await upload('A - Matching', b'New published text.', first['source_id'])
            new_third = await upload('C - Unique', duplicate, third['source_id'])
            staged = await upload('D - No publication', duplicate)

            pending = await diagnostics()
            for version, state, matches in ((first, 'queued', True), (second, 'failed', True), (third, 'queued', False)):
                row = pending[version['source_id']]
                assert row['state'] == state and row['possible_duplicate'] is matches
                assert row['current_available'] and row['current_version_id'] == version['id']
                assert row['version_id'] is None and row['processing_generation'] is None
            row = pending[staged['source_id']]
            assert row['state'] == 'queued' and not row['current_available'] and not row['possible_duplicate']

            assert worker.tick() >= 3
            published = await diagnostics()
            assert [published[v['source_id']]['possible_duplicate'] for v in (first, second, third, staged)] == [False, True, True, True]
            for version in (new_first, second, new_third, staged):
                assert published[version['source_id']]['current_version_id'] == version['id']
    asyncio.run(check())
