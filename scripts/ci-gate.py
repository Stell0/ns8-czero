#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Create acceptance proof from this run's actual jobs, never from old statuses."""
import json
import os
from pathlib import Path
import subprocess

from ci_policy import POLICY_VERSION, classify_source, testing_release_on_push, validation_mode, verify_gate


selection = json.loads(Path('ci-selection.json').read_text())
assert selection['event'] == os.environ['GITHUB_EVENT_NAME'], 'Validation event changed'
source, base = selection['source'], selection['base']
assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip() == source
actual = classify_source(base, source, pr=selection.get('pr_number') is not None)
assert actual['diff_hash'] == selection['diff_hash'] and actual['kind'] == selection['kind']
assert selection['policy_version'] == POLICY_VERSION
if any(selection[key] != actual[key] for key in ('native_required', 'native_reason', 'pytest', 'node', 'vue', 'feedback')):
    raise AssertionError
expected_mode = validation_mode(actual['kind'], actual['feedback'], selection['event'], selection['draft'],
                                native_required=actual['native_required'])
ref = os.environ.get('GITHUB_REF', '')
release = testing_release_on_push(os.environ.get('GITHUB_REPOSITORY', ''), selection['event'], ref, actual)
assert selection['testing_release'] is release, 'Testing release eligibility changed'
if release or (selection['event'] == 'push' and ref.startswith('refs/tags/')):
    expected_mode = 'full'
assert selection['mode'] == expected_mode, 'Validation mode differs from current policy'
draft = selection['draft']
if selection.get('pr_number') is not None:
    pr = json.loads(subprocess.check_output(['gh', 'api', 'repos/'+os.environ['GITHUB_REPOSITORY']+
        '/pulls/'+str(selection['pr_number'])], text=True))
    assert pr['head']['sha'] == source and pr['base']['sha'] == base, 'PR changed during validation'
    subprocess.run(['git', 'merge-base', '--is-ancestor', base, source], check=True)
    draft = pr['draft']
jobs = {key: value['result'] for key, value in json.loads(os.environ['CI_NEEDS']).items()}
images = native = False
if selection['mode'] == 'full':
    image_proof = json.loads(Path('candidate-images.json').read_text())
    native_proof = json.loads(Path('native-acceptance.json').read_text())
    images = image_proof['source'] == source and len(image_proof['images']) == 3
    native = native_proof['source'] == source and native_proof['accepted'] is True
proof = {**selection, 'draft': draft, 'jobs': jobs,
         'run_id': int(os.environ['GITHUB_RUN_ID']), 'run_attempt': int(os.environ['GITHUB_RUN_ATTEMPT']),
         'images_verified': images, 'native_verified': native}
Path('ci-proof.json').write_text(json.dumps(proof, indent=2)+'\n')
verify_gate(proof, source, base, actual['diff_hash'], native_required=actual['native_required'])
print('C0 merge acceptance verified for '+source+' ('+selection['mode']+')')
