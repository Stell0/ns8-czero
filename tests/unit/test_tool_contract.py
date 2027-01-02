# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from copy import deepcopy
import importlib.util
from pathlib import Path
import re

import pytest

from czero_app.annotations import StructuredResult
from czero_app.retrieval import CompactSearchResult, SearchResult
from czero_app.sources import IngestTextRequest
from czero_app.tool_guidance import annotations_for, description_for

spec = importlib.util.spec_from_file_location('tool_contract', Path(__file__).parents[1] / 'tool_contract.py')
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


def test_documentation_fingerprint_keeps_named_properties_and_literal_values():
    schema = {'type':'object', 'title':'Presentation', 'description':'Help',
        'properties':{'title':{'type':'string', 'description':'Actual field'},
            'description':{'const':{'title':'literal', 'description':'literal data'}},
            'values':{'type':'array', 'items':{'$ref':'#/$defs/Entry'}}},
        '$defs':{'Entry':{'type':'string', 'title':'Entry title',
            'enum':['a','b'], 'default':'a'}},
        'required':['title'], 'additionalProperties':False}
    changed = deepcopy(schema)
    changed['description'] = 'Different help'
    changed['properties']['title']['description'] = 'Different field help'
    changed['$defs']['Entry']['title'] = 'Another label'
    assert contract.schema_hash(schema) == contract.schema_hash(changed)
    result = contract.structural_schema(schema)
    assert set(result['properties']) == {'title','description','values'}
    assert result['properties']['description']['const'] == {'title':'literal','description':'literal data'}
    assert schema['title'] == 'Presentation'  # Never mutate trusted schemas.


@pytest.mark.parametrize('change', ['property', 'literal', 'required', 'default', 'reference', 'extra'])
def test_validation_changes_cannot_hide_behind_documentation(change):
    original = {'type':'object', 'properties':{'title':{'type':'string', 'maxLength':8},
        'description':{'const':{'description':'original'}},
        'value':{'$ref':'#/$defs/Value'}}, '$defs':{'Value':{'type':'integer','default':1}},
        'required':['title'], 'additionalProperties':False}
    changed = deepcopy(original)
    if change == 'property': changed['properties']['title']['maxLength'] = 9
    elif change == 'literal': changed['properties']['description']['const']['description'] = 'other'
    elif change == 'required': changed['required'] = []
    elif change == 'default': changed['$defs']['Value']['default'] = 2
    elif change == 'reference': changed['properties']['value']['$ref'] = '#/$defs/Other'
    elif change == 'extra': changed['additionalProperties'] = True
    assert contract.schema_hash(original) != contract.schema_hash(changed)


@pytest.mark.parametrize('model', [SearchResult, StructuredResult, CompactSearchResult])
@pytest.mark.parametrize('change', ['title', 'description', 'revision_type'])
def test_public_search_passage_contract_preserves_structure(model, change):
    schema = model.model_json_schema()
    compact = model is CompactSearchResult

    def check(value):
        if compact:
            return contract.assert_search_passage_contract(value, compact=True)
        return contract.legacy_search_output(value)

    expected = check(schema)
    edited = deepcopy(schema)
    passage = edited['$defs']['CompactSearchPassage' if compact else 'SearchPassage']
    if change == 'revision_type':
        assert passage['properties']['revision']['type'] == 'integer'
        passage['properties']['revision']['type'] = 'string'
        with pytest.raises(AssertionError, match='SearchPassage schema changed'):
            check(edited)
    else:
        passage[change] = 'Supporting evidence metadata'
        assert check(edited) == expected


@pytest.mark.parametrize('name,destructive,replay,open_world', [
    ('objects_create', False, False, False),
    ('wiki_pages_create', False, True, False),
    ('sources_ingest_text', True, True, False),
    ('automatic_sources_save', True, True, True),
])
def test_create_and_replace_operations_advertise_consequential_updates(name, destructive, replay, open_world):
    assert annotations_for({'name': name, 'read_only': False}) == {
        'readOnlyHint': False, 'destructiveHint': destructive,
        'idempotentHint': replay, 'openWorldHint': open_world,
    }


@pytest.mark.parametrize('name,requirements', [
    ('sources_ingest_text', (r'existing[- ]source|prior (?:version|evidence)',
        r'replac|supersed', r'after extraction|when (?:ready|published)|on publication', r'unpublished replacement')),
    ('automatic_sources_save', (r'replac', r'configur', r'cancel',
        r'discard.*staged', r'queued', r'active|running')),
])
def test_replacement_guidance_explains_the_effects_of_an_update(name, requirements):
    description = description_for(name, '').lower()
    if name == 'sources_ingest_text':
        fields = IngestTextRequest.model_json_schema()['properties']
        assert re.search(r'replacement version.*publication.*supersedes', fields['source_id']['description'])
        assert 'current expected_revision' in fields['source_id']['description']
        assert 'Omit to create a new source' in fields['source_id']['description']
        assert 'staging a replacement' in fields['expected_revision']['description']
        assert fields['source_id']['default'] is fields['expected_revision']['default'] is None
    for requirement in requirements:
        assert re.search(requirement, description), description


def test_unreviewed_tools_keep_conservative_hints_and_fresh_metadata():
    operation = {'name':'future_operation', 'read_only':False}
    assert annotations_for(operation) == {'readOnlyHint':False,
        'destructiveHint':True, 'idempotentHint':False, 'openWorldHint':True}
    first = annotations_for({'name':'get_profile', 'read_only':True})
    first['destructiveHint'] = True
    assert annotations_for({'name':'get_profile', 'read_only':True})['destructiveHint'] is False
    assert operation == {'name':'future_operation','read_only':False}


def test_legacy_space_projection_checks_optional_personal_policy():
    boolean = {'type':'boolean', 'default':False}
    operation = {'name':'spaces_create',
        'input_schema': {'type':'object', 'properties':{'data':{'$ref':'#/$defs/SpaceCreate'}},
            '$defs':{'SpaceCreate':{'type':'object', 'properties':{
                'readable_by_all':deepcopy(boolean)}}}},
        'output_schema': {'type':'object', 'properties':{
            'readable_by_all':deepcopy(boolean), 'personal':deepcopy(boolean)}}}
    projected = contract.legacy_space_audience(operation)
    assert projected['input_schema']['$defs']['SpaceCreate']['properties'] == {}
    assert projected['output_schema']['properties'] == {}
    assert 'personal' in operation['output_schema']['properties']

    for changed in ('missing', 'required', 'default', 'numeric_default', 'type'):
        invalid = deepcopy(operation)
        output = invalid['output_schema']
        if changed == 'missing':
            del output['properties']['personal']
        elif changed == 'required':
            output['required'] = ['personal']
        elif changed == 'default':
            output['properties']['personal']['default'] = True
        elif changed == 'numeric_default':
            output['properties']['personal']['default'] = 0
        else:
            output['properties']['personal']['type'] = 'string'
        with pytest.raises(AssertionError):
            contract.legacy_space_audience(invalid)

    invalid = deepcopy(operation)
    invalid['input_schema']['properties']['readable_by_all'] = deepcopy(boolean)
    with pytest.raises(AssertionError):
        contract.legacy_space_audience(invalid)


def test_legacy_space_list_projection_keeps_fields_on_space_view():
    boolean = {'type':'boolean', 'default':False}
    operation = {'name':'spaces_list',
        'input_schema': {'type':'object', 'properties':{}},
        'output_schema': {'type':'object', 'properties':{'spaces':{'type':'array'}},
            '$defs':{'SpaceView':{'type':'object', 'properties':{
                'readable_by_all':deepcopy(boolean), 'personal':deepcopy(boolean)}}}}}
    projected = contract.legacy_space_audience(operation)
    assert projected['output_schema']['$defs']['SpaceView']['properties'] == {}
    assert set(operation['output_schema']['$defs']['SpaceView']['properties']) == {
        'readable_by_all', 'personal'}

    for changed in ('move_personal', 'duplicate_audience', 'numeric_default', 'wrapper_personal'):
        invalid = deepcopy(operation)
        output = invalid['output_schema']
        view = output['$defs']['SpaceView']['properties']
        if changed == 'move_personal':
            output['properties']['personal'] = view.pop('personal')
        elif changed == 'duplicate_audience':
            del view['personal']
            output['properties']['readable_by_all'] = deepcopy(boolean)
        elif changed == 'numeric_default':
            view['personal']['default'] = 0
        else:
            output['properties']['personal'] = deepcopy(boolean)
        with pytest.raises(AssertionError):
            contract.legacy_space_audience(invalid)
