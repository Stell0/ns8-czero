# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""New collectors publish through the actual SDK/OAuth/Core/PostgreSQL boundary."""
import asyncio
import json
import os
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

from httpx import ASGITransport, AsyncClient
import pytest
from c0_ingest.client import C0
from c0_ingest.errors import C0Error
from c0_ingest.sources import submit_text, verify_document
from c0_ingest.state import atomic, read
from c0_projects.cli import bootstrap
from c0_projects.model import Item, source_config, sha
from c0_projects.publish import save_snapshot,parts, sync_part, approved, verify_snapshot
from czero_core.identity import PermissionDenied
from test_ingestion_samples_http import sample_connection
from test_knowledge_http import knowledge_http
from test_mcp_http import transport
from test_spaces_http import space_http
from test_auth_http import application, ORIGIN

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='isolated PostgreSQL required')


def setup(config, definition=None):
    client=C0(config,bootstrap=True);client.select_space(config['space_id'])
    manifest={'project_id':config['space_id'],'space_id':config['space_id'],'name':'Synthetic ingestion project',
        'purpose':'Test original evidence','scope':'Fabricated documents only'}
    client.call('project_initialize',data={'manifest':manifest,'authorization_ref':'synthetic setup','idempotency_key':'setup'})
    if definition is None:
        definition=source_config({'id':'documents','adapter':'local_files','root':'inputs'})
    bootstrap(client,{'sources':[definition]},'synthetic explicit source approval')
    assert approved(client,definition)['data']['definition_hash']==sha(definition)
    return client,definition


@pytest.fixture
def saved_part_statuses(sample_connection, tmp_path):
    config, _ = sample_connection
    client, definition = setup(config)
    try:
        part = next(parts(Item('documents', 'part.md', 'Source receipt', b'Synthetic source receipt.')))
        sync_part(client, part, tmp_path / 'receipt.json', definition_hash=sha(definition), stage_only=True)
        generated = client.call('project_source_status_get', connector_id='documents', external_id=part.external_id)
        values = {key: value for key, value in generated['data'].items() if key != 'key'}
        saved = [generated]
        for external_id in ('x' * 128, 'archive/part: café+%2F'):
            receipt = client.call('project_source_status_set', data={
                'data': {**values, 'external_id': external_id},
                'idempotency_key': sha(['custom-part-receipt', external_id]),
            })
            stored = client.call('project_record_get', kind='source_sync_v1', identity='documents:' + external_id)
            assert stored['id'] == receipt['id']
            assert stored['data']['external_id'] == external_id
            saved.append(receipt)
        yield config['space_id'], client, saved
    finally:
        client.close()


def assert_same_part_status(received, saved):
    assert received['id'] == saved['id']
    assert received['revision'] == saved['revision']
    assert received['data'] == saved['data']


def test_source_status_core_round_trips_saved_part_ids(saved_part_statuses, knowledge_http):
    space_id, _, receipts = saved_part_statuses
    app, owner_token, *_ = knowledge_http
    auth = app.state.auth
    owner = auth.access.resolve(auth.oidc.verify_access_token(owner_token))
    project = app.state.projects.in_space(space_id)
    for external_id in ('', 'x' * 129, None, '\x00'):
        with pytest.raises(ValueError, match='^invalid_project_identifier$'):
            project.source_status(owner, 'documents', external_id)
    external_id = receipts[-1]['data']['external_id']
    with pytest.raises(ValueError, match='^invalid_project_identifier$'):
        project.source_status(owner, 'invalid/connector', external_id)
    for saved in receipts:
        received = project.source_status(owner, 'documents', saved['data']['external_id'])
        assert_same_part_status(received, saved)
    with pytest.raises(PermissionDenied):
        app.state.projects.in_space(uuid4()).source_status(owner, 'documents', external_id)


def test_source_status_rest_round_trips_saved_part_ids(saved_part_statuses, knowledge_http):
    space_id, _, receipts = saved_part_statuses
    app, owner, member, *_ = knowledge_http
    path = '/api/v1/project/source-status'

    async def check():
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as rest:
            lookup = {'space_id': space_id, 'connector_id': 'documents'}
            for external_id in ('', 'x' * 129):
                invalid = await rest.get(path, params={**lookup, 'external_id': external_id})
                assert invalid.status_code == 422 and invalid.json() == {'detail': 'invalid_project_request'}
            custom = {**lookup, 'external_id': receipts[-1]['data']['external_id']}
            wrong_connector = await rest.get(path, params={**custom, 'connector_id': 'invalid/connector'})
            assert wrong_connector.status_code == 422
            denied = await rest.get(path, params=custom, headers={'Authorization': 'Bearer ' + member})
            assert denied.status_code == 403 and denied.json() == {'detail': 'forbidden'}
            for saved in receipts:
                response = await rest.get(path, params={**lookup, 'external_id': saved['data']['external_id']})
                assert response.status_code == 200
                assert_same_part_status(response.json(), saved)

    asyncio.run(check())


def test_source_status_mcp_round_trips_saved_part_ids(saved_part_statuses):
    _, client, receipts = saved_part_statuses
    for saved in receipts:
        received = client.call('project_source_status_get', connector_id='documents',
                               external_id=saved['data']['external_id'])
        assert_same_part_status(received, saved)


def test_source_repeat_changed_and_lost_publication_reply_preserve_versions(sample_connection,knowledge_http,tmp_path,monkeypatch):
    config,_=sample_connection;client,definition=setup(config)
    try:
        item=Item('documents','article.md','Original','Original café evidence.\n'.encode(), 'text/markdown',provenance={'relative_path':'article.md'})
        part=next(parts(item));journal=tmp_path/'publication.json'
        original=client.call;lost=[]
        def fail_after_save(name,**arguments):
            result=original(name,**arguments)
            if name=='sources_ingest_text' and not lost:
                lost.append(result['id']);raise C0Error('Synthetic lost publication response')
            return result
        monkeypatch.setattr(client,'call',fail_after_save)
        with pytest.raises(C0Error):sync_part(client,part,journal,definition_hash=sha(definition),attempts=4,seconds=0)
        first=sync_part(client,part,journal,definition_hash=sha(definition),attempts=4,seconds=0)
        first_snapshot = save_snapshot(client, item, [first])
        again=sync_part(client,part,journal,definition_hash=sha(definition),attempts=4,seconds=0)
        assert first==again and first['version_id']==lost[0]
        assert len(client.call('source_versions_list',source_id=first['source_id'])['versions'])==1
        changed=next(parts(Item('documents','article.md','Original',b'Changed original evidence.\n','text/markdown')))
        second=sync_part(client,changed,journal,definition_hash=sha(definition),attempts=4,seconds=0)
        assert second['source_id']==first['source_id'] and second['version_id']!=first['version_id']
        assert client.call('source_documents_get',logical_document_id=save_snapshot(client,changed.item,[second])['id'])['body']==changed.content.decode()
        assert len(client.call('source_versions_list',source_id=first['source_id'])['versions'])==1
        with pytest.raises(C0Error,match='content_superseded'):client.call('documents_get',version_id=first['version_id'])
        with pytest.raises(C0Error):client.call('project_records_list',kind='source_sync_history_v1')
        # The applied earlier observation cannot roll back a newer generation.
        with pytest.raises(C0Error,match='superseded'):sync_part(client,part,journal,definition_hash=sha(definition),attempts=4,seconds=0)
        # A fresh observation returning to A is a valid new update, with new IDs.
        returned=Item('documents','article.md','Original',item.content,'text/markdown',provenance=item.provenance)
        third=sync_part(client,next(parts(returned)),journal,definition_hash=sha(definition),attempts=4,seconds=0)
        restored=save_snapshot(client,returned,[third])
        assert restored['id']==save_snapshot(client,returned,[third])['id']
        assert third['source_id']==first['source_id'] and third['version_id'] not in (first['version_id'],second['version_id'])
        assert verify_snapshot(client, returned, restored)['body'] == item.content.decode()
        with pytest.raises(C0Error, match='content_superseded'):
            verify_snapshot(client, item, first_snapshot)
        assert len(client.call('source_versions_list',source_id=third['source_id'])['versions'])==1
    finally:client.close()


def test_prepared_text_replacement_preserves_concurrent_writer(sample_connection, knowledge_http, tmp_path, monkeypatch):
    config, _ = sample_connection
    client, definition = setup(config)
    writer = C0(config)
    try:
        writer.select_space(config['space_id'])
        part = next(parts(Item('documents', 'article.md', 'Original', b'Prepared replacement.')))
        key = sha([part.item.connector_id, part.external_id])
        original = dict(body='Original evidence.', title=part.item.title,
                        metadata={'external_key': key}, external_key=key)
        created = submit_text(client, **original)
        assert submit_text(client, **original) == created
        verify_document(client, created, original['body'], attempts=4, seconds=0)
        observed = client.call('sources_get', source_id=created['source_id'])
        replacement = {**original, 'body': 'Concurrent writer evidence.', 'source': observed}
        committed = []
        attempted = []
        call = client.call

        def capture_submission(name, **arguments):
            if name == 'sources_ingest_text':
                attempted.append(arguments['data'])
            return call(name, **arguments)

        def save_and_advance(path, data):
            atomic(path, data)
            if not committed:
                [entry] = read(path).values()
                assert entry['state'] == 'prepared' and entry['intent']['source_revision'] == observed['revision']
                committed.append(submit_text(writer, **replacement))

        monkeypatch.setattr('c0_projects.publish.atomic', save_and_advance)
        monkeypatch.setattr(client, 'call', capture_submission)
        journal = tmp_path / 'publication.json'
        with pytest.raises(C0Error):
            sync_part(client, part, journal, definition_hash=sha(definition), stage_only=True)
        [request] = attempted

        async def check_conflict():
            # MCP currently emits a generic rejection for this operation.
            app, owner, *_ = knowledge_http
            async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                                   headers={'Authorization': 'Bearer ' + owner}) as rest:
                response = await rest.post('/api/v1/sources/ingest-text', json=request,
                                           params={'space_id': config['space_id']})
            assert response.status_code == 409 and response.json()['detail'] == 'source_conflict'

        asyncio.run(check_conflict())
        [entry] = read(journal).values()
        assert entry['state'] == 'prepared' and entry['intent']['source_revision'] == observed['revision']
        [winner] = committed
        assert submit_text(writer, **replacement) == winner
        verify_document(writer, winner, replacement['body'], attempts=4, seconds=0)
        versions = client.call('source_versions_list', source_id=created['source_id'])['versions']
        assert [version['id'] for version in versions] == [winner['id']]
    finally:
        writer.close()
        client.close()


def test_queued_extraction_cannot_be_claimed_verified_and_cursors_do_not_advance(sample_connection,knowledge_http,tmp_path):
    config,_=sample_connection;client,definition=setup(config)
    try:
        part=next(parts(Item('documents','queued.md','Queued',b'Original queued extraction.')))
        with pytest.raises(C0Error):sync_part(client,part,tmp_path/'pending.json',definition_hash=sha(definition),attempts=1,seconds=0)
        pending=client.call('project_source_status_get',connector_id='documents',external_id=part.external_id)
        assert pending['data']['sync_status']=='partial' and pending['data']['extraction_status']=='queued'
        bad={k:v for k,v in pending['data'].items() if k!='key'};bad['sync_status']='verified'
        with pytest.raises(C0Error):
            client.call('project_source_status_set',data={'data':bad,'expected_revision':pending['revision'],'idempotency_key':'premature'})
        with pytest.raises(C0Error):client.call('project_records_list',kind='source_sync_history_v1')
    finally:client.close()


def test_batch_staging_queues_all_before_waiting_and_recovers_through_normal_readback(sample_connection,knowledge_http,tmp_path):
    from czero_core.worker import Worker
    config,_=sample_connection;client,definition=setup(config)
    try:
        originals=[Item('documents',name,name,('Complete '+name+' body.\n').encode()) for name in ('first','second')]
        pieces=[next(parts(item)) for item in originals];journal=tmp_path/'batch.json'
        timings={}
        staged=[sync_part(client,part,journal,definition_hash=sha(definition),stage_only=True,timings=timings) for part in pieces]
        assert timings['publication_seconds']>0
        assert all(r['status']=='queued' for r in staged)
        assert all(client.call('project_source_status_get',connector_id='documents',external_id=part.external_id)['data']['sync_status']=='queued' for part in pieces)
        assert client.call('knowledge_search',options={'query':'Complete','mode':'text','rerank':'off'})['hits']==[]
        # Repeating the submitted stage reconciles the same versions and journal.
        assert [sync_part(client,part,journal,definition_hash=sha(definition),stage_only=True) for part in pieces]==staged
        worker=Worker(knowledge_http[4],knowledge_http[0].state.jobs.registry)
        worker.tick();worker.tick()
        for item,part,queued in zip(originals,pieces,staged):
            verified=sync_part(client,part,journal,definition_hash=sha(definition),attempts=1,seconds=0)
            assert verified['status']=='verified' and verified['version_id']==queued['version_id']
            saved=save_snapshot(client,item,[verified])
            assert client.call('source_documents_get',logical_document_id=saved['id'])['body']==item.content.decode()
    finally:client.close()


def test_partial_collection_keeps_success_cursor_and_recovers_with_fenced_revision(sample_connection,knowledge_http,tmp_path):
    from c0_projects.cli import connector_status
    from c0_projects.model import Batch
    config,_=sample_connection;client,definition=setup(config)
    try:
        from c0_projects.publish import save_snapshot
        original=Item('documents','cursor.md','Original cursor evidence',b'Synthetic persisted cursor evidence.')
        receipt=sync_part(client,next(parts(original)),tmp_path/'cursor.json',definition_hash=sha(definition),attempts=4,seconds=0)
        save_snapshot(client,original,[receipt]);proof=[receipt['receipt_id']]
        first=connector_status(client,definition,Batch(cursor={'page':1}),0,0)
        partial=connector_status(client,definition,Batch(cursor={'page':2},status='partial',errors=['github_rate_limit']),1,1,proof)
        assert json.loads(partial['data']['remote_cursor'])=={'page':1}
        assert json.loads(partial['data']['progress_cursor'])=={'page':2}
        assert partial['data']['last_success_at']==first['data']['last_success_at']
        assert partial['data']['attempt_count']==1 and partial['data']['retry_after']
        unverified=connector_status(client,definition,Batch(cursor={'page':3}),0,1)
        assert json.loads(unverified['data']['progress_cursor'])=={'page':2}
        assert json.loads(unverified['data']['remote_cursor'])=={'page':1}
        assert unverified['data']['attempt_count']==2
        stale={k:v for k,v in first['data'].items() if k!='key'}
        with pytest.raises(C0Error):client.call('project_connector_status_set',data={'data':stale,'expected_revision':1,'idempotency_key':'stale-collector'})
        recovered=connector_status(client,definition,Batch(cursor={'page':3}),1,1,proof)
        assert recovered['data']['status']=='complete' and recovered['data']['retry_after']==''
        assert json.loads(recovered['data']['remote_cursor'])=={'page':3}
    finally:client.close()


@pytest.mark.parametrize(('extension', 'media_type'), [
    ('pdf', 'application/pdf'),
    ('docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
])
def test_binary_uses_actual_existing_rest_upload_and_immutable_citations(
    sample_connection, knowledge_http, tmp_path, extension, media_type,
):
    import asyncio
    import httpx
    from c0_ingest.auth import credentials
    from czero_core.worker import Worker
    from test_auth_http import ORIGIN
    config,_=sample_connection;client,definition=setup(config)
    filename = f'original.{extension}'
    original = (Path(__file__).parents[1] / 'fixtures' / 'evidence' / f'sample.{extension}').read_bytes()
    if extension == 'pdf':
        replacement = original.replace(b'/Producer (pypdf)', b'/Producer (proof)', 1)
    else:
        archive = BytesIO(original)
        with ZipFile(archive, 'a') as document:
            document.comment = b'Synthetic archive revision'
        replacement = archive.getvalue()
    assert replacement != original
    item = Item('documents', filename, 'Synthetic original', original, media_type)
    part = next(parts(item))

    def binary(client,part,source):
        metadata = {
            'external_key': sha([part.item.connector_id, part.external_id]),
            'connector_id': part.item.connector_id,
            'external_id': part.external_id,
            'parent_external_id': part.item.external_id,
            'original_url': part.item.original_url,
            'canonical_url': part.item.canonical_url,
            'provenance': part.item.provenance,
        }
        form = {'title': part.item.title, 'media_type': part.item.media_type,
                'retain_original': 'true', 'metadata': json.dumps(metadata)}
        if source:
            form.update(source_id=source['id'], expected_revision=str(source['revision']))

        async def send():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=knowledge_http[0]),base_url=ORIGIN) as rest:
                response=await rest.post('/api/v1/sources/upload',params={'space_id':client.space_id},
                    headers={'Authorization':'Bearer '+credentials(client.config)},
                    data=form, files={'file':(filename,part.content,part.item.media_type)})
                assert response.status_code==202,response.text
                return response.json()
        version=asyncio.run(send())
        Worker(knowledge_http[4],knowledge_http[0].state.jobs.registry).tick()
        return version
    try:
        first=sync_part(client,part,tmp_path/'binary.json',definition_hash=sha(definition),binary_publisher=binary,attempts=3,seconds=0)
        second=sync_part(client,part,tmp_path/'binary.json',definition_hash=sha(definition),binary_publisher=binary,attempts=3,seconds=0)
        assert first==second
        assert len(client.call('source_versions_list',source_id=first['source_id'])['versions'])==1
        assert client.call('documents_get',version_id=first['version_id'])['body'].strip()
        saved = save_snapshot(client, item, [first])
        original_document = verify_snapshot(client, item)
        assert original_document['content_hash'] == item.content_hash

        changed = Item('documents', filename, item.title, replacement, media_type)
        updated = sync_part(client, next(parts(changed)), tmp_path/'binary.json',
                            definition_hash=sha(definition), binary_publisher=binary, attempts=3, seconds=0)
        assert updated['source_id'] == first['source_id']
        assert updated['version_id'] != first['version_id']
        assert save_snapshot(client, changed, [updated])['id'] == saved['id']
        current_document = verify_snapshot(client, changed)
        assert current_document['revision_id'] != original_document['revision_id']
        assert current_document['body'] == original_document['body']
        assert current_document['text_hash'] == original_document['text_hash']
        assert current_document['content_hash'] == changed.content_hash != item.content_hash
        with pytest.raises(C0Error, match='current_document_readback_mismatch'):
            verify_snapshot(client, item)

        returned = Item('documents', filename, item.title, original, media_type)
        restored = sync_part(client, next(parts(returned)), tmp_path/'binary.json',
                             definition_hash=sha(definition), binary_publisher=binary, attempts=3, seconds=0)
        latest = save_snapshot(client, returned, [restored])
        assert latest['id'] == saved['id'] and latest['revision'] > saved['revision']
        latest_document = verify_snapshot(client, returned, latest)
        assert latest_document['content_hash'] == original_document['content_hash']
        assert latest_document['revision_id'] != original_document['revision_id']
        with pytest.raises(C0Error, match='content_superseded'):
            verify_snapshot(client, item, saved)
    finally:client.close()


def test_large_source_shrink_has_exact_current_snapshot_and_retained_old_parts(sample_connection,knowledge_http,tmp_path):
    from c0_projects.publish import save_snapshot
    config,_=sample_connection;client,definition=setup(config)
    try:
        large=Item('documents','large.md','Large original',('A bounded original paragraph.\n\n'*6000).encode(),'text/markdown')
        initial=[sync_part(client,part,tmp_path/'large.json',definition_hash=sha(definition),attempts=4,seconds=0) for part in parts(large,limit=131072)]
        assert len(initial)==2
        first=save_snapshot(client,large,initial)
        assert len(first['data']['part_receipt_ids'])==2
        short=Item('documents','large.md','Shortened original',b'Updated shorter original.\n','text/markdown')
        current=[sync_part(client,part,tmp_path/'large.json',definition_hash=sha(definition),attempts=4,seconds=0) for part in parts(short)]
        second=save_snapshot(client,short,current)
        assert second['id']==first['id'] and len(second['data']['part_receipt_ids'])==1
        assert save_snapshot(client,short,current)==second
        with pytest.raises(C0Error):client.call('project_records_list',kind='source_snapshot_history_v1')
        for old in initial:
            with pytest.raises(C0Error,match='content_superseded'):client.call('documents_get',version_id=old['version_id'])
        bad={'connector_id':'documents','external_id':short.external_id,'content_hash':short.content_hash,
            'part_receipt_ids':[row['receipt_id'] for row in initial],'expected_revision':second['revision'],'idempotency_key':'wrong-old-parts'}
        with pytest.raises(C0Error):client.call('project_source_snapshot_set',data=bad)
    finally:client.close()


@pytest.mark.parametrize('unreadable', [False, True], ids=['complete-inventory', 'unreadable-file'])
def test_cli_wikiplant_export_resumes_verified_inventory(sample_connection, transport, tmp_path, monkeypatch, unreadable):
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    from c0_projects import cli

    config, _ = sample_connection
    definition = source_config({'id': 'legacy', 'adapter': 'wikiplant_export', 'root': 'export', 'max_items': 1})
    client, definition = setup(config, definition)
    try:
        # Leave time for the first retry to elapse without sleeping or changing the CLI.
        clock = datetime.now(timezone.utc) - timedelta(minutes=2)
        monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)
        job = tmp_path / 'job'
        job.mkdir(mode=0o700)
        (job / 'config').mkdir(mode=0o700)
        (job / '.env').write_text('C0_FIXTURE=synthetic\n')
        (job / '.env').chmod(0o600)
        export = job / 'export'
        (export / 'data').mkdir(parents=True)
        (export / 'INSTANCE.json').write_text(json.dumps({'instance_id': 'synthetic-legacy'}))
        originals = {'first.md': 'First original', 'second.md': 'Second original'}
        for name, body in originals.items():
            (export / 'data' / name).write_text(body)
        if unreadable:
            (export / 'data' / 'blocked.md').write_bytes(b'')
        path = job / 'config' / 'project.json'
        path.write_text(json.dumps({'schema_version': 1, 'server_url': config['url'],
                                    'project_space_id': config['space_id'], 'sources': [definition]}))
        monkeypatch.setattr(cli, 'connection_settings', lambda _: config)
        args = SimpleNamespace(group='sources', operation='sync', config=path, job=job,
                               dry_run=False, apply=True, authorization_ref=None)

        first, code = cli.run(args)
        assert code == 2 and first['status'] == 'PARTIAL' and first['verified'] == 1
        partial, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        progress = json.loads(partial['data']['progress_cursor'])
        assert progress['offset'] == (2 if unreadable else 1) and progress['complete'] is False
        assert partial['data']['last_success_at'] == '' and partial['data']['remote_cursor'] == ''
        retry_at = datetime.fromisoformat(partial['data']['retry_after'])
        assert clock < retry_at < datetime.now(timezone.utc)
        clock = retry_at + timedelta(seconds=1)

        resumed, code = cli.run(args)
        assert resumed['verified'] == 1
        assert resumed['resource_refs'][0]['version_id'] != first['resource_refs'][0]['version_id']
        status, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        coverage = status['data']
        if unreadable:
            assert code == 2 and resumed['status'] == 'PARTIAL'
            assert coverage['status'] == 'partial' and coverage['last_error'] == 'local_file_unavailable'
            assert not coverage['last_success_at'] and not coverage['remote_cursor'] and coverage['retry_after']
            cursor = json.loads(coverage['progress_cursor'])
            assert cursor['offset'] == 0 and cursor['complete'] is False
        else:
            assert code == 0 and resumed['status'] == 'SAVED'
            assert coverage['status'] == 'complete' and coverage['last_success_at'] and not coverage['retry_after']
            assert coverage['remote_cursor'] == coverage['progress_cursor']
            assert json.loads(coverage['remote_cursor']) == {**progress, 'offset': 2, 'complete': True}
        snapshots = client.call('project_records_list', kind='source_snapshot_v1')['objects']
        assert {row['data']['external_id']: row['data']['content_hash'] for row in snapshots} == {
            'synthetic-legacy:data/' + name: sha(body.encode()) for name, body in originals.items()
        }
    finally:
        client.close()


def test_private_cli_dry_run_resume_status_and_verify_use_actual_c0(sample_connection,knowledge_http,tmp_path,monkeypatch):
    from types import SimpleNamespace
    from c0_projects import cli
    config,_=sample_connection;client,definition=setup(config)
    job=tmp_path/'job';job.mkdir(mode=0o700);(job/'config').mkdir(mode=0o700)
    (job/'.env').write_text('C0_FIXTURE=synthetic\n');(job/'.env').chmod(0o600)
    (job/'inputs').mkdir();original=job/'inputs/article.md';original.write_text('Synthetic original CLI evidence.')
    path=job/'config/project.json';path.write_text(json.dumps({'schema_version':1,'server_url':config['url'],
        'project_space_id':config['space_id'],'sources':[definition]}))
    monkeypatch.setattr(cli,'connection_settings',lambda _:config)
    def run(operation,**changes):
        args=SimpleNamespace(group='sources',operation=operation,config=path,job=job,dry_run=False,apply=True,authorization_ref=None)
        for field,value in changes.items():setattr(args,field,value)
        return cli.run(args)
    try:
        assert run('validate')[0]['writes_c0']==0
        assert run('scan')[0]['writes_c0']==0
        dry,code=run('sync',dry_run=True,apply=False)
        assert code==0 and dry['status']=='dry_run'
        assert client.call('sources_list')['sources']==[]
        saved,code=run('sync');assert code==0 and saved['status']=='SAVED' and saved['verified']==1
        original.write_text('Changed on disk after the frozen scan.')
        resumed,code=run('resume');assert code==0 and resumed['resource_refs'][0]['version_id']==saved['resource_refs'][0]['version_id']
        assert len(client.call('sources_list')['sources'])==1
        assert run('verify')[0]['verified']==1
        assert run('status')[0]['connectors'][0]['data']['status']=='complete'
        snapshots=client.call('project_records_list',kind='source_snapshot_v1')['objects']
        assert len(snapshots)==1 and snapshots[0]['data']['content_hash']==sha(b'Synthetic original CLI evidence.')
    finally:client.close()


def test_cli_local_enumeration_error_preserves_successful_coverage(sample_connection, tmp_path, monkeypatch):
    from types import SimpleNamespace
    from c0_projects import cli

    config, _ = sample_connection
    client, definition = setup(config)
    job = tmp_path / 'job'
    job.mkdir(mode=0o700)
    (job / 'config').mkdir(mode=0o700)
    (job / '.env').write_text('C0_FIXTURE=synthetic\n')
    (job / '.env').chmod(0o600)
    child = job / 'inputs' / 'nested'
    child.mkdir(parents=True)
    (job / 'inputs' / 'visible.md').write_text('Readable original')
    (child / 'hidden.md').write_text('Original in the nested directory')
    path = job / 'config' / 'project.json'
    path.write_text(json.dumps({'schema_version': 1, 'server_url': config['url'],
                                'project_space_id': config['space_id'], 'sources': [definition]}))
    monkeypatch.setattr(cli, 'connection_settings', lambda _: config)
    args = SimpleNamespace(group='sources', operation='sync', config=path, job=job,
                           dry_run=False, apply=True, authorization_ref=None)
    real_scandir = os.scandir

    def fail_child(path):
        if path in (child, str(child)):
            raise PermissionError('Synthetic child enumeration error')
        return real_scandir(path)

    try:
        saved, code = cli.run(args)
        assert code == 0 and saved['verified'] == 2
        before, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        assert before['data']['status'] == 'complete' and before['data']['last_success_at']
        with monkeypatch.context() as failed:
            failed.setattr(os, 'scandir', fail_child)
            partial, code = cli.run(args)
        assert code == 2 and partial['status'] == 'PARTIAL' and partial['verified'] == 1
        after, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        coverage = after['data']
        assert coverage['status'] == 'partial' and coverage['last_error'] == 'local_directory_unavailable'
        assert coverage['remote_cursor'] == before['data']['remote_cursor']
        assert coverage['last_success_at'] == before['data']['last_success_at']
        assert coverage['attempt_count'] == 1 and coverage['retry_after']
        retry = json.loads(coverage['progress_cursor'])
        assert retry['complete'] is False and retry['offset'] == 0
        assert len(client.call('project_records_list', kind='source_snapshot_v1')['objects']) == 2
    finally:
        client.close()


def configure_source_cli(job, config, definition, monkeypatch, capsys):
    from c0_projects import cli

    job.mkdir(mode=0o700)
    (job / '.env').write_text('C0_FIXTURE=synthetic\n')
    (job / '.env').chmod(0o600)
    (job / 'config').mkdir(mode=0o700)
    path = job / 'config' / 'project.json'
    path.write_text(json.dumps({'schema_version': 1, 'server_url': config['url'],
                                'project_space_id': config['space_id'], 'sources': [definition]}))
    monkeypatch.setattr(cli, 'connection_settings', lambda _: config)

    def invoke(operation, *flags):
        code = cli.main(['sources', operation, '--config', str(path), '--job', str(job), *flags])
        return json.loads(capsys.readouterr().out), code

    return invoke


def test_cli_dry_run_reports_lookup_failure_and_preserves_valid_plans(sample_connection, tmp_path, monkeypatch, capsys):
    config, _ = sample_connection
    client, definition = setup(config)
    job = tmp_path / 'job'
    cli = configure_source_cli(job, config, definition, monkeypatch, capsys)
    inputs = job / 'inputs'
    inputs.mkdir()
    try:
        for name in ('current.md', 'changed.md'):
            (inputs / name).write_text('Synthetic original ' + name)
        saved, code = cli('sync', '--apply')
        assert code == 0 and saved['verified'] == 2
        before_sources = client.call('sources_list')['sources']
        before = {kind: client.call('project_records_list', kind=kind)['objects']
                  for kind in ('source_snapshot_v1', 'connector_sync_v1', 'run_v1')}
        (inputs / 'changed.md').write_text('A new synthetic revision')
        (inputs / 'new.md').write_text('A new synthetic document')
        (inputs / 'blocked.md').write_text('A synthetic document with a failed lookup')
        original_call = C0.call
        blocked_id = next(parts(Item('documents', 'blocked.md', 'blocked.md', b'Synthetic'))).external_id
        failures = []

        def fail_receipt(self, name, **kwargs):
            if (name == 'objects_list' and kwargs.get('type_name') == 'c0_project_source_sync_v1'
                    and json.loads(kwargs['where'])['external_id'] == blocked_id):
                failures.append(blocked_id)
                raise C0Error('Synthetic failed receipt lookup')
            return original_call(self, name, **kwargs)

        with monkeypatch.context() as failed:
            failed.setattr(C0, 'call', fail_receipt)
            partial, code = cli('sync', '--dry-run')
        assert failures == [blocked_id]
        assert sorted(row['status'] for row in partial['resource_refs']) == [
            'BLOCKED', 'unchanged', 'would_create', 'would_update']
        assert code == 2 and partial['status'] == 'PARTIAL'
        ready, code = cli('sync', '--dry-run')
        assert code == 0 and ready['status'] == 'dry_run'
        assert sorted(row['status'] for row in ready['resource_refs']) == [
            'unchanged', 'would_create', 'would_create', 'would_update']
        assert client.call('sources_list')['sources'] == before_sources
        assert before == {kind: client.call('project_records_list', kind=kind)['objects'] for kind in before}
    finally:
        client.close()


@pytest.mark.parametrize('empty', [False, True], ids=['matching-document', 'empty-scan'])
def test_cli_verify_keeps_website_scan_pending_until_coverage(sample_connection, transport, tmp_path, monkeypatch, capsys, empty):
    from datetime import datetime, timedelta, timezone
    from c0_projects import website

    config, _ = sample_connection
    client, _ = setup(config)
    seed = 'https://docs.example.invalid/manual/start'
    definition = source_config({'id': 'manual', 'adapter': 'website', 'website': {
        'seeds': [seed], 'allowed_roots': ['https://docs.example.invalid/manual/'],
        'exclude': ['*/start'] if empty else []}})
    job = tmp_path / 'website-job'
    cli = configure_source_cli(job, config, definition, monkeypatch, capsys)
    requests = []

    class Site:
        def __init__(self, _definition):
            self.requests = 0
            self.downloaded = 0

        def response(self, url, *, validate_url, **_):
            validate_url(url)
            self.requests += 1
            requests.append(url)
            if url.endswith('/sitemap.xml'):
                return b'', url, 'application/xml', {'status': 404}
            if url.endswith('/robots.txt'):
                body, media = b'User-agent: *\nAllow: /\n', 'text/plain'
            else:
                assert url == seed
                body, media = b'<article><h1>Manual</h1><p>Synthetic reference prose.</p></article>', 'text/html'
            self.downloaded += len(body)
            return body, url, media, {'status': 200}

        def close(self):
            pass

    monkeypatch.setattr(website, 'Fetcher', Site)
    clock = datetime.now(timezone.utc)
    monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)
    original_call = C0.call

    def fail_coverage(self, name, **kwargs):
        if name == 'project_connector_status_set':
            raise C0Error('Synthetic stopped before durable coverage')
        return original_call(self, name, **kwargs)

    try:
        bootstrap(client, {'sources': [definition]}, 'synthetic website approval')
        with monkeypatch.context() as failed:
            failed.setattr(C0, 'call', fail_coverage)
            interrupted, code = cli('sync', '--apply')
        assert code == 1 and interrupted['status'] == 'BLOCKED'
        latest = job / 'data' / 'c0-projects' / 'latest.json'
        pending = read(latest)
        assert not pending.get('verified')
        assert not client.call('project_records_list', kind='connector_sync_v1')['objects']
        snapshots = client.call('project_records_list', kind='source_snapshot_v1')['objects']
        assert len(snapshots) == (0 if empty else 1)

        verified, code = cli('verify')
        assert code == 0 and verified['verified'] == len(snapshots)
        assert read(latest) == pending
        assert not client.call('project_records_list', kind='connector_sync_v1')['objects']

        clock += timedelta(minutes=16)
        requests_before = list(requests)
        resumed, code = cli('sync', '--apply')
        assert code == 0 and resumed['verified'] == len(snapshots)
        assert requests == requests_before and read(latest) == {**pending, 'verified': True}
        coverage, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        assert coverage['data']['status'] == 'complete' and coverage['data']['verified_items'] == len(snapshots)
        run, = client.call('project_records_list', kind='run_v1')['objects']
        assert run['data']['state'] == 'complete' and coverage['id'] in run['data']['result_refs']
    finally:
        client.close()


@pytest.mark.parametrize('coverage_kind', ['missing', 'definition', 'wrong-cursor', 'prior-scan', 'matching'])
def test_cli_completed_website_scan_reads_back_exact_coverage(
        sample_connection, transport, tmp_path, monkeypatch, capsys, coverage_kind):
    from datetime import datetime, timedelta, timezone
    from c0_projects.cli import connector_status, save_scan
    from c0_projects.model import Batch
    from c0_projects.website_state import prepare_scan, recover_scan
    from c0_projects.workflow import SourceWorkflow

    config, _ = sample_connection
    client, _ = setup(config)
    root = 'https://docs.example.invalid/manual/'
    definition = source_config({'id': 'manual', 'adapter': 'website',
                                'website': {'seeds': [root], 'allowed_roots': [root]}})
    job = tmp_path / 'website-job'
    invoke = configure_source_cli(job, config, definition, monkeypatch, capsys)
    state = job / 'data' / 'c0-projects'
    latest = state / 'latest.json'
    try:
        bootstrap(client, {'sources': [definition]}, 'synthetic website approval')
        scan = prepare_scan(state)
        batch = Batch(cursor={'position': 1})
        manifest = save_scan(scan, [(definition, batch)], prepared=True)
        recover_scan(state)
        pending = read(latest)
        coverage = None
        if coverage_kind == 'prior-scan':
            clock = datetime.now(timezone.utc)
            monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)
            earlier = SourceWorkflow(client, definition['id'], 'synthetic-prior-scan')
            coverage = connector_status(earlier, definition, batch, 0, 0)
            earlier.finish(coverage, True)
            clock += timedelta(seconds=1)
        publisher = SourceWorkflow(client, definition['id'], sha(manifest))
        if coverage_kind == 'definition':
            coverage = approved(client, definition)
        elif coverage_kind in ('wrong-cursor', 'matching'):
            observed = Batch(cursor={'position': 2}) if coverage_kind == 'wrong-cursor' else batch
            coverage = connector_status(publisher, definition, observed, 0, 0)
        publisher.finish(coverage, True)
        assert publisher.completed
        before_runs = client.call('project_records_list', kind='run_v1')['objects']
        before_coverage = client.call('project_records_list', kind='connector_sync_v1')['objects']

        result, code = invoke('sync', '--apply')

        if coverage_kind == 'matching':
            assert code == 0 and result['status'] == 'SAVED'
            assert read(latest) == {**pending, 'verified': True}
        else:
            assert code == 1 and result['status'] == 'BLOCKED'
            assert read(latest) == pending and scan.is_dir()
        assert client.call('project_records_list', kind='connector_sync_v1')['objects'] == before_coverage
        assert client.call('project_records_list', kind='run_v1')['objects'] == before_runs
    finally:
        client.close()


@pytest.mark.parametrize('saved_deferred', [False, True], ids=['fresh-poll', 'legacy-pending'])
def test_cli_deferred_website_poll_preserves_acknowledged_scan_and_retries_when_due(
        sample_connection, transport, tmp_path, monkeypatch, capsys, saved_deferred):
    from datetime import datetime, timedelta, timezone
    from pathlib import Path
    from c0_projects import cli as source_cli, website, website_state
    from c0_projects.model import Batch
    from c0_projects.website_state import prepare_scan, recover_scan

    config, _ = sample_connection
    client, _ = setup(config)
    root = 'https://docs.example.invalid/manual/'
    seeds = [root + 'first', root + 'second']
    definition = source_config({'id': 'manual', 'adapter': 'website', 'max_items': 1,
                                'website': {'seeds': seeds, 'allowed_roots': [root]}})
    job = tmp_path / 'website-job'
    invoke = configure_source_cli(job, config, definition, monkeypatch, capsys)
    requests = []

    class Site:
        def __init__(self, _definition):
            self.requests = 0
            self.downloaded = 0

        def response(self, url, *, validate_url, **_):
            validate_url(url)
            self.requests += 1
            requests.append(url)
            if url.endswith('/sitemap.xml'):
                return b'', url, 'application/xml', {'status': 404}
            if url.endswith('/robots.txt'):
                body, media = b'User-agent: *\nAllow: /\n', 'text/plain'
            else:
                assert url in seeds
                label = url.rsplit('/', 1)[-1]
                body = f'<article><h1>{label}</h1><p>Synthetic reference prose for {label}.</p></article>'.encode()
                media = 'text/html'
            self.downloaded += len(body)
            return body, url, media, {'status': 200}

        def close(self):
            pass

    monkeypatch.setattr(website, 'Fetcher', Site)
    clock = datetime.now(timezone.utc) + timedelta(minutes=5)
    monkeypatch.setattr(transport[0].state.projects, 'clock', lambda: clock)
    try:
        bootstrap(client, {'sources': [definition]}, 'synthetic website approval')
        first, code = invoke('sync', '--apply')
        assert code == 2 and first['status'] == 'PARTIAL' and first['verified'] == 1
        state = job / 'data' / 'c0-projects'
        latest = state / 'latest.json'
        original = read(latest)
        original_scan = Path(original['directory'])
        assert original['verified'] is True and original_scan.is_dir()
        coverage = client.call('project_records_list', kind='connector_sync_v1')['objects']
        runs = client.call('project_records_list', kind='run_v1')['objects']
        retry_at = datetime.fromisoformat(coverage[0]['data']['retry_after'])
        assert retry_at > datetime.now(timezone.utc)
        if saved_deferred:
            placeholder = prepare_scan(state)
            deferred_batch = Batch(status='partial', errors=['retry_deferred'], retry_after=retry_at.isoformat(),
                                   attempted=False)
            source_cli.save_scan(placeholder, [(definition, deferred_batch)], prepared=True)
            recover_scan(state)
        selected = read(latest)
        owned = read(state / 'website-owned-scans.json')
        before = list(requests)

        deferred, code = invoke('sync', '--apply')
        assert code == 2 and deferred['status'] == 'PARTIAL' and deferred['verified'] == 0
        assert requests == before and read(latest) == selected and original_scan.is_dir()
        assert read(state / 'website-owned-scans.json') == owned
        assert client.call('project_records_list', kind='connector_sync_v1')['objects'] == coverage
        assert client.call('project_records_list', kind='run_v1')['objects'] == runs

        clock = retry_at + timedelta(seconds=1)
        monkeypatch.setattr(source_cli, 'now', lambda: clock.isoformat())
        if saved_deferred:
            def failed_prepare(*args, **kwargs):
                raise OSError('Synthetic interruption before replacement staging')

            with monkeypatch.context() as failed:
                failed.setattr(website_state, 'prepare_scan', failed_prepare)
                interrupted, code = invoke('sync', '--apply')
            assert code == 1 and interrupted['status'] == 'BLOCKED'
            recover_scan(state)
            assert read(latest) == selected and read(state / 'website-owned-scans.json') == owned
            assert client.call('project_records_list', kind='run_v1')['objects'] == runs

        resumed, code = invoke('sync', '--apply')
        assert code == 0 and resumed['status'] == 'SAVED' and resumed['verified'] == 1
        current = read(latest)
        assert current['verified'] is True and current['directory'] != original['directory']
        assert not original_scan.exists() and seeds[1] in requests[len(before):]
        if saved_deferred:
            assert current['directory'] != str(placeholder) and placeholder.is_dir()
            assert read(state / 'website-owned-scans.json') == [Path(current['directory']).relative_to(state).as_posix()]
        completed, = client.call('project_records_list', kind='connector_sync_v1')['objects']
        assert completed['data']['status'] == 'complete' and completed['data']['retry_after'] == ''
    finally:
        client.close()


def test_c0_space_source_uses_explicit_authorized_space_and_immutable_revision(sample_connection,knowledge_http,tmp_path):
    from c0_projects.adapters import collect
    config,_=sample_connection;client,definition=setup(config)
    try:
        page=client.call('wiki_pages_create',data={'slug':'synthetic-source','title':'Same topic label',
            'body':'Synthetic separately selected source knowledge.','idempotency_key':'source-page'})
        subscription=source_config({'id':'subscription','adapter':'c0_space','source_space_id':client.space_id,
            'authorization_ref':'synthetic explicit source read','include':['wiki']})
        batch=collect(subscription,root=tmp_path,source_client=client)
        assert batch.status=='complete' and len(batch.items)==1
        assert batch.items[0].provenance['space_id']==client.space_id
        assert batch.items[0].provenance['page_id']==page['id']
        assert batch.items[0].provenance['revision']==1 and batch.items[0].external_id=='wiki:'+page['id']
        with pytest.raises(C0Error):client.select_space(str(uuid4()),writable=False)
        assert client.space_id is None # Denial clears selection; no Shared fallback.
        with pytest.raises(C0Error):collect(subscription,root=tmp_path,source_client=client)
        client.select_space(config['space_id'],writable=False)
        assert collect(subscription,root=tmp_path,source_client=client).items[0].content==batch.items[0].content
    finally:client.close()


def test_same_external_item_in_two_connectors_has_independent_source_identity(sample_connection,knowledge_http,tmp_path):
    config,_=sample_connection;client,first=setup(config)
    second=source_config({'id':'independent','adapter':'local_files','root':'inputs'})
    try:
        bootstrap(client,{'sources':[first,second]},'synthetic independent connector approval')
        receipts=[]
        for definition in (first,second):
            part=next(parts(Item(definition['id'],'same.md','Same label',b'Same synthetic original content.')))
            receipts.append(sync_part(client,part,tmp_path/'connectors.json',definition_hash=sha(definition),attempts=4,seconds=0))
        assert receipts[0]['source_id']!=receipts[1]['source_id']
        assert len(client.call('project_records_list',kind='source_sync_v1')['objects'])==2
    finally:client.close()


def test_core_connector_approval_rejects_credential_urls_without_fetching(sample_connection,knowledge_http):
    config,_=sample_connection;client,_=setup(config)
    base=source_config({'id':'public-pages','adapter':'http','url':'https://example.org/page'})
    try:
        for field in ('apiKey','client_secret','X-Amz-Signature','client_assertion','sessionid','authorization'):
            with pytest.raises(C0Error):
                client.call('project_connector_set',data={'definition':{**base,'url':base['url']+'?'+field+'=synthetic-value'},
                    'authorization_ref':'synthetic setup','idempotency_key':'bad-url-'+field.replace('_','-')})
        with pytest.raises(C0Error):
            client.call('project_connector_set',data={'definition':{**base,'url':base['url']+'?lang=en;api_key=synthetic-value'},
                'authorization_ref':'synthetic setup','idempotency_key':'bad-url-semicolon-key'})
        assert len(client.call('project_records_list',kind='connector_v1')['objects'])==1
        assert client.call('project_connector_set',data={'definition':base,'authorization_ref':'synthetic public page approval',
            'idempotency_key':'public-page-approved'})['data']['definition']==base
    finally:client.close()


@pytest.mark.parametrize(('field', 'bad_url'), [
    ('seeds', 'https://example.org/docs/intro?api_key=synthetic'),
    ('allowed_roots', 'https://example.org/docs/?api_key=synthetic'),
    ('sitemaps', 'https://example.org/sitemap.xml?api_key=synthetic'),
    ('sitemaps', 'https://reader:synthetic@example.org/sitemap.xml'),
    ('sitemaps', 'https://example.org/sitemap.xml#synthetic'),
    ('seeds', 'https://example.org/docs/intro?lang=en;api_key=synthetic'),
    ('sitemaps', 'https://example.org/sitemap.xml?lang=en;api_key=synthetic'),
    ('seeds', 'https://example.org/docs/intro?lang=en%253Bapi_key%253Dsynthetic'),
    ('url', 'https://example.org/ignored?api_key=synthetic'),
])
def test_website_connector_rejects_credential_urls_before_saving(sample_connection, knowledge_http, field, bad_url):
    config, _ = sample_connection
    client, _ = setup(config)
    base = source_config({'id': 'public-website', 'adapter': 'website', 'website': {
        'seeds': ['https://example.org/docs/intro?lang=en'],
        'allowed_roots': ['https://example.org/docs/'],
        'sitemaps': ['https://example.org/sitemap.xml?lang=en']}})
    bad = ({**base, 'url': bad_url} if field == 'url' else
        {**base, 'website': {**base['website'], field: [bad_url]}})
    if ';' in bad_url:
        bad = source_config(bad)
    try:
        before_current = client.call('project_records_list', kind='connector_v1')['objects']
        before_history = client.call('project_records_list', kind='connector_config_v1')['objects']
        with pytest.raises(C0Error):
            client.call('project_connector_set', data={'definition': bad, 'authorization_ref': 'synthetic approval',
                'idempotency_key': 'reject-website-create-' + field + bad_url[-8:]})
        assert client.call('project_records_list', kind='connector_v1')['objects'] == before_current
        assert client.call('project_records_list', kind='connector_config_v1')['objects'] == before_history

        accepted = client.call('project_connector_set', data={'definition': base,
            'authorization_ref': 'synthetic public website approval', 'idempotency_key': 'approve-website'})
        assert accepted['data']['definition'] == base
        before_current = client.call('project_records_list', kind='connector_v1')['objects']
        before_history = client.call('project_records_list', kind='connector_config_v1')['objects']
        with pytest.raises(C0Error):
            client.call('project_connector_set', data={'definition': bad, 'expected_revision': 1,
                'authorization_ref': 'synthetic approval', 'idempotency_key': 'reject-website-update-' + field + bad_url[-8:]})
        assert client.call('project_records_list', kind='connector_v1')['objects'] == before_current
        assert client.call('project_records_list', kind='connector_config_v1')['objects'] == before_history
    finally:
        client.close()


def test_changed_connector_definition_cannot_inherit_old_success_or_progress(sample_connection,knowledge_http,tmp_path):
    from c0_projects.cli import connector_status
    from c0_projects.model import Batch
    config,_=sample_connection;client,definition=setup(config)
    try:
        from c0_projects.publish import save_snapshot
        original=Item('documents','configured.md','Configured original',b'Synthetic configured source evidence.')
        receipt=sync_part(client,next(parts(original)),tmp_path/'configured.json',definition_hash=sha(definition),attempts=4,seconds=0)
        save_snapshot(client,original,[receipt])
        connector_status(client,definition,Batch(cursor={'offset':99,'inventory_hash':'old'}),1,1,[receipt['receipt_id']])
        changed={**definition,'root':'different-explicit-inputs'}
        bootstrap(client,{'sources':[changed]},'synthetic source selection change')
        current=connector_status(client,changed,Batch(cursor={},status='partial',errors=['source_unavailable']),0,1)
        assert current['data']['remote_cursor']=='' and current['data']['progress_cursor']==''
        assert current['data']['last_success_at']=='' and current['data']['attempt_count']==1
    finally:client.close()


def test_connector_cannot_advance_cursor_with_unbacked_verified_counts(sample_connection,knowledge_http):
    from c0_projects.cli import connector_status
    from c0_projects.model import Batch
    config,_=sample_connection;client,definition=setup(config)
    try:
        with pytest.raises(C0Error):connector_status(client,definition,Batch(cursor={'page':99}),1,1)
        with pytest.raises(C0Error):connector_status(client,definition,Batch(cursor={'page':99}),1,1,[str(uuid4())])
        assert client.call('project_records_list',kind='connector_sync_v1')['objects']==[]
    finally:client.close()


def test_source_sync_workflow_fences_status_commits_and_reuses_completed_scan(sample_connection,knowledge_http,tmp_path):
    from c0_projects.workflow import SourceWorkflow
    from c0_projects.publish import save_snapshot
    from c0_projects.cli import connector_status
    from c0_projects.model import Batch
    config,_=sample_connection;client,definition=setup(config)
    try:
        publisher=SourceWorkflow(client,'documents','synthetic-frozen-scan')
        # Long extraction polling renews ownership even between read calls.
        previous_expiry=publisher.run['lease_expiry'];publisher.renewed-=61
        publisher.call('project_get')
        assert publisher.run['lease_expiry']>previous_expiry
        assert publisher.run['fencing_generation']==1
        item=Item('documents','leased.md','Leased original',b'Synthetic fenced publication.')
        result=sync_part(publisher,next(parts(item)),tmp_path/'leased.json',definition_hash=sha(definition),attempts=4,seconds=0)
        snapshot=save_snapshot(publisher,item,[result])
        coverage=connector_status(publisher,definition,Batch(),1,1,[result['receipt_id']])
        finished=publisher.finish(coverage,True)
        assert finished['status']=='SAVED' and publisher.completed
        same=SourceWorkflow(client,'documents','synthetic-frozen-scan')
        assert same.completed
        assert len(client.call('project_records_list',kind='run_v1')['objects'])==1
        assert len(client.call('source_versions_list',source_id=result['source_id'])['versions'])==1
        # Actual persisted lease, not a mocked guard. An old owner cannot replay
        # a status receipt or alter its successful cursor after completion.
        saved=client.call('project_source_status_get',connector_id='documents',external_id=next(parts(item)).external_id)
        data={k:v for k,v in saved['data'].items() if k!='key'}
        with pytest.raises(C0Error):client.call('project_source_status_set',data={'lease':publisher.lease,'data':data,
            'expected_revision':saved['revision'],'idempotency_key':'old-source-owner'})
        with pytest.raises(C0Error):client.call('project_source_status_set',data={'data':data,
            'expected_revision':saved['revision'],'idempotency_key':'stale-owner-omits-fence'})
        assert client.call('project_record_get',kind='source_snapshot_v1',identity='documents:leased.md')['id']==snapshot['id']
    finally:client.close()
