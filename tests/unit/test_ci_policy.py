# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Development feedback must never masquerade as exact-source acceptance."""
from copy import deepcopy
import json
import os
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess
import sys

import pytest


def policy():
    return runpy.run_path(str(Path(__file__).parents[2] / 'scripts/ci_policy.py'))


@pytest.mark.parametrize('path,area', [
    ('plugins/c0-knowledge/plugin.json', 'broad'),
    ('plugins/c0-knowledge/skills/c0-setup/SKILL.md', 'broad'),
    ('docs/plugin.md', 'docs'),
    ('docs/history/PLAN.md', 'docs'),
    ('README.md', 'docs'), ('PLAN.md', 'docs'), ('AGENTS.md', 'docs'),
    ('docs/ci-policy.md', 'docs'), ('app/static/agents.html', 'ui'),
    ('app/static/reader.js', 'ui'), ('ui/src/views/Status.vue', 'ui'),
    ('app/src/czero_app/sources.py', 'app'),
    ('app/src/czero_app/auth.py', 'broad'),
    ('app/src/czero_app/mcp_transport.py', 'broad'),
    ('packages/czero-core/README.md', 'broad'),
    ('samples/ingestion/README.md', 'broad'),
    ('samples/ingestion/src/c0_ingest/client.py', 'broad'),
    ('.agents/skills/c0-ingest-sources/SKILL.md', 'docs'),
    ('packages/czero-core/src/czero_core/access.py', 'broad'),
    ('packages/czero-core/src/czero_core/migrations/versions/0017.py', 'broad'),
    ('app/uv.lock', 'broad'), ('containers/czero-app/Containerfile', 'broad'),
    ('imageroot/actions/restore-module/40restoreDB', 'broad'),
    ('.github/workflows/test-local.yml', 'broad'),
    ('scripts/ci_policy.py', 'broad'), ('api/openapi.json', 'unknown'),
    ('docs/new-unreviewed.md', 'unknown'), ('new-runtime.txt', 'unknown'),
])
def test_impact_is_not_inferred_from_document_extension(path, area):
    assert policy()['area'](path) == area


def change(path, status='M', old=None, **extra):
    return {'status': status, 'old_path': old or path, 'path': path,
            'old_mode': '100644', 'mode': '100644', **extra}


def test_complete_diff_renames_deletions_and_modes_fail_closed():
    classify = policy()['classify']
    assert classify([change('README.md', 'D', mode='000000')])['kind'] == 'docs'
    assert classify([change('README.md', 'R100', 'app/static/agents.html')])['kind'] == 'runtime'
    assert classify([change('app/static/agents.html', 'R100', 'README.md')])['kind'] == 'runtime'
    assert classify([change('README.md', mode='120000')])['feedback'] == 'broad'
    assert classify([change('README.md'), change('app/uv.lock', 'D', mode='000000')])['feedback'] == 'broad'
    assert classify([])['feedback'] == 'broad'


def test_git_diff_includes_deleted_and_both_renamed_paths(tmp_path):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    git('init', '-q')
    (tmp_path / 'README.md').write_text('retained\n' * 30)
    (tmp_path / 'PLAN.md').write_text('delete this\n')
    git('add', '.')
    git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test', 'commit', '-qm', 'baseline')
    base = git('rev-parse', 'HEAD')
    initial = policy()['git_changes'](policy()['EMPTY_TREE'], base, cwd=tmp_path, pr=False)
    assert {c['path'] for c in initial} == {'README.md', 'PLAN.md'}
    assert all(c['status'] == 'A' for c in initial)
    (tmp_path / 'runtime.html').write_bytes((tmp_path / 'README.md').read_bytes())
    (tmp_path / 'README.md').unlink()
    (tmp_path / 'PLAN.md').unlink()
    git('add', '-A')
    git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test', 'commit', '-qm', 'rename and delete')
    changes = policy()['git_changes'](base, git('rev-parse', 'HEAD'), cwd=tmp_path)
    assert {c['old_path'] for c in changes} == {'README.md', 'PLAN.md'}
    assert next(c for c in changes if c['status'].startswith('R'))['path'] == 'runtime.html'
    assert policy()['classify'](changes)['kind'] == 'runtime'


SHA = 'a' * 40
BASE = 'b' * 40


def evidence(kind='runtime', mode='full'):
    required = policy()['required_jobs'](kind, mode)
    return {'source': SHA, 'base': BASE, 'diff_hash': 'c' * 64, 'kind': kind,
            'policy_version': 2, 'native_required': kind == 'runtime',
            'native_reason': 'risk_or_unknown' if kind == 'runtime' else 'docs_allowlist',
            'mode': mode, 'draft': False, 'run_id': 12, 'run_attempt': 1,
            'jobs': {name: 'success' for name in required},
            'images_verified': mode == 'full', 'native_verified': mode == 'full'}


def test_scoped_success_cannot_authorize_runtime_merge():
    p = policy()
    with pytest.raises(ValueError, match='full_validation_required'):
        p['verify_gate'](evidence(mode='scoped'), SHA, BASE, 'c' * 64)
    p['verify_gate'](evidence(), SHA, BASE, 'c' * 64)
    p['verify_gate'](evidence('docs', 'docs'), SHA, BASE, 'c' * 64)


@pytest.mark.parametrize('state', ['skipped', 'cancelled', 'failure', 'pending', None])
def test_every_required_full_job_must_actually_succeed(state):
    value = evidence()
    value['jobs']['native'] = state
    with pytest.raises(ValueError, match='required_job_not_successful'):
        policy()['verify_gate'](value, SHA, BASE, 'c' * 64)


@pytest.mark.parametrize('field,value', [('source', 'd'*40), ('base', 'd'*40),
    ('diff_hash', 'd'*64), ('draft', True), ('images_verified', False), ('native_verified', False)])
def test_stale_or_incomplete_proof_cannot_authorize_merge(field, value):
    proof = deepcopy(evidence()); proof[field] = value
    with pytest.raises(ValueError):
        policy()['verify_gate'](proof, SHA, BASE, 'c' * 64)


def test_sensitive_drafts_are_fast_ready_and_manual_runs_are_full():
    decide = policy()['validation_mode']
    assert decide('runtime', 'app', 'pull_request', True) == 'fast'
    for event in ('ready_for_review', 'synchronize', 'reopened'):
        assert decide('runtime', 'app', 'pull_request', False) == 'full', event
    assert decide('docs', 'docs', 'push', False) == 'docs'
    assert decide('docs', 'docs', 'workflow_dispatch', False) == 'full'
    assert decide('runtime', 'unknown', 'pull_request', True) == 'fast'


def test_document_label_and_missing_readiness_cannot_bypass_gate():
    for proof in (evidence('docs', 'scoped'), {k:v for k,v in evidence().items() if k != 'draft'}):
        with pytest.raises(ValueError, match='invalid_classification'):
            policy()['verify_gate'](proof, SHA, BASE, 'c'*64)


@pytest.mark.parametrize('damage', ['revision', 'digest', 'siblings', 'missing'])
def test_candidate_identity_verifier_rejects_retagged_or_partial_images(damage):
    verify = runpy.run_path(str(Path(__file__).parents[2]/'scripts/verify-ci-images.py'))['verify_records']
    tag = 'ci-'+SHA+'-12-1'
    refs = ['ghcr.io/example/'+name+':'+tag for name in ('czero', 'czero-app', 'czero-postgres')]
    rows = [{'reference':ref, 'digest':'sha256:'+'c'*64, 'revision':SHA} for ref in refs]
    rows[0]['siblings'] = refs[1:]
    verify(rows, SHA, 'example', tag)
    if damage == 'missing':rows.pop()
    elif damage == 'siblings':rows[0]['siblings'] = [refs[1].rsplit(':',1)[0]+':main', refs[2]]
    else:rows[1][damage] = 'd'*40 if damage == 'revision' else 'sha256:wrong'
    with pytest.raises(ValueError):verify(rows, SHA, 'example', tag)


def test_every_selected_application_test_exists():
    root = Path(__file__).parents[2]
    for paths in policy()['APP_TESTS'].values():
        assert all((root/path).is_file() for path in paths)


@pytest.mark.parametrize('supports_flag', [True, False])
def test_completed_job_log_reader_allows_then_strips_terminal_escapes(monkeypatch, supports_flag):
    audit = runpy.run_path(str(Path(__file__).parents[2]/'scripts/audit-ci-artifacts.py'))
    def output(args, **kwargs):
        if args == ['gh', 'api', '--help']:
            return '--allow-escape-sequences' if supports_flag else 'Legacy API help'
        if supports_flag and '--allow-escape-sequences' not in args:
            raise ValueError('GH refuses terminal escapes without explicit capture permission')
        assert ('--allow-escape-sequences' in args) == supports_flag
        return '\x1b[32mC0 installed candidates: {}\x1b[0m\n'
    monkeypatch.setattr(subprocess, 'check_output', output)
    assert audit['gh']('api', 'repos/example/repo/actions/jobs/1/logs') == 'C0 installed candidates: {}\n'


@pytest.mark.parametrize('later_path,publication_state,reason', [
    ('README.md', 'not_published', None),
    ('README.md', 'wrong_latest', None),
    ('README.md', 'wrong_latest_digest', None),
    ('README.md', 'published', 'main_aliases_advanced'),
    ('README.md', 'interrupted', 'main_aliases_advanced'),
    ('registry', 'not_published', None),
    ('registry', 'published', 'main_aliases_advanced'),
    ('registry_and_runtime', 'not_published', 'main_runtime_advanced'),
    ('app.py', 'published', 'main_runtime_advanced'),
    ('app.py', 'not_published', 'main_runtime_advanced'),
])
def test_main_publication_cannot_replace_a_newer_source(tmp_path, monkeypatch, later_path, publication_state, reason):
    """Exercise the actual publication command with a real ancestor/diff graph."""
    root = Path(__file__).parents[2]
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(root/'scripts'))
    monkeypatch.setenv('GITHUB_REPOSITORY', 'example/ns8-czero')
    monkeypatch.delenv('C0_RELEASE_TAG', raising=False)
    actual_output, actual_run = subprocess.check_output, subprocess.run
    def git(*args):
        return actual_output(['git', *args], text=True).strip()
    git('init', '-q')
    (tmp_path/'app.py').write_text('baseline\n')
    registry_change = later_path in {'registry', 'registry_and_runtime'}
    if registry_change:
        (tmp_path/'README.md').write_text('baseline docs\n')
    git('add', '.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','baseline')
    base = git('rev-parse','HEAD')
    (tmp_path/'app.py').write_text('accepted runtime\n')
    if registry_change:
        manifest = tmp_path/'c0-upstream.json'
        upstream = {'format': 1, 'upstream': 'https://example.org/repo.git', 'revision': base,
                    'files': [{'path': 'README.md', 'mode': '100644', 'sha256': 'a' * 64}]}
        manifest.write_text(json.dumps(upstream))
    git('add', '.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','accepted')
    source = git('rev-parse','HEAD')
    if registry_change:
        upstream['files'].append({'path': '.github/pull_request_template.md',
                                  'mode': None, 'sha256': None})
        manifest.write_text(json.dumps(upstream))
        if later_path == 'registry_and_runtime':
            (tmp_path/'app.py').write_text('later runtime\n')
    else:
        (tmp_path/later_path).write_text('later change\n')
    git('add', '.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','later')
    current = git('rev-parse','HEAD')
    p = policy()
    registry = {}
    revisions = {}
    copies = []
    inspections = []

    def select_candidate(candidate_base, revision, digit):
        selected = p['classify'](p['git_changes'](candidate_base, revision, pr=False))
        proof = {**evidence(), 'source': revision, 'base': candidate_base, 'diff_hash': selected['diff_hash']}
        Path('ci-proof.json').write_text(json.dumps(proof))
        images = []
        for index, name in enumerate(('czero', 'czero-app', 'czero-postgres')):
            digest = f'sha256:{digit * 63}{index}'
            revisions[digest] = revision
            images.append({'reference': f'ghcr.io/example/{name}:ci-owned', 'digest': digest})
        Path('candidate-images.json').write_text(json.dumps({'source': revision, 'images': images}))

    def output(args, **kwargs):
        if args[0]=='gh':return json.dumps({'object':{'sha':current}})
        if args[:2] == ['skopeo', 'list-tags']:
            tags = [alias for alias in ('main', 'latest') if f'{args[-1]}:{alias}' in registry]
            return json.dumps({'Tags': tags})
        if args[:2] == ['skopeo', 'inspect']:
            inspections.append(args[-1])
            digest = registry[args[-1]]
            revision = revisions[digest]
            if publication_state == 'wrong_latest' and args[-1].endswith(':latest'):
                revision = current
            if publication_state == 'wrong_latest_digest' and args[-1].endswith(':latest'):
                digest = 'sha256:' + 'f' * 64
            return json.dumps({'Digest': digest, 'Labels': {'org.opencontainers.image.revision': revision}})
        return actual_output(args, **kwargs)
    interrupt_later = publication_state == 'interrupted'

    def run(args, **kwargs):
        if args[:2] == ['skopeo', 'copy']:
            if interrupt_later and copies:
                raise subprocess.CalledProcessError(1, args)
            copies.append(args)
            registry[args[-1]] = args[-2].split('@')[1]
            return subprocess.CompletedProcess(args, 0)
        if args[0]=='git' and 'fetch' in args:return subprocess.CompletedProcess(args,0)
        return actual_run(args, **kwargs)
    monkeypatch.setattr(subprocess,'check_output',output)
    monkeypatch.setattr(subprocess,'run',run)
    if publication_state in {'published', 'interrupted'}:
        select_candidate(source, current, 'd')
        if interrupt_later:
            with pytest.raises(subprocess.CalledProcessError):
                runpy.run_path(str(root/'scripts/promote-ci-images.py'))
            assert registry == {'docker://ghcr.io/example/czero-app:main': f'sha256:{"d" * 63}1'}
            interrupt_later = False
        else:
            runpy.run_path(str(root/'scripts/promote-ci-images.py'))
        copies.clear()
    previous = registry.copy()
    select_candidate(base, source, 'c')
    if reason is not None:
        with pytest.raises(SystemExit) as skipped:
            runpy.run_path(str(root/'scripts/promote-ci-images.py'))
        assert skipped.value.code == 0
        publication = json.loads(Path('main-publication.json').read_text())
        assert publication['reason'] == reason
        assert publication['canonical_aliases_verified'] is False
        assert not copies
        assert registry == previous
    elif publication_state in {'wrong_latest', 'wrong_latest_digest'}:
        with pytest.raises(SystemExit, match='latest already points to a different image'):
            runpy.run_path(str(root/'scripts/promote-ci-images.py'))
        assert not Path('main-publication.json').exists()
        return
    else:
        runpy.run_path(str(root/'scripts/promote-ci-images.py'))
        assert len(copies) == 6 and inspections == [command[-1] for command in copies]
        assert json.loads(Path('main-publication.json').read_text())['publication_ref_commit'] == current
    if publication_state == 'published' or reason is None:
        digit = 'd' if publication_state == 'published' else 'c'
        assert registry == {
            f'docker://ghcr.io/example/{name}:{alias}': f'sha256:{digit * 63}{index}'
            for index, name in enumerate(('czero', 'czero-app', 'czero-postgres')) for alias in ('main', 'latest')
        }


def test_development_cancellation_covers_mode_changes_without_cancelling_acceptance():
    import re
    workflow = (Path(__file__).parents[2]/'.github/workflows/validate.yml').read_text()
    jobs = dict(re.findall(r'^  ([a-z-]+):\n(.*?)(?=^  [a-z-]+:\n|\Z)', workflow, re.M | re.S))
    assert 'cancel-in-progress: true' in jobs['docs']
    assert "needs.classify.outputs.kind == 'runtime'" in jobs['feedback']
    assert "needs.classify.outputs.mode == 'full'" in jobs['retire-feedback']
    assert 'retire-feedback' in policy()['required_jobs']('runtime', 'full')
    for name in ('feedback', 'retire-feedback', 'local', 'released', 'renovate', 'producer', 'images', 'native', 'artifacts', 'gate'):
        assert 'concurrency:' not in jobs[name], name


def test_canonical_jobs_queue_by_alias_destination():
    import yaml

    workflow = yaml.safe_load((Path(__file__).parents[2]/'.github/workflows/validate.yml').read_text())
    assert 'concurrency' not in workflow
    assert workflow['jobs']['publish-canonical']['concurrency'] == {
        'group': "c0-canonical-${{ github.ref_type == 'tag' && format('version-{0}', github.ref_name) || 'main' }}",
        'queue': 'max',
    }


@pytest.mark.parametrize('damage,expected', [
    ('docs', [9]), ('scoped', [9]), ('full', []), ('missing', []),
    ('different_pr', []), ('different_source', []), ('newer', []),
    ('same_source', []), ('finished', []), ('superseded', []),
])
def test_retirement_requires_old_development_proof_and_preserves_full_runs(tmp_path, monkeypatch, damage, expected):
    import json
    retire = runpy.run_path(str(Path(__file__).parents[2]/'scripts/retire-ci-feedback.py'))['retire']
    selection = {'source': SHA, 'mode': 'full', 'pr_number': 14}
    run = {'id': 9, 'head_sha': BASE, 'status': 'in_progress', 'created_at': '2026-10-18T15:00:00Z'}
    prior = {'source': BASE, 'mode': damage, 'pr_number': 14, 'event': 'pull_request'}
    if damage == 'different_pr': prior.update(mode='scoped', pr_number=99)
    if damage == 'different_source': prior.update(mode='scoped', source='c'*40)
    if damage == 'newer': run['created_at'] = '2026-10-18T17:00:00Z'
    if damage == 'same_source': run['head_sha'] = SHA
    calls = []
    def gh(*args):
        calls.append(args)
        if args[0] == 'run':
            if damage == 'missing': raise subprocess.CalledProcessError(1, 'gh')
            Path(args[args.index('--dir')+1], 'ci-selection.json').write_text(json.dumps(prior))
            return ''
        if '--method' in args:
            assert args[-1].endswith('/9/cancel')
            return ''
        path = args[1]
        if path.endswith('/runs/100'):
            return json.dumps({'created_at': '2026-10-18T16:00:00Z'})
        if path.endswith('/pulls/14'):
            return json.dumps({'head': {'sha': 'c'*40 if damage == 'superseded' else SHA}})
        if 'workflows/validate.yml/runs?' in path:
            return json.dumps({'workflow_runs': [run]})
        assert path.endswith('/runs/9')
        return json.dumps({'status': 'completed' if damage == 'finished' else 'in_progress'})
    monkeypatch.setitem(retire.__globals__, 'gh', gh)
    assert retire(selection, 'example/ns8-czero', '100', 'feature/example') == expected
    assert sum('--method' in call for call in calls) == len(expected)


@pytest.mark.parametrize('mode,ref,gate,classify_result,cancelled,expected', [
    ('full', 'refs/heads/main', 'success', 'success', False, True),
    ('full', 'refs/tags/0.44.0', 'success', 'success', False, True),
    ('full', 'refs/tags/core-v0.29.0', 'success', 'success', False, False),
    ('full', 'refs/pull/18/merge', 'success', 'success', False, False),
    ('full', 'refs/heads/feature', 'success', 'success', False, False),
    ('docs', 'refs/heads/main', 'success', 'success', False, False),
    ('scoped', 'refs/heads/main', 'success', 'success', False, False),
    ('fast', 'refs/heads/main', 'success', 'success', False, False),
    ('full', 'refs/heads/main', 'failure', 'success', False, False),
    ('full', 'refs/heads/main', 'skipped', 'success', False, False),
    ('full', 'refs/heads/main', 'cancelled', 'success', False, False),
    ('full', 'refs/heads/main', 'success', 'failure', False, False),
    ('full', 'refs/heads/main', 'success', 'success', True, False),
])
def test_actual_publication_condition_handles_skipped_ancestors_and_failed_gates(mode, ref, gate, classify_result, cancelled, expected):
    import re
    workflow = (Path(__file__).parents[2]/'.github/workflows/validate.yml').read_text()
    publisher = workflow.split('  publish-canonical:\n', 1)[1]
    condition = re.search(r'^    if: (.+)$', publisher, re.M).group(1)
    # GitHub injects success() unless a status function is explicit; a skipped
    # docs/feedback ancestor makes that implicit dependency-chain check false.
    # See actions/runner#2205. Evaluate the real job expression, not a copy.
    explicit = re.search(r'\b(?:always|cancelled|success|failure)\(', condition)
    expression = condition
    for key, value in {'needs.classify.outputs.mode': mode, 'github.ref': ref,
            'needs.gate.result': gate, 'needs.classify.result': classify_result}.items():
        expression = expression.replace(key, repr(value))
    expression = expression.replace('always()', 'True').replace('cancelled()', repr(cancelled))
    expression = expression.replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
    result = bool(eval(expression, {'__builtins__': {}, 'startsWith': lambda value, prefix: value.startswith(prefix)})) if explicit else False
    assert result is expected


def test_broad_feedback_rejects_a_syntax_error_in_the_second_shell_file(tmp_path, monkeypatch):
    # bash -n accepts positional arguments but parses only the first script.
    # Exercise actual bash against an independent invalid later input.
    import json
    import sys
    root=Path(__file__).parents[2]
    for name in ('build-images.sh','imageroot/actions/configure-module/80start_services',
                 'imageroot/actions/create-module/40scheduler',
                 'imageroot/update-module.d/60scheduler','imageroot/update-module.d/80restart'):
        path=tmp_path/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('true\n')
    (tmp_path/'imageroot/actions/configure-module/80start_services').write_text('if then\n')
    for name in policy()['FAST_TESTS']:
        path=tmp_path/name
        if name.endswith('.py'):path.parent.mkdir(parents=True,exist_ok=True);path.write_text('pass\n')
        else:path.mkdir(parents=True,exist_ok=True)
    selection=tmp_path/'selection.json';selection.write_text(json.dumps({'feedback':'broad','node':False,'vue':False,'pytest':policy()['FAST_TESTS']}))
    actual_run=subprocess.run
    def run(args, **kwargs):
        if args[0]=='bash':return actual_run(args, **kwargs)
        return subprocess.CompletedProcess(args,0)
    monkeypatch.chdir(tmp_path);monkeypatch.syspath_prepend(str(root/'scripts'))
    monkeypatch.setattr(sys,'argv',['run-ci-feedback.py',str(selection)])
    monkeypatch.setattr(subprocess,'run',run)
    with pytest.raises(subprocess.CalledProcessError):
        runpy.run_path(str(root/'scripts/run-ci-feedback.py'),run_name='__main__')


@pytest.mark.parametrize('path', [
    'app/frontend/src/style.css', 'ui/src/assets/theme.scss',
    'tests/ui/test_navigation.cjs', 'tests/e2e/test_nebula_theme.py',
])
def test_presentation_changes_can_merge_after_fast_checks(path):
    p = policy()
    selection = p['classify']([change(path)])
    assert selection['native_required'] is False
    assert selection['native_reason'] == 'ui_allowlist'
    assert p['validation_mode']('runtime', selection['feedback'], 'pull_request', False,
                               native_required=False) == 'fast'
    proof = evidence(mode='fast')
    proof.update(native_required=False, native_reason='ui_allowlist')
    p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=False)
    with pytest.raises(ValueError, match='full_validation_required'):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=False, require_full=True)


@pytest.mark.parametrize('path', [
    'imageroot/actions/configure-module/80start_services', 'ui/src/views/Settings.vue',
    'containers/czero-app/Containerfile', 'build-images.sh', 'app/uv.lock',
    'ui/package.json', 'ui/yarn.lock', 'app/frontend/public/vendor/new-font.woff2',
    'app/frontend/package-lock.json', 'app/frontend/vite.config.ts',
    'app/frontend/src/views/WikiView.vue', 'app/frontend/src/App.vue',
    'packages/czero-core/src/czero_core/migrations/versions/0024.py',
    'app/src/czero_app/auth.py', 'app/static/auth.js', 'app/static/consent.html',
    'app/static/connect.js', 'app/static/workspace-access.js', 'app/static/admin.html',
    'app/static/reader.js', '.github/workflows/validate.yml', 'scripts/ci-gate.py',
    'unknown/new.css', 'ui/src/assets/../settings.css',
])
def test_sensitive_or_uncertain_change_cannot_hide_in_a_ui_diff(path):
    p = policy()
    selection = p['classify']([change('app/frontend/src/style.css'), change(path)])
    assert selection['native_required'] is True
    for draft in (False, True):
        assert p['validation_mode']('runtime', selection['feedback'], 'pull_request', draft,
                                   native_required=selection['native_required']) == ('fast' if draft else 'full')
    proof = evidence(mode='fast')
    proof.update(native_required=False, native_reason='ui_allowlist')
    with pytest.raises(ValueError, match='native_classification_changed'):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=True)


@pytest.mark.parametrize('record', [
    change('app/frontend/src/style.css', 'A', old_mode='000000'),
    change('app/frontend/src/style.css', 'D', mode='000000'),
    change('app/static/wiki.html', 'R100', old='app/static/consent.html'),
    change('app/static/wiki.html', 'R100', old='app/static/search.html'),
    change('app/frontend/src/style.css', mode='100755'),
    change('app/frontend/src/style.css', mode='120000'),
])
def test_presentation_addition_deletion_rename_and_mode_require_native(record):
    assert policy()['classify']([record])['native_required'] is True


def test_frozen_full_and_documentation_proofs_remain_verifiable():
    p = policy()
    for kind, mode in [('runtime', 'full'), ('docs', 'docs')]:
        proof = evidence(kind, mode)
        for key in ('policy_version', 'native_required', 'native_reason'):
            proof.pop(key)
        proof['jobs'].pop('feedback', None)
        p['verify_gate'](proof, SHA, BASE, 'c'*64, require_full=mode == 'full')
    proof = evidence(mode='fast')
    proof.pop('policy_version')
    proof.update(native_required=False, native_reason='ui_allowlist')
    with pytest.raises(ValueError, match='full_validation_required'):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=False)


@pytest.mark.parametrize('damage', ['missing_fast', 'failed_fast', 'unbound_risk', 'missing_version',
                                  'wrong_reason', 'fake_native', 'draft', 'new_version'])
def test_fast_proof_cannot_bypass_its_boundaries(damage):
    p = policy()
    proof = evidence(mode='fast')
    proof.update(native_required=False, native_reason='ui_allowlist')
    expected = False
    if damage == 'missing_fast':proof['jobs'].pop('feedback')
    elif damage == 'failed_fast':proof['jobs']['feedback'] = 'failure'
    elif damage == 'unbound_risk':expected = None
    elif damage == 'missing_version':proof.pop('policy_version')
    elif damage == 'wrong_reason':proof['native_reason'] = 'docs_allowlist'
    elif damage == 'fake_native':proof['native_verified'] = True
    elif damage == 'draft':proof['draft'] = True
    else:proof['policy_version'] = 99
    with pytest.raises(ValueError):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=expected)


def test_native_required_full_proof_also_requires_its_fast_job():
    proof = evidence()
    proof['jobs'].pop('feedback')
    with pytest.raises(ValueError, match='required_job_not_successful'):
        policy()['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=True)


def test_fast_runner_remains_bounded_for_broad_changes(tmp_path, monkeypatch):
    import json, sys
    root = Path(__file__).parents[2]
    for name in policy()['FAST_TESTS']:
        path=tmp_path/name
        if name.endswith('.py'):path.parent.mkdir(parents=True,exist_ok=True);path.write_text('pass\n')
        else:path.mkdir(parents=True,exist_ok=True)
    selection = tmp_path/'selection.json'
    selection.write_text(json.dumps({'feedback':'broad','node':False,'vue':False,'pytest':policy()['FAST_TESTS']}))
    calls = []
    monkeypatch.chdir(tmp_path);monkeypatch.syspath_prepend(str(root/'scripts'))
    monkeypatch.setattr(sys, 'argv', ['run-ci-feedback.py', str(selection)])
    monkeypatch.setattr(subprocess, 'run', lambda args, **kwargs: calls.append(args))
    runpy.run_path(str(root/'scripts/run-ci-feedback.py'), run_name='__main__')
    assert 'tests/unit' in calls[0] and 'packages/czero-core/tests' in calls[0]
    assert 'app/tests/test_app.py' in calls[0]
    assert 'tests/integration' not in calls[0] and 'tests/packaging' not in calls[0]
    assert any(args[:2] == ['node', '--test'] for args in calls)
    assert sum(args[:2] == ['bash', '-n'] for args in calls) == 5


@pytest.mark.parametrize('path,event,ref,expected', [
    ('app/frontend/src/style.css','pull_request','refs/pull/14/merge','fast'),
    ('app/static/consent.html','pull_request','refs/pull/14/merge','full'),
    ('README.md','pull_request','refs/pull/14/merge','docs'),
    ('app/frontend/src/style.css','workflow_dispatch','refs/heads/ui','full'),
    ('README.md','push','refs/tags/0.58.0','full'),
    ('README.md','push','refs/heads/main','docs'),
    ('app/frontend/src/style.css','push','refs/heads/main','full'),
])
def test_event_selection_binds_risk_and_forces_manual_and_release_native(tmp_path, monkeypatch, path,event,ref,expected):
    import json, sys
    root=Path(__file__).parents[2]
    monkeypatch.chdir(tmp_path);monkeypatch.syspath_prepend(str(root/'scripts'))
    def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
    git('init','-q');target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text('baseline\n');git('add','.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','baseline')
    base=git('rev-parse','HEAD');target.write_text('candidate\n');git('add','.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','candidate')
    source=git('rev-parse','HEAD')
    payload={'before':base,'ref':ref}
    pr={'head':{'sha':source},'base':{'sha':base},'number':14,'draft':False}
    if event=='pull_request':payload['pull_request']=pr
    if event=='workflow_dispatch':payload['inputs']={'pr_number':'14'}
    event_file=tmp_path/'event.json';event_file.write_text(json.dumps(payload))
    for key,value in {'GITHUB_EVENT_NAME':event,'GITHUB_EVENT_PATH':str(event_file),
            'GITHUB_SHA':source,'GITHUB_OUTPUT':str(tmp_path/'output'),'GITHUB_REPOSITORY':'Stell0/ns8-czero',
            'GITHUB_REF':ref}.items():monkeypatch.setenv(key,value)
    original=subprocess.check_output
    def output(args,**kwargs):
        if args[0]=='gh':return json.dumps(pr)
        return original(args,**kwargs)
    monkeypatch.setattr(subprocess,'check_output',output)
    runpy.run_path(str(root/'scripts/select-ci.py'))
    selection=json.loads((tmp_path/'ci-selection.json').read_text())
    assert selection['source']==source and selection['base']==base
    assert selection['policy_version']==2 and selection['mode']==expected
    assert selection['testing_release'] is (ref=='refs/heads/main' and path=='app/frontend/src/style.css')
    assert selection['native_required']==(path=='app/static/consent.html')
    # Exercise the actual gate on this real diff, not just a synthetic proof.
    if expected!='full':
        monkeypatch.setenv('GITHUB_RUN_ID','12');monkeypatch.setenv('GITHUB_RUN_ATTEMPT','1')
        monkeypatch.setenv('CI_NEEDS',json.dumps({name:{'result':'success'} for name in policy()['required_jobs'](selection['kind'],expected)}))
        runpy.run_path(str(root/'scripts/ci-gate.py'))
        proof=json.loads((tmp_path/'ci-proof.json').read_text())
        assert proof['native_verified'] is False and proof['images_verified'] is False
        policy()['verify_gate'](proof,source,base,selection['diff_hash'],native_required=False)
        with pytest.raises(ValueError,match='full_validation_required'):
            policy()['verify_gate'](proof,source,base,selection['diff_hash'],native_required=False,require_full=True)
        # A changed native declaration must fail before producing another proof.
        (tmp_path/'ci-proof.json').unlink()
        selection['native_required']=True
        (tmp_path/'ci-selection.json').write_text(json.dumps(selection))
        with pytest.raises(AssertionError):runpy.run_path(str(root/'scripts/ci-gate.py'))
        assert not (tmp_path/'ci-proof.json').exists()


@pytest.mark.parametrize('repo,event,ref,paths,expected', [
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['README.md'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main',
     ['.github/workflows/validate.yml', 'tests/unit/test_ci_policy.py'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['scripts/publish-testing-release.py'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['docs/api-keys.md'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['app/frontend/tests/client.test.ts'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['scripts/audit-ci-artifacts.py'], False),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['scripts/select-core-source.py'], True),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['README.md', 'app/frontend/src/style.css'], True),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['packages/czero-core/README.md'], True),
    ('Stell0/ns8-czero', 'push', 'refs/heads/main', ['plugins/c0-knowledge/memory-skill.md'], True),
    ('example/ns8-czero', 'push', 'refs/heads/main', ['app/pyproject.toml'], False),
    ('Stell0/ns8-czero', 'workflow_dispatch', 'refs/heads/main', ['app/pyproject.toml'], False),
    ('Stell0/ns8-czero', 'push', 'refs/tags/0.1.0-testing.2', ['app/pyproject.toml'], False),
])
def test_main_testing_release_eligibility(repo, event, ref, paths, expected):
    decide = policy()['testing_release_on_push']
    assert decide(repo, event, ref, {'paths': paths, 'kind': 'runtime'}) is expected


@pytest.mark.parametrize('event,payload,mode', [
    ('push', {'before': '0' * 40}, 'full'),
    ('push', {}, None),
    ('push', {'before': 'invalid'}, None),
    ('push', {'before': None}, None),
    ('workflow_dispatch', {}, 'full'),
])
def test_selector_handles_push_provenance_and_manual_dispatch(tmp_path, event, payload, mode):
    root = Path(__file__).parents[2]
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    git('init', '-q')
    git('config', 'user.name', 'Fixture')
    git('config', 'user.email', 'fixture@example.test')
    git('config', 'commit.gpgsign', 'false')
    (tmp_path/'runtime.py').write_text('print(1)\n')
    git('add', 'runtime.py')
    git('commit', '-qm', 'runtime')
    parent = git('rev-parse', 'HEAD')
    (tmp_path/'README.md').write_text('Documentation\n')
    git('add', 'README.md')
    git('commit', '-qm', 'documentation')
    event_file = tmp_path/'event.json'
    event_file.write_text(json.dumps(payload))
    output = tmp_path/'output'
    result = subprocess.run([sys.executable, str(root/'scripts/select-ci.py')], cwd=tmp_path,
        env=dict(os.environ, GITHUB_EVENT_NAME=event, GITHUB_EVENT_PATH=str(event_file),
                 GITHUB_SHA=git('rev-parse', 'HEAD'), GITHUB_REPOSITORY='example/czero',
                 GITHUB_REF='refs/heads/main', GITHUB_OUTPUT=str(output)),
        capture_output=True, text=True)
    if mode is None:
        assert result.returncode != 0 and 'Invalid push before SHA' in result.stderr
        assert not output.exists() and not (tmp_path/'ci-selection.json').exists()
        return
    assert result.returncode == 0, result.stderr
    selection = json.loads((tmp_path/'ci-selection.json').read_text())
    assert selection['mode'] == mode
    if event == 'push':
        assert selection['base'] == policy()['EMPTY_TREE']
        assert selection['kind'] == 'runtime'
        assert selection['paths'] == ['README.md', 'runtime.py']
    else:
        assert selection['base'] == parent
        assert selection['kind'] == 'docs'
        assert selection['paths'] == ['README.md']


@pytest.mark.parametrize('old,new', [
    ('app/frontend/src/style.css', 'README.md'),
    ('README.md', 'app/frontend/src/style.css'),
    ('ui/src/assets/theme.scss', 'tests/ui/theme.cjs'),
    ('tests/ui/theme.cjs', 'ui/src/assets/theme.scss'),
    ('ui/src/assets/theme.scss', 'app/frontend/src/style.css'),
])
def test_presentation_renames_require_native_from_committed_diff(tmp_path, old, new):
    root = Path(__file__).parents[2]
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    git('init', '-q')
    git('config', 'user.name', 'Fixture')
    git('config', 'user.email', 'fixture@example.test')
    git('config', 'commit.gpgsign', 'false')
    (tmp_path/old).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path/old).write_text('body { color: black; }\n')
    git('add', old)
    git('commit', '-qm', 'baseline')
    base = git('rev-parse', 'HEAD')
    (tmp_path/new).parent.mkdir(parents=True, exist_ok=True)
    git('mv', old, new)
    git('commit', '-qm', 'rename')
    output = tmp_path/'selection.json'
    subprocess.run([sys.executable, str(root/'scripts/ci_policy.py'), '--event', 'pull_request',
                    '--base', base, '--head', git('rev-parse', 'HEAD'), '--output', str(output)],
                   cwd=tmp_path, check=True, capture_output=True, text=True)
    selection = json.loads(output.read_text())
    assert selection['changes'] == [change(new, 'R100', old)]
    assert selection['native_required'] and selection['mode'] == 'full'


@pytest.mark.parametrize('tool,vector_present,packages_current,expected', [
    (None, True, True, 0),
    ('gcc', True, True, 1),
    ('make', True, True, 1),
    ('gosu', True, True, 1),
    (None, False, True, 1),
    (None, True, False, 1),
])
def test_database_image_workflow_checks_runtime_inventory(tmp_path, tool, vector_present,
                                                         packages_current, expected):
    import yaml

    root = Path(__file__).parents[2]
    workflow = yaml.safe_load((root/'.github/workflows/publish-images.yml').read_text())
    steps = workflow['jobs']['publish-images']['steps']
    step = next(s for s in steps if s.get('name') == 'Validate database runtime contents')
    args = shlex.split(step['run'])
    assert args[-2] == '-ec'
    (tmp_path/'cut').symlink_to(shutil.which('cut'))

    def executable(name, body):
        stub = tmp_path/name
        stub.write_text('#!/bin/sh\n' + body + '\n')
        stub.chmod(0o700)

    executable('id', 'printf "1000\\n"')
    executable('dpkg-query', 'printf "%s\\t77\\n" "$2"')
    executable('dpkg', 'exit 0' if packages_current else 'exit 1')
    if tool:
        executable(tool, 'exit 0')
    filesystem = f"""
test() {{
    case "$*" in
        "-f /usr/lib/postgresql/17/lib/vector.so") return {0 if vector_present else 1} ;;
        "! -e /usr/lib/postgresql/17/lib/pgxs") return 0 ;;
        *) command test "$@" ;;
    esac
}}
"""
    result = subprocess.run(['/bin/sh', '-ec', filesystem + args[-1]],
                            env={'PATH': str(tmp_path)}, capture_output=True, text=True)
    assert result.returncode == expected, result.stdout + result.stderr
    if tool:
        assert tool in result.stderr


@pytest.mark.parametrize('path,body,required', [
    ('app/frontend/src/style.css', ':root { color: var(--ink); }', False),
    ('app/frontend/src/style.css', '@import url("https://example.org/theme.css");', True),
    ('app/frontend/src/style.css', '[hidden] { display: block; }', True),
    ('app/frontend/src/views/WikiView.vue', '<template><h1>Knowledge</h1></template>', True),
    ('app/static/wiki.html', '<script src="./auth.js"></script>', True),
    ('app/static/wiki.html', '++<script src="./auth.js"></script>', True),
    ('app/static/wiki.html', '<link href="https://example.org/theme.css" rel="stylesheet">', True),
    ('app/static/wiki.html', '<base href="https://example.org/">', True),
    ('app/static/wiki.html', '<a href="javascript:login()">Connect</a>', True),
    ('app/static/wiki.html', '<form action="./api/v1/auth"><input name="scope"></form>', True),
    ('app/static/wiki.html', '<a onclick="login()">Connect</a>', True),
    ('app/static/wiki.html', '<main data-page="admin">Account</main>', True),
])
def test_ui_content_review_cannot_hide_dependencies_or_executable_wiring(tmp_path,path,body,required):
    def git(*args):return subprocess.check_output(['git','-C',str(tmp_path),*args],text=True).strip()
    git('init','-q');target=tmp_path/path;target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text('baseline\n');git('add','.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','baseline')
    base=git('rev-parse','HEAD');target.write_text(body);git('add','.')
    git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-qm','candidate')
    selected=policy()['classify_source'](base,git('rev-parse','HEAD'),cwd=tmp_path)
    assert selected['native_required'] is required
    expected_reason = 'risk_or_unknown' if path != 'app/frontend/src/style.css' else 'ui_behavior_or_dependency' if required else 'ui_allowlist'
    assert selected['native_reason']==expected_reason
    # The content audit does not rewrite identities of already-frozen proofs.
    assert selected['diff_hash']==policy()['classify'](policy()['git_changes'](base,git('rev-parse','HEAD'),cwd=tmp_path))['diff_hash']


def test_fast_workflow_starts_no_database_or_browser_and_full_retains_them():
    import yaml
    workflow=yaml.safe_load((Path(__file__).parents[2]/'.github/workflows/test-local.yml').read_text())
    job=workflow['jobs']['checks']
    assert job['services']['postgres']['image'].startswith("${{ !inputs.feedback && '")
    assert job['services']['postgres']['image'].endswith(" || '' }}")
    assert job['env']['CZERO_TEST_DATABASE_URL'].endswith(" || '' }}")
    browser_steps=[step for step in job['steps'] if step.get('name') in {
        'Install pinned disposable browser','Full document browser acceptance'}]
    assert len(browser_steps)==2
    assert all(step['if']=='${{ !inputs.feedback }}' for step in browser_steps)
    assert policy()['FAST_TESTS']==['app/tests/test_app.py','app/tests/test_compiled_website.py','packages/czero-core/tests','tests/unit']


def test_native_ci_runs_rocky_browser_suite_without_screenshot_publishing(tmp_path, monkeypatch):
    import os
    import yaml

    root = Path(__file__).parents[2]
    workflow = yaml.load((root / '.github/workflows/test-module.yml').read_text(), Loader=yaml.BaseLoader)
    validation = yaml.safe_load((root / '.github/workflows/validate.yml').read_text())['jobs']['native']
    assert validation['with']['disable_screenshot_publishing'] is True
    assert 'pull-requests' not in validation['permissions'] and 'pull-requests' not in workflow['permissions']
    assert workflow['jobs']['debian']['with']['run_ui_tests'] == 'false'
    assert 'disable_screenshot_publishing' not in workflow['on']['workflow_dispatch']['inputs']
    assert workflow['on']['workflow_call']['inputs']['disable_screenshot_publishing']['default'] == 'false'
    rocky = workflow['jobs']['rocky']
    wrapper = root / 'tests/run-native-browser.sh'
    assert rocky['with']['script'] == "${{ inputs.disable_screenshot_publishing && 'tests/run-native-browser.sh' || '' }}"
    assert rocky['with']['run_ui_tests'] == '${{ !inputs.disable_screenshot_publishing }}'
    runner_ref = rocky['uses'].rsplit('@', 1)[1]
    assert rocky['with']['ci_actions_ref'] == runner_ref
    assert runner_ref in wrapper.read_text()
    curl = tmp_path / 'curl'
    curl.write_text("""#!/bin/sh
test "$1" = --output || exit 1
cat > "$2" <<'EOF'
test "$RUN_UI_TESTS" = true || exit 2
printf '%s\\n' "$@"
exit 23
EOF
""")
    curl.chmod(0o755)
    monkeypatch.setenv('PATH', f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv('RUN_UI_TESTS', 'false')

    args = ['disposable.invalid', 'ghcr.io/example/czero:ci', *rocky['with']['args'].split()]
    result = subprocess.run(['bash', str(wrapper), *args], cwd=root, capture_output=True, text=True)
    assert result.returncode == 23
    assert result.stdout.splitlines() == args


def test_fast_runner_rejects_slow_or_incomplete_selection(tmp_path,monkeypatch):
    import json,sys
    root=Path(__file__).parents[2]
    selection=tmp_path/'selection.json'
    selection.write_text(json.dumps({'pytest':['tests/integration'],'vue':False}))
    monkeypatch.syspath_prepend(str(root/'scripts'))
    monkeypatch.setattr(sys,'argv',['run-ci-feedback.py',str(selection)])
    calls=[];monkeypatch.setattr(subprocess,'run',lambda *args,**kwargs:calls.append(args))
    with pytest.raises(SystemExit,match='Invalid or missing fast'):
        runpy.run_path(str(root/'scripts/run-ci-feedback.py'),run_name='__main__')
    assert not calls


def test_full_documentation_dispatch_still_runs_required_fast_job():
    workflow=(Path(__file__).parents[2]/'.github/workflows/validate.yml').read_text()
    feedback=workflow.split('  feedback:\n',1)[1].split('  retire-feedback:\n',1)[0]
    assert "needs.classify.outputs.mode == 'full'" in feedback
    assert 'feedback' in policy()['required_jobs']('docs','full')
    policy()['verify_gate'](evidence('docs','full'),SHA,BASE,'c'*64,require_full=True,native_required=False)


def test_draft_feedback_never_becomes_sensitive_merge_proof():
    p = policy()
    for feedback in ('app', 'broad', 'unknown'):
        assert p['validation_mode']('runtime', feedback, 'pull_request', True) == 'fast'
        assert p['validation_mode']('runtime', feedback, 'pull_request', False) == 'full'
        for event in ('push', 'workflow_dispatch'):
            assert p['validation_mode']('runtime', feedback, event, True) == 'full'
    proof = evidence(mode='fast')
    proof['draft'] = True
    with pytest.raises(ValueError, match='ready_for_review_required'):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=True)
    proof['draft'] = False  # Becoming ready cannot promote the old fast result.
    with pytest.raises(ValueError, match='full_validation_required'):
        p['verify_gate'](proof, SHA, BASE, 'c'*64, native_required=True)


@pytest.mark.parametrize('damage', [None, 'runtime_path', 'metadata', 'remove',
    'entry_change', 'duplicate_path', 'duplicate_key', 'malformed', 'missing_baseline',
    'existing_baseline_path', 'registry_mode', 'mixed_runtime'])
def test_registry_document_exemption_uses_committed_content(tmp_path, damage):
    import json
    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()
    def commit():
        git('add', '.')
        git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.test', 'commit', '-qm', 'fixture')
        return git('rev-parse', 'HEAD')
    git('init', '-q')
    (tmp_path/'README.md').write_text('fixture\n')
    (tmp_path/'docs').mkdir()
    (tmp_path/'docs/ci-policy.md').write_text('existing policy\n')
    baseline = commit()
    value = {'format':1, 'upstream':'https://example.org/repo.git', 'revision':baseline,
             'files':[{'path':'README.md','mode':'100644','sha256':'a'*64}]}
    registry = tmp_path/'c0-upstream.json'
    registry.write_text(json.dumps(value))
    base = commit()
    added = {'path':'.github/pull_request_template.md','mode':None,'sha256':None}
    value['files'].append(added)
    if damage == 'runtime_path': added['path']='containers/czero-app/Containerfile'
    elif damage == 'metadata': value['upstream']='https://example.org/other.git'
    elif damage == 'remove': value['files'].pop(0)
    elif damage == 'entry_change': value['files'][0]['sha256']='b'*64
    elif damage == 'duplicate_path': value['files'].append(added.copy())
    elif damage == 'missing_baseline': value['revision']='f'*40
    elif damage == 'existing_baseline_path':
        # The original registry omitted this existing document; null is invalid.
        added['path']='docs/ci-policy.md'
    raw=json.dumps(value)
    if damage == 'duplicate_key': raw=raw.replace('"format": 1','"format": 1, "format": 1')
    elif damage == 'malformed': raw='{'
    registry.write_text(raw)
    if damage == 'registry_mode': registry.chmod(0o755)
    if damage == 'mixed_runtime': (tmp_path/'runtime.py').write_text('print(1)\n')
    head=commit()
    result=policy()['classify_source'](base, head, cwd=tmp_path)
    assert (result['kind']=='docs') == (damage is None)
    assert result['native_required'] == (damage is not None)
    # Exercise the real docs entry point; a forged declaration cannot bypass it.
    selection = {**result, 'kind':'docs', 'base':base, 'source':head, 'event':'pull_request'}
    selected = tmp_path/'selection.json'
    selected.write_text(json.dumps(selection))
    checked = subprocess.run(['python3', str(Path(__file__).parents[2]/'scripts/check-docs.py'),
                              str(selected)], cwd=tmp_path, capture_output=True, text=True)
    assert (checked.returncode == 0) == (damage is None), checked.stdout + checked.stderr


def test_developer_instructions_are_docs_but_packaged_skills_are_runtime():
    p=policy()
    for name in ('c0-project-workflows','c0-benchmark-agentic-retrieval',
                 'c0-generate-retrieval-questions','c0-maintain-semantic-layer','c0-test-assistant-setup'):
        assert p['classify']([change('.agents/skills/'+name+'/SKILL.md')])['kind']=='docs'
    assert p['classify']([change('.github/pull_request_template.md','A',old_mode='000000')])['kind']=='docs'
    assert p['classify']([change('plugins/c0-knowledge/skills/c0-research/SKILL.md')])['native_required']
