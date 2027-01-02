"""Fixture generation never reads application/private data or changes its source."""
import importlib.util
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).parents[2]
SPEC = importlib.util.spec_from_file_location("fork_example", ROOT / "examples/fork/create.py")
EXAMPLE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXAMPLE)


def test_original_example_has_only_explicit_infrastructure_and_consumer(tmp_path):
    destination = tmp_path / "consumer"
    EXAMPLE.create(destination, ROOT)
    manifest = json.loads((destination / "c0-upstream.json").read_text())
    for entry in manifest["files"]:
        if entry["path"].startswith(".github/workflows/"):
            continue  # The consumer has focused CI, not an unconfigured module publisher.
        assert (destination / entry["path"]).read_bytes() == (ROOT / entry["path"]).read_bytes()
    assert (destination / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    assert not (destination / "app").exists()
    assert not (destination / "packages").exists()
    assert not (destination / ".git").exists()
    assert (destination / "tests/test_consumer.py").is_file()
    assert (destination / ".github/workflows/check.yml").is_file()
    assert not (destination / ".github/workflows/publish-images.yml").exists()
    assert "git =" in (destination / "pyproject.toml").read_text()


def test_generator_does_not_overwrite_existing_destination(tmp_path):
    destination = tmp_path / "existing"
    destination.mkdir()
    (destination / "keep").write_text("draft")
    with pytest.raises(ValueError):
        EXAMPLE.create(destination, ROOT)
    assert (destination / "keep").read_text() == "draft"


@pytest.mark.parametrize("kind", ["unsafe", "missing", "symlink"])
def test_generator_preflights_paths_before_creating_destination(tmp_path, kind):
    repository = tmp_path / "repository"
    (repository / "scripts").mkdir(parents=True)
    shutil.copy2(ROOT / "scripts/sync-upstream.py", repository / "scripts/sync-upstream.py")
    (repository / "safe.txt").write_text("safe")
    bad = {"unsafe": "../outside", "missing": "absent", "symlink": "link"}[kind]
    if kind == "symlink":
        (repository / "link").symlink_to(repository / "safe.txt")
    (repository / "c0-upstream.json").write_text(json.dumps({"files": [{"path": "safe.txt"}, {"path": bad}]}))
    destination = tmp_path / "result"
    with pytest.raises(ValueError):
        EXAMPLE.create(destination, repository)
    assert not destination.exists()


def test_generated_fork_retires_discovery_switch_and_keeps_upgrade_cleanup(tmp_path):
    destination = tmp_path / 'consumer'
    EXAMPLE.create(destination, ROOT)
    for name in ('imageroot/bin/czero_cimd_config.py', 'imageroot/bin/czero-create-cimd-config',
                 'imageroot/actions/create-module/33cimd',
                 'imageroot/actions/configure-module/14validate-cimd',
                 'imageroot/actions/configure-module/39persist-cimd'):
        assert not (destination / name).exists()
    cleanup = destination / 'imageroot/update-module.d/53cimd'
    assert cleanup.is_file() and cleanup.stat().st_mode & 0o111
    assert "unset_env('CZERO_CIMD_ENABLED')" in cleanup.read_text()


def test_generated_consumer_includes_workspace_audit_dependencies(tmp_path):
    destination = tmp_path / "consumer"
    EXAMPLE.create(destination, ROOT)
    test_dir = destination / "tests"
    required = ("access_fixture.py", "workspace_access_evidence.py", "CzeroSso.py",
                "vue_native_browser.py", "renewal_fixture.py", "accessibility_probe.js")
    assert not [name for name in required if not (test_dir / name).is_file()]
    validator = runpy.run_path(str(test_dir / "workspace_access_evidence.py"))
    assert "blocked_after_restart" in validator["EXPECTED"]

    guest = tmp_path / "guest"
    guest.mkdir()
    # Stage only the selector and its guest-side dependencies. The Robot suite tests the upload.
    for name in ("access_fixture.py", "workspace_access_evidence.py", "oidc_fixture.py",
                 "oidc_probe.py", "profile_fixture.py", "oauth_fixture.py", "renewal_fixture.py"):
        shutil.copyfile(test_dir / name, guest / name)
    assert_workspace_guest_selector(guest)


def assert_workspace_guest_selector(guest):
    (guest / "selectors.json").write_text(json.dumps({
        "member_id": "member-id",
        "request_id": "request-id",
        "member_connections": {"selected": {"id": "selected-id"}, "sibling": {"id": "sibling-id"}},
    }))
    selectors = """
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from access_fixture import run

run.__globals__['PATH'] = Path('selectors.json')
run('czero7', 'selectors')
"""
    result = subprocess.run(
        [sys.executable, "-ISB", "-c", selectors], cwd=guest, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {
        "member_id": "member-id", "request_id": "request-id", "selected_connection_id": "selected-id",
    }


def test_generated_fork_keeps_publisher_and_ingestion_audit_dependencies(tmp_path):
    import ast
    import re
    import runpy
    destination=tmp_path/'consumer'
    EXAMPLE.create(destination,ROOT)
    publisher=(ROOT/'.github/workflows/publish-images.yml').read_text()
    for path in re.findall(r'\btests/[A-Za-z0-9_./-]+\.py\b',publisher):
        assert (destination/path).is_file(),path
    known={path.stem for path in (ROOT/'tests').glob('*.py')}
    audit=ast.parse((destination/'scripts/audit-ci-artifacts.py').read_text())
    for node in ast.walk(audit):
        if isinstance(node,ast.ImportFrom) and node.module in known:
            assert (destination/'tests'/(node.module+'.py')).is_file(),node.module
    assert (destination/'tests/CzeroExtraction.py').is_file()
    assert (destination/'tests/extraction_pool_fixture.py').is_file()
    evidence=runpy.run_path(str(destination/'tests/extraction_pool_evidence.py'))
    assert evidence['require_reindexes']([
        {'stage':'reindex','workers':workers,'units':9,'verified':True} for workers in (2,4)])
