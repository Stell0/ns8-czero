# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the workflow's audit entry point with offline native evidence."""
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import xml.etree.ElementTree as ET

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'a' * 40
IMAGES = [{'digest': 'sha256:' + char * 64} for char in 'bcd']
CANARY = 'ordinary-fixture-trace'


def marker(name, value):
    return f'C0 {name}: {json.dumps(value)}'


def write_reports(directory, monkeypatch, *, missing_timer_case=False):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    audit = runpy.run_path(str(ROOT / 'scripts/audit-ci-artifacts.py'))
    offline = audit['validate_offline_provider'].__globals__['EXPECTED']
    persistent = audit['validate_persistent_connection'].__globals__['FIELDS']
    recovery = audit['require_persistent_recovery'].__globals__['RECOVERY_FIELDS']
    cimd = audit['require_cimd_recovery'].__globals__
    remembered = audit['require_remembered_recovery'].__globals__['FIELDS']
    predecessors = re.findall(r'ghcr.io/[^\s\x27\x22]+@sha256:([0-9a-f]{64})', (ROOT / 'tests/czero.robot').read_text())

    for mode in ('install', 'update'):
        parent = directory / f'test-outputs-{mode}-fixture'
        (parent / 'diag').mkdir(parents=True)
        (parent / 'diag/module-version.txt').write_text(IMAGES[0]['digest'])
        robot = ET.Element('robot')
        def add(name, value):
            ET.SubElement(robot, 'msg').text = '\n' + marker(name, value) + '\n'

        add('renewable session', dict(elapsed_seconds=330, browser_reads=17, native_access_renewals=1,
            native_refresh_rotated=1, public_refresh_rotations=2, idle_elapsed_seconds=80,
            absolute_elapsed_seconds=140, absolute_bound_preserved=1, logout_and_reconnect=1, client_disabled=1))
        add('offline provider', offline)
        add('persistent connection', dict.fromkeys(persistent, True) | dict(browser_absolute_seconds=120, elapsed_seconds=121))
        for stage in ('seed', 'update', 'restore'):
            add('CIMD recovery', {k: k != 'network_fetch_tested' for k in cimd['COMMON'] | cimd['EXTRAS'][stage]} | {'stage': stage})
            add('persistent recovery', dict.fromkeys(recovery[stage], True) | dict(stage=stage, inactivity_seconds=604800))
            add('remembered browser', dict.fromkeys(remembered[stage], True) | {'stage': stage})
        for workers in (2, 4):
            add('explicit reindex', dict(stage='reindex', workers=workers, units=9, verified=True))
            for stage in ('seed', 'verify'):
                seed = stage == 'seed'
                limit = workers * 1073741824 if seed else None
                add('extraction pool', dict(stage=stage, workers=workers, units=9, body_hash_verified=True,
                    staging_cleared=True, native_limits_verified=seed, backup_readback=not seed, ocr_pages=1,
                    ocr_text_verified=True, memory_peak_bytes=None, parser_peak_rss_bytes=1024 if seed else None,
                    memory_limit_bytes=limit, swap_limit_bytes=limit, pids_limit=256 if seed else None,
                    duration_seconds=1 if seed else None))
        for readers in (0, 1):
            add('admission', dict(fresh_readers=readers, blocked_signins=3, shared_only=True))
        add('onboarding', dict(core_seeded_approval=True, network_fetch_tested=False, unknown_client_handoff=True,
            explicit_consent=True, replay_rejected=True))

        required = ['Verify exact installed candidate images', 'Verify protected Core spaces in the installed runtime',
            'Preserve admitted identities through update and clean restore',
            'Verify the module ships its Grafana dashboard and exports instance statistics',
            'Verify hosted apps after the module upgrade',
            'Fixture substitute' if missing_timer_case else 'Observe a hosted app update triggered by the user timer']
        skipped = ['Update an unconfigured instance without starting it',
            'Preserve a legacy prefix during native upgrade', 'Exercise the native module update']
        native_tests = required + skipped + [f'Fixture native case {n}' for n in range(15)]
        ui_tests = sorted(audit['REQUIRED_UI']) if mode == 'install' else []
        for name in native_tests + ui_tests:
            case = ET.SubElement(robot, 'test', name=name)
            ET.SubElement(case, 'status', status='SKIP' if mode == 'install' and name in skipped else 'PASS')
            if name in ui_tests:
                ET.SubElement(case, 'tag').text = 'ui'
        keywords = (['Verify Disposable Sso'] * 2 + ['Prepare Disposable Identity Persistence'] +
            ['Verify Disposable Identity Persistence'] * 2 + ['Check private password'] * 4)
        if mode == 'update':
            keywords += ['Predecessor Profile'] * 2
            ET.SubElement(robot, 'msg').text = ' '.join(predecessors)
            (parent / 'playwright-log.txt').write_text('Synthetic browser run\n')
        for name in keywords:
            ET.SubElement(ET.SubElement(robot, 'kw', name=name), 'status', status='PASS')
        ET.ElementTree(robot).write(parent / 'output.xml', encoding='unicode')
    return audit['require_workspace_access'].__globals__['EXPECTED']


@pytest.mark.parametrize('mode,failed_stage', [('pass', None), ('invalid_marker', 'native_reports'),
    ('log_download_fails', 'native_log_download'), ('missing_timer_case', 'native_reports')])
def test_workflow_audit_artifact_omits_raw_native_logs(tmp_path, monkeypatch, mode, failed_stage):
    expected_access = write_reports(tmp_path / 'native-reports', monkeypatch, missing_timer_case=mode == 'missing_timer_case')
    (tmp_path / 'candidate-images.json').write_text(json.dumps({'source': SOURCE, 'images': IMAGES}))
    (tmp_path / 'tests').symlink_to(ROOT / 'tests', target_is_directory=True)
    for n in range(5):
        scan = tmp_path / 'scan-reports' / f'trivy-fixture-{n}'
        scan.mkdir(parents=True)
        (scan / 'trivy-results.sarif').write_text('{"version":"2.1.0","runs":[{}]}')
        (scan / 'sbom.cdx.json').write_text('{"bomFormat":"CycloneDX","metadata":{"fixture":true}}')
    jobs = []
    for n, distro in enumerate(('debian13', 'rocky9')):
        jobs.append({'id': n, 'name': f'native / {distro}', 'conclusion': 'success'})
        stage = 'seed' if n == 0 else 'verify'
        logs = [f'Fixture diagnostic {CANARY}', f'git checkout --progress --force {SOURCE}',
            'git log -1 --format=%H', SOURCE, marker('installed candidates', {'source': SOURCE, 'images': IMAGES[1:], 'note': CANARY}),
            marker('predecessor background', {'stage': stage, 'verified': True}),
            marker('predecessor content', {'stage': stage, 'verified': True})]
        logs += [marker('accessibility', {'page': page, 'role': role, 'unnamed_controls': 0}) for page, role in
                 [('tables', 'admin'), ('tables', 'reader'), ('account', 'admin'), ('account', 'editor'), ('account', 'reader')] * 4]
        if n == 0:
            logs += [marker('workspace access', {'phase': phase, **values}) for phase, values in expected_access.items()]
            if mode == 'invalid_marker':
                logs.append(marker('accessibility', {'page': 'account', 'role': 'reader', 'unnamed_controls': 1}))
        (tmp_path / f'fixture-job-{n}').write_text('\n'.join(logs) + '\n')
    (tmp_path / 'fixture-jobs.json').write_text(json.dumps({'jobs': jobs}))
    gh = tmp_path / 'gh'
    gh.write_text(f'''#!/bin/sh
case "$1:$2" in
    run:download) ;;
    api:--help) echo --allow-escape-sequences ;;
    api:*/runs/123/jobs?per_page=100) cat fixture-jobs.json ;;
    api:*/jobs/0/logs)
        if [ "$FIXTURE_MODE" = log_download_fails ]; then
            echo "Fixture diagnostic {CANARY}" >&2
            exit 1
        fi
        cat fixture-job-0 ;;
    api:*/jobs/1/logs) cat fixture-job-1 ;;
    *) exit 2 ;;
esac
''')
    gh.chmod(0o755)

    workflow = yaml.safe_load((ROOT / '.github/workflows/validate.yml').read_text())
    steps = workflow['jobs']['artifacts']['steps']
    command = next(step['run'] for step in steps if 'run' in step)
    upload = next(step for step in steps if step.get('with', {}).get('name') == 'acceptance-artifact-audit')
    result = subprocess.run([sys.executable, str(ROOT / command.removeprefix('python '))], cwd=tmp_path,
        env={**os.environ, 'PATH': f'{tmp_path}:{os.environ["PATH"]}', 'GITHUB_REPOSITORY': 'example/c0',
            'GITHUB_RUN_ID': '123', 'FIXTURE_MODE': mode}, capture_output=True, text=True)

    assert result.returncode == (1 if failed_stage else 0)
    assert CANARY not in result.stdout + result.stderr
    selected = {file for pattern in upload['with']['path'].splitlines() for file in tmp_path.glob(pattern)}
    assert [file.name for file in selected if CANARY in file.read_text()] == []
    assert {file.name for file in selected} == {'native-acceptance.json'}
    assert not (tmp_path / 'native-job-logs.txt').exists()
    proof = json.loads((tmp_path / 'native-acceptance.json').read_text())
    if failed_stage:
        assert upload['if'] == 'always()'
        assert proof['accepted'] is False and proof['stage'] == failed_stage
        assert failed_stage in result.stderr
        assert 'Traceback' not in result.stderr
    else:
        assert proof['accepted'] is True and proof['source'] == SOURCE
        assert proof['actual_scan_pairs'] == 5 and proof['query_artifacts'] == 3
        assert proof['accessibility_contexts'] == 40 and proof['three_installed_candidate_images_verified'] is True
        assert len(proof['workspace_access_measurements']) == 10
