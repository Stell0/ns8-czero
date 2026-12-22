# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Official SDK transport over the trusted C0 catalog and delegated grants.

The host must enter the returned router's lifespan before serving requests.
Public mounting/discovery follows OAuth consent/handler acceptance.
"""
import asyncio
from functools import partial
import json
import logging
import os
import re
from urllib.parse import urlsplit

from anyio import CapacityLimiter, to_thread
from .context_errors import CONTEXT_OPERATIONS,mcp_context_error
from fastapi import HTTPException
from mcp.server import Server
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken
from mcp.server.auth.routes import create_protected_resource_routes
from mcp.server.auth.settings import AuthSettings
from mcp.server.transport_security import TransportSecuritySettings
from mcp.shared.exceptions import MCPError
from mcp import types
from pydantic import AnyHttpUrl, Field, PrivateAttr
from sqlalchemy.exc import SQLAlchemyError
from starlette.responses import JSONResponse

from czero_core.identity import PermissionDenied, TokenRejected
try:
    from czero_core.identity import CredentialRejected
except ImportError:  # Older released Core reports these as permission denials.
    CredentialRejected = TokenRejected
from czero_core.oauth_grants import GrantRejected
from czero_core.renewal import RenewalUnavailable
from czero_app.auth_events import mark
from czero_core.operations import OperationRejected, ScopeDenied, SCOPES
from czero_app import __version__
from czero_app.agent_guidance import agent_guidance, SERVER_INSTRUCTIONS
from czero_app.mcp_metrics import module_tool_counts
from czero_app.tool_guidance import annotations_for, presented_operations
from czero_app.object_errors import mcp_object_error
from czero_app.knowledge_errors import KNOWLEDGE_OPERATIONS, mcp_knowledge_error
from czero_app.space_errors import SPACE_OPERATIONS, mcp_space_error
from czero_app.reference_errors import REFERENCE_OPERATIONS, mcp_reference_error
from czero_app.project_errors import PROJECT_OPERATIONS, mcp_project_error
from czero_app.compilation_errors import COMPILATION_OPERATIONS, mcp_compilation_error
from czero_app.automatic_source_errors import AUTOMATIC_SOURCE_OPERATIONS, AutomaticSourceError, source_error_payload

MAX_RESPONSE_BYTES = 8 * 1024 * 1024
RESOURCES = {
    'wiki/pages': ('wiki_pages_get', 'page_id', 'Wiki page with immutable content'),
    'source-versions': ('documents_get', 'version_id', 'Retained extracted document'),
    'entities': ('entities_get', 'entity_id', 'Knowledge entity metadata'),
}


class PrivateAccessToken(AccessToken):
    token: str = Field(repr=False)
    # Private to this SDK request and never serialized in claims or logs.
    _principal: object = PrivateAttr(default=None)


class TransportUnavailable(Exception):
    pass


def _json(value):
    encoded = json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(',', ':'))
    if len(encoded.encode('ascii')) > MAX_RESPONSE_BYTES:
        raise OperationRejected()
    return encoded


def _bad_request_body(body):
    """SDK envelope validation can include input_value; expose only fixed text."""
    code, message, request_id = -32600, 'invalid_mcp_request', None
    try:
        value = json.loads(body)
        error = value.get('error', {})
        candidate = error.get('code')
        if type(candidate) is int and candidate in (-32700, -32600, -32601, -32602, -32603):
            code = candidate
        # Existing resource errors have fixed application text and need normal
        # response correlation. Never pass through SDK validation diagnostics.
        if error.get('message') in ('invalid_resource_request', 'service_unavailable'):
            message = error['message']
            if value.get('id') is None or type(value.get('id')) in (str, int):
                request_id = value.get('id')
    except (ValueError, TypeError, AttributeError, RecursionError):
        pass
    return json.dumps({'jsonrpc':'2.0','id':request_id,
        'error':{'code':code,'message':message}}, separators=(',', ':')).encode()


async def oauth_tool_metadata(ctx, call_next):
    """Preserve the optional OAuth extension through MCP 2.3's wire sieve.

    The SDK's public middleware receives the already validated wire result.
    Copy only our trusted tool metadata; do not change any request or grant.
    Both protocol eras otherwise discard unknown top-level Tool properties.
    """
    result = await call_next(ctx)
    if ctx.method == 'tools/list':
        result = {**result, 'tools': [{**tool,
            'securitySchemes': tool['_meta']['securitySchemes']} for tool in result['tools']]}
    return result


class TransportLimits:
    def __init__(self, app, *, pool_size=None):
        self.app = app
        active = int(os.getenv('CZERO_MCP_CONCURRENCY', '32'))
        queued = int(os.getenv('CZERO_MCP_QUEUE', '32'))
        self.timeout = float(os.getenv('CZERO_MCP_WAIT_SECONDS', '5'))
        if not (1 <= active <= 256 and 0 <= queued <= 512 and 0 < self.timeout <= 30):
            raise ValueError('invalid_mcp_capacity')
        # Gate once, before the SDK can start a response. An admitted
        # request has a worker for verification and execution, even on an
        # older Core with a smaller pool. Keep the total burst bound.
        self.capacity = asyncio.BoundedSemaphore(min(active, pool_size or active))
        self.admission = asyncio.BoundedSemaphore(active + queued)

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        if sum(name.lower()==b'authorization' for name, _ in scope.get('headers', [])) > 1:
            return await JSONResponse({'error':'invalid_token'}, status_code=401)(scope, receive, send)
        bad_start, bad_body, bad_overflow = None, bytearray(), False
        async def private_send(message):
            nonlocal bad_start, bad_overflow
            if message['type'] == 'http.response.start':
                bad_start, bad_overflow = None, False
                bad_body.clear()
                message = {**message, 'headers':list(message.get('headers', [])) + [(b'cache-control', b'no-store')]}
                if message['status'] == 400:
                    # Keep SDK request validation intact. Buffer only its bounded
                    # error response, never successful evidence/tool output.
                    bad_start = message
                    return
            if bad_start is not None and message['type'] == 'http.response.body':
                part = message.get('body', b'')
                if not bad_overflow and len(bad_body) + len(part) <= 16384:
                    bad_body.extend(part)
                else:
                    bad_overflow = True
                    bad_body.clear()
                if message.get('more_body', False):
                    return
                body = _bad_request_body(bytes(bad_body))
                headers = [(key,value) for key,value in bad_start['headers']
                    if key.lower() not in (b'content-length', b'content-type', b'transfer-encoding')]
                headers += [(b'content-type', b'application/json'), (b'content-length', str(len(body)).encode())]
                await send({**bad_start, 'headers':headers})
                await send({'type':'http.response.body', 'body':body, 'more_body':False})
                bad_start = None
                return
            await send(message)
        async def unavailable(code):
            mark('server_busy' if code == 'server_busy' else 'dependency_unavailable')
            await JSONResponse({'error': code}, status_code=503,
                headers={'Retry-After': '5'})(scope, receive, private_send)
        if self.admission.locked():
            return await unavailable('server_busy')
        async with self.admission:
            try:
                async with asyncio.timeout(self.timeout):
                    await self.capacity.acquire()
            except TimeoutError:
                return await unavailable('server_busy')
            try:
                await self.app(scope, receive, private_send)
            except TransportUnavailable:
                await unavailable('service_unavailable')
            finally:
                self.capacity.release()


def create_mcp_app(registry, grants, *, issuer_url, api_keys=None, features=None):
    resource = grants.resource
    parsed = urlsplit(resource)
    if parsed.path != '/mcp':
        raise ValueError('mcp_requires_hostname_root')
    if issuer_url != parsed.scheme + '://' + parsed.netloc + '/oauth':
        raise ValueError('invalid_mcp_issuer')

    # Limit simultaneous MCP database users to the ordinary pool capacity.
    # Overflow stays available to non-MCP callers (token rotation, readiness).
    database = getattr(getattr(grants, 'access', None), 'database', None)
    pool = getattr(getattr(database, 'engine', None), 'pool', None)
    database_slots = CapacityLimiter(pool.size() if hasattr(pool, 'size') else 16)

    async def verified(value):
        try:
            verifier = api_keys if value.startswith('c0k_') and len(value) != 43 and api_keys is not None else grants
            return await to_thread.run_sync(partial(verifier.verify, value, resource=resource), limiter=database_slots)
        except (SQLAlchemyError, RenewalUnavailable):
            raise TransportUnavailable() from None

    class Verifier:
        async def verify_token(self, value):
            mark(None, access_token=value)
            try:
                current = await verified(value)
            except (GrantRejected, TokenRejected, PermissionDenied) as error:
                mark(getattr(error, 'reason', 'credential_rejected'))
                return None
            token = PrivateAccessToken(token=value, client_id=current.client_id,
                subject=str(current.actor.user_id), scopes=sorted(current.scopes),
                expires_at=int(current.expires_at.timestamp()) if current.expires_at else None, resource=resource,
                claims={'iss': issuer_url})
            token._principal = current
            return token

    def principal():
        token = get_access_token()
        if not isinstance(token, PrivateAccessToken) or token._principal is None:
            raise PermissionDenied()
        # Core validates the bound token, expiry and membership again inside
        # each operation transaction. No second provider call is necessary.
        return token._principal

    async def describe(*, include_scope_upgrades=False):
        current = principal()
        # Discovery may show a role-eligible operation requiring fresh consent.
        # Execution and resource discovery always use the token's actual scopes.
        scopes = SCOPES if include_scope_upgrades and getattr(current.actor, 'api_key_binding', None) is None else current.scopes
        try:
            return await to_thread.run_sync(partial(registry.describe, current.actor, scopes=scopes), limiter=database_slots)
        except RenewalUnavailable:
            raise MCPError(-32603, 'service_unavailable') from None

    async def execute(name, arguments):
        current = principal()
        return await to_thread.run_sync(partial(registry.execute, name, current.actor,
            arguments, scopes=current.scopes), limiter=database_slots)

    async def tools(ctx, params):
        return types.ListToolsResult(tools=[types.Tool(name=item['name'], description=item['description'],
            input_schema=item['input_schema'],
            output_schema=item['output_schema'] if item['output_schema'].get('type') == 'object' else None,
            annotations=types.ToolAnnotations.model_validate(annotations_for(item)),
            meta={'securitySchemes':[{'type':'oauth2', 'scopes':item.get('required_scopes', [item['required_scope']])}],
                **({'openai/profile':True} if item['name'] == 'get_profile' else {})})
            for item in await describe(include_scope_upgrades=True)])

    async def call(ctx, params):
        is_api_key = False
        try:
            is_api_key = getattr(principal().actor, 'api_key_binding', None) is not None
            result = await execute(params.name, params.arguments or {})
            encoded = _json(result)
            return types.CallToolResult(content=[types.TextContent(type='text', text=encoded)],
                structured_content=result if isinstance(result, dict) else None)
        except ScopeDenied as error:
            # Core checks persisted membership/role before delegated scopes.
            # A role denial must never suggest that extra consent can admit it.
            challenge = (f'Bearer resource_metadata="{parsed.scheme}://{parsed.netloc}{path}", '
                'error="insufficient_scope", error_description="Additional OAuth scope is required", '
                f'scope="{error.scope}"')
            metadata = {'mcp/www_authenticate':[challenge]} if not is_api_key else {}
            metadata['c0/error'] = {'code':'insufficient_scope', 'status':403}
            return types.CallToolResult(is_error=True,
                content=[types.TextContent(type='text', text='insufficient_scope')], meta=metadata)
        except (GrantRejected, TokenRejected, CredentialRejected):
            message, status = 'invalid_token', 401
        except PermissionDenied:
            message, status = 'permission_denied', 403
        except AutomaticSourceError as error:
            return types.CallToolResult(is_error=True,
                content=[types.TextContent(type='text',text=_json(error.payload))],
                meta={'c0/error':{'code':error.detail,'status':error.status_code,**error.payload}})
        except HTTPException as error:
            if error.status_code==410 and error.detail=='content_superseded':
                return types.CallToolResult(is_error=True,content=[types.TextContent(type='text',text='content_superseded')],
                    meta={'c0/error':{'code':'content_superseded','status':410}})
            code = mcp_object_error(params.name, error.status_code, error.detail)
            if code is not None:
                return types.CallToolResult(is_error=True,
                    content=[types.TextContent(type='text', text=code)],
                    meta={'c0/error':{'code':code, 'status':error.status_code}})
            mapped = (mcp_reference_error(params.name, error.status_code, error.detail)
                or mcp_compilation_error(params.name, error.status_code, error.detail)
                or mcp_project_error(params.name, error.status_code, error.detail)
                or mcp_space_error(params.name, error.status_code, error.detail)
                or mcp_knowledge_error(params.name, error.status_code, error.detail)
                or mcp_context_error(params.name,error.status_code,error.detail))
            message, status = mapped if mapped is not None else ('invalid_operation_request', 422)
        except RenewalUnavailable:
            message, status = 'service_unavailable', 503
        except (OperationRejected, ValueError):
            if params.name in AUTOMATIC_SOURCE_OPERATIONS:
                payload=source_error_payload()
                return types.CallToolResult(is_error=True,
                    content=[types.TextContent(type='text',text=_json(payload))],
                    meta={'c0/error':{'code':payload['detail'],'status':422,**payload}})
            message = ('invalid_reference_request' if params.name in REFERENCE_OPERATIONS else 'invalid_compilation_request' if params.name in COMPILATION_OPERATIONS else 'invalid_space_request' if params.name in SPACE_OPERATIONS else
                ('invalid_project_request' if params.name in PROJECT_OPERATIONS else
                 'invalid_source_request' if params.name in CONTEXT_OPERATIONS else
                 'invalid_knowledge_request' if params.name in KNOWLEDGE_OPERATIONS else 'invalid_operation_request'))
            status = 422
        except (SQLAlchemyError, TransportUnavailable):
            message, status = 'service_unavailable', 503
        except Exception as error:
            logging.getLogger('czero.mcp').error('Operation failed (%s)', type(error).__name__)
            message, status = 'service_unavailable', 503
        metadata = {'c0/error':{'code':message, 'status':status}}
        return types.CallToolResult(is_error=True, content=[types.TextContent(type='text', text=message)], meta=metadata)

    tool_counts = module_tool_counts()

    async def counted_call(ctx, params):
        result = await call(ctx, params)
        if tool_counts is not None:
            tool_counts.record(is_error=result.is_error)
        request = ctx.request
        reference = getattr(getattr(request, 'state', None), 'c0_request_id', None)
        if result.is_error and reference:
            code = (result.meta.get('c0/error') or {}).get('code')
            mark({'invalid_token':'credential_rejected', 'permission_denied':'permission_denied',
                  'insufficient_scope':'insufficient_scope', 'service_unavailable':'dependency_unavailable'
                  }.get(code, 'tool_error'))
            result.meta = {**(result.meta or {}), 'c0/request_id': reference}
            status = (result.meta.get('c0/error') or {}).get('status')
            logging.getLogger('uvicorn.error.czero.requests').info(
                'mcp operation error request %s status=%s', reference,
                status if type(status) is int and 400 <= status <= 599 else 'unknown')
        return result

    async def resources(ctx, params):
        await describe()
        return types.ListResourcesResult(resources=[types.Resource(uri='c0://capabilities',
            name='Current capabilities', mime_type='application/json')])

    async def templates(ctx, params):
        names = {item['name'] for item in await describe()}
        return types.ListResourceTemplatesResult(resource_templates=[types.ResourceTemplate(
            uri_template='c0://' + prefix + path + '/{' + argument + '}', name=description,
            mime_type='application/json') for path, (operation, argument, description) in RESOURCES.items()
            if operation in names for prefix in ('', 'spaces/{space_id}/')])

    async def read(ctx, params):
        uri = str(params.uri)
        try:
            if uri == 'c0://capabilities':
                operations = presented_operations(await describe())
                result = {'operations': operations, 'guidance': agent_guidance(operations)}
                if features is not None:
                    result['features'] = features
            else:
                match = re.fullmatch(r'c0://(wiki/pages|source-versions|entities)/([0-9a-fA-F-]{36})', uri)
                if match is not None:
                    operation, argument, _ = RESOURCES[match[1]]
                    arguments = {argument: match[2]}
                else:
                    match = re.fullmatch(r'c0://spaces/([0-9a-fA-F-]{36})/(wiki/pages|source-versions|entities)/([0-9a-fA-F-]{36})', uri)
                    if match is None:raise OperationRejected()
                    operation, argument, _ = RESOURCES[match[2]]
                    arguments = {argument: match[3], 'space_id': match[1]}
                result = await execute(operation, arguments)
            return types.ReadResourceResult(contents=[types.TextResourceContents(uri=uri,
                mime_type='application/json', text=_json(result))])
        except RenewalUnavailable:
            raise MCPError(-32603, 'service_unavailable') from None
        except (PermissionDenied, GrantRejected, TokenRejected, OperationRejected, HTTPException, ValueError) as error:
            if isinstance(error, HTTPException) and error.status_code == 410 and error.detail == 'content_superseded':
                # MCP resource-not-found, with the authorized reason for this exact version.
                raise MCPError(-32002, 'content_superseded', {'status': 410}) from None
            raise MCPError(-32602, 'invalid_resource_request') from None
        except (SQLAlchemyError, TransportUnavailable):
            raise MCPError(-32603, 'service_unavailable') from None

    server = Server('Czero', version=__version__, instructions=SERVER_INSTRUCTIONS, on_list_tools=tools, on_call_tool=counted_call,
        on_list_resources=resources, on_list_resource_templates=templates, on_read_resource=read)
    server.middleware.append(oauth_tool_metadata)
    child = server.streamable_http_app(stateless_http=True, json_response=True,
        max_request_body_size=1024 * 1024,
        auth=AuthSettings(issuer_url=issuer_url, resource_server_url=resource,
            validate_token_resource=True, required_scopes=[]), token_verifier=Verifier(),
        transport_security=TransportSecuritySettings(allowed_hosts=[parsed.netloc],
            allowed_origins=[parsed.scheme + '://' + parsed.netloc]))
    # Advertise the catalog without making any one scope globally mandatory.
    metadata = create_protected_resource_routes(AnyHttpUrl(resource), [AnyHttpUrl(issuer_url)],
        scopes_supported=sorted(SCOPES), resource_name='Czero')
    path = metadata[0].path
    child.router.routes = [route for route in child.router.routes if route.path != path] + metadata
    child.add_middleware(TransportLimits, pool_size=database_slots.total_tokens)
    return child
