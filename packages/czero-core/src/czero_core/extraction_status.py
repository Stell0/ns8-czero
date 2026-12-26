# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded metadata views. Private results never enter these queries."""
from collections import Counter
from stat import S_ISREG
from uuid import UUID
from sqlalchemy import text
from .identity import Role
from .sources import SourceNotFound


_MANAGED_SOURCE = """(s.metadata ? 'parent_external_id' OR EXISTS (
    SELECT 1 FROM c0_objects o WHERE o.space_id=s.space_id
    AND o.type_name IN ('c0_project_source_part_v1', 'c0_project_source_sync_v1')
    AND o.data->>'source_id'=s.id::text))"""
_AUTOMATIC_SOURCE = """(s.metadata ? 'automatic_source_id' OR
    COALESCE(v.publication_metadata->>'_automatic_attachment_queue' = 'true'
        OR v.publication_metadata->>'automatic_source_id' IS NOT NULL, false))"""


def page(limit, offset):
    if type(limit) is not int or not 1 <= limit <= 100 or type(offset) is not int or not 0 <= offset <= 10000:
        raise ValueError('invalid_page')


def _can_recover(actor):
    return actor.role is not Role.READER and (
        actor.delegated_scopes is None or 'c0:write' in actor.delegated_scopes)


def _original_state(queue, row):
    # Status is advisory. Recovery verifies the full hash before queuing work.
    if row['original_present']:
        try:
            info = (queue.originals.root / row['version_id'].hex).lstat()
            if S_ISREG(info.st_mode) and info.st_size == row['size_bytes']:
                return 'present'
        except OSError:
            pass
        return 'missing'
    return 'missing' if row['retain_original'] else 'not_retained'


def _manual_restart(row):
    return (row['version_state'] in ('queued', 'failed')
            and row['job_state'] not in ('queued', 'running')
            and not (row['managed'] or row['managed_stage'] or row['automatic']))


def progress(queue, actor, source_id):
    from .extraction_queue import RUN_SUMMARY_COLUMNS

    with queue.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as c:
        current = queue._space_authorize(c, actor)
        row = c.execute(text(f'''SELECT s.id AS source_id, s.current_version_id,
            v.id AS source_version_id, v.generation, v.state AS version_state, v.error_code AS version_error,
            v.original_present, v.retain_original, v.size_bytes,
            {_MANAGED_SOURCE} AS managed,
            v.publication_metadata->>'parent_external_id' IS NOT NULL AS managed_stage,
            {_AUTOMATIC_SOURCE} AS automatic,
            j.state AS job_state,
            {RUN_SUMMARY_COLUMNS}, counts.completed, counts.retrying, counts.failed AS failed_units,
            statement_timestamp() AS checked_at
            FROM c0_sources s JOIN LATERAL (
                SELECT id,generation,state,error_code,original_present,retain_original,size_bytes,publication_metadata,job_id
                FROM c0_source_versions
                WHERE source_id=s.id AND space_id=s.space_id ORDER BY number DESC LIMIT 1
            ) v ON true
            LEFT JOIN c0_jobs j ON j.id=v.job_id AND j.space_id=s.space_id
            LEFT JOIN c0_extraction_runs r ON r.version_id=v.id AND r.processing_generation=v.generation
                AND r.space_id=s.space_id
            LEFT JOIN LATERAL (
                SELECT count(*) FILTER(WHERE state IN ('succeeded','published')) AS completed,
                    count(*) FILTER(WHERE state='retry_wait') AS retrying,
                    count(*) FILTER(WHERE state='failed') AS failed
                FROM c0_extraction_units WHERE run_id=r.id
            ) counts ON r.id IS NOT NULL
            WHERE s.id=:id AND s.space_id=:space AND NOT s.deleted'''),
            {'id': UUID(str(source_id)), 'space': current.space_id}).mappings().one_or_none()
        if row is None:
            raise SourceNotFound()
        result = {'source_id': row['source_id'], 'version_id': row['source_version_id'], 'generation': row['generation'],
                  'state': row['version_state'], 'error_code': row['version_error'],
                  'current_available': row['current_version_id'] is not None, 'run': None}
        if row['id'] is not None:
            result['run'] = queue._summary(row, row['checked_at'])
            counts = {'completed': row['completed'], 'retrying': row['retrying'], 'failed': row['failed_units']}
            result['run'].update(counts)
            state=result['run']['state']
            result['state']=('cancelled' if result['run']['error_code']=='cancelled' else
                'failed' if state in ('failed','superseded') else 'ready' if state=='ready' else
                'retrying' if counts['retrying'] else 'processing' if row['claimed'] else 'queued')
            result['error_code']=result['run']['error_code']
            if result['error_code'] == 'staging_expired':
                result['can_retry_version'] = (
                    _can_recover(current) and _manual_restart(row)
                    and _original_state(queue, row) == 'present')
        return result


def reconciliation(queue, actor, *, limit=50, offset=0):
    """Dry-run inspection of current publication and the most recent technical version."""
    page(limit, offset)
    with queue.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as c:
        current = queue._space_authorize(c, actor)
        can_recover = _can_recover(current)
        rows = c.execute(text(f"""WITH selected AS MATERIALIZED (
            SELECT id,space_id,title,revision,current_version_id,metadata
            FROM c0_sources WHERE space_id=:space AND NOT deleted
            ORDER BY title,id LIMIT :limit OFFSET :offset
        )
        SELECT s.id,s.title,s.revision,s.current_version_id,{_MANAGED_SOURCE} AS managed,
            current_doc.id IS NOT NULL AS current_available,
            published_version.content_hash AS published_content_hash, v.id AS version_id, v.generation,
            v.state AS version_state, v.error_code AS version_error, v.original_present,
            v.retain_original, v.size_bytes, v.media_type,
            v.publication_metadata->>'parent_external_id' IS NOT NULL AS managed_stage,
            COALESCE(v.publication_metadata->>'_automatic_attachment_queue' = 'true', false) AS automatic_queue,
            {_AUTOMATIC_SOURCE} AS automatic,
            j.state AS job_state, r.id AS run_id, r.revision AS run_revision, r.state AS run_state,
            r.error_code AS run_error, r.expires_at<=clock_timestamp() AS expired,
            EXISTS (SELECT 1 FROM c0_extraction_units u WHERE u.run_id=r.id AND u.state='failed') AS failed_unit,
            EXISTS (SELECT 1 FROM c0_extraction_units u WHERE u.run_id=r.id AND u.state='leased'
                AND u.lease_deadline > clock_timestamp()) AS active_unit
        FROM selected s
        LEFT JOIN c0_documents current_doc ON current_doc.version_id=s.current_version_id
            AND current_doc.space_id=:space
        LEFT JOIN c0_source_versions published_version ON published_version.id=current_doc.version_id
            AND published_version.space_id=current_doc.space_id AND published_version.source_id=s.id
        LEFT JOIN LATERAL (
            SELECT version.* FROM c0_source_versions version
            WHERE version.source_id=s.id AND version.space_id=:space ORDER BY version.number DESC LIMIT 1
        ) v ON true
        LEFT JOIN c0_jobs j ON j.id=v.job_id AND j.space_id=:space
        LEFT JOIN c0_extraction_runs r ON r.version_id=v.id AND r.processing_generation=v.generation
            AND r.space_id=:space
        ORDER BY s.title,s.id"""),
            {'space': current.space_id, 'limit': limit, 'offset': offset}).mappings().all()
        duplicates = Counter(row['published_content_hash'] for row in rows if row['published_content_hash'] is not None)
        return [reconciliation_item(queue, row, can_recover, duplicates) for row in rows]


def reconciliation_item(queue, row, can_recover, duplicates):
    original = _original_state(queue, row)
    error = row['run_error'] or row['version_error']
    state, action = 'ready', 'read_current'
    if row['current_version_id'] and not row['current_available']:
        state, action = 'inconsistent', 'review_inventory'
    elif row['version_id'] is None:
        state, action = 'incomplete', 'reacquire_original'
    elif row['expired'] and row['run_state'] not in ('ready', 'superseded'):
        state, action, error = 'expired', 'reacquire_original', 'staging_expired'
        if row['job_state'] in ('queued', 'running'):
            action = 'wait_for_work'
        elif original == 'present' and _manual_restart(row):
            action = 'retry_version'
    elif row['run_state'] == 'superseded':
        state = 'cancelled' if error == 'cancelled' else 'stale_dependency'
        action = 'reacquire_original'
    elif row['run_state'] == 'failed' or row['job_state'] in ('failed', 'cancelled') or row['version_state'] == 'failed':
        state, action = 'failed', 'reacquire_original'
        if original == 'present':
            if row['run_state'] == 'failed' and row['failed_unit']:
                action = 'retry_extraction_run'
            elif not row['automatic_queue'] and error not in ('unsupported_scan', 'no_text', 'invalid_pdf', 'too_large'):
                action = 'retry_version'
    elif row['version_state'] == 'queued':
        active = row['job_state'] == 'running' or row['run_state'] == 'assembling' or row['active_unit']
        state = 'running' if active else 'queued'
        action = 'wait_for_work'
    elif not row['current_available']:
        state, action = 'incomplete', 'review_inventory'
    elif original == 'missing':
        state, action = 'missing_original', 'reacquire_original'
    if (row['managed'] or row['managed_stage']) and state not in ('ready', 'running', 'queued'):
        action = 'reimport_complete_document'
    if action.startswith('retry_') and not can_recover:
        action = 'ask_editor'
    return {'source_id': row['id'], 'title': row['title'], 'state': state, 'next_step': action,
        'current_version_id': row['current_version_id'], 'current_available': row['current_available'],
        'version_id': row['version_id'] if can_recover or row['version_id'] == row['current_version_id'] else None,
        'processing_generation': row['generation'] if can_recover else None, 'media_type': row['media_type'],
        'error_code': error, 'original': original, 'possible_duplicate': duplicates[row['published_content_hash']] > 1,
        'extraction_run_id': row['run_id'] if can_recover else None,
        'extraction_run_revision': row['run_revision'] if can_recover else None}


def runs(queue, actor, *, limit=50, offset=0):
    from .extraction_queue import LIVE_RUNS, RUN_SUMMARY_COLUMNS

    page(limit,offset)
    with queue.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as c:
        current=queue._space_authorize(c,actor,Role.ADMIN)
        rows=c.execute(text(f'''SELECT {RUN_SUMMARY_COLUMNS} {LIVE_RUNS}
            WHERE r.space_id=:space ORDER BY r.created_at DESC,r.id LIMIT :limit OFFSET :offset'''),
            {'space':current.space_id,'limit':limit,'offset':offset}).mappings()
        now=c.execute(text('SELECT clock_timestamp()')).scalar_one()
        return [queue._summary(row,now) for row in rows]


def units(queue, actor, run_id, *, limit=50, offset=0):
    from .extraction_queue import LIVE_RUNS, RUN_SUMMARY_COLUMNS

    page(limit,offset)
    with queue.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as c:
        current=queue._space_authorize(c,actor,Role.ADMIN)
        rows = c.execute(text(f'''SELECT {RUN_SUMMARY_COLUMNS}, r.profile, v.source_id,
            statement_timestamp() AS checked_at, u.*
            {LIVE_RUNS}
            LEFT JOIN LATERAL (
                SELECT ordinal, locator, state AS unit_state, attempts, lifetime_attempts, error_code AS unit_error,
                    available_at, started_at, finished_at, CASE WHEN finished_at IS NOT NULL AND started_at IS NOT NULL
                    THEN GREATEST(0,floor(extract(epoch FROM finished_at-started_at)*1000))::bigint
                    ELSE NULL END AS duration_ms, reused
                FROM c0_extraction_units WHERE run_id=r.id ORDER BY ordinal LIMIT :limit OFFSET :offset
            ) u ON true
            WHERE r.space_id=:space AND r.id=:id ORDER BY u.ordinal'''),
            {'space': current.space_id, 'id': UUID(str(run_id)), 'limit': limit, 'offset': offset}).mappings().all()
        if not rows:
            raise SourceNotFound()
        run = rows[0]
        profile=run['profile']
        unit_fields = ('ordinal', 'locator', 'attempts', 'lifetime_attempts', 'available_at', 'started_at',
                       'finished_at', 'duration_ms', 'reused')
        items = [{**{key: row[key] for key in unit_fields}, 'state': row['unit_state'], 'error_code': row['unit_error']}
                 for row in rows if row['ordinal'] is not None]
        return {'run':queue._summary(run,run['checked_at']),
            'parser':{key:profile[key] for key in ('partitioner','normalization','pypdf','python_docx','chunking') if key in profile},
            'source_id':run['source_id'],'units':items,'offset':offset,'limit':limit}
