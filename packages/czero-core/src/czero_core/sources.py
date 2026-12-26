# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared evidence operations; originals are separate from current extracted text."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import stat
import time
from uuid import UUID, uuid4, uuid5

from sqlalchemy import text

from .extraction import MEDIA_TYPES, MAX_UPLOAD, ExtractionError, extract_isolated, chunks, upload_limit
from .identity import PermissionDenied, Role
from .spaces import SpaceBound, SpaceService, content_row, hold_authority
from .jobs import Handler, JobService, bounded_json
from .receipts import mutate
from .pdf_access import PdfAccess, pdf_input

MAX_INGEST_TEXT_BYTES = 131072
TEXT_MEDIA_TYPES = frozenset(('text/plain', 'text/markdown'))


class SourceConflict(ValueError):
    def __init__(self):
        super().__init__('source_conflict')


class SourceNotFound(ValueError):
    def __init__(self):
        super().__init__('source_not_found')


def _uuid(value):
    try:
        return value if isinstance(value, UUID) else UUID(value)
    except (ValueError, TypeError, AttributeError):
        raise ValueError('invalid_reference') from None


def _label(value, maximum):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum or any(ord(c) < 32 for c in value):
        raise ValueError('invalid_label')
    return value.strip()


def _payload(value):
    if not isinstance(value, dict) or set(value) != {'version_id'}:
        raise ValueError('invalid_payload')
    return {'version_id': str(_uuid(value['version_id']))}


def _metadata(value):
    encoded = bounded_json(value)
    pending = [value]
    while pending:
        node = pending.pop()
        if isinstance(node, dict):
            if any(not isinstance(key, str) for key in node):
                raise ValueError('invalid_metadata')
            pending.extend(node.keys())
            pending.extend(node.values())
        elif isinstance(node, list):
            pending.extend(node)
        elif isinstance(node, str) and '\0' in node:
            raise ValueError('invalid_metadata')
    return encoded


def version_view(row):
    value=content_row(row)
    value.pop('publication_title',None)
    value.pop('publication_metadata',None)
    return value


_CURRENT_CITATIONS_SQL = '''SELECT c.id AS chunk_id,c.document_id,c.start_offset,c.end_offset,
    c.body,c.content_hash,c.locations,d.version_id,d.text_hash,v.source_id,v.number AS version,
    v.filename,v.media_type,v.content_hash AS source_hash,s.title,s.deleted FROM c0_chunks c
    JOIN c0_documents d ON d.id=c.document_id JOIN c0_source_versions v ON v.id=d.version_id
    JOIN c0_sources s ON s.id=v.source_id WHERE s.space_id=:space AND s.current_version_id=v.id'''


class OriginalStore:
    """Only generated UUID names; untrusted display filenames never become paths."""
    def __init__(self, root):
        self.root = Path(root)

    def _prepare(self):
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self.root.is_symlink() or not self.root.is_dir():
            raise ValueError('invalid_source_directory')
        self.root.chmod(0o700)

    def path(self, version_id):
        self._prepare()
        return self.root / _uuid(version_id).hex

    def write(self, version_id, stream, *, media_type=None):
        target = self.path(version_id)
        staging = self.root / ('.' + _uuid(version_id).hex)
        digest = hashlib.sha256()
        size = 0
        maximum = upload_limit(media_type)
        try:
            with staging.open('xb') as output:
                os.chmod(staging, 0o600)
                while True:
                    part = stream.read(65536)
                    if not part:
                        break
                    if not isinstance(part, bytes):
                        raise ValueError('invalid_upload')
                    size += len(part)
                    if size > maximum:
                        raise ExtractionError('too_large')
                    digest.update(part)
                    output.write(part)
                if not size:
                    raise ValueError('empty_upload')
                output.flush()
                os.fsync(output.fileno())
            os.replace(staging, target)
            self._sync()
            return digest.hexdigest(), size
        finally:
            staging.unlink(missing_ok=True)

    def _sync(self):
        descriptor = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def check(self, version):
        path = self.path(version['id'])
        try:
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_size != version['size_bytes']:
                raise ExtractionError('invalid_file')
            with path.open('rb') as stream:
                digest = hashlib.file_digest(stream, 'sha256').hexdigest()
            if digest != version['content_hash']:
                raise ExtractionError('invalid_file')
        except OSError:
            raise ExtractionError('invalid_file') from None
        return path

    def remove(self, version_id):
        self.path(version_id).unlink(missing_ok=True)
        (self.root / ('.'+_uuid(version_id).hex)).unlink(missing_ok=True)
        self._sync()


class SourceService(SpaceBound):
    def __init__(self, database, access, registry, originals, *, pdf_access=None):
        self.database, self.access = database, access
        self.originals = originals
        self.pdf_access = pdf_access
        self.jobs = JobService(database, registry)

    def _authorize(self, connection, actor, role=Role.READER):
        return self._space_authorize(connection, actor, role)

    @staticmethod
    def _page(limit, offset):
        if type(limit) is not int or not 1 <= limit <= 100 or type(offset) is not int or not 0 <= offset <= 100000:
            raise ValueError('invalid_page')

    def _source(self, connection, source_id, *, lock=False):
        row = connection.execute(text('SELECT * FROM c0_sources WHERE space_id=:space AND id=:id' + (' FOR UPDATE' if lock else '')),
            {'space': self._space(connection), 'id': _uuid(source_id)}).mappings().one_or_none()
        if row is None:
            raise SourceNotFound()
        return content_row(row)

    @staticmethod
    def _update_current_metadata(connection, source_id, title, encoded):
        """Caller holds the live source row and verified its expected revision."""
        return connection.execute(text("""UPDATE c0_sources SET title=:title,metadata=CAST(:metadata AS jsonb),
            revision=revision+1,updated_at=now() WHERE id=:id RETURNING revision"""),
            {'id':source_id,'title':title,'metadata':encoded}).scalar_one()

    def _check_manual_pdf(self, stream, current, *, target, revision, password, approval_token):
        if password is not None and (not isinstance(password, str) or len(password.encode()) > 1024
                                     or '\0' in password):
            raise ValueError('invalid_pdf_password')
        if self.pdf_access is None:
            from .protected_pdf import inspect_pdf
            if inspect_pdf(stream, password).encrypted or password is not None or approval_token is not None:
                raise ExtractionError('pdf_unlock_unavailable')
            return None
        return self.pdf_access.check(stream, actor_id=current.user_id, space_id=current.space_id,
            target=target, revision=revision, password=password, token=approval_token)

    def ingest_manual(self, actor, stream, *, pdf_password=None, pdf_approval_token=None, **options):
        authorization = None
        if options['media_type'] == 'application/pdf':
            source_id, revision = options.get('source_id'), options.get('expected_revision')
            with self.database.engine.connect() as connection:
                current = self._authorize(connection, actor, Role.EDITOR)
                if source_id is not None:
                    source = self._source(connection, source_id)
                    if source['deleted'] or source['revision'] != revision:
                        raise SourceConflict()
            authorization = self._check_manual_pdf(stream, current, target=('upload:' + str(source_id)),
                revision=revision, password=pdf_password, approval_token=pdf_approval_token)
        elif pdf_password is not None or pdf_approval_token is not None:
            raise ValueError('unexpected_pdf_authorization')
        return self.ingest(actor, stream, **options, _pdf_authorization=authorization)

    def ingest(self, actor, stream, *, title, filename, media_type, retain_original=False,
               metadata=None, source_id=None, expected_revision=None, _pdf_authorization=None):
        title, filename = _label(title, 256), _label(filename, 255)
        if media_type not in MEDIA_TYPES or type(retain_original) is not bool:
            raise ValueError('invalid_upload')
        encoded = _metadata({} if metadata is None else metadata)
        with self.database.engine.begin() as connection:
            # A caller may configure the engine for repeatable reads. The snapshot
            # must be refreshed after the content mutex wait to see revocations.
            connection.exec_driver_sql('SET TRANSACTION ISOLATION LEVEL READ COMMITTED')
            from .current_content import content_lock
            # Match the importer before authorizing or updating its receipt.
            content_lock(connection)
            hold_authority(connection)
            self._authorize(connection, actor, Role.EDITOR)
            from .personal_data import mark_local_change
            local_override = mark_local_change(connection, source_id)
            return self._ingest(connection, stream, title=title, filename=filename,
                media_type=media_type, retain_original=retain_original, encoded=encoded,
                source_id=source_id, expected_revision=expected_revision, pdf_authorization=_pdf_authorization,
                local_override=local_override)

    def ingest_text(self, actor, *, idempotency_key, title, body, media_type='text/plain',
                    metadata=None, source_id=None, expected_revision=None):
        """Submit bounded text to the staged current-content evidence pipeline.

        The receipt is the original submission snapshot; poll versions for current
        extraction state. Superseded receipts return an explicit unavailable outcome.
        """
        if not isinstance(body, str) or not body.strip() or '\0' in body or len(body) > MAX_INGEST_TEXT_BYTES:
            raise ValueError('invalid_source_text')
        title = _label(title, 256)
        try:
            content = body.encode('utf-8')
            title.encode('utf-8')
        except UnicodeError:
            raise ValueError('invalid_source_text') from None
        if len(content) > MAX_INGEST_TEXT_BYTES or not isinstance(media_type, str) or media_type not in TEXT_MEDIA_TYPES:
            raise ValueError('invalid_source_text')
        # Normalize JSON containers before the shared NUL/UTF-8/size checks.
        encoded = _metadata(json.loads(bounded_json({} if metadata is None else metadata)))
        source_id = None if source_id is None else _uuid(source_id)
        if ((source_id is None and expected_revision is not None)
                or (source_id is not None and (type(expected_revision) is not int
                    or not 1 <= expected_revision < 2147483647))):
            raise ValueError('invalid_revision')
        payload = {'title': title, 'content_hash': hashlib.sha256(content).hexdigest(),
            'media_type': media_type, 'metadata': json.loads(encoded),
            'source_id': str(source_id) if source_id else None, 'expected_revision': expected_revision}
        def execute(connection, current):
            from .personal_data import mark_local_change
            local_override = mark_local_change(connection, source_id)
            return self._ingest(connection, BytesIO(content), title=title,
                filename='evidence.md' if media_type == 'text/markdown' else 'evidence.txt',
                media_type=media_type, retain_original=False, encoded=encoded,
                source_id=source_id, expected_revision=expected_revision, local_override=local_override)
        return mutate(self.database, self._authorize, actor, 'source.ingest_text', payload,
                      idempotency_key, execute, conflict=SourceConflict)

    @staticmethod
    def _pending_versions(connection, source):
        return connection.execute(text('''SELECT id FROM c0_source_versions
            WHERE source_id=:source AND id IS DISTINCT FROM CAST(:current AS uuid)'''),
            {'source':source['id'],'current':source['current_version_id']}).scalars().all()

    def _ingest(self, connection, stream, *, title, filename, media_type,
                retain_original, encoded, source_id, expected_revision, force_reindex=False,
                queue_extraction=True, pdf_authorization=None, retired_source=None, local_override=False):
        """Trusted writer; callers own validation, authorization and transaction."""
        from .current_content import content_lock,retire_versions
        from .personal_data import bind_local_publication
        content_lock(connection)
        version_id = uuid4()
        if source_id is None:
            if expected_revision is not None:
                raise ValueError('invalid_revision')
        else:
            source = self._source(connection, source_id, lock=True)
            if source['deleted'] or type(expected_revision) is not int or source['revision'] != expected_revision:
                raise SourceConflict()
        # On uncertain database COMMIT failure, keep the original. Do not
        # remove a possibly committed version's only recoverable evidence.
        # A separately committed, delayed deletion intent covers rollback/crash
        # between the file write and version COMMIT. GC takes the writer lock.
        with self.database.engine.begin() as intent:
            intent.execute(text("INSERT INTO c0_original_cleanup(version_id,space_id,available_at) VALUES (:id,:space,now()+interval '1 hour')"),
                {'id':version_id,'space':self._space(connection)})
        digest, size = self.originals.write(version_id, stream, media_type=media_type)
        if pdf_authorization is not None and digest != pdf_authorization.digest:
            self.originals.remove(version_id)
            raise ExtractionError('invalid_file')
        if source_id is None:
            # Identical first uploads with the same provenance deduplicate,
            # including concurrent deliveries. Different provenance stays
            # a separate source; changed bytes require explicit versioning.
            key_parts = [title, encoded, media_type, digest]
            if retired_source is not None:
                # A returning import starts a new source lineage. Keep the
                # old source and its first-upload key reserved.
                key_parts.append(str(retired_source))
            ingest_key = hashlib.sha256(json.dumps(key_parts, ensure_ascii=False).encode()).hexdigest()
            source = connection.execute(text('''INSERT INTO c0_sources(space_id,id,ingest_key,title,metadata)
                VALUES (:space,:id,:key,:title,CAST(:metadata AS jsonb))
                ON CONFLICT(space_id,ingest_key) DO UPDATE SET ingest_key=EXCLUDED.ingest_key RETURNING *'''),
                {'space': self._space(connection), 'id': uuid4(), 'key': ingest_key, 'title': title, 'metadata': encoded}).mappings().one()
            source_id = source['id']
            if source['deleted']:
                self.originals.remove(version_id)
                raise SourceConflict()
        existing = connection.execute(text('SELECT * FROM c0_source_versions WHERE source_id=:source AND content_hash=:hash ORDER BY number DESC LIMIT 1'),
            {'source': source_id, 'hash': digest}).mappings().one_or_none()
        if existing and pdf_authorization is not None and existing['state'] == 'failed':
            try:
                if not existing['original_present']:
                    raise ExtractionError('invalid_file')
                self.originals.check(existing)
            except ExtractionError:
                existing = None  # The verified new copy can replace unavailable staging.
        if existing and not force_reindex:
            self.originals.remove(version_id)
            connection.execute(text('DELETE FROM c0_original_cleanup WHERE version_id=:id'),{'id':version_id})
            if existing['media_type'] != media_type or existing['retain_original'] != retain_original:
                raise SourceConflict()
            if local_override and existing['id'] == source['current_version_id']:
                # The local edit chose the current evidence. Pending imports
                # must not inherit the receipt's new local override status.
                from .extraction_queue import cancel_versions
                pending = self._pending_versions(connection, source)
                cancel_versions(connection, pending)
                retire_versions(connection, pending)
            if existing['id']==source['current_version_id'] and (source['title']!=title or source['metadata']!=json.loads(encoded)):
                self._update_current_metadata(connection,source_id,title,encoded)
            elif existing['id']!=source['current_version_id'] and (existing['publication_title']!=title or existing['publication_metadata']!=json.loads(encoded)):
                connection.execute(text('UPDATE c0_source_versions SET publication_title=:title,publication_metadata=CAST(:metadata AS jsonb) WHERE id=:id'),
                    {'id':existing['id'],'title':title,'metadata':encoded})
                connection.execute(text('UPDATE c0_sources SET revision=revision+1,updated_at=now() WHERE id=:id'),{'id':source_id})
            if local_override:
                bind_local_publication(connection, source_id, existing['id'])
            if pdf_authorization is not None:
                if existing['state'] == 'failed' and existing['error_code'] == 'encrypted_pdf':
                    self.originals.check(existing)
                    self.pdf_access.save(connection, existing, pdf_authorization)
                    return self._queue_retry(connection, existing)
                if existing['original_present'] and existing['retain_original']:
                    self.pdf_access.save(connection, existing, pdf_authorization)
            return version_view(existing)
        # Bound abandoned replacements; current publication remains protected.
        retire_versions(connection,self._pending_versions(connection, source))
        number=connection.execute(text('UPDATE c0_sources SET next_version_number=next_version_number+1 WHERE id=:id RETURNING next_version_number-1'),{'id':source_id}).scalar_one()
        job_id = None
        if queue_extraction:
            job_id = self.jobs._enqueue(connection, 'source.extract', {'version_id': str(version_id)},
                'source:' + str(version_id) + ':extract:1', space_id=self._space(connection))['id']
        row = connection.execute(text('''INSERT INTO c0_source_versions
            (space_id,id,source_id,number,filename,media_type,content_hash,size_bytes,retain_original,job_id,publication_title,publication_metadata,force_reindex)
            VALUES (:space,:id,:source,:number,:filename,:media,:hash,:size,:retain,:job,:title,CAST(:metadata AS jsonb),:reindex) RETURNING *'''),
            {'space': self._space(connection), 'id': version_id, 'source': source_id, 'number': number, 'filename': filename,
             'media': media_type, 'hash': digest, 'size': size, 'retain': retain_original, 'job': job_id,'title':title,'metadata':encoded,'reindex':force_reindex}).mappings().one()
        if pdf_authorization is not None:
            self.pdf_access.save(connection, row, pdf_authorization)
        if local_override:
            bind_local_publication(connection, source_id, version_id)
        if number > 1:
            connection.execute(text('UPDATE c0_sources SET revision=revision+1,updated_at=now() WHERE id=:id'), {'id': source_id})
        connection.execute(text('DELETE FROM c0_original_cleanup WHERE version_id=:id'),{'id':version_id})
        return version_view(row)

    def list(self, actor, *, limit=50, offset=0, include_deleted=False, external_key=None):
        self._page(limit, offset)
        if type(include_deleted) is not bool:
            raise ValueError('invalid_filter')
        if external_key is not None:external_key=_label(external_key,128)
        with self.database.engine.connect() as connection:
            self._authorize(connection, actor)
            return [self._import_view(connection, content_row(row)) for row in connection.execute(text('''SELECT * FROM c0_sources
                WHERE space_id=:space AND (:deleted OR NOT deleted) AND (CAST(:external AS text) IS NULL OR metadata->>'external_key'=:external)
                ORDER BY created_at DESC,id LIMIT :limit OFFSET :offset'''),
                {'space': self._space(connection), 'deleted': include_deleted,'external':external_key,'limit': limit, 'offset': offset}).mappings()]

    def get(self, actor, source_id):
        with self.database.engine.connect() as connection:
            self._authorize(connection, actor)
            return self._import_view(connection, self._source(connection, source_id))

    @staticmethod
    def _import_view(connection, row):
        if connection.execute(text("SELECT to_regclass('c0_personal_imports') IS NOT NULL")).scalar_one():
            status=connection.execute(text('SELECT connector,state FROM c0_personal_imports WHERE source_id=:id'), {'id':row['id']}).mappings().one_or_none()
            if status is not None:
                return {**row,'managed_import':dict(status)}
        return row

    def versions(self, actor, source_id, *, limit=50, offset=0):
        self._page(limit, offset)
        with self.database.engine.connect() as connection:
            current=self._authorize(connection, actor)
            source=self._source(connection, source_id)
            staging=current.role is not Role.READER and (current.delegated_scopes is None or 'c0:write' in current.delegated_scopes)
            return [version_view(row) for row in connection.execute(text('''SELECT v.*,j.state AS job_state
                FROM c0_source_versions v LEFT JOIN c0_jobs j ON j.id=v.job_id
                WHERE v.space_id=:space AND v.source_id=:id AND (:staging OR v.id=CAST(:current AS uuid))
                ORDER BY v.number DESC LIMIT :limit OFFSET :offset'''),
                {'space':self._space(connection),'id':_uuid(source_id),'staging':staging,
                 'current':source['current_version_id'],'limit':limit,'offset':offset}).mappings()]

    def _retry_version(self, connection, version_id, expected_generation, *, lock=False):
        from .current_content import check_retired
        identifier = _uuid(version_id)
        space = self._space(connection)
        check_retired(connection, space, 'source_version', identifier)
        row = connection.execute(text('''SELECT v.*,j.state AS job_state FROM c0_source_versions v
            JOIN c0_sources s ON s.id=v.source_id AND NOT s.deleted
            LEFT JOIN c0_jobs j ON j.id=v.job_id WHERE v.space_id=:space AND v.id=:id'''
            + (' FOR UPDATE OF v' if lock else '')),
            {'space': space, 'id': identifier}).mappings().one_or_none()
        if row is None:
            raise SourceNotFound()
        if row['publication_metadata'].get('_automatic_attachment_queue') and row['job_id'] is None:
            raise SourceConflict()
        if (type(expected_generation) is not int or expected_generation != row['generation']
                or row['state'] == 'ready' or (row['state'] == 'queued' and row['job_state'] in ('queued','running'))):
            raise SourceConflict()
        return row

    def retry_pdf(self, actor, version_id, *, expected_generation, pdf_password=None, pdf_approval_token=None):
        with self.database.engine.connect() as connection:
            current = self._authorize(connection, actor, Role.EDITOR)
            row = self._retry_version(connection, version_id, expected_generation)
            if row['media_type'] != 'application/pdf':
                raise ValueError('unexpected_pdf_authorization')
            saved = PdfAccess.get(connection, row)
        original_path = self.originals.check(row)
        if saved is not None and self.pdf_access is not None and pdf_password is None and pdf_approval_token is None:
            try:
                self.pdf_access.authorization(row, saved)
            except ExtractionError:
                pass  # The retained original can be reviewed again after key loss.
            else:
                return self.retry(actor, version_id, expected_generation=expected_generation)
        try:
            original = original_path.open('rb')
        except OSError:
            with self.database.engine.connect() as connection:
                self._authorize(connection, actor, Role.EDITOR)
                self._retry_version(connection, version_id, expected_generation)
            raise ExtractionError('invalid_file') from None
        with original:
            authorization = self._check_manual_pdf(original, current, target='retry:' + str(row['id']),
                revision=expected_generation, password=pdf_password, approval_token=pdf_approval_token)
        return self.retry(actor, version_id, expected_generation=expected_generation,
            _pdf_authorization=authorization)

    def retry(self, actor, version_id, *, expected_generation, _pdf_authorization=None):
        with self.database.engine.begin() as connection:
            from .current_content import content_lock
            content_lock(connection)
            hold_authority(connection)
            self._authorize(connection, actor, Role.EDITOR)
            row = self._retry_version(connection, version_id, expected_generation, lock=True)
            if _pdf_authorization is not None:
                self.pdf_access.save(connection, row, _pdf_authorization)
            elif row['error_code'] == 'encrypted_pdf' and PdfAccess.get(connection, row) is None:
                raise ExtractionError('encrypted_pdf')
            self.originals.check(row)
            return self._queue_retry(connection, row)

    def _queue_retry(self, connection, row):
        from .extraction_queue import cancel_versions
        cancel_versions(connection, [row['id']])
        generation = row['generation'] + 1
        job = self.jobs._enqueue(connection, 'source.extract', {'version_id': str(row['id'])},
            'source:' + str(row['id']) + ':extract:' + str(generation), space_id=self._space(connection))
        return version_view(connection.execute(text('''UPDATE c0_source_versions SET state='queued',error_code=NULL,
            generation=:generation,job_id=:job WHERE id=:id RETURNING *'''),
            {'id': row['id'], 'generation': generation, 'job': job['id']}).mappings().one())

    def reindex(self, actor, source_id, *, expected_revision, idempotency_key):
        """A new complete generation, using only a retained verified original.

        Existing published evidence remains current until replacement succeeds.
        Managed multipart publications must use their source-sync workflow.
        """
        identifier=_uuid(source_id)
        if type(expected_revision) is not int or expected_revision<1: raise ValueError('invalid_revision')
        payload={'source_id':str(identifier),'expected_revision':expected_revision}
        def execute(connection,current):
            source=self._source(connection,identifier,lock=True)
            if source['deleted'] or source['revision']!=expected_revision: raise SourceConflict()
            if source['metadata'].get('parent_external_id') or connection.execute(text("""SELECT 1 FROM c0_objects
                WHERE space_id=:space AND type_name IN ('c0_project_source_sync_v1','c0_project_source_part_v1')
                AND data->>'source_id'=:id LIMIT 1"""),{'space':current.space_id,'id':str(identifier)}).scalar_one_or_none():
                raise ValueError('managed_source_reindex')
            row=connection.execute(text('SELECT * FROM c0_source_versions WHERE id=:id'),
                {'id':source['current_version_id']}).mappings().one_or_none()
            if row is None or not row['retain_original'] or not row['original_present']:
                raise ValueError('original_unavailable')
            if connection.execute(text("SELECT 1 FROM c0_source_versions WHERE source_id=:id AND state='queued' LIMIT 1"),
                    {'id':identifier}).scalar_one_or_none(): raise SourceConflict()
            authorization = None
            if row['media_type'] == 'application/pdf':
                saved = PdfAccess.get(connection, row)
                if saved is not None:
                    if self.pdf_access is None:
                        raise ExtractionError('pdf_unlock_unavailable')
                    authorization = self.pdf_access.authorization(row, saved)
            # check() verifies immutable input; open pins bytes across cleanup.
            with self.originals.check(row).open('rb') as original:
                return self._ingest(connection,original,title=source['title'],filename=row['filename'],
                    media_type=row['media_type'],retain_original=row['retain_original'],encoded=json.dumps(source['metadata']),
                    source_id=identifier,expected_revision=expected_revision,force_reindex=True,
                    pdf_authorization=authorization, local_override=True)
        return mutate(self.database,self._authorize,actor,'source.reindex',payload,idempotency_key,
            execute,conflict=SourceConflict)

    def delete(self, actor, source_id, *, expected_revision):
        with self.database.engine.begin() as connection:
            from .current_content import content_lock
            from .extraction_queue import cancel_versions
            content_lock(connection)
            hold_authority(connection)
            self._authorize(connection, actor, Role.EDITOR)
            row = self._source(connection, source_id, lock=True)
            if type(expected_revision) is not int or row['revision'] != expected_revision:
                raise SourceConflict()
            from .personal_data import mark_local_change
            mark_local_change(connection, source_id, deleted=True)
            if not row['deleted']:
                versions = connection.execute(text('SELECT id FROM c0_source_versions WHERE source_id=:id'), {'id':source_id}).scalars().all()
                cancel_versions(connection, versions, 'source_deleted')
                row = content_row(connection.execute(text('''UPDATE c0_sources SET deleted=true,
                    revision=revision+1,updated_at=now() WHERE id=:id RETURNING *'''), {'id': row['id']}).mappings().one())
            return row

    def document(self, actor, version_id,*,include_derivatives=False):
        from .current_content import check_retired
        if type(include_derivatives) is not bool: raise ValueError('invalid_document_options')
        columns='id,version_id,body,text_hash,locations,created_at'
        if include_derivatives: columns+=',structure,chunking_profile'
        with self.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as connection:
            current=self._authorize(connection, actor)
            version_id = _uuid(version_id)
            self._read_version(connection,current,version_id)
            row = connection.execute(text('SELECT '+columns+' FROM c0_documents WHERE space_id=:space AND version_id=:id'),
                {'space': current.space_id, 'id': version_id}).mappings().one_or_none()
            if row is None:
                # Publication can retire the version after the visibility check.
                check_retired(connection, current.space_id, 'source_version', version_id)
                raise SourceNotFound()
            return content_row(row)

    def original(self, actor, version_id):
        from .current_content import check_retired
        with self.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as connection:
            current=self._authorize(connection, actor)
            version_id = _uuid(version_id)
            self._read_version(connection,current,version_id)
            row = connection.execute(text('SELECT * FROM c0_source_versions WHERE space_id=:space AND id=:id'),
                {'space': current.space_id, 'id': version_id}).mappings().one_or_none()
            if row is None:
                check_retired(connection, current.space_id, 'source_version', version_id)
                raise SourceNotFound()
            if not row['original_present'] or not (row['retain_original'] or row['state'] == 'failed'):
                raise SourceNotFound()
            try:
                return self.originals.check(row), content_row(row)
            except ExtractionError:
                # Retirement may have removed the file since we read its metadata.
                check_retired(connection, current.space_id, 'source_version', version_id)
                raise

    def chunks(self, actor, document_id, *, limit=50, offset=0):
        from .current_content import check_retired
        self._page(limit, offset)
        with self.database.engine.connect().execution_options(isolation_level='READ COMMITTED') as connection:
            current=self._authorize(connection, actor)
            document_id = _uuid(document_id)
            params = {'space': current.space_id, 'id': document_id}
            version = connection.execute(text('SELECT version_id FROM c0_documents WHERE space_id=:space AND id=:id'),
                params).scalar_one_or_none()
            if version is None:
                check_retired(connection, current.space_id, 'document', document_id)
                return []
            self._read_version(connection, current, version)
            rows = connection.execute(text('''SELECT id,document_id,ordinal,
                start_offset,end_offset,body,content_hash,locations FROM c0_chunks WHERE space_id=:space AND document_id=:id
                ORDER BY ordinal LIMIT :limit OFFSET :offset'''),
                {**params, 'limit': limit, 'offset': offset}).mappings().all()
            if not rows:
                check_retired(connection, current.space_id, 'document', document_id)
            return [content_row(row) for row in rows]

    @staticmethod
    def _citations(connection, chunk_ids, *, space_id=None):
        identifiers = [_uuid(key) for key in chunk_ids]
        if not identifiers:
            return []
        space = SpaceService.shared_id(connection) if space_id is None else space_id
        rows = connection.execute(text(_CURRENT_CITATIONS_SQL + ' AND c.id=ANY(CAST(:ids AS uuid[]))'),
            {'space': space, 'ids': identifiers}).mappings()
        citations = {row['chunk_id']: content_row(row) for row in rows}
        for key in identifiers:
            if key not in citations:
                from .current_content import check_retired
                check_retired(connection, space, 'chunk', key)
                raise SourceNotFound()
        return [citations[key] for key in identifiers]

    @staticmethod
    def _citation(connection, chunk_id, *, space_id=None):
        return SourceService._citations(connection, [chunk_id], space_id=space_id)[0]

    def citation(self, actor, chunk_id):
        with self.database.engine.connect() as connection:
            self._authorize(connection, actor)
            return self._citation(connection, chunk_id, space_id=self._space(connection))

    def search(self, actor, query, *, limit=20, offset=0):
        from .lexical import select_lexical
        from .bm25 import search_documents
        self._page(limit, offset)
        from .search_query import normalize_query
        query = normalize_query(query)
        with self.database.engine.connect() as connection:
            connection.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ'))
            self._authorize(connection, actor)
            rows=search_documents(connection,query,space=self._space(connection),limit=limit,offset=offset,kind='source')
            if rows is not None:
                return self._citations(connection,[row['id'] for row in rows],space_id=self._space(connection))
            def fetch(lexical, *, first=False):
                return connection.execute(text(f'''SELECT c.id FROM c0_chunks c JOIN c0_documents d ON d.id=c.document_id
                JOIN c0_source_versions v ON v.id=d.version_id JOIN c0_sources s ON s.id=v.source_id
                WHERE s.space_id=:space AND s.current_version_id=v.id AND NOT s.deleted AND {lexical.match('c.search_vector')}
                ORDER BY {lexical.rank('c.search_vector')} DESC,c.id
                LIMIT :limit OFFSET :offset'''), {'space': self._space(connection), **lexical.parameters,
                'limit':1 if first else limit, 'offset':0 if first else offset}).scalars().all()
            ids,_=select_lexical(connection,query,fetch,offset=offset)
            return [self._citation(connection, key, space_id=self._space(connection)) for key in ids]

    def _read_version(self,connection,current,version_id):
        row=connection.execute(text('''SELECT v.id,s.current_version_id FROM c0_source_versions v JOIN c0_sources s ON s.id=v.source_id
            WHERE v.space_id=:space AND v.id=:id'''),{'space':self._space(connection),'id':_uuid(version_id)}).mappings().one_or_none()
        if row is None:
            from .current_content import check_retired
            check_retired(connection,self._space(connection),'source_version',_uuid(version_id))
            raise SourceNotFound()
        # Editors can verify their staged bytes through technical source APIs;
        # ordinary document browsing and every search use current pointers only.
        if row['id']!=row['current_version_id'] and (current.role is Role.READER or
                (current.delegated_scopes is not None and 'c0:write' not in current.delegated_scopes)):raise SourceNotFound()

    def reference_resolvers(self):
        def source(connection, actor, key):
            bound = self.in_space(actor.space_id) if actor.space_id is not None else self
            bound._authorize(connection, actor)
            try:
                row = bound._source(connection, key)
            except SourceNotFound:
                return None
            return {'type_name': 'source', 'data': {'title': row['title'], 'revision': row['revision'], 'deleted': row['deleted']}}

        def chunk(connection, actor, key):
            bound = self.in_space(actor.space_id) if actor.space_id is not None else self
            bound._authorize(connection, actor)
            try:
                row = bound._citation(connection, key, space_id=bound._space(connection))
            except SourceNotFound:
                return None
            # UUIDs must be JSON strings; no paths or retained binary content.
            data = {name: str(row[name]) for name in ('source_id', 'version_id', 'document_id')}
            data.update({name: row[name] for name in ('body', 'source_hash', 'content_hash', 'start_offset', 'end_offset', 'deleted')})
            return {'type_name': 'chunk', 'data': data}
        def document(connection, actor, key):
            bound = self.in_space(actor.space_id) if actor.space_id is not None else self
            current = bound._authorize(connection, actor)
            space = bound._space(connection)
            row = connection.execute(text('SELECT id,version_id,text_hash,char_length(body) AS characters FROM c0_documents WHERE space_id=:space AND id=:id'),
                {'space': space, 'id': key}).mappings().one_or_none()
            if row is None:
                from .current_content import check_retired
                check_retired(connection, space, 'document', key)
                return None
            try:
                bound._read_version(connection, current, row['version_id'])
            except SourceNotFound:
                return None
            return {'type_name': 'document', 'data': {'version_id': str(row['version_id']),
                'text_hash': row['text_hash'], 'characters': row['characters']}}
        return {'source': source, 'document': document, 'chunk': chunk}


def _publish_extracted(connection,row,evidence,segments,jobs,*,reuse_identical=True,structure=None,chunking_profile='fixed-v1',access=None):
    """Trusted complete evidence; caller owns the content lock/transaction."""
    from .personal_data import guard_publication
    personal_import = guard_publication(connection, row['source_id'], row['id'], access=access)
    from .automatic_sources import guard_publication as guard_automatic
    automatic=guard_automatic(connection,row,access)
    if automatic is False:return {'state':'cancelled'}
    if automatic:reuse_identical=False
    if automatic:
        row={**row,'publication_metadata':{key:value for key,value in row['publication_metadata'].items() if key not in ('_automatic_source_revision', '_automatic_attachment_queue')}}
    from .current_content import publish_versions
    version_id=row['id']
    source=connection.execute(text('SELECT * FROM c0_sources WHERE id=:id'),{'id':row['source_id']}).mappings().one()
    managed=bool(source['metadata'].get('parent_external_id') or (row['publication_metadata'] or {}).get('parent_external_id')) or connection.execute(text("SELECT 1 FROM c0_objects WHERE type_name IN ('c0_project_source_sync_v1','c0_project_source_part_v1') AND data->>'source_id'=:id LIMIT 1"),{'id':str(row['source_id'])}).scalar_one_or_none()
    if reuse_identical and not managed and row['media_type'] in TEXT_MEDIA_TYPES and source['current_version_id']:
        current=connection.execute(text('''SELECT d.*,v.media_type,v.retain_original FROM c0_documents d
            JOIN c0_source_versions v ON v.id=d.version_id WHERE d.version_id=:id'''),
            {'id':source['current_version_id']}).mappings().one_or_none()
        if (current and current['media_type']==row['media_type'] and current['retain_original']==row['retain_original']
                and current['text_hash']==evidence.text_hash and current['body']==evidence.text):
            from .current_content import retire_versions
            connection.execute(text('UPDATE c0_sources SET title=:title,metadata=CAST(:metadata AS jsonb),updated_at=now() WHERE id=:id'),
                {'id':source['id'],'title':row['publication_title'],'metadata':json.dumps(row['publication_metadata'])})
            if personal_import:
                # A repeat of the new raw input should resolve to the retained
                # evidence even though the candidate version is retired.
                connection.execute(text('''UPDATE c0_personal_imports SET version_id=:current
                    WHERE source_id=:source AND version_id=:candidate'''),
                    {'current':source['current_version_id'], 'source':source['id'], 'candidate':version_id})
            retire_versions(connection,[version_id])
            return {'state':'unchanged','current_version_id':str(source['current_version_id'])}
    document_id = uuid5(version_id, 'document')
    connection.execute(text('''INSERT INTO c0_documents(space_id,id,version_id,body,text_hash,locations,structure,chunking_profile)
        VALUES (:space,:id,:version,:body,:hash,CAST(:locations AS jsonb),CAST(:structure AS jsonb),:profile)'''),
        {'space': row['space_id'], 'id': document_id, 'version': version_id, 'body': evidence.text, 'hash': evidence.text_hash,
         'locations': json.dumps(evidence.locations),'structure':json.dumps(structure) if structure is not None else None,'profile':chunking_profile})
    connection.execute(text('''INSERT INTO c0_chunks(space_id,id,document_id,ordinal,start_offset,end_offset,body,content_hash,locations,section_context)
        VALUES (:space,:id,:document,:ordinal,:start,:end,:body,:hash,CAST(:locations AS jsonb),CAST(:context AS jsonb))'''),
        [{'space': row['space_id'], 'id': uuid5(document_id, str(i)), 'document': document_id, 'ordinal': i,
          'start': chunk['start'], 'end': chunk['end'], 'body': chunk['text'],
          'hash': chunk['text_hash'], 'locations': json.dumps(chunk['locations']),'context':json.dumps(chunk.get('context',[]))}
         for i, chunk in enumerate(segments)])
    connection.execute(text("UPDATE c0_source_versions SET state='ready',error_code=NULL WHERE id=:id"), {'id': version_id})
    if not managed:publish_versions(connection,[version_id])
    if not row['retain_original']:
        if row['media_type'] == 'application/pdf':
            connection.execute(text('DELETE FROM c0_pdf_authorizations WHERE version_id=:id'), {'id':version_id})
        jobs._enqueue(connection, 'source.cleanup', {'version_id':str(version_id)}, 'source:' + str(version_id) + ':cleanup', space_id=row['space_id'])
    return {'state': 'ready', 'document_id': str(document_id), 'chunks': len(segments)}


def register_source_handlers(registry, database, originals, *, access=None, pdf_access=None):
    jobs = JobService(database, registry)

    def extract(connection, payload):
        from .current_content import content_lock
        content_lock(connection)
        version_id = _uuid(payload['version_id'])
        row = connection.execute(text('''SELECT v.* FROM c0_source_versions v
            JOIN c0_sources s ON s.id=v.source_id AND NOT s.deleted
            WHERE v.id=:id FOR UPDATE OF v'''), {'id': version_id}).mappings().one_or_none()
        if row is None or row['state'] != 'queued':
            return {'state': 'unchanged'}
        if connection.execute(text('''SELECT 1 FROM c0_extraction_runs
            WHERE version_id=:id AND processing_generation=:generation'''),
            {'id':version_id,'generation':row['generation']}).scalar_one_or_none():
            return {'state':'extraction_staged'}
        try:
            saved = PdfAccess.get(connection, row) if row['media_type'] == 'application/pdf' else None
            original = originals.check(row)
            if saved is None:
                if (row['media_type'] == 'application/pdf'
                        and row['publication_metadata'].get('attachment_type') == 'application/pdf'
                        and '_automatic_source_revision' in row['publication_metadata']):
                    evidence = extract_isolated(original, row['media_type'], allow_mixed_pdf=True)
                    if evidence.textless_pages:
                        raise ExtractionError('unsupported_scan')
                else:
                    evidence = extract_isolated(original, row['media_type'])
            else:
                started = time.monotonic()
                with pdf_input(original, row, saved, pdf_access) as parser_path:
                    timeout = min(25, 27 - (time.monotonic() - started))
                    if timeout <= 0:
                        raise ExtractionError('parser_timeout')
                    evidence = extract_isolated(parser_path, row['media_type'], timeout=timeout)
            segments = chunks(evidence)
        except ExtractionError as error:
            connection.execute(text("UPDATE c0_source_versions SET state='failed',error_code=:code WHERE id=:id"),
                {'id': version_id, 'code': error.code})
            return {'state': 'failed', 'error_code': error.code}
        return _publish_extracted(connection,row,evidence,segments,jobs,reuse_identical=not row['force_reindex'],access=access)

    def cleanup(connection, payload):
        from .current_content import content_lock,retire_versions
        content_lock(connection)
        if _uuid(payload['version_id']).int==0:
            from .extraction_queue import cleanup_extractions
            cleanup_extractions(connection)
            # Drain before retiring versions. Those new intents belong to the
            # next sweep, after the versions' deletion has committed.
            removed=0
            pending=connection.execute(text('SELECT version_id FROM c0_original_cleanup WHERE available_at<=now() ORDER BY available_at,version_id LIMIT 100 FOR UPDATE')).scalars().all()
            for identifier in pending:
                if connection.execute(text('SELECT 1 FROM c0_source_versions WHERE id=:id'),{'id':identifier}).scalar_one_or_none():continue
                try:originals.remove(identifier)
                except OSError:
                    connection.execute(text("UPDATE c0_original_cleanup SET attempts=attempts+1,available_at=now()+interval '5 minutes' WHERE version_id=:id"),{'id':identifier})
                    continue
                connection.execute(text('DELETE FROM c0_original_cleanup WHERE version_id=:id'),{'id':identifier});removed+=1
            abandoned=connection.execute(text("""SELECT v.id FROM c0_source_versions v JOIN c0_sources s ON s.id=v.source_id
                WHERE v.id IS DISTINCT FROM s.current_version_id AND v.created_at<now()-interval '24 hours'
                AND NOT EXISTS(SELECT 1 FROM c0_jobs j WHERE j.id=v.job_id
                    AND j.state IN ('queued','running') AND j.created_at>now()-interval '24 hours')
                AND NOT EXISTS(SELECT 1 FROM c0_extraction_runs r WHERE r.version_id=v.id
                    AND r.expires_at>clock_timestamp() AND r.state IN ('extracting','assembling','failed'))
                ORDER BY v.created_at LIMIT 20""")).scalars().all()
            retire_versions(connection,abandoned)
            return {'removed':removed}
        row = connection.execute(text('SELECT * FROM c0_source_versions WHERE id=:id FOR UPDATE'),
            {'id': _uuid(payload['version_id'])}).mappings().one_or_none()
        if row is None or row['state'] != 'ready' or row['retain_original']:
            return {'removed': False}
        # A separate job can observe this row only after extraction COMMIT.
        # Unlink is idempotent if cleanup COMMIT is interrupted.
        originals.remove(row['id'])
        connection.execute(text('UPDATE c0_source_versions SET original_present=false WHERE id=:id'), {'id': row['id']})
        return {'removed': True}

    registry.register(Handler('source.extract', extract, _payload, timeout_seconds=30))
    registry.register(Handler('source.cleanup', cleanup, _payload))
