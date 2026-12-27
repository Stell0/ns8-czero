# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json

import pytest
from czero_core.object_schema import bounded_json, schema_validator, validate_record, tags

SCHEMA={'type':'object','properties':{'name':{'type':'string','maxLength':64}},'required':['name']}


def test_schema_normalization_and_unknown_field_validation():
    v=schema_validator(SCHEMA)
    assert v.schema['additionalProperties'] is False
    assert validate_record(v.schema,{'name':'safe <script>'})=={'name':'safe <script>'}
    assert 'additionalProperties' not in SCHEMA
    for value in ({},{'name':42},{'name':'x','extra':True}):
        with pytest.raises(ValueError,match='record_invalid'): validate_record(SCHEMA,value)


@pytest.mark.parametrize('schema',[
    {'type':'object','$ref':'https://untrusted.invalid/schema'},
    {'type':'object','$defs':{'loop':{'$ref':'#/$defs/loop'}}},
    {'type':'object','properties':{'x':{'type':'string','pattern':'(a+)+$'}}},
    {'type':'object','allOf':[{'type':'object'}]},
    {'type':'object','additionalProperties':True},
    {'type':['object','null']},
    {'type':'object','properties':{'x':{'type':'array','items':{'type':'string'},'maxItems':101}}},
    {'type':'object','properties':{'x':{'type':'string','maxLength':8193}}},
    {'type':'object','required':'name'},
    {'type':'object','$schema':'http://json-schema.org/draft-07/schema#'},
])
def test_unsafe_or_invalid_schemas_are_rejected(schema):
    with pytest.raises(ValueError): schema_validator(schema)


@pytest.mark.parametrize('value',[{'x':float('nan')},{'x':object()}, {1:'bad'}, {'x':'a'*65536}])
def test_invalid_json_never_reaches_postgresql(value):
    with pytest.raises(ValueError): bounded_json(value)


@pytest.mark.parametrize('character', ['\0', '\ud800', '\udfff'], ids=['nul', 'high-surrogate', 'low-surrogate'])
def test_invalid_json_characters_are_rejected_in_keys_and_values(character):
    for data in ({character: 'example'}, {'nested': [{'name': character}]}):
        with pytest.raises(ValueError, match='^invalid_json_value$'):
            bounded_json(data)


@pytest.mark.parametrize('hidden', ['\0', {'\0': 'value'}], ids=['value', 'nested-key'])
def test_actual_nul_cannot_disappear_when_equivalent_unicode_keys_merge(hidden):
    pair, scalar = '\ud83d\ude00', '\U0001f600'
    assert bounded_json({pair: 'first', scalar: 'second'}) == {scalar: 'second'}
    data = {pair: hidden, scalar: 'second'}
    with pytest.raises(ValueError, match='^invalid_json_value$'):
        bounded_json(data)
    with pytest.raises(ValueError, match='^json_too_large$'):
        bounded_json(data, maximum=1)


@pytest.mark.parametrize('spelling', [r'\u0000', r'\\u0000'])
def test_bounded_json_preserves_printable_nul_escape_in_keys_and_values(spelling):
    data = {spelling: [{'example': 'café ' + spelling}]}
    maximum = len(json.dumps(data, sort_keys=True, separators=(',', ':')).encode('utf-8'))
    assert bounded_json(data, maximum=maximum) == data
    with pytest.raises(ValueError, match='^json_too_large$'):
        bounded_json(data, maximum=maximum - 1)


def test_validate_record_preserves_printable_nul_escape():
    data = {'name': r'The JSON NUL escape is \u0000.'}
    assert validate_record(SCHEMA, data) == data


def test_depth_and_node_limits():
    deep={}; child=deep
    for _ in range(17): child['x']={}; child=child['x']
    with pytest.raises(ValueError): bounded_json(deep)
    with pytest.raises(ValueError): bounded_json({'x':[0]*4096})
    assert tags(['inventory','priority','inventory'])==['inventory','priority']
    with pytest.raises(ValueError): tags(['two words'])


def test_validation_errors_do_not_echo_record_values():
    with pytest.raises(ValueError) as e: validate_record(SCHEMA,{'name':'private-value'*10})
    assert str(e.value)=='record_invalid:name:maxLength'
