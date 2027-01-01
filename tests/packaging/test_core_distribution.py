# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the actual distributed package, never an editable checkout import."""
import hashlib
import json
import os
import runpy
from pathlib import Path
import sys
import subprocess
import shutil
import tarfile
import tomllib
from urllib.parse import urlsplit
from uuid import uuid4
import zipfile

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[2]
REFERENCE_EVIDENCE = ('installed_references', 'payload_free_replay', 'packaged_schema_current')


def command(arguments, *, cwd, env=None):
    result = subprocess.run(arguments, cwd=cwd, env=env, capture_output=True, text=True, timeout=240, umask=0o022)
    (cwd / 'last-package-command.log').write_text(result.stdout + result.stderr)
    if result.returncode:
        raise AssertionError('Package command failed; inspect the isolated command log')
    return result.stdout


def require_probe_evidence(output, *markers, **details):
    evidence = json.loads(output)
    expected = {**dict.fromkeys(markers, True), **details}
    if (not isinstance(evidence, dict) or evidence.keys() != expected.keys()
            or any(type(evidence[key]) is not type(value) or evidence[key] != value
                   for key, value in expected.items())):
        raise AssertionError('Package probe evidence differs from expected: ' + ', '.join(expected))


@pytest.fixture(scope='module')
def distributions(tmp_path_factory):
    directory=tmp_path_factory.mktemp('core-distribution')
    env={**os.environ,'SOURCE_DATE_EPOCH':os.getenv('SOURCE_DATE_EPOCH','1767225600'),'UV_CACHE_DIR':str(directory/'cache')}
    supplied=os.getenv('CZERO_CORE_DISTRIBUTION_DIR')
    if supplied:
        shutil.copytree(Path(supplied).resolve(),directory/'dist')
        return directory,env
    command(['uv','build','--no-sources',str(ROOT/'packages/czero-core'),'--out-dir',str(directory/'dist')],cwd=directory,env=env)
    command([sys.executable,str(ROOT/'scripts/normalize-core-sdist.py'),str(next((directory/'dist').glob('*.tar.gz')))],cwd=directory,env=env)
    command(['uv','build','--no-sources','--wheel',str(next((directory/'dist').glob('*.tar.gz'))),'--out-dir',str(directory/'dist')],cwd=directory,env=env)
    return directory, env


def check_standalone_readme(readme):
    # The source archive and wheel metadata ship without the monorepo docs.
    links = runpy.run_path(str(ROOT/'scripts/documentation.py'))['links'](readme)
    assert links
    for link in links:
        if not link.startswith('#'):
            parsed = urlsplit(link)
            assert parsed.scheme == 'https' and parsed.hostname, link


def test_core_readme_links_work_outside_the_repository():
    check_standalone_readme((ROOT/'packages/czero-core/README.md').read_text())


def test_distributions_have_license_runtime_metadata_and_complete_migrations(distributions):
    directory,_=distributions
    version=tomllib.loads((ROOT/'packages/czero-core/pyproject.toml').read_text())['project']['version']
    wheel=directory/'dist'/f'czero_core-{version}-py3-none-any.whl'
    source=directory/'dist'/f'czero_core-{version}.tar.gz'
    with zipfile.ZipFile(wheel) as archive:
        names=archive.namelist()
        metadata=archive.read(f'czero_core-{version}.dist-info/METADATA').decode()
        assert f'Version: {version}\n' in metadata
        assert 'License-Expression: GPL-3.0-or-later' in metadata
        description = metadata.partition('\n\n')[2]
        assert description.rstrip() == (ROOT/'packages/czero-core/README.md').read_text().rstrip()
        check_standalone_readme(description)
        assert archive.read(f'czero_core-{version}.dist-info/licenses/LICENSE')==(ROOT/'LICENSE').read_bytes()
        expected={str(p.relative_to(ROOT/'packages/czero-core/src')) for p in (ROOT/'packages/czero-core/src/czero_core/migrations').rglob('*.py')}
        assert expected == {name for name in names if name.startswith('czero_core/migrations/') and name.endswith('.py')}
        assert {'czero_core/compilation_plans.py','czero_core/compilation_plan_schema.py',
                'czero_core/compilation_content.py','czero_core/compilation_client.py',
                'czero_core/automatic_sources.py','czero_core/drive_sources.py','czero_core/drive_pdf.py',
                'czero_core/source_updates.py','czero_core/source_collectors.py',
                'czero_core/source_http.py','czero_core/source_html.py'} <= set(names)
        assert not any(part in name.split('/') for name in names for part in ('tests','.agents','.github','app'))
        assert not any(name.endswith(('.pyc','.h','.pxd','.pyx')) for name in names)
    with tarfile.open(source) as archive:
        names=set(archive.getnames())
        assert f'czero_core-{version}/LICENSE' in names
        readme = archive.extractfile(f'czero_core-{version}/README.md').read().decode()
        assert readme == (ROOT/'packages/czero-core/README.md').read_text()
        check_standalone_readme(readme)
        assert {f'czero_core-{version}/src/{migration}' for migration in expected} <= names


def test_wheel_and_source_rebuild_have_identical_hashes(distributions):
    directory,env=distributions
    command(['uv','build','--no-sources',str(ROOT/'packages/czero-core'),'--out-dir',str(directory/'repeat')],cwd=directory,env=env)
    command([sys.executable,str(ROOT/'scripts/normalize-core-sdist.py'),str(next((directory/'repeat').glob('*.tar.gz')))],cwd=directory,env=env)
    command(['uv','build','--no-sources','--wheel',str(next((directory/'repeat').glob('*.tar.gz'))),'--out-dir',str(directory/'repeat')],cwd=directory,env=env)
    for first in (directory/'dist').iterdir():
        if first.name.endswith(('.whl','.tar.gz')):
            second=directory/'repeat'/first.name
            assert hashlib.sha256(first.read_bytes()).digest()==hashlib.sha256(second.read_bytes()).digest()


@pytest.fixture(scope='module',params=['wheel','source'])
def installed(distributions,request):
    directory,env=distributions
    environment=directory/('venv-'+request.param)
    artifact=next((directory/'dist').glob('*.whl' if request.param=='wheel' else '*.tar.gz'))
    command(['uv','venv','--python','3.12',str(environment)],cwd=directory,env=env)
    command(['uv','pip','install','--python',str(environment/'bin/python'),str(artifact)],cwd=directory,env=env)
    return directory,env,environment/'bin/python'


def test_clean_install_is_independent_of_checkout_and_ns8_sdk(installed):
    directory,env,python=installed
    value=command([str(python),'-I','-c',
        "import sys,json,importlib.util,importlib.metadata;from pathlib import Path;import czero_core;"
        "from czero_core.jobs import default_registry;from czero_core.objects import ObjectService;"
        "from czero_core.wiki import WikiService;from czero_core.sources import SourceService;"
        "from czero_core.lexical import LexicalQuery;"
        "from czero_core.search_query import normalize_query;"
        "from czero_core.embedding_context import contextual_input;"
        "assert normalize_query('  alpha\\n beta')=='alpha beta';"
        "assert contextual_input({'title':'Guide','body':'evidence'}).endswith('\\nevidence');"
        "from czero_core.renewal import NativeAuthorityService,SessionPolicy;"
        "from czero_core.cimd import CimdService;from czero_core.cimd_metadata import parse_metadata;"
        "from czero_core.projects import ProjectService;from czero_core.project_schedules import schedule_contract;"
        "assert callable(ProjectService.monitor_reserve);assert callable(ProjectService.observe_runner);"
        "assert callable(ProjectService.export_page);assert callable(ProjectService.audit_step);"
        "assert SessionPolicy().absolute_seconds==28800;"
        "assert importlib.util.find_spec('agent') is None;assert importlib.util.find_spec('czero_app') is None;"
        "assert Path(czero_core.__file__).is_relative_to(Path(sys.prefix).resolve());"
        "assert default_registry().get('health').name=='health';"
        "assert czero_core.core_version==importlib.metadata.version('czero-core');"
        "print(json.dumps(czero_core.core_health()))"],cwd=directory,env=env)
    assert json.loads(value)['status']=='ok'


def test_installed_package_migrates_fresh_database_and_preserves_identity(installed):
    url=os.getenv('CZERO_TEST_DATABASE_URL')
    if not url:pytest.skip('Requires an isolated PostgreSQL/pgvector test database')
    directory,env,python=installed
    name='czero_distribution_'+uuid4().hex
    parsed=make_url(url)
    engine=create_engine(parsed,hide_parameters=True)
    target=parsed.set(database=name).render_as_string(hide_password=False)
    try:
        with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
            connection.execute(text('CREATE DATABASE '+name))
        results=[]
        for _ in range(2):
            command([str(python),'-I','-m','czero_core.migrate'],cwd=directory,env={**env,'CZERO_DATABASE_URL':target})
            output=command([str(python),'-I','-c',
                "import json;from sqlalchemy import text;from czero_core import Database;d=Database();"
                "c=d.engine.connect();print(json.dumps([str(c.execute(text('SELECT knowledge_space_id FROM instance_metadata')).scalar_one()),"
                "c.execute(text('SELECT version_num FROM alembic_version')).scalar_one()]));c.close();d.close()"],cwd=directory,env={**env,'CZERO_DATABASE_URL':target})
            results.append(json.loads(output))
        assert results[0]==results[1] and results[0][1]=='0054_embedding_coverage'
        automatic_probe=directory/'core_automatic_sources_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_automatic_sources_probe.py',automatic_probe)
        shutil.copyfile(ROOT/'tests/fixtures/evidence/sample.pdf',directory/'drive-sample.pdf')
        automatic_evidence=command([str(python),'-I',str(automatic_probe)],cwd=directory,
            env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1'})
        require_probe_evidence(automatic_evidence, 'installed_automatic_sources', 'background_fence',
                               'source_configuration_replay', 'installed_staged_publication_fence',
                               'installed_source_resume', 'installed_drive_source')
        reference_probe=directory/'core_references_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_references_probe.py',reference_probe)
        reference_evidence=command([str(python),'-I',str(reference_probe)],cwd=directory,
            env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1','CZERO_REFERENCE_STAGE':'once'})
        require_probe_evidence(reference_evidence, *REFERENCE_EVIDENCE)
        reference_state=directory/'reference-state.json'
        for stage, marker in (('seed', 'retained_reference_seeded'), ('verify', 'restored_reference_verified')):
            retained_evidence=command([str(python),'-I',str(reference_probe)],cwd=directory,
                env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1',
                     'CZERO_REFERENCE_STAGE':stage,'CZERO_REFERENCE_STATE':str(reference_state)})
            require_probe_evidence(retained_evidence, *REFERENCE_EVIDENCE, marker)
        assert not reference_state.exists()
        probe=directory/'core_text_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_text_probe.py',probe)
        evidence=command([str(python),'-I',str(probe)],cwd=directory,
                         env={**env,'CZERO_DATABASE_URL':target})
        require_probe_evidence(evidence, 'ready_evidence', 'replay_after_reconnect', 'original_cleanup',
                               'independent_package', 'wiki_revisions_replay_reconnect',
                               'protected_space_reconnect')
        spaces_probe=directory/'core_spaces_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_spaces_probe.py',spaces_probe)
        scoped=command([str(python),'-I',str(spaces_probe)],cwd=directory,
                       env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1'})
        require_probe_evidence(scoped, 'spaces', 'scoped_names', 'immutable_evidence', 'typed_references',
                               'grant_revocation', 'annotations', 'structured_retrieval', 'atomic_consolidation',
                               'maintenance_annotations', 'research_projects')
        compiler_probe=directory/'core_compilation_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_compilation_probe.py',compiler_probe)
        coordinated=command([str(python),'-I',str(compiler_probe)],cwd=directory,
            env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1',
                'CZERO_COMPILATION_STAGE':'exercise',
                'CZERO_COMPILATION_STATE':str(directory/'compiler-state.json')})
        require_probe_evidence(coordinated, 'compilation_state', 'six_tables', 'publication_disabled',
                               'guarded_compilation', 'retrieval_feedback_disabled', 'maintenance_cursor_restored',
                               'assessment_after_actual_child_verification', 'pending_compilation_verified',
                               stage='exercise', restored_fence_invalidated=False)
        personal_probe=directory/'core_personal_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_personal_probe.py',personal_probe)
        personal=command([str(python),'-I',str(personal_probe)],cwd=directory,
            env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1'})
        require_probe_evidence(personal, 'installed_personal_spaces', 'no_fabricated_login',
                               'personal_authorization', 'directory_disable')
        personal_backup=directory/'core_personal_backup_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_personal_backup_probe.py',personal_backup)
        personal_state=directory/'personal-state.json'
        for stage, markers in (
            ('seed', ('personal_backup_seeded',)),
            ('verify', ('personal_mapping_checkpoint_exclusion_restored', 'personal_restore_fenced',
                        'personal_import_cleanup', 'personal_authored_retained')),
        ):
            if stage=='verify':
                # Same source-binding invalidation as the supported native restore.
                command([str(python),'-I','-c',
                    "from czero_core import Database;from sqlalchemy import text;d=Database();"
                    "c=d.engine.begin();t=c.__enter__();t.execute(text('UPDATE c0_personal_config SET validated=false'));"
                    "c.__exit__(None,None,None);d.close()"],cwd=directory,env={**env,'CZERO_DATABASE_URL':target})
            result=command([str(python),'-I',str(personal_backup)],cwd=directory,
                env={**env,'CZERO_DATABASE_URL':target,'CZERO_DISPOSABLE_TEST':'1',
                     'CZERO_PERSONAL_STAGE':stage,'CZERO_PERSONAL_STATE':str(personal_state)})
            require_probe_evidence(result, *markers)
        assert not personal_state.exists()
        shutil.copyfile(ROOT/'tests/integration/ocr_original.py',directory/'ocr_original.py')
        extraction_probe=directory/'core_extraction_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_extraction_probe.py',extraction_probe)
        staged=command([str(python),'-I',str(extraction_probe)],cwd=directory,
                       env={**env,'CZERO_DATABASE_URL':target})
        require_probe_evidence(staged, 'installed_extraction_staging', 'installed_pdf_publication',
                               'installed_document_formats', 'installed_local_ocr', 'installed_current_cache',
                               'installed_selective_context', 'installed_progress_reindex')
        cimd_probe = directory/'core_cimd_probe.py'
        shutil.copyfile(ROOT/'tests/packaging/core_cimd_probe.py', cimd_probe)
        cimd = command([str(python), '-I', str(cimd_probe)], cwd=directory,
                       env={**env, 'CZERO_DATABASE_URL': target, 'CZERO_DISPOSABLE_TEST': '1'})
        require_probe_evidence(cimd, 'approval', 'url_identity', 'rotation', 'revocation',
                               'loopback_port', 'exact_code_callback')
    finally:
        with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as connection:
            connection.execute(text('DROP DATABASE IF EXISTS '+name+' WITH (FORCE)'))
        engine.dispose()
