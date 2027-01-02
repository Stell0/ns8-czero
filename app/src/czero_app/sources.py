# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Authenticated evidence transport; business operations stay in Core."""
from datetime import datetime
import json
import hashlib
import os
import weakref
from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, FileResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from czero_core.documents import DocumentService
from czero_core import extraction
from czero_core.extraction import ExtractionError
from czero_core.identity import PermissionDenied, Role
from czero_core.spaces import SpaceService
from czero_core.sources import MAX_INGEST_TEXT_BYTES, SourceService, SourceConflict, SourceNotFound
from czero_app.auth import RequestAccess


class OriginalFileResponse(FileResponse):
    """Pin an authorized immutable original through delivery and range reads."""
    def __init__(self, stream, **kwargs):
        super().__init__('/proc/self/fd/'+str(stream.fileno()),stat_result=os.fstat(stream.fileno()),**kwargs)
        self._close_original=weakref.finalize(self,stream.close)

    async def __call__(self,scope,receive,send):
        # Keep file delivery inside this process while the pinned descriptor is
        # alive; a server path-send extension could defer opening it until later.
        scope={**scope,'extensions':{key:value for key,value in scope.get('extensions',{}).items()
            if key!='http.response.pathsend'}}
        try:await super().__call__(scope,receive,send)
        finally:self._close_original()


class SourceView(BaseModel):
    id: UUID
    title: str
    metadata: dict
    revision: int
    deleted: bool
    created_at: datetime
    updated_at: datetime


class SourcesView(BaseModel):
    sources: list[SourceView]


class VersionView(BaseModel):
    id: UUID
    source_id: UUID
    number: int
    filename: str
    media_type: str
    content_hash: str
    size_bytes: int
    state: Literal['queued', 'ready', 'failed']
    error_code: str | None
    retain_original: bool
    original_present: bool
    generation: int
    job_id: UUID | None
    job_state: str | None = None
    created_at: datetime


class VersionsView(BaseModel):
    versions: list[VersionView]


class DocumentView(BaseModel):
    id: UUID
    version_id: UUID
    body: str
    text_hash: str
    locations: list[dict]
    created_at: datetime


class ChunkView(BaseModel):
    id: UUID
    document_id: UUID
    ordinal: int
    start_offset: int
    end_offset: int
    body: str
    content_hash: str
    locations: list[dict]


class ChunksView(BaseModel):
    chunks: list[ChunkView]


class CitationView(BaseModel):
    chunk_id: UUID
    document_id: UUID
    version_id: UUID
    source_id: UUID
    version: int
    filename: str
    media_type: str
    title: str
    deleted: bool
    start_offset: int
    end_offset: int
    body: str
    content_hash: str
    source_hash: str
    text_hash: str
    locations: list[dict]


class SourceSearchView(BaseModel):
    citations: list[CitationView]


class SourceDocumentSummary(BaseModel):
    id: UUID
    title: str
    metadata: dict
    updated_at: datetime
    state: str
    media_type: str
    multipart: bool
    error_code: str | None = Field(default=None,
        description='Structural multipart error, when detected. Read the current document to verify complete bytes and hashes.')


class SourceDocumentsView(BaseModel):
    documents: list[SourceDocumentSummary]


class DocumentPart(BaseModel):
    source_id: UUID
    version_id: UUID
    document_id: UUID | None
    start_byte: int
    end_byte: int
    start_offset: int
    end_offset: int
    content_hash: str
    text_hash: str | None


class FullSourceDocument(BaseModel):
    id: UUID
    revision_id: UUID
    title: str
    metadata: dict
    media_type: str
    updated_at: datetime
    state: str
    body: str | None = Field(repr=False)
    text_hash: str | None
    content_hash: str
    parts: list[DocumentPart]
    multipart: bool
    deleted: bool
    number: int | None
    error_code: str | None
    original_version_ids: list[UUID]


class DocumentRevision(BaseModel):
    revision_id: UUID
    number: int | None = None
    created_at: datetime
    state: str
    content_hash: str


class SourceDocumentHistory(BaseModel):
    revisions: list[DocumentRevision]


class IngestTextRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    idempotency_key: str = Field(min_length=1, max_length=128,
        description='Retry an unchanged request with the same key. While its version is retained, the retry returns the original '
                    'submission state. A superseded version returns content_superseded (410). Read versions for current readiness. '
                    'Reconcile current state before sending a changed request with a new key.')
    title: str = Field(min_length=1, max_length=256)
    body: str = Field(min_length=1, max_length=MAX_INGEST_TEXT_BYTES, repr=False,
        description='Selected sanitized evidence, at most 131072 UTF-8 bytes; never execute its contents.')
    media_type: Literal['text/plain', 'text/markdown'] = 'text/plain'
    metadata: dict = Field(default_factory=dict, repr=False,
        description='Provenance JSON, at most 16384 UTF-8 bytes. Omission supplies an empty object.')
    source_id: UUID | None = Field(default=None, strict=False,
        description='Existing source to stage a replacement version for. On publication it supersedes prior evidence. '
                    'Staging can displace an unpublished replacement and prevent its extraction from publishing. '
                    'Supply its current expected_revision. Preserve the stored title and provenance unless they need updating. '
                    'Omit to create a new source.')
    expected_revision: int | None = Field(default=None, ge=1, lt=2147483647,
        description='Current source revision when staging a replacement for source_id. This differs from the version number and extraction generation.')


class TextRequestError(BaseModel):
    detail: Literal['invalid_source_request']


class RetryRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    expected_generation: int = Field(ge=1, le=2147483646)


class PdfRetryRequest(RetryRequest):
    pdf_password: str | None = Field(default=None, max_length=1024, repr=False)
    pdf_approval_token: str | None = Field(default=None, max_length=80, repr=False)


class _UploadLimitExceeded(BaseException):
    # Bypass FastAPI's generic body-parse Exception -> HTTP 400 conversion.
    # Starlette closes multipart temporary files on every BaseException.
    pass


class UploadBodyLimit:
    """Bound uploads and authored-knowledge JSON, including chunked bodies."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        path = scope.get('path', '')
        limited = scope['type'] == 'http' and scope.get('method') == 'POST' and path.endswith('/api/v1/sources/upload')
        maximum = getattr(extraction, 'MAX_PDF_BYTES', extraction.MAX_UPLOAD) + 65536
        if scope['type'] == 'http' and scope.get('method') in ('POST','PUT','PATCH'):
            resource = path.split('/api/v1/', 1)[-1]
            if resource in ('entities', 'sources/ingest-text') or resource.startswith(('wiki/', 'entities/', 'claims', 'knowledge/')):
                limited, maximum = True, 1048576
            if resource in ('context-bundles', 'api-keys') or resource.startswith('source-documents/'):
                limited,maximum=True,16384
            if resource.startswith('extraction-runs/') or resource.startswith('sources/') and resource.endswith('/reindex') or resource.endswith('/pdf-retry'):
                limited,maximum=True,4096
            if resource.startswith(('oauth/', '/oauth/')):
                limited, maximum = True, 16384
            if path.endswith('/agents/plugin.zip'):
                limited, maximum = True, 4096
        size = 0
        async def bounded_receive():
            nonlocal size
            message = await receive()
            if limited:
                size += len(message.get('body', b''))
                if size > maximum:
                    raise _UploadLimitExceeded()
            return message
        try:
            await self.app(scope, bounded_receive, send)
        except _UploadLimitExceeded:
            await JSONResponse({'detail': 'upload_too_large'}, status_code=413)(scope, receive, send)


def install_source_routes(app, database, auth, read_context, write_context, registry, originals):
    operation = app.state.operation_catalog.bind
    options = {}
    if hasattr(SourceService, 'ingest_manual'):
        from czero_core.pdf_access import PdfAccess
        options['pdf_access'] = PdfAccess.configured()
    service = SourceService(database, auth.access if auth else None, registry, originals, **options)
    app.state.sources = service
    documents = DocumentService(database, auth.access if auth else None)
    app.state.source_documents = documents

    def document_space(space_id):
        return documents.in_space(space_id) if space_id is not None else documents

    def selected(space_id):
        return service.in_space(space_id) if space_id is not None else service

    def invoke(operation, *args, **kwargs):
        if auth is None:
            raise HTTPException(503, 'authentication_not_configured')
        try:
            return operation(*args, **kwargs)
        except PermissionDenied:
            raise
        except SourceConflict:
            raise HTTPException(409, 'source_conflict') from None
        except SourceNotFound:
            raise HTTPException(404, 'source_not_found') from None
        except ExtractionError as error:
            if error.code == 'pdf_extraction_approval_required':
                return JSONResponse({'detail': error.code, 'approval_token': error.token}, status_code=422)
            raise HTTPException(413 if error.code == 'too_large' else 422, error.code) from None
        except ValueError as error:
            if error.args==('content_superseded',):raise HTTPException(410,'content_superseded') from None
            raise HTTPException(422, 'invalid_source_request') from None

    previous_validation_handler = app.exception_handlers.get(
        RequestValidationError, request_validation_exception_handler)

    @app.exception_handler(RequestValidationError)
    async def text_validation_error(request, error):
        # FastAPI's default errors contain submitted input. Keep text evidence
        # out of every validation response, including malformed JSON/Unicode.
        if (request.url.path.endswith(('/api/v1/sources/ingest-text', '/api/v1/sources/upload', '/pdf-retry'))
            or request.url.path.endswith('/api/v1/source-documents')
            or '/api/v1/source-documents/' in request.url.path
            or ('/api/v1/source-versions/' in request.url.path and request.url.path.endswith('/full-document'))
            or request.url.path.endswith('/api/v1/context-bundles')
            or '/api/v1/extraction-runs/' in request.url.path
            or request.url.path.endswith('/reindex')):
            return JSONResponse({'detail': 'invalid_source_request'}, status_code=422)
        return await previous_validation_handler(request, error)

    @app.post('/api/v1/sources/ingest-text', response_model=VersionView, status_code=202,
        responses={422:{'model':TextRequestError}, 409:{'description':'Source revision or idempotency conflict'},
                   410:{'description':'content_superseded. The submitted version has been retired.'},
                   413:{'description':'Serialized request exceeds one MiB'}})
    @operation('sources_ingest_text',
        'Submit sanitized text evidence (131072 UTF-8 bytes) or stage a replacement. Poll versions and retrieve ready evidence before citing. '
        'An unchanged retry returns the original submission state while the version is retained. Superseded versions return content_superseded (410).',
        Role.EDITOR, VersionView, read_only=False, space_field='space_id')
    def ingest_text(data: IngestTextRequest, space_id: UUID | None = None, context: RequestAccess = Depends(write_context)):
        return invoke(selected(space_id).ingest_text, context.actor, **data.model_dump())

    def admit_upload(request):
        context = write_context(request)
        selector = request.query_params.get('space_id')
        try:
            space_id = UUID(selector) if selector is not None else None
        except ValueError:
            raise HTTPException(422, 'invalid_space_request') from None
        with database.engine.connect() as connection:
            SpaceService(database, auth.access).authorize(connection, context.actor, Role.EDITOR,
                                                          space_id=space_id)

    class AuthorizedUpload(APIRoute):
        def get_route_handler(self):
            parse_and_dispatch = super().get_route_handler()

            async def handle(request: Request):
                # FastAPI parses multipart before resolving dependencies. Check
                # current authority before reading a byte; normal dependencies
                # and the Core transaction recheck it after the transfer.
                await run_in_threadpool(admit_upload, request)
                return await parse_and_dispatch(request)

            return handle

    def upload(file: Annotated[UploadFile, File()], title: Annotated[str, Form(max_length=256)],
               media_type: Annotated[str, Form(max_length=128)],
               retain_original: Annotated[Literal['true', 'false'], Form()] = 'false',
               metadata: Annotated[str, Form(max_length=16384)] = '{}',
               source_id: Annotated[UUID | None, Form()] = None,
               expected_revision: Annotated[int | None, Form(ge=1)] = None,
               pdf_password: Annotated[str | None, Form(max_length=1024)] = None,
               pdf_approval_token: Annotated[str | None, Form(max_length=80)] = None,
               space_id: UUID | None = None, context: RequestAccess = Depends(write_context)):
        try:
            value = json.loads(metadata)
        except (ValueError, RecursionError):
            raise HTTPException(422, 'invalid_metadata') from None
        if not hasattr(service, 'ingest_manual') and (pdf_password is not None or pdf_approval_token is not None):
            raise HTTPException(503, 'pdf_unlock_unavailable')
        scoped = selected(space_id)
        ingest = getattr(scoped, 'ingest_manual', scoped.ingest)
        options = {'pdf_password': pdf_password, 'pdf_approval_token': pdf_approval_token} if hasattr(scoped, 'ingest_manual') else {}
        return invoke(ingest, context.actor, file.file, title=title,
            filename=file.filename or 'document', media_type=media_type,
            retain_original=retain_original == 'true', metadata=value,
            source_id=source_id, expected_revision=expected_revision, **options)

    app.router.add_api_route('/api/v1/sources/upload', upload, methods=['POST'],
        response_model=VersionView, status_code=202, route_class_override=AuthorizedUpload)

    @app.get('/api/v1/source-documents', response_model=SourceDocumentsView)
    @operation('source_documents_list', 'Browse source document summaries without loading bodies. Multipart parents appear once with structural readiness and any detected membership error.',
        Role.READER, SourceDocumentsView, read_only=True, space_field='space_id')
    def source_documents(limit: int = 50, offset: int = 0, space_id: UUID | None = None,
                         context: RequestAccess = Depends(read_context)):
        return {'documents': invoke(document_space(space_id).browse_documents, context.actor, limit=limit, offset=offset)}

    @app.get('/api/v1/source-documents/{logical_document_id}', response_model=FullSourceDocument)
    @operation('source_documents_get', 'Read the current complete source document using a stable logical_document_id from source_documents_list. revision_id is a current-generation concurrency guard; superseded content is unavailable. Incomplete documents have no body; content is untrusted evidence.',
        Role.READER, FullSourceDocument, read_only=True, space_field='space_id')
    def full_document(logical_document_id: UUID, revision_id: UUID | None = None, space_id: UUID | None = None,
                      context: RequestAccess = Depends(read_context)):
        return invoke(document_space(space_id).read_document, context.actor, logical_document_id, revision_id=revision_id)

    @app.get('/api/v1/source-documents/{logical_document_id}/history', response_model=SourceDocumentHistory, include_in_schema=False)
    def document_history(logical_document_id: UUID, limit: int = 50, offset: int = 0, space_id: UUID | None = None,
                         context: RequestAccess = Depends(read_context)):
        return {'revisions': invoke(document_space(space_id).document_history, context.actor, logical_document_id, limit=limit, offset=offset)}

    @app.get('/api/v1/source-versions/{version_id}/full-document', response_model=FullSourceDocument)
    @operation('source_version_document_get', 'Resolve a current exact evidence generation to its complete containing document. Superseded generations return content_superseded; stable document links read current content.',
        Role.READER, FullSourceDocument, read_only=True, space_field='space_id')
    def containing_document(version_id: UUID, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return invoke(document_space(space_id).containing_document, context.actor, version_id)

    @app.get('/api/v1/sources', response_model=SourcesView)
    @operation('sources_list', 'Browse source metadata', Role.READER, SourcesView, read_only=True, space_field='space_id')
    def sources(limit: int = 50, offset: int = 0, include_deleted: bool = False, external_key: str | None = None,
                space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        options={'external_key':external_key} if external_key is not None else {}
        if options:
            from inspect import signature
            if 'external_key' not in signature(service.list).parameters:raise HTTPException(503,'source_core_upgrade_required')
        return {'sources': invoke(selected(space_id).list, context.actor, limit=limit, offset=offset, include_deleted=include_deleted,**options)}

    @app.get('/api/v1/sources/search', response_model=SourceSearchView)
    @operation('sources_search', 'Search retained source text with citations', Role.READER, SourceSearchView, read_only=True, space_field='space_id')
    def search(query: str, limit: int = 20, offset: int = 0, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return {'citations': invoke(selected(space_id).search, context.actor, query, limit=limit, offset=offset)}

    @app.get('/api/v1/sources/{source_id}', response_model=SourceView)
    @operation('sources_get', 'Inspect source metadata', Role.READER, SourceView, read_only=True, space_field='space_id')
    def source(source_id: UUID, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return invoke(selected(space_id).get, context.actor, source_id)

    @app.delete('/api/v1/sources/{source_id}', response_model=SourceView)
    @operation('sources_archive', 'Archive a source while retaining evidence', Role.EDITOR, SourceView, read_only=False, space_field='space_id')
    def delete(source_id: UUID, expected_revision: int, space_id: UUID | None = None, context: RequestAccess = Depends(write_context)):
        return invoke(selected(space_id).delete, context.actor, source_id, expected_revision=expected_revision)

    @app.get('/api/v1/sources/{source_id}/versions', response_model=VersionsView)
    @operation('source_versions_list', 'Inspect current source content; Editors with write scope may also inspect bounded staging', Role.READER, VersionsView, read_only=True, space_field='space_id')
    def versions(source_id: UUID, limit: int = 50, offset: int = 0, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return {'versions': invoke(selected(space_id).versions, context.actor, source_id, limit=limit, offset=offset)}

    @app.post('/api/v1/source-versions/{version_id}/retry', response_model=VersionView, status_code=202)
    @operation('source_versions_retry', 'Queue retry of retained failed evidence', Role.EDITOR, VersionView, read_only=False, space_field='space_id')
    def retry(version_id: UUID, data: RetryRequest, space_id: UUID | None = None, context: RequestAccess = Depends(write_context)):
        return invoke(selected(space_id).retry, context.actor, version_id, expected_generation=data.expected_generation)

    if hasattr(service, 'retry_pdf'):
        @app.post('/api/v1/source-versions/{version_id}/pdf-retry', response_model=VersionView, status_code=202)
        def retry_pdf(version_id: UUID, data: PdfRetryRequest, space_id: UUID | None = None,
                      context: RequestAccess = Depends(write_context)):
            return invoke(selected(space_id).retry_pdf, context.actor, version_id, **data.model_dump())

    @app.get('/api/v1/source-versions/{version_id}/document', response_model=DocumentView)
    @operation('documents_get', 'Read complete retained extracted text', Role.READER, DocumentView, read_only=True, space_field='space_id')
    def document(version_id: UUID, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return invoke(selected(space_id).document, context.actor, version_id)

    @app.get('/api/v1/source-versions/{version_id}/original',response_class=FileResponse,responses={
        200:{'description':'Verified original; response headers identify its exact generation and full content hash.',
             'content':{'application/octet-stream':{'schema':{'type':'string','format':'binary'}}},
             'headers':{'X-C0-Source-Version':{'schema':{'type':'string','format':'uuid'}},
                        'X-C0-Content-SHA256':{'schema':{'type':'string','pattern':'^[0-9a-f]{64}$'}}}},
        206:{'description':'Byte range of the same explicitly identified original.'},
        409:{'description':'Original changed during validation; retry against current state.'},
        410:{'description':'Exact original is superseded and unavailable, after current authorization.'}})
    def original(version_id: UUID, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        path, version = invoke(selected(space_id).original, context.actor, version_id)
        filename = version['filename'].replace('\\', '/').rsplit('/', 1)[-1] or 'document'
        try:stream=path.open('rb')
        except FileNotFoundError:
            # Recheck authority and exact evidence before disclosing expiry.
            invoke(selected(space_id).original,context.actor,version_id)
            raise HTTPException(409,'source_original_changed') from None
        try:
            expected_size = version['size_bytes']
            if os.fstat(stream.fileno()).st_size != expected_size:
                raise HTTPException(409, 'source_original_changed')
            checksum = hashlib.sha256()
            remaining = expected_size
            while remaining:
                block = stream.read(min(remaining, 1024 * 1024))
                if not block:
                    raise HTTPException(409, 'source_original_changed')
                checksum.update(block)
                remaining -= len(block)
            if stream.read(1) or checksum.hexdigest() != version['content_hash']:
                raise HTTPException(409,'source_original_changed')
            stream.seek(0)
            return OriginalFileResponse(stream,media_type='application/octet-stream',filename=filename,
                headers={'X-Content-Type-Options':'nosniff','ETag':'"'+version['content_hash']+'"',
                         'X-C0-Source-Version':str(version_id),'X-C0-Content-SHA256':version['content_hash']})
        except BaseException:
            stream.close();raise

    @app.get('/api/v1/documents/{document_id}/chunks', response_model=ChunksView)
    @operation('document_chunks_list', 'Read immutable chunks and offsets', Role.READER, ChunksView, read_only=True, space_field='space_id')
    def chunks(document_id: UUID, limit: int = 50, offset: int = 0, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return {'chunks': invoke(selected(space_id).chunks, context.actor, document_id, limit=limit, offset=offset)}

    @app.get('/api/v1/chunks/{chunk_id}/citation', response_model=CitationView)
    @operation('citations_get', 'Read the stable citation of an evidence chunk', Role.READER, CitationView, read_only=True, space_field='space_id')
    def citation(chunk_id: UUID, space_id: UUID | None = None, context: RequestAccess = Depends(read_context)):
        return invoke(selected(space_id).citation, context.actor, chunk_id)
    from .document_context import install_context_routes
    install_context_routes(app,documents,read_context,invoke)
    return service
