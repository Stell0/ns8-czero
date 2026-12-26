# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise package evidence and restore retry without a service."""
from contextlib import nullcontext
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import czero_core
from czero_core import access, cross_space_references, database, wiki
import pytest

PACKAGING = Path(__file__).resolve().parents[1] / 'packaging'
REFERENCES = 'installed_references payload_free_replay packaged_schema_current'
REPORTS = {
    ('automatic_sources', ''): 'installed_automatic_sources background_fence source_configuration_replay '
                               'installed_staged_publication_fence installed_source_resume installed_drive_source',
    ('references', 'once'): REFERENCES,
    ('references', 'seed'): REFERENCES + ' retained_reference_seeded',
    ('references', 'verify'): REFERENCES + ' restored_reference_verified',
    ('text', ''): 'ready_evidence replay_after_reconnect original_cleanup independent_package '
                  'wiki_revisions_replay_reconnect protected_space_reconnect',
    ('spaces', ''): 'spaces scoped_names immutable_evidence typed_references grant_revocation annotations '
                    'structured_retrieval atomic_consolidation maintenance_annotations research_projects',
    ('compilation', ''): 'compilation_state six_tables publication_disabled guarded_compilation '
                         'retrieval_feedback_disabled maintenance_cursor_restored '
                         'assessment_after_actual_child_verification pending_compilation_verified',
    ('personal', ''): 'installed_personal_spaces no_fabricated_login personal_authorization directory_disable',
    ('personal_backup', 'seed'): 'personal_backup_seeded',
    ('personal_backup', 'verify'): 'personal_mapping_checkpoint_exclusion_restored personal_restore_fenced '
                                    'personal_import_cleanup personal_authored_retained',
    ('extraction', ''): 'installed_extraction_staging installed_pdf_publication installed_document_formats '
                        'installed_local_ocr installed_current_cache installed_selective_context installed_progress_reindex',
    ('cimd', ''): 'approval url_identity rotation revocation loopback_port exact_code_callback',
}


@pytest.fixture
def package_acceptance(monkeypatch, tmp_path):
    check = runpy.run_path(str(PACKAGING / 'test_core_distribution.py'))[
        'test_installed_package_migrates_fresh_database_and_preserves_identity'
    ]
    monkeypatch.setenv('CZERO_TEST_DATABASE_URL', 'postgresql://fixture@localhost/unused')
    engine = Mock()
    connection = Mock()
    connection.execution_options.return_value = nullcontext(connection)
    engine.connect.return_value = connection
    monkeypatch.setitem(check.__globals__, 'create_engine', lambda *args, **kwargs: engine)
    reports = {key: dict.fromkeys(markers.split(), True) for key, markers in REPORTS.items()}
    reports['compilation', ''].update(stage='exercise', restored_fence_invalidated=False)

    def command(arguments, *, cwd, env):
        if arguments[2] == '-m':
            return ''
        if arguments[2] == '-c':
            return json.dumps(['fixture-space', database.SCHEMA_REVISION]) if 'SELECT' in arguments[3] else ''
        probe = Path(arguments[2]).stem.removeprefix('core_').removesuffix('_probe')
        stage = {'references': env.get('CZERO_REFERENCE_STAGE', 'once'),
                 'personal_backup': env.get('CZERO_PERSONAL_STAGE', '')}.get(probe, '')
        return json.dumps(reports[probe, stage])

    monkeypatch.setitem(check.__globals__, 'command', command)
    return lambda: check((tmp_path, {}, sys.executable)), reports, engine


def test_packaging_accepts_complete_probe_reports(package_acceptance):
    run, _, engine = package_acceptance
    run()
    engine.dispose.assert_called_once()


@pytest.mark.parametrize('report_key', REPORTS)
def test_packaging_rejects_missing_probe_evidence(package_acceptance, report_key):
    run, reports, engine = package_acceptance
    reports[report_key].pop(next(reversed(reports[report_key])))
    with pytest.raises(AssertionError):
        run()
    engine.dispose.assert_called_once()


@pytest.mark.parametrize('defect', ['empty', 'unrelated', 'truthy', 'false', 'wrong-stage', 'missing-shared'])
def test_packaging_rejects_invalid_or_wrong_stage_report(package_acceptance, defect):
    run, reports, _ = package_acceptance
    valid = reports['references', 'verify']
    if defect == 'missing-shared':
        valid.pop('installed_references')
    else:
        reports['references', 'verify'] = {
            'empty': {},
            'unrelated': {'unrelated': True},
            'truthy': {**valid, 'installed_references': 'true'},
            'false': {**valid, 'installed_references': False},
            'wrong-stage': reports['references', 'seed'],
        }[defect]
    with pytest.raises(AssertionError):
        run()


@pytest.mark.parametrize('defect', ['partial', 'truthy', 'wrong-stage', 'numeric-false', 'numeric-extraction'])
def test_packaging_rejects_invalid_compilation_and_extraction_reports(package_acceptance, defect):
    run, reports, _ = package_acceptance
    compiled = reports['compilation', '']
    if defect == 'numeric-extraction':
        reports['extraction', ''] = dict.fromkeys(reports['extraction', ''], 1)
    else:
        reports['compilation', ''] = {
            'partial': {'six_tables': True, 'guarded_compilation': True},
            'truthy': {**compiled, 'six_tables': 'false', 'guarded_compilation': 1},
            'wrong-stage': {**compiled, 'stage': 'verify'},
            'numeric-false': {**compiled, 'restored_fence_invalidated': 0},
        }[defect]
    with pytest.raises(AssertionError):
        run()


def test_package_command_rejects_failed_child(tmp_path):
    command = runpy.run_path(str(PACKAGING / 'test_core_distribution.py'))['command']
    with pytest.raises(AssertionError, match='Package command failed'):
        command([sys.executable, '-c', 'raise SystemExit(7)'], cwd=tmp_path)


def test_reference_verification_keeps_fixture_until_schema_and_close_succeed(monkeypatch, tmp_path, capsys):
    state_path = tmp_path / 'reference-state.json'
    request = {'space_id': 'source-space', 'source': {'id': 'object'},
               'target': {'id': 'page', 'space_id': 'target-space'}, 'idempotency_key': 'request'}
    retained = {**request, 'idempotency_key': 'retained'}
    ack = {'reference_id': 'deleted-reference'}
    retained_ack = {'reference_id': 'retained-reference'}
    state = {'key': 'synthetic-key', 'issuer': 'https://fixture.example.test', 'request': request,
             'ack': ack, 'retained': retained, 'retained_ack': retained_ack}
    original = json.dumps(state)
    state_path.write_text(original)
    monkeypatch.setenv('CZERO_DISPOSABLE_TEST', '1')
    monkeypatch.setenv('CZERO_REFERENCE_STAGE', 'verify')
    monkeypatch.setenv('CZERO_REFERENCE_STATE', str(state_path))

    db = Mock()
    revision = Mock(return_value='stale-schema')
    db.engine.connect.return_value = nullcontext(
        SimpleNamespace(execute=lambda query: SimpleNamespace(scalar_one=revision)))
    service = SimpleNamespace(
        create=lambda owner, **args: ack if args == request else retained_ack,
        list=lambda *args, **kwargs: {'references': [
            {'id': retained_ack['reference_id'], 'target': {'id': request['target']['id']}}]},
    )
    page_reader = SimpleNamespace(get_page=lambda *args: {'content': {'body': 'Original guide.'}})
    monkeypatch.setattr(czero_core, 'Database', lambda: db)
    monkeypatch.setattr(access, 'AccessService', lambda *args: SimpleNamespace(resolve=lambda identity: None))
    monkeypatch.setattr(cross_space_references, 'CrossSpaceReferenceService', lambda *args: service)
    monkeypatch.setattr(wiki, 'WikiService', lambda *args: SimpleNamespace(in_space=lambda space: page_reader))

    probe = str(PACKAGING / 'core_references_probe.py')
    with pytest.raises(AssertionError):
        runpy.run_path(probe)
    assert state_path.read_text() == original
    assert capsys.readouterr().out == ''

    revision.return_value = database.SCHEMA_REVISION
    db.close.side_effect = RuntimeError('fixture database close failed')
    with pytest.raises(RuntimeError, match='fixture database close failed'):
        runpy.run_path(probe)
    assert state_path.read_text() == original
    assert capsys.readouterr().out == ''

    db.close.side_effect = None
    runpy.run_path(probe)
    assert not state_path.exists()
    assert json.loads(capsys.readouterr().out) == dict.fromkeys(
        REPORTS['references', 'verify'].split(), True)
