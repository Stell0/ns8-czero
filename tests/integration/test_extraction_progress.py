# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
import os
from uuid import uuid4
import pytest
from sqlalchemy import text
from czero_core.current_content import ContentSuperseded
from czero_core.extraction_queue import ExtractionPool
from czero_core.identity import PermissionDenied,Role
from czero_core.sources import SourceConflict
from test_access import access
from test_sources import sources,upload,execute
from test_spaces import spaces,member
from test_pdf_unit_pipeline import pdf

pytestmark=pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'),reason='disposable PostgreSQL required')


def test_progress_diagnostics_are_bounded_metadata_and_page_ordered(sources):
    q,owner,v,run=pdf(sources)
    assert q.progress(owner,v['source_id'])['state']=='queued'
    claim=q.claim()
    progress=q.progress(owner,v['source_id'])
    assert progress['state']=='processing' and progress['run']['completed']==0
    detail=q.units(owner,run['id'],limit=2,offset=35)
    assert [u['ordinal'] for u in detail['units']]==[36,37]
    assert detail['units'][1]['locator']=={'kind':'page','first':37,'last':37}
    assert not {'body','locations','result_sha256','profile','lease_token'} & detail['units'][0].keys()
    assert detail['parser']['partitioner']=='pdf-page-v1'
    assert q.runs(owner,limit=1)[0]['id']==run['id']
    for kwargs in ({'limit':101},{'offset':-1},{'limit':True}):
        with pytest.raises(ValueError):q.units(owner,run['id'],**kwargs)
    q.fail(claim,'invalid_file')
    assert q.progress(owner,v['source_id'])['state']=='failed'


def test_editor_can_cancel_with_revision_and_reader_cannot_inspect_units(spaces,sources):
    q,owner,v,run=pdf(sources)
    reader=member(spaces,Role.READER)
    assert q.progress(reader,v['source_id'])['run']['expected_units']==100
    with pytest.raises(PermissionDenied):q.units(reader,run['id'])
    with pytest.raises(PermissionDenied):q.cancel(reader,run['id'],expected_revision=1)
    editor=member(spaces,Role.EDITOR)
    with pytest.raises(SourceConflict):q.cancel(editor,run['id'],expected_revision=99)
    cancelled=q.cancel(editor,run['id'],expected_revision=1)
    assert cancelled['error_code']=='cancelled'
    assert q.cancel(editor,run['id'],expected_revision=1)==cancelled
    assert q.progress(reader,v['source_id'])['state']=='cancelled'
    assert q.claim() is None
    sources[0].access.set_role(owner,editor.user_id,None)
    with pytest.raises(PermissionDenied):q.cancel(editor,run['id'],expected_revision=1)


def test_protected_status_does_not_fall_back(spaces,sources):
    from czero_core.extraction_queue import ExtractionQueue
    from czero_core.sources import SourceNotFound
    service,owner,_,created=sources
    private=spaces[0].create(owner,'Progress '+uuid4().hex,idempotency_key=uuid4().hex)
    spaces[2].append(private['id'])
    selected=service.in_space(private['id'])
    from io import BytesIO
    v=selected.ingest(owner,BytesIO(b'Private progress'),title='Private',filename='private.txt',media_type='text/plain')
    created.append(v['source_id'])
    q=ExtractionQueue(service.database,service.access,service.originals,enabled=True)
    run=q.in_space(private['id']).enqueue(owner,v['id'],expected_generation=1)
    with pytest.raises(SourceNotFound):q.progress(owner,v['source_id'])
    reader=member(spaces,Role.READER)
    with pytest.raises(PermissionDenied):q.in_space(private['id']).progress(reader,v['source_id'])
    with pytest.raises(PermissionDenied):q.in_space(private['id']).units(reader,run['id'])


def test_expired_staging_requires_full_restart(sources):
    q,owner,v,run=pdf(sources,'blank-pages.pdf')
    with q.database.engine.begin() as c:
        c.execute(text("UPDATE c0_extraction_runs SET expires_at=clock_timestamp()-interval '1 second' WHERE id=:id"),{'id':run['id']})
    assert q.progress(owner,v['source_id'])['error_code']=='staging_expired'
    with pytest.raises(ValueError,match='staging_expired'):q.retry_failed(owner,run['id'],expected_revision=1,idempotency_key=uuid4().hex)
    q.cleanup()


def test_expired_restart_guidance_checks_actor_original_and_workflow(spaces, sources):
    import json
    from czero_core.api_keys import ApiKeyService
    from czero_core.extraction import ExtractionError
    from czero_core.extraction_status import reconciliation
    from czero_core.project_schema import SCHEMAS

    q, owner, version, run = pdf(sources, 'blank-pages.pdf')
    service = sources[0]
    reader = member(spaces, Role.READER)
    keys = ApiKeyService(service.access, client_id='fixture', client_secret='synthetic',
                         resource='https://c0.example.test/mcp')
    token = keys.create(owner, name='Read only', scopes={'c0:read'},
                        space_ids=[str(run['space_id'])])['key']
    read_only = keys.verify(token, resource=keys.resource).actor
    with q.database.engine.begin() as connection:
        connection.execute(text("UPDATE c0_extraction_runs SET expires_at=now()-interval '1 second' WHERE id=:id"),
                           {'id': run['id']})

    def guidance(actor, can_retry, step, original='present'):
        status = q.progress(actor, version['source_id'])
        assert status['error_code'] == 'staging_expired'
        assert status['can_retry_version'] is can_retry
        item = next(item for item in reconciliation(q, actor)
                    if item['source_id'] == version['source_id'])
        assert item['state'] == 'expired'
        assert item['next_step'] == step and item['original'] == original
        return item

    guidance(owner, True, 'retry_version')
    for actor in (reader, read_only):
        item = guidance(actor, False, 'ask_editor')
        assert item['version_id'] is None and item['processing_generation'] is None
        with pytest.raises(PermissionDenied):
            service.retry(actor, version['id'], expected_generation=1)

    for state in ('queued', 'running'):
        with q.database.engine.begin() as connection:
            connection.execute(text('UPDATE c0_jobs SET state=:state WHERE id=:id'),
                               {'state': state, 'id': version['job_id']})
        guidance(owner, False, 'wait_for_work')
        with pytest.raises(SourceConflict):
            service.retry(owner, version['id'], expected_generation=1)
    with q.database.engine.begin() as connection:
        connection.execute(text("UPDATE c0_jobs SET state='succeeded' WHERE id=:id"),
                           {'id': version['job_id']})
    for metadata, action in (
        ('{"parent_external_id":"fixture"}', 'reimport_complete_document'),
        ('{"_automatic_attachment_queue":true}', 'reacquire_original'),
        ('{"automatic_source_id":"fixture"}', 'reacquire_original'),
    ):
        with q.database.engine.begin() as connection:
            connection.execute(text('UPDATE c0_source_versions SET publication_metadata=CAST(:data AS jsonb) WHERE id=:id'),
                               {'id': version['id'], 'data': metadata})
        guidance(owner, False, action)
    with q.database.engine.begin() as connection:
        connection.execute(text("UPDATE c0_source_versions SET publication_metadata='{}' WHERE id=:id"),
                           {'id': version['id']})
    receipt = {'id': uuid4(), 'space': run['space_id'], 'source': str(version['source_id'])}
    with q.database.engine.begin() as connection:
        created_type = connection.execute(text("""
            INSERT INTO c0_object_types(name,label,schema,unique_fields)
            VALUES ('c0_project_source_part_v1','Source part',CAST(:schema AS jsonb),ARRAY['key'])
            ON CONFLICT DO NOTHING RETURNING name
        """), {'schema': json.dumps(SCHEMAS['source_part_v1'])}).scalar_one_or_none()
        connection.execute(text("""
            INSERT INTO c0_objects(id,space_id,type_name,data,tags)
            VALUES (:id,:space,'c0_project_source_part_v1',
                jsonb_build_object('source_id',CAST(:source AS text)),ARRAY[]::text[])
        """), receipt)
    try:
        guidance(owner, False, 'reimport_complete_document')
    finally:
        with q.database.engine.begin() as connection:
            connection.execute(text('DELETE FROM c0_objects WHERE id=:id'), {'id': receipt['id']})
            if created_type is not None:
                connection.execute(text('DELETE FROM c0_object_types WHERE name=:name'), {'name': created_type})

    original = q.originals.path(version['id'])
    size = original.stat().st_size
    original.write_bytes(b'x' * size)
    guidance(owner, True, 'retry_version')  # Status only checks metadata.
    with pytest.raises(ExtractionError, match='invalid_file'):
        service.retry(owner, version['id'], expected_generation=1)
    original.write_bytes(b'truncated')
    guidance(owner, False, 'reacquire_original', 'missing')
    original.unlink()
    guidance(owner, False, 'reacquire_original', 'missing')
    assert q.progress(owner, version['source_id'])['generation'] == 1


def test_ready_counts_remain_complete_after_staging_is_erased_and_cancel_is_rejected(sources):
    q,owner,v,run=pdf(sources,'blank-pages.pdf')
    ExtractionPool(q).tick()
    assert q.progress(owner,v['source_id'])['run']['completed']==5
    with pytest.raises(SourceConflict):q.cancel(owner,run['id'],expected_revision=q.status(owner,run['id'])['revision'])


def test_explicit_reindex_keeps_current_until_new_publication_and_retires_exact_evidence(sources):
    service,owner,_,_=sources
    v=upload(sources,b'# Original\n\nRetained reindex evidence',media_type='text/markdown',retain_original=True)
    execute(sources,'source.extract',v['id'])
    before=service.document(owner,v['id']); old=service.chunks(owner,before['id'])[0]['id']
    key=uuid4().hex
    next_version=service.reindex(owner,v['source_id'],expected_revision=1,idempotency_key=key)
    assert next_version['id']!=str(v['id']) and next_version['number']==2
    assert service.reindex(owner,v['source_id'],expected_revision=1,idempotency_key=key)==next_version
    assert service.citation(owner,old)['body']
    execute(sources,'source.extract',next_version['id'])
    after=service.document(owner,next_version['id'])
    assert after['body']==before['body'] and after['id']!=before['id']
    with pytest.raises(ContentSuperseded):service.citation(owner,old)
    with pytest.raises(ContentSuperseded):service.document(owner,v['id'])
    with pytest.raises(SourceConflict):service.reindex(owner,v['source_id'],expected_revision=1,idempotency_key=uuid4().hex)


def test_reindex_requires_actual_retained_original_and_does_not_recreate_text(sources):
    service,owner,_,_=sources
    v=upload(sources)
    execute(sources,'source.extract',v['id']);execute(sources,'source.cleanup',v['id'])
    with pytest.raises(ValueError,match='original_unavailable'):
        service.reindex(owner,v['source_id'],expected_revision=1,idempotency_key=uuid4().hex)
    assert service.document(owner,v['id'])['body']
