# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Discovery and download contracts over synthetic in-process HTTP."""
import asyncio
from dataclasses import replace
import hashlib
import json
import os
import re
from uuid import uuid4

import httpx2
from httpx import ASGITransport, AsyncClient
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
import pytest

from test_agent_downloads import unpack
from test_auth_http import application, ORIGIN
from test_knowledge_http import knowledge_http
from test_mcp_http import transport, RESOURCE
from test_onboarding_http import headers, signin

pytestmark = pytest.mark.skipif(not os.getenv('CZERO_TEST_DATABASE_URL'), reason='isolated PostgreSQL required')


@pytest.mark.parametrize('mode', ['auto', 'legacy'])
def test_create_or_replace_discovery_hints(transport, mode):
    async def check():
        app, child, _, _, pair, _, owner_token, _ = transport
        # The pairs are destructiveHint and idempotentHint, respectively.
        expected = {
            'automatic_sources_save': (True, True),
            'sources_ingest_text': (True, True),
            'objects_create': (False, False),
            'wiki_pages_create': (False, True),
        }
        paths = {
            'automatic_sources_save': '/api/v1/automatic-sources',
            'sources_ingest_text': '/api/v1/sources/ingest-text',
            'objects_create': '/api/v1/objects',
            'wiki_pages_create': '/api/v1/wiki/pages',
        }
        wire = {}

        async def capture(response):
            await response.aread()
            if response.content and 'application/json' in response.headers.get('content-type', ''):
                tools = response.json().get('result', {}).get('tools', [])
                wire.update((tool['name'], tool['annotations']) for tool in tools)

        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner_token}) as http:
            discovery = await http.get('/agents/capabilities.json')
            assert discovery.status_code == 200 and discovery.json()['authenticated']
            rest = {item['name']: item['annotations'] for item in discovery.json()['operations']}
            openapi = await http.get('/openapi.json')
            assert openapi.status_code == 200
            routes = openapi.json()['paths']

        openapi_hints = {}
        for name, path in paths.items():
            operation = routes[path]['post']['x-c0-operation']
            assert operation['name'] == name
            openapi_hints[name] = operation['annotations']

        async with child.router.lifespan_context(child):
            async with httpx2.AsyncClient(
                    transport=httpx2.ASGITransport(app=app), base_url=ORIGIN,
                    headers={'Authorization': 'Bearer ' + pair.access_token},
                    event_hooks={'response': [capture]}) as http:
                async with Client(streamable_http_client(RESOURCE, http_client=http), mode=mode) as client:
                    sdk = {
                        tool.name: tool.annotations.model_dump(by_alias=True, exclude_none=True)
                        for tool in (await client.list_tools()).tools if tool.name in expected
                    }
                    resource = await client.read_resource('c0://capabilities')
                    mcp_discovery = {
                        item['name']: item['annotations']
                        for item in json.loads(resource.contents[0].text)['operations']
                    }

        surfaces = {
            'SDK': sdk, 'wire': wire, 'HTTP capabilities': rest,
            'MCP capabilities': mcp_discovery, 'OpenAPI': openapi_hints,
        }
        observed = {
            surface: {
                name: (hints[name]['destructiveHint'], hints[name]['idempotentHint'])
                for name in expected
            }
            for surface, hints in surfaces.items()
        }
        assert observed == dict.fromkeys(surfaces, expected)

    asyncio.run(check())


@pytest.mark.parametrize('host', [
    pytest.param('docs-eu.example.test', id='ordinary'),
    pytest.param('docs--eu.example.test', id='double-hyphen'),
    pytest.param('xn--bcher-kva.example.test', id='ascii-idn'),
    pytest.param('a' * 28 + '--bc.example.test', id='double-hyphen-at-truncation'),
    pytest.param('a' * 30 + '--b.example.test', id='truncated-trailing-hyphens'),
])
def test_signed_in_plugin_preserves_hostname_binding(application, monkeypatch, host):
    async def check():
        app = application[0]
        origin = f'https://{host}'
        mcp_url = origin + '/mcp'
        oidc = app.state.auth.oidc
        monkeypatch.setattr(oidc, 'config', replace(oidc.config, public_origin=origin))
        registered_app = 'asdk_app_discovery_fixture'

        async with AsyncClient(transport=ASGITransport(app=app), base_url=origin) as http:
            profile = await signin(http)
            response = await http.post('/agents/plugin.zip', json={'chatgpt_app_id': registered_app},
                                       headers={**headers(profile), 'Origin': origin})

        payload = unpack(response, '.zip')
        name = json.loads(payload['plugin.json'])['name']
        assert len(name) <= 64 and re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*', name)
        assert name.endswith('-' + hashlib.sha256(host.encode()).hexdigest()[:8])
        assert response.headers['content-disposition'] == f'attachment; filename="{name}.zip"'
        assert json.loads(payload['.app.json']) == {'apps': {'c0': {'id': registered_app, 'required': True}}}
        assert f'Canonical MCP URL: `{mcp_url}`'.encode() in payload['references/instance.md']

    asyncio.run(check())


def test_public_connection_skill_url_serves_the_advertised_archive(application):
    async def check():
        async with AsyncClient(transport=ASGITransport(app=application[0]), base_url=ORIGIN) as http:
            connection = await http.get('/agents/connection.json')
            assert connection.status_code == 200
            metadata = connection.json()
            assert metadata['available'] and metadata['mcp_url'] == ORIGIN + '/mcp'
            skill_url = connection.url.join(metadata['skill_url'])
            assert (skill_url.scheme, skill_url.netloc) == (connection.url.scheme, connection.url.netloc)
            response = await http.get(skill_url)

        payload = unpack(response, '.skill')
        assert b'name: c0-memory-' in payload['SKILL.md']
        assert metadata['mcp_url'].encode() in payload['agents/openai.yaml']

    asyncio.run(check())


@pytest.mark.parametrize('origin', [
    pytest.param('https://localhost', id='localhost'),
    pytest.param('https://c0.example.test:8443', id='nonstandard-port'),
])
def test_public_connection_omits_skill_link_for_ineligible_origin(application, monkeypatch, origin):
    async def check():
        app = application[0]
        oidc = app.state.auth.oidc
        monkeypatch.setattr(oidc, 'config', replace(oidc.config, public_origin=origin))
        async with AsyncClient(transport=ASGITransport(app=app), base_url=origin) as http:
            connection = await http.get('/agents/connection.json')
            capabilities = await http.get('/agents/capabilities.json')

        assert connection.status_code == capabilities.status_code == 200
        assert connection.headers['cache-control'] == 'no-store'
        metadata = connection.json()
        discovery = capabilities.json()
        assert metadata['available'] is True and discovery['interfaces']['mcp'] is True
        assert metadata['mcp_url'] == discovery['mcp_url'] == origin + '/mcp'
        assert metadata['skill_url'] is None

    asyncio.run(check())


def test_ingest_discovery_documents_expired_replay(knowledge_http):
    async def check():
        app, owner, *_ = knowledge_http
        path = '/api/v1/sources/ingest-text'
        original = {'idempotency_key': uuid4().hex, 'title': 'HTTP Wiki evidence ' + uuid4().hex,
                    'body': 'First fixture observation', 'metadata': {'origin': 'fixture A'}}
        async with AsyncClient(transport=ASGITransport(app=app), base_url=ORIGIN,
                               headers={'Authorization': 'Bearer ' + owner}) as http:
            created = await http.post(path, json=original)
            assert created.status_code == 202
            receipt = created.json()
            replay = await http.post(path, json=original)
            assert replay.status_code == 202 and replay.json() == receipt
            changed = {**original, 'idempotency_key': uuid4().hex,
                       'source_id': receipt['source_id'], 'expected_revision': 1,
                       'body': 'Replacement fixture observation', 'metadata': {'origin': 'fixture B'}}
            staged = await http.post(path, json=changed)
            assert staged.status_code == 202
            assert staged.json()['source_id'] == receipt['source_id']
            assert staged.json()['number'] == receipt['number'] + 1
            expired = await http.post(path, json=original)
            assert expired.status_code == 410 and expired.json() == {'detail': 'content_superseded'}
            replay = await http.post(path, json=changed)
            assert replay.status_code == 202 and replay.json() == staged.json()

            capabilities = await http.get('/agents/capabilities.json')
            openapi = await http.get('/openapi.json')

        assert capabilities.status_code == openapi.status_code == 200
        discovery = capabilities.json()
        assert discovery['authenticated'] is True
        schema = next(item['input_schema'] for item in discovery['operations']
                      if item['name'] == 'sources_ingest_text')
        data_ref = schema['properties']['data']['$ref'].rsplit('/', 1)[1]
        replay_doc = schema['$defs'][data_ref]['properties']['idempotency_key']['description']
        spec = openapi.json()
        body = spec['paths'][path]['post']['requestBody']['content']['application/json']['schema']
        body_ref = body['$ref'].rsplit('/', 1)[1]
        rest_doc = spec['components']['schemas'][body_ref]['properties']['idempotency_key']['description']
        assert replay_doc == rest_doc
        assert expired.json()['detail'] in replay_doc

    asyncio.run(check())
