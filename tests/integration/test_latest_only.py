# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Publication, deletion and payload-free retries against real PostgreSQL."""
import json
import os
from uuid import UUID,uuid4

import pytest
from sqlalchemy import text

from czero_core.current_content import CONTENT_LOCK, ContentSuperseded
from czero_core.documents import DocumentService
from czero_core.identity import PermissionDenied, Role
from test_access import access
from test_sources import sources,upload,execute
from test_wiki import wiki,create_page,create_entity
from test_knowledge import knowledge,evidence
from test_spaces import spaces,create,member
from test_knowledge_http import knowledge_http
from test_auth_http import application
from test_spaces_http import space_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


def test_source_atomic_failure_replacement_and_a_b_a(sources):
    service,actor,_,_=sources
    documents=DocumentService(service.database,service.access)
    first=upload(sources,b'OLD-ONLY-MARKER current A',retain_original=True)
    execute(sources,'source.extract',first['id'])
    current=service.get(actor,first['source_id'])
    first_body=service.document(actor,first['id'])
    citation=service.chunks(actor,first_body['id'])[0]
    broken=upload(sources,b'\xff',source_id=current['id'],expected_revision=current['revision'],retain_original=True)
    assert documents.read_document(actor,current['id'])['body']=='OLD-ONLY-MARKER current A'
    assert execute(sources,'source.extract',broken['id'])['state']=='failed'
    assert documents.read_document(actor,current['id'])['body']=='OLD-ONLY-MARKER current A'
    current=service.get(actor,current['id'])
    second=upload(sources,b'NEW-ONLY-MARKER current B',source_id=current['id'],expected_revision=current['revision'],retain_original=True)
    assert documents.read_document(actor,current['id'])['body']=='OLD-ONLY-MARKER current A'
    execute(sources,'source.extract',second['id'])
    assert documents.read_document(actor,current['id'])['body']=='NEW-ONLY-MARKER current B'
    assert service.search(actor,'"OLD-ONLY-MARKER"')==[]
    with pytest.raises(ContentSuperseded):service.citation(actor,citation['id'])
    with pytest.raises(ContentSuperseded):service.document(actor,first['id'])
    current=service.get(actor,current['id'])
    third=upload(sources,b'OLD-ONLY-MARKER current A',source_id=current['id'],expected_revision=current['revision'],retain_original=True)
    execute(sources,'source.extract',third['id'])
    assert third['id']!=first['id'] and third['number']>second['number']
    assert len(service.versions(actor,current['id']))==1
    with pytest.raises(ContentSuperseded):service.document(actor,first['id'])
    with pytest.raises(ContentSuperseded):service.citation(actor,citation['id'])
    third_body=service.document(actor,third['id'])
    assert third_body['version_id']==third['id'] and third_body['body']=='OLD-ONLY-MARKER current A'
    fresh_chunk=service.chunks(actor,third_body['id'])[0]
    fresh_citation=service.citation(actor,fresh_chunk['id'])
    assert fresh_citation['version_id']==third['id'] and fresh_citation['body']==third_body['body']
    execute(sources,'source.cleanup',UUID(int=0))
    assert not service.originals.path(first['id']).exists()
    assert not service.originals.path(second['id']).exists()
    assert not service.originals.path(broken['id']).exists()
    assert service.originals.path(third['id']).read_bytes()==b'OLD-ONLY-MARKER current A'


def test_wiki_removes_bodies_and_receipt_copies_without_replaying_old_content(wiki):
    service,actor,*_=wiki
    first=create_page(wiki,body='FIRST-RETIRED-SECRET-BODY')
    changed=service.update_page(actor,first['id'],'Latest article','CURRENT-ARTICLE',expected_revision=1,idempotency_key='replace')
    assert service.update_page(actor,first['id'],'Latest article','CURRENT-ARTICLE',expected_revision=1,idempotency_key='replace')==changed
    with service.database.engine.connect() as connection:
        bodies=connection.execute(text('SELECT body FROM c0_wiki_revisions WHERE page_id=:id'),{'id':first['id']}).scalars().all()
        receipts=connection.execute(text('SELECT result FROM c0_knowledge_receipts WHERE actor_id=:id'),{'id':actor.user_id}).scalars().all()
    assert bodies==['CURRENT-ARTICLE']
    assert 'FIRST-RETIRED-SECRET-BODY' not in json.dumps(receipts)
    assert 'CURRENT-ARTICLE' not in json.dumps(receipts)
    with pytest.raises(ContentSuperseded):service.get_page(actor,first['id'],revision=1)
    restored=service.update_page(actor,first['id'],'Latest article','FIRST-RETIRED-SECRET-BODY',expected_revision=2,idempotency_key='restore-by-new-write')
    assert restored['revision']==3
    with pytest.raises(ContentSuperseded):service.update_page(actor,first['id'],'Latest article','CURRENT-ARTICLE',expected_revision=1,idempotency_key='replace')
    assert service.get_page(actor,first['id'])==restored


def test_unchanged_wiki_and_metadata_updates_reuse_content_generation(wiki):
    service,actor,*_=wiki
    first=create_page(wiki,body='Stable authored content')
    same=service.update_page(actor,first['id'],first['title'],first['content']['body'],expected_revision=1,idempotency_key='same-bytes')
    assert same==first
    changed=service.update_page(actor,first['id'],'New current title',first['content']['body'],expected_revision=1,idempotency_key='new-title')
    assert changed['revision']==2 and changed['content']['id']==first['content']['id']
    assert changed['content']['content_hash']==first['content']['content_hash']
    service.delete_page(actor,first['id'],expected_revision=2,idempotency_key='archive-same-bytes')
    retained=service.get_page(actor,first['id'])
    assert retained['deleted'] and retained['content']['id']==first['content']['id']
    assert len(service.page_history(actor,first['id']))==1


def test_normalized_text_reconciliation_keeps_current_chunks(sources):
    service,actor,*_=sources
    first=upload(sources,b'Line one\nLine two\n',retain_original=True)
    execute(sources,'source.extract',first['id'])
    before=service.document(actor,first['id']);chunks=service.chunks(actor,before['id'])
    staged=upload(sources,b'Line one\r\nLine two\r\n',source_id=first['source_id'],expected_revision=1,retain_original=True)
    result=execute(sources,'source.extract',staged['id'])
    assert result['state']=='unchanged' and result['current_version_id']==str(first['id'])
    assert service.document(actor,first['id'])==before
    assert service.chunks(actor,before['id'])==chunks
    assert [row['id'] for row in service.versions(actor,first['source_id'])]==[first['id']]
    with pytest.raises(ContentSuperseded):service.document(actor,staged['id'])


def test_claim_publication_race_invalidates_evidence_after_committed_claim(knowledge,monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from queue import Empty, Queue
    from threading import Event
    from time import monotonic

    service,wiki,sources=knowledge;actor=wiki[1]
    version,document,chunk=evidence(knowledge)
    entity=create_entity(wiki)
    replacement=upload(sources,b'Replacement evidence',source_id=version['source_id'],expected_revision=1)
    engine=service.database.engine
    claim_backend=Queue()
    publisher_backend=Queue()
    release=Event()
    original=service._evidence

    def hold(connection,values):
        result=original(connection,values)
        claim_backend.put(connection.connection.driver_connection.info.backend_pid)
        assert release.wait(15),'Controlled evidence reader was not released'
        return result

    def publish():
        with engine.begin() as connection:
            connection.execute(text("SET LOCAL statement_timeout = '10s'"))
            publisher_backend.put(connection.connection.driver_connection.info.backend_pid)
            return sources[2].get('source.extract').execute(connection, {'version_id':str(replacement['id'])})

    monkeypatch.setattr(service,'_evidence',hold)
    with ThreadPoolExecutor(max_workers=2) as pool:
        claiming=pool.submit(service.create_claim,actor,entity['id'],'observed',{'current':True},
            evidence_chunk_ids=[str(chunk['id'])],idempotency_key='raced-evidence')
        try:
            try:
                claim_pid=claim_backend.get(timeout=5)
            except Empty:
                pytest.fail('Claim did not acquire the evidence lock')
            publishing=pool.submit(publish)
            try:
                publisher_pid=publisher_backend.get(timeout=5)
            except Empty:
                pytest.fail('Publisher did not reach its database transaction')
            assert publisher_pid!=claim_pid
            with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as observer:
                deadline=monotonic()+5
                while monotonic()<deadline and not publishing.done():
                    waiting=observer.execute(text("""SELECT :claim = ANY(pg_blocking_pids(:publisher))
                        AND EXISTS (SELECT 1 FROM pg_locks WHERE pid=:publisher
                            AND locktype='advisory' AND mode='ExclusiveLock' AND NOT granted
                            AND classid=0 AND objid=CAST(:key AS oid) AND objsubid=1)"""),
                        {'claim':claim_pid,'publisher':publisher_pid,'key':CONTENT_LOCK}).scalar_one()
                    if waiting:
                        break
                else:
                    pytest.fail('Publisher was never observed waiting on the claim transaction content lock')
        finally:
            release.set()
        assertion=claiming.result(timeout=10)
        assert publishing.result(timeout=10)['state']=='ready'
    assert sources[0].document(actor,replacement['id'])['body']=='Replacement evidence'
    current=service.get_claim(actor,assertion['id'])
    assert current['evidence_stale'] and current['evidence'][0]['status']=='superseded'
    assert current['evidence'][0]['body'] is None


def test_source_retirement_only_updates_claims_with_newly_retired_evidence(spaces,knowledge):
    claims,wiki,sources=knowledge;owner=wiki[1]
    private=create(spaces)
    private_sources=(sources[0].in_space(private['id']),*sources[1:])
    private_wiki=(wiki[0].in_space(private['id']),*wiki[1:])
    private_claims=claims.in_space(private['id'])

    private_version=upload(private_sources,b'Private old evidence')
    execute(private_sources,'source.extract',private_version['id'])
    private_document=private_sources[0].document(owner,private_version['id'])
    private_chunk=private_sources[0].chunks(owner,private_document['id'])[0]
    private_entity=create_entity(private_wiki)
    private_claim=private_claims.create_claim(owner,private_entity['id'],'fact',{'private':True},
        evidence_chunk_ids=[str(private_chunk['id'])],metadata={'scope':'private'},idempotency_key=uuid4().hex)
    replacement=upload(private_sources,b'Private new evidence',source_id=private_version['source_id'],expected_revision=1)
    execute(private_sources,'source.extract',replacement['id'])
    assert private_claims.get_claim(owner,private_claim['id'])['evidence_stale']

    shared_version=upload(sources,b'Shared old evidence')
    execute(sources,'source.extract',shared_version['id'])
    shared_document=sources[0].document(owner,shared_version['id'])
    shared_chunk=sources[0].chunks(owner,shared_document['id'])[0]
    shared_entity=create_entity(wiki)
    shared_claim=claims.create_claim(owner,shared_entity['id'],'fact',{'shared':True},
        evidence_chunk_ids=[str(shared_chunk['id'])],idempotency_key=uuid4().hex)
    outsider=member(spaces,Role.EDITOR)
    with pytest.raises(PermissionDenied):
        private_claims.get_claim(outsider,private_claim['id'])

    def private_storage():
        with claims.database.engine.connect() as connection:
            return connection.execute(text('SELECT to_jsonb(c),c.xmin::text FROM c0_claims c WHERE c.id=:id'),
                {'id':private_claim['id']}).one()

    before=private_storage()
    replacement=upload(sources,b'Shared new evidence',source_id=shared_version['source_id'],expected_revision=1)
    execute(sources,'source.extract',replacement['id'])
    assert claims.get_claim(owner,shared_claim['id'])['evidence_stale']
    assert private_claims.get_claim(owner,private_claim['id'])['metadata']=={'scope':'private'}
    assert private_storage()==before


def test_exact_native_content_upgrade_verifier_uses_signed_http(knowledge_http,space_http):
    import runpy
    from pathlib import Path
    from types import SimpleNamespace
    from fastapi.testclient import TestClient
    from czero_core.worker import Worker
    probe=runpy.run_path(str(Path(__file__).parents[1]/'current_content_fixture.py'))
    app,owner,*_=knowledge_http
    with TestClient(app,headers={'Authorization':'Bearer '+owner}) as http:
        created=http.post('/api/v1/spaces',json={'name':'Disposable content upgrade '+uuid4().hex,'idempotency_key':uuid4().hex})
        assert created.status_code==201
        selected=created.json()['id'];space_http[1].append(selected)
        def api(path,data=None,method=None,csrf=None):
            if '/versions' in path:Worker(knowledge_http[4],app.state.jobs.registry).tick()
            path+=('&' if '?' in path else '?')+'space_id='+selected
            response=http.request(method or 'GET',path,json=data)
            return response.status_code,response.content,str(response.url)
        browser=SimpleNamespace(origin='https://c0.example.test',api=api);profile={'csrf_token':None}
        saved=probe['seed'](browser,profile)
        probe['verify'](browser,profile,saved)
