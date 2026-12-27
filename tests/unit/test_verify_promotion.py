# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Promotion requires the actual merge gate and native suites."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess

import pytest


@pytest.fixture
def acceptance_runs():
    return {}


@pytest.fixture
def acceptance_errors():
    return {}


@pytest.fixture
def promotion(monkeypatch, acceptance_runs, acceptance_errors):
    scripts = Path(__file__).parents[2] / 'scripts'
    monkeypatch.syspath_prepend(str(scripts))
    verify = runpy.run_path(str(scripts / 'verify-promotion.py'))['accepted_source']
    policy = verify.__globals__
    source, base = 'a' * 40, 'b' * 40
    proof = {'source': source, 'base': base, 'diff_hash': 'c' * 64,
             'kind': 'runtime', 'mode': 'full', 'draft': False,
             'policy_version': 2, 'native_required': True,
             'native_reason': 'risk_or_unknown', 'run_id': 12,
             'images_verified': True, 'native_verified': True,
             'jobs': {name: 'success' for name in policy['required_jobs']('runtime', 'full')}}
    jobs = [{'name': name, 'status': 'completed', 'conclusion': 'success'}
            for name in proof['jobs'] if name != 'native']
    jobs.extend({'name': name, 'status': 'completed', 'conclusion': result}
                for name, result in [
                    ('native / debian / update debian13', 'success'),
                    ('native / rocky / install rocky9', 'success'),
                    ('native / debian / screenshots', 'skipped'),
                    ('native / rocky / screenshots', 'success'),
                    ('C0 merge gate', 'success')])
    response_overrides = {}
    acceptance_runs[12] = proof

    def gh(*args):
        if args[:2] in acceptance_errors:
            raise acceptance_errors[args[:2]]
        if args[:2] == ('run', 'list'):
            return json.dumps([{'headSha': source, 'status': 'completed',
                                'conclusion': 'success', 'databaseId': run_id}
                               for run_id in acceptance_runs])
        if args[:2] == ('run', 'download'):
            candidate = acceptance_runs[args[2]]
            if isinstance(candidate, subprocess.CalledProcessError):
                raise candidate
            proof_path = Path(args[-1]) / 'ci-proof.json'
            if candidate == 'directory':
                proof_path.mkdir()
            elif isinstance(candidate, bytes):
                proof_path.write_bytes(candidate)
            elif candidate is not None:
                proof_path.write_text(json.dumps(candidate))
            return ''
        assert args[0] == 'api'
        if args[1] == 'repos/example/czero/pulls/7':
            return json.dumps({'head': {'sha': source}, 'base': {'sha': base},
                               'draft': False, 'state': 'open'})
        assert '/actions/runs/12/jobs?' in args[1]
        return json.dumps({'jobs': jobs, 'total_count': len(jobs), **response_overrides})

    monkeypatch.setitem(policy, 'gh', gh)
    monkeypatch.setitem(policy, 'classify_source', lambda *a, **kw: deepcopy(proof))
    monkeypatch.setattr(policy['subprocess'], 'check_output', lambda *a, **kw: 'false\n')
    monkeypatch.setattr(policy['subprocess'], 'run', lambda *a, **kw: None)
    def select(*, pr_number=None):
        return verify('example/czero', source, pr_number=pr_number, require_full=True)

    return select, jobs, proof, response_overrides


def test_skipped_screenshot_publishing_does_not_reject_successful_suites(promotion):
    verify, _, proof, _ = promotion
    result = verify()
    assert result == proof


@pytest.mark.parametrize('suite', ['native / debian / update debian13', 'native / rocky / install rocky9'])
@pytest.mark.parametrize('defect', ['missing', 'failure', 'skipped', 'in_progress', 'duplicate'])
def test_both_exact_native_suites_are_required(promotion, suite, defect):
    verify, jobs, _, _ = promotion
    jobs[:] = [j for j in jobs if not j['name'].endswith(' / screenshots')]
    job = next(j for j in jobs if j['name'] == suite)
    if defect == 'missing':
        jobs.remove(job)
    elif defect == 'duplicate':
        jobs.append(deepcopy(job))
    elif defect == 'in_progress':
        job.update(status='in_progress', conclusion=None)
    else:
        job['conclusion'] = defect
    with pytest.raises(ValueError, match='actual_required_jobs_missing'):
        verify()


def test_other_required_jobs_still_reject_skips(promotion):
    verify, jobs, _, _ = promotion
    next(j for j in jobs if j['name'] == 'local')['conclusion'] = 'skipped'
    with pytest.raises(ValueError, match='actual_required_jobs_missing'):
        verify()


@pytest.mark.parametrize('defect', ['missing', 'failure', 'skipped', 'cancelled', 'incomplete',
                                    'duplicate', 'conflicting_duplicate'])
def test_actual_merge_gate_requires_one_completed_success(promotion, defect):
    verify, jobs, _, _ = promotion
    gate = next(j for j in jobs if j['name'] == 'C0 merge gate')
    if defect == 'missing':
        jobs.remove(gate)
    elif defect == 'incomplete':
        gate['status'] = 'in_progress'
    elif defect == 'duplicate':
        jobs.append(gate.copy())
    elif defect == 'conflicting_duplicate':
        jobs.insert(0, {**gate, 'conclusion': 'failure'})
    else:
        gate['conclusion'] = defect
    with pytest.raises(ValueError, match='actual_required_jobs_missing'):
        verify()


@pytest.mark.parametrize('reported_count', [100, 101, '100', True, None])
def test_actual_merge_gate_requires_complete_job_inventory(promotion, reported_count):
    verify, jobs, proof, response = promotion
    jobs.extend({'name': f'optional {i}', 'status': 'completed', 'conclusion': 'success'}
                for i in range(100 - len(jobs)))
    response['total_count'] = reported_count
    if reported_count == 100:
        result = verify()
        assert result == proof
    else:
        with pytest.raises(ValueError, match='actual_required_jobs_missing'):
            verify()


def test_unavailable_first_proof_allows_another_exact_full_run(promotion, acceptance_runs):
    verify, _, proof, _ = promotion
    acceptance_runs[11] = subprocess.CalledProcessError(1, ['gh', 'run', 'download'])
    acceptance_runs[12] = acceptance_runs.pop(12)
    result = verify()
    assert result == proof


@pytest.mark.parametrize('bad_proof', ['directory', b'{"run_id":' + b'1' * 5000 + b'}'],
                         ids=['directory', 'oversized-integer'])
def test_invalid_proof_file_allows_another_exact_full_run(promotion, acceptance_runs, bad_proof):
    verify, _, proof, _ = promotion
    acceptance_runs[11] = bad_proof
    acceptance_runs[12] = acceptance_runs.pop(12)
    result = verify()
    assert result == proof


@pytest.mark.parametrize('bad_first', [True, False])
@pytest.mark.parametrize('stale', [
    {'base': 'd' * 40},
    {'diff_hash': 'e' * 64},
    {'kind': 'docs'},
    {'native_reason': 'docs_allowlist'},
])
def test_verify_uses_only_proofs_for_the_current_pr(promotion, acceptance_runs, stale, bad_first):
    verify, _, proof, _ = promotion
    acceptance_runs[11] = {**proof, **stale, 'run_id': 11}
    if bad_first:
        acceptance_runs[12] = acceptance_runs.pop(12)
    result = verify(pr_number=7)
    assert result == proof


def test_verify_reports_each_rejected_candidate_without_weakening_full_requirement(
        promotion, acceptance_runs):
    verify, _, proof, _ = promotion
    acceptance_runs.clear()
    acceptance_runs.update({
        10: subprocess.CalledProcessError(1, ['gh', 'run', 'download']),
        11: None,
        12: {**proof, 'mode': 'fast'},
        13: {**proof, 'source': 'f' * 40, 'run_id': 13},
    })
    with pytest.raises(ValueError, match='successful_current_acceptance_not_found') as error:
        verify()
    message = str(error.value)
    for run_id, reason in [(10, 'proof_download_failed'), (11, 'invalid_acceptance_proof'),
                           (12, 'full_validation_required'), (13, 'stale_validation_source')]:
        assert f'run {run_id}: {reason}' in message


@pytest.mark.parametrize('command', [
    ('run', 'list'),
    ('api', 'repos/example/czero/actions/runs/12/jobs?filter=latest&per_page=100'),
])
def test_service_errors_propagate_during_promotion(promotion, acceptance_errors, command):
    verify, _, _, _ = promotion
    expected = subprocess.CalledProcessError(1, ['gh', *command])
    acceptance_errors[command] = expected
    with pytest.raises(subprocess.CalledProcessError) as error:
        verify()
    assert error.value is expected
