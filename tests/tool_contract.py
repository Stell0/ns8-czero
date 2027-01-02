# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent structural fingerprints; documentation is not validation.

Property names and literal data are never confused with schema annotations.
"""
from copy import deepcopy
import hashlib
import json

MAP_SCHEMAS = frozenset({'properties', 'patternProperties', '$defs',
    'definitions', 'dependentSchemas'})
ONE_SCHEMA = frozenset({'items', 'additionalProperties', 'unevaluatedProperties',
    'additionalItems', 'unevaluatedItems', 'contains', 'propertyNames',
    'not', 'if', 'then', 'else', 'contentSchema'})
MANY_SCHEMAS = frozenset({'allOf', 'anyOf', 'oneOf', 'prefixItems'})


SEARCH_PASSAGE_PROPERTIES = {
    'id': {'type': 'string', 'format': 'uuid'},
    'kind': {'type': 'string', 'enum': ['chunk', 'wiki_revision']},
    'resource_id': {'type': 'string', 'format': 'uuid'},
    'revision': {'type': 'integer'},
    'title': {'type': 'string'},
    'content_hash': {'type': 'string'},
    'excerpt': {'type': 'string'},
    'start_offset': {'type': 'integer'},
    'end_offset': {'type': 'integer'},
    'citation': {'anyOf': [{'$ref': '#/$defs/CitationView'}, {'type': 'null'}]},
    'wiki': {'anyOf': [{'$ref': '#/$defs/WikiCitation'}, {'type': 'null'}]},
}


def structural_schema(schema):
    if not isinstance(schema, dict):
        return deepcopy(schema)
    result = {}
    for key, value in schema.items():
        if key in {'title', 'description'}:
            continue
        if key in MAP_SCHEMAS:
            result[key] = {name: structural_schema(child) for name, child in value.items()}
        elif key in MANY_SCHEMAS or (key == 'items' and isinstance(value, list)):
            result[key] = [structural_schema(child) for child in value]
        elif key in ONE_SCHEMA:
            result[key] = structural_schema(value)
        else:
            # enum, const, default and unknown extension values are literal.
            result[key] = deepcopy(value)
    return result


def schema_hash(schema):
    value = json.dumps(structural_schema(schema), sort_keys=True,
        separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(value.encode()).hexdigest()


def assert_search_passage_contract(schema, *, compact=False):
    """Freeze the supporting passage independently of the primary hit schema."""
    name = 'CompactSearchPassage' if compact else 'SearchPassage'
    properties = SEARCH_PASSAGE_PROPERTIES.copy()
    required = list(properties)
    if compact:
        required.remove('excerpt')
        properties['excerpt'] = {'anyOf': [{'type': 'string'}, {'type': 'null'}], 'default': None}
    expected = {'type': 'object', 'required': required, 'properties': properties}
    if structural_schema(schema['$defs'][name]) != expected:
        raise AssertionError(f'{name} schema changed')


def legacy_search_output(schema):
    """Validate additive search fields before comparing historical schemas."""
    assert_search_passage_contract(schema)
    projected = deepcopy(schema)
    assert 'lexical_strategy' not in projected.get('required', [])
    assert 'lexical_ranker_version' not in projected.get('required', [])
    version = projected['properties'].pop('lexical_ranker_version')
    assert structural_schema(version) == {'anyOf':[{'type':'string'},{'type':'null'}], 'default':None}
    field = projected['properties'].pop('lexical_strategy')
    assert structural_schema(field) == {'anyOf':[
        {'enum':['websearch','relaxed','bm25'],'type':'string'},{'type':'null'}], 'default':None}
    definitions=projected.get('$defs',{})
    for name in ('SearchHit','StructuredHit'):
        if name not in definitions:continue
        hit=definitions[name]
        assert 'supporting_passages' not in hit.get('required',[])
        support=hit['properties'].pop('supporting_passages')
        assert structural_schema(support)=={'type':'array','maxItems':1,'items':{'$ref':'#/$defs/SearchPassage'}}
    definitions.pop('SearchPassage')
    return projected


def legacy_search_input(schema):
    """Check the deliberate raw bound while retaining all other frozen rules."""
    projected=deepcopy(schema)
    definitions=projected.get('$defs',{})
    for candidate in (projected,definitions.get('SearchOptions',{}),definitions.get('StructuredSearch',{})):
        query=candidate.get('properties',{}).get('query')
        if query is not None:
            assert query['type']=='string' and query['minLength']==1 and query['maxLength']==8192
            query['maxLength']=512
    return projected


def legacy_index_status_output(schema):
    """Check additive optional coverage counts before frozen-schema comparison."""
    projected = deepcopy(schema)
    for name in ('source_indexed', 'wiki_indexed','source_expected','wiki_expected'):
        assert name not in projected.get('required', [])
        field = projected['properties'].pop(name)
        assert structural_schema(field) == {'anyOf':[
            {'type':'integer'}, {'type':'null'}], 'default':None}
    for name,shape in [('input_format',{'enum':['legacy','context-v1'],'type':'string'}),('complete',{'type':'boolean'})]:
        assert name not in projected.get('required',[])
        field=projected['properties'].pop(name)
        assert structural_schema(field)=={'anyOf':[shape,{'type':'null'}],'default':None}
    return projected


def operation_contract(operation):
    return {**{key: operation[key] for key in
        ('name', 'minimum_role', 'required_scope', 'read_only')},
        'input_sha256': schema_hash(operation['input_schema']),
        'output_sha256': schema_hash(operation['output_schema'])}


def route_contract(schema):
    return sorted([{'path': path, 'method': method,
        'operation': definition['x-c0-operation']['name']}
        for path, methods in schema['paths'].items()
        for method, definition in methods.items()
        if isinstance(definition, dict) and 'x-c0-operation' in definition],
        key=lambda value: (value['path'], value['method']))


def legacy_space_audience(operation):
    """Check additive space visibility fields before comparing older frozen schemas."""
    projected = deepcopy(operation)
    name = operation['name']
    assert name in ('spaces_list', 'spaces_get', 'spaces_create')

    def shapes(schema):
        return [schema, *schema.get('$defs', {}).values()]

    def remove_optional_boolean(shape, field_name):
        assert field_name not in shape.get('required', [])
        assert field_name in shape.get('properties', {})
        field = shape['properties'].pop(field_name)
        assert field.get('default') is False
        assert structural_schema(field) == {'type': 'boolean', 'default': False}

    input_schema = projected['input_schema']
    assert all('personal' not in shape.get('properties', {}) for shape in shapes(input_schema))
    if name == 'spaces_create':
        create_shape = input_schema['$defs']['SpaceCreate']
        assert all('readable_by_all' not in shape.get('properties', {})
            for shape in shapes(input_schema) if shape is not create_shape)
        remove_optional_boolean(create_shape, 'readable_by_all')
    else:
        assert all('readable_by_all' not in shape.get('properties', {})
            for shape in shapes(input_schema))

    output_schema = projected['output_schema']
    output_shape = output_schema['$defs']['SpaceView'] if name == 'spaces_list' else output_schema
    assert all(not {'readable_by_all', 'personal'} & shape.get('properties', {}).keys()
        for shape in shapes(output_schema) if shape is not output_shape)
    remove_optional_boolean(output_shape, 'readable_by_all')
    remove_optional_boolean(output_shape, 'personal')
    return projected


def legacy_table_input(schema, operation):
    """Check additive browse parameters before retaining the frozen contract."""
    projected = deepcopy(schema)
    additions = ({'populated_only': {'type': 'boolean', 'default': False},
        'space_id': {'anyOf': [{'type': 'string', 'format': 'uuid'}, {'type': 'null'}], 'default': None}}
        if operation == 'object_types_list' else
        {'sort': {'anyOf': [{'type': 'string'}, {'type': 'null'}], 'default': None},
         'direction': {'enum': ['asc', 'desc'], 'type': 'string', 'default': 'asc'}})
    for key, expected in additions.items():
        assert key not in projected.get('required', [])
        assert structural_schema(projected['properties'].pop(key)) == expected
    return projected


def legacy_space_context(operation):
    """Validate additive space selectors separately from the original output."""
    result = deepcopy(operation)
    out = result['output_schema']
    if result['name'] == 'spaces_get':
        value = out['properties'].pop('automation')
        assert structural_schema(value) == {'anyOf':[
            {'type':'object','additionalProperties':{'type':'boolean'}},{'type':'null'}], 'default':None}
        assert 'automation' not in out['required']
    elif result['name'].startswith('wiki_pages_'):
        if result['name']=='wiki_pages_list':
            assert out['properties']['pages']['items']['$ref']=='#/$defs/ScopedSummary'
            out['properties']['pages']['items']['$ref']='#/$defs/PageSummary'
            out['$defs']['PageSummary']=out['$defs'].pop('ScopedSummary')
            out=out['$defs']['PageSummary']
        assert structural_schema(out['properties'].pop('space_id')) == {'type':'string','format':'uuid'}
        out['required'].remove('space_id')
    return result
