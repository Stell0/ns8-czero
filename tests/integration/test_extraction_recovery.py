# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Queue limits and recovery through trusted Core and application entry points."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
import subprocess
import sys
from threading import Barrier, Event
from types import SimpleNamespace
from uuid import uuid4

from httpx import ASGITransport, AsyncClient
from pypdf import PdfWriter
import pytest
from sqlalchemy import text

import czero_core.extraction_queue as extraction_queue
import czero_core.sources as source_module
from czero_core.current_content import ContentSuperseded
from czero_core.extraction import Extracted
from czero_core.extraction_queue import ExtractionQueue, ExtractionWorker
from czero_core.pdf_units import extract_page_isolated
from czero_core.sources import SourceConflict
from test_access import access
from test_auth_http import ORIGIN, application
from test_pdf_unit_pipeline import FIXTURES, pdf
from test_sources import execute, sources, upload
from test_sources_http import source_http

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='disposable PostgreSQL required')


def saturated_retry(fixture, *, limit=200, second_pages=95):
    service, owner, _, _ = fixture
    queue = ExtractionQueue(service.database, service.access, service.originals, enabled=True, max_queued_units=limit)
    version = upload(fixture, (FIXTURES/'blank-pages.pdf').read_bytes(), media_type='application/pdf', retain_original=True)
    run = queue.enqueue(owner, version['id'], expected_generation=1)
    assert run['expected_units'] == 5
    assert queue.fail(queue.claim(), 'invalid_file')
    failed = queue.status(owner, run['id'])
    # Four queued siblings already count even though their run is failed.
    for pages in (100, second_pages):
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=100, height=100)
        buffer = BytesIO()
        writer.write(buffer)
        filler = upload(fixture, buffer.getvalue(), title=f'Filler {pages}', media_type='application/pdf')
        queue.enqueue(owner, filler['id'], expected_generation=1)
    last = upload(fixture, b'Final admitted unit')
    filler = queue.enqueue(owner, last['id'], expected_generation=1)
    with queue.database.engine.connect() as c:
        assert c.execute(text("SELECT count(*) FROM c0_extraction_units WHERE state='queued'")).scalar_one() == 105 + second_pages
    return queue, failed, filler


def assert_no_retry_receipt(c, owner, run):
    assert c.execute(text("""SELECT count(*) FROM c0_knowledge_receipts
        WHERE actor_id=:actor AND key LIKE 'extraction.retry:%' AND result->>'id'=:run"""),
        {'actor':owner.user_id, 'run':str(run['id'])}).scalar_one() == 0


def assert_failed_unchanged(queue, owner, failed):
    assert queue.status(owner, failed['id']) == failed
    with queue.database.engine.connect() as c:
        assert_no_retry_receipt(c, owner, failed)
        assert c.execute(text("SELECT count(*) FROM c0_extraction_units WHERE state='queued'")).scalar_one() == 200


@pytest.mark.parametrize('entry', ['core', 'native'])
def test_retry_rechecks_live_capacity_and_same_key_can_succeed(sources, entry):
    queue, failed, filler = saturated_retry(sources)
    owner = sources[1]
    key = uuid4().hex
    args = {'expected_revision': failed['revision'], 'idempotency_key': key}
    if entry == 'core':
        with pytest.raises(ValueError, match='^extraction_queue_full$'):
            queue.retry_failed(owner, failed['id'], **args)
        assert_failed_unchanged(queue, owner, failed)
        queue.cancel(owner, filler['id'])
        result = queue.retry_failed(owner, failed['id'], **args)
        assert result['retried_units'] == 1
        assert queue.retry_failed(owner, failed['id'], **args) == result
    else:
        env = {**os.environ, 'CZERO_EXTRACTION_UNITS': '1', 'CZERO_EXTRACTION_MAX_QUEUED_UNITS': '200',
               'CZERO_DATABASE_URL': queue.database.engine.url.render_as_string(hide_password=False),
               'CZERO_OIDC_ISSUER': queue.access.issuer, 'CZERO_OWNER_LDAP_UUID': str(queue.access.owner_account_key),
               'CZERO_SOURCE_DIR': str(queue.originals.root)}
        command = [sys.executable, '-m', 'czero_app.extraction_admin', '--run', str(failed['id']),
                   '--space', str(failed['space_id']), '--expected-revision', str(failed['revision']),
                   '--idempotency-key', key]
        def retry():
            return subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
        denied = retry()
        assert denied.returncode == 1 and denied.stderr == 'extraction_queue_full\n'
        assert_failed_unchanged(queue, owner, failed)
        queue.cancel(owner, filler['id'])
        result, replay = retry(), retry()
        assert result.returncode == replay.returncode == 0
        assert json.loads(result.stdout)['retried_units'] == 1 and replay.stdout == result.stdout


def test_retry_and_enqueue_compete_for_one_selected_space_slot(sources):
    queue, failed, filler = saturated_retry(sources, limit=402, second_pages=96)
    owner = sources[1]
    key = uuid4().hex
    with pytest.raises(ValueError, match='^extraction_queue_full$'):
        queue.retry_failed(owner, failed['id'], expected_revision=failed['revision'], idempotency_key=key)
    queue.cancel(owner, filler['id'])
    next_source = upload(sources, b'Another admitted unit')
    barrier = Barrier(2)
    def attempt(retry):
        barrier.wait(timeout=5)
        try:
            if retry:
                queue.retry_failed(owner, failed['id'], expected_revision=failed['revision'], idempotency_key=key)
            else:
                queue.enqueue(owner, next_source['id'], expected_generation=1)
        except ValueError as error:
            assert str(error) == 'extraction_queue_full'
            return False
        return True
    with ThreadPoolExecutor(max_workers=2) as pool:
        retry_won, enqueue_won = pool.map(attempt, (True, False))
    assert retry_won != enqueue_won
    with queue.database.engine.connect() as c:
        assert c.execute(text("SELECT count(*) FROM c0_extraction_units WHERE state='queued'")).scalar_one() == 201
        if not retry_won:
            assert_no_retry_receipt(c, owner, failed)
        if not enqueue_won:
            assert c.execute(text('SELECT state FROM c0_jobs WHERE id=:job'),
                             {'job': next_source['job_id']}).scalar_one() == 'queued'


@pytest.fixture
def configured_capacity(monkeypatch):
    monkeypatch.setenv('CZERO_EXTRACTION_MAX_QUEUED_UNITS', '200')


def test_http_retry_reports_capacity_and_preserves_receipt(configured_capacity, source_http):
    async def check():
        (app, token, *_), created = source_http
        actor = app.state.auth.access.resolve(app.state.auth.oidc.verify_access_token(token))
        q, failed, filler = saturated_retry((app.state.sources, actor, app.state.jobs.registry, created))
        path = f"/api/v1/extraction-runs/{failed['id']}/retry"
        request = {'expected_revision': failed['revision'], 'idempotency_key': uuid4().hex}
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer '+token}) as client:
            denied = await client.post(path, json=request)
            assert denied.status_code == 503 and denied.json() == {'detail': 'extraction_queue_full'}
            assert_failed_unchanged(q, actor, failed)
            q.cancel(actor, filler['id'])
            accepted = await client.post(path, json=request)
            assert accepted.status_code == 200 and accepted.json()['retried_units'] == 1
            assert (await client.post(path, json=request)).json() == accepted.json()
    asyncio.run(check())


def test_retry_rejection_commits_manifest_invalidation(sources, monkeypatch):
    queue, owner, _, run = pdf(sources, 'mixed-scan.pdf')
    first = queue.claim()
    assert queue.complete(first, extract_page_isolated(queue.originals.check(first.original), first.ordinal))
    assert queue.fail(queue.claim(), 'invalid_file')
    failed = queue.status(owner, run['id'])
    with queue.database.engine.connect() as c:
        assert c.execute(text('SELECT result_bytes FROM c0_extraction_runs WHERE id=:id'),
                         {'id': run['id']}).scalar_one() > 0
    actual = extraction_queue.version
    monkeypatch.setattr(extraction_queue, 'version', lambda package: 'changed-parser' if package == 'pypdf' else actual(package))
    key = uuid4().hex
    with pytest.raises(SourceConflict):
        queue.retry_failed(owner, run['id'], expected_revision=failed['revision']-1, idempotency_key=key)
    assert queue.status(owner, run['id']) == failed
    with pytest.raises(SourceConflict):
        queue.retry_failed(owner, run['id'], expected_revision=failed['revision'], idempotency_key=key)
    with queue.database.engine.connect() as c:
        assert c.execute(text('''SELECT state,error_code,revision,result_bytes,result_characters
            FROM c0_extraction_runs WHERE id=:id'''), {'id':run['id']}).one() == (
                'superseded', 'manifest_mismatch', failed['revision']+1, 0, 0)
        assert c.execute(text('''SELECT DISTINCT state,body,locations,lease_token
            FROM c0_extraction_units WHERE run_id=:id'''), {'id':run['id']}).one() == ('cancelled', None, None, None)
        assert_no_retry_receipt(c, owner, failed)


def assembled(queue, fixture, title, *, source_id=None):
    args = {'source_id': source_id, 'expected_revision': 1} if source_id is not None else {}
    version = upload(fixture, title.encode(), title=title, **args)
    run = queue.enqueue(fixture[1], version['id'], expected_generation=1)
    claim = queue.claim()
    assert claim.run_id == run['id']
    assert queue.complete(claim, Extracted(title, [{'kind':'body','index':1,'start':0,'end':len(title)}]))
    return version, run


@pytest.mark.parametrize('boundary', ['stop_before', 'budget_before', 'stop_between', 'budget_between'])
def test_sweep_admits_only_while_stop_and_budget_allow(sources, monkeypatch, boundary):
    service, owner, _, _ = sources
    queue = ExtractionQueue(service.database, service.access, service.originals, enabled=True)
    _, first = assembled(queue, sources, 'First pending')
    _, second = assembled(queue, sources, 'Second pending')
    stop, now, attempted = Event(), [0], []
    actual_publish = queue.publish
    monkeypatch.setattr(extraction_queue, 'time', SimpleNamespace(monotonic=lambda: now[0]))
    def publish(run_id):
        attempted.append(run_id)
        result = actual_publish(run_id)
        if boundary == 'stop_between':
            stop.set()
        if boundary == 'budget_between':
            now[0] = 2
        return result
    monkeypatch.setattr(queue, 'publish', publish)
    if boundary == 'stop_before':
        stop.set()
    elif boundary == 'budget_before':
        actual_cleanup = queue.cleanup
        def cleanup():
            actual_cleanup()
            now[0] = 2
        monkeypatch.setattr(queue, 'cleanup', cleanup)
    assert ExtractionWorker(queue).tick(stop=stop, budget_seconds=1) == 0
    expected = [first['id']] if boundary.endswith('between') else []
    assert attempted == expected
    assert queue.status(owner, second['id'])['state'] == 'assembling'
    monkeypatch.undo()
    assert ExtractionWorker(queue).tick() == 0
    assert queue.status(owner, first['id'])['state'] == queue.status(owner, second['id'])['state'] == 'ready'


def test_worker_publishes_one_pending_run_before_claiming_and_sweeps_again_afterward(sources, monkeypatch):
    service, owner, _, _ = sources
    queue = ExtractionQueue(service.database, service.access, service.originals, enabled=True)
    _, first = assembled(queue, sources, 'First pending')
    _, second = assembled(queue, sources, 'Second pending')
    fresh = upload(sources, b'New extraction to claim', title='New extraction to claim')
    third = queue.enqueue(owner, fresh['id'], expected_generation=1)
    operations = []
    actual_publish, actual_claim = queue.publish, queue.claim

    def publish(run_id):
        operations.append(run_id)
        return actual_publish(run_id)

    def claim():
        operations.append('claim')
        return actual_claim()

    monkeypatch.setattr(queue, 'publish', publish)
    monkeypatch.setattr(queue, 'claim', claim)

    assert ExtractionWorker(queue).tick(max_units=1) == 1
    assert operations == [first['id'], 'claim', second['id'], third['id']]
    assert all(queue.status(owner, run['id'])['state'] == 'ready' for run in (first, second, third))


def test_terminal_publication_rolls_back_one_run_and_drains_later_runs(sources, monkeypatch):
    service, owner, _, _ = sources
    queue = ExtractionQueue(service.database, service.access, service.originals, enabled=True)
    original = upload(sources, b'Current evidence', retain_original=True)
    execute(sources, 'source.extract', original['id'])
    bad, first = assembled(queue, sources, 'Rejected replacement', source_id=original['source_id'])
    good, second = assembled(queue, sources, 'Healthy replacement')
    actual = source_module._publish_extracted
    failure = RuntimeError('infrastructure failure')
    def publish(c, version, *args, **kwargs):
        if version['id'] == bad['id']:
            c.execute(text("UPDATE c0_sources SET title='Must roll back' WHERE id=:id"), {'id':version['source_id']})
            raise failure
        return actual(c, version, *args, **kwargs)
    monkeypatch.setattr(source_module, '_publish_extracted', publish)
    with pytest.raises(RuntimeError, match='infrastructure failure'):
        queue.publish_pending()
    assert queue.status(owner, first['id'])['state'] == queue.status(owner, second['id'])['state'] == 'assembling'
    failure = ContentSuperseded()
    queue.publish_pending()
    failed = queue.status(owner, first['id'])
    assert (failed['state'], failed['error_code']) == ('superseded', 'content_superseded')
    assert queue.status(owner, second['id'])['state'] == 'ready'
    assert service.document(owner, original['id'])['body'] == 'Current evidence'
    assert service.get(owner, original['source_id'])['title'] != 'Must roll back'
    assert service.document(owner, good['id'])['body'] == 'Healthy replacement'
    queue.publish_pending()
    with queue.database.engine.connect() as c:
        assert c.execute(text('SELECT count(*) FROM c0_documents WHERE version_id=:id'),
                         {'id':good['id']}).scalar_one() == 1
        assert c.execute(text('SELECT state,body FROM c0_extraction_units WHERE run_id=:id'),
                         {'id': first['id']}).one() == ('cancelled', None)
