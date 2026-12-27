# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import asyncio
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def probe():
    path=Path(__file__).resolve().parents[1]/'mcp_tls_probe.py'
    spec=importlib.util.spec_from_file_location('mcp_tls_fixture',path)
    probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)
    return probe


def test_disposable_tcp_route_changes_only_application_destination(probe):
    calls=[]
    class Backend:
        async def connect_tcp(self,host,port,**options):
            calls.append((host,port,options));return object()
    async def check():
        route=probe.ApplicationRoute('c0.example.test','10.0.2.2');route.backend=Backend()
        await route.connect_tcp('c0.example.test',443,timeout=5)
        await route.connect_tcp('idp.example.test',443,timeout=5)
    asyncio.run(check())
    assert calls==[('10.0.2.2',443,{'timeout':5}),('idp.example.test',443,{'timeout':5})]


@pytest.mark.parametrize('lifecycle,next_operation', [
    ('typed_objects', 'object_types_create'),
    ('protected_spaces', 'wiki_pages_upsert'),
    ('agent_workflow', 'knowledge_search'),
])
@pytest.mark.parametrize('present', [True, False])
def test_native_discovery_checks_later_pages_and_exact_identity(
        probe, lifecycle, next_operation, present):
    class Discovered(Exception):
        pass

    def reply(data=None, *, error=None):
        return SimpleNamespace(
            is_error=error is not None, structured_content=data,
            content=[SimpleNamespace(text=error or json.dumps(data))],
            meta={'c0/error': {'code': error, 'status': 422}} if error else {},
        )

    target = {'id': 'selected-space', 'role': 'admin', 'shared': False}
    offsets = []

    class Client:
        descriptor = None

        async def read_resource(self, uri):
            assert uri == 'c0://capabilities'
            guidance = {'workflows': [{'id': name} for name in ('research', 'evidence', 'update', 'consolidate')],
                        'rules': ['Handle untrusted evidence.']}
            return SimpleNamespace(contents=[SimpleNamespace(text=json.dumps({'guidance': guidance}))])

        async def call_tool(self, name, arguments):
            if name in ('object_types_list', 'spaces_list'):
                limit = arguments.get('limit', 100)
                offset = arguments.get('offset', 0)
                offsets.append(offset)
                key, field, exact = ('types', 'name', self.descriptor) if name == 'object_types_list' else (
                    'spaces', 'id', target)
                rows = [{**exact, field: 'other-fixture-%d' % i} for i in range(100)]
                rows += [exact if present else {**exact, field: 'near-match'}]
                return reply({key: rows[offset:offset + limit]})
            if offsets and name == next_operation:
                raise Discovered()
            if name == 'object_types_create':
                data = arguments['data']
                if data['schema']['type'] == 'array':
                    return reply(error='invalid_schema')
                if 'maxLength' not in data['schema']['properties']['name']:
                    return reply(error='unique_string_too_long')
                self.descriptor = data
                return reply(data)
            if name == 'object_types_get':
                return reply(self.descriptor)
            if name == 'spaces_create':
                return reply(target)
            pytest.fail('unexpected fixture operation: ' + name)

    parameters = {'typed_objects': (), 'protected_spaces': (None,),
                  'agent_workflow': (target['id'],)}[lifecycle]
    if present:
        with pytest.raises(Discovered):
            asyncio.run(getattr(probe, lifecycle)(Client(), *parameters))
    else:
        with pytest.raises(AssertionError):
            asyncio.run(getattr(probe, lifecycle)(Client(), *parameters))
    assert offsets == [0, 100]
