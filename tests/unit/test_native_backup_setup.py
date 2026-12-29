# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import shlex
import sys
from types import SimpleNamespace

import pytest
from robot.api import ExecutionResult, TestSuite as RobotSuite


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("failure", ["schedule", "path"])
@pytest.mark.parametrize("repository", [None, "supplied-repository"])
def test_backup_setup_retains_owned_cleanup_after_failure(monkeypatch, tmp_path, failure, repository):
    repositories = {repository} if repository else set()
    existing_schedules = {7: repository} if repository else {}
    schedules = existing_schedules.copy()
    removed = []

    def execute(command):
        if "ip_address" in command:
            return "192.0.2.1", 0
        if "MODULE_UUID" in command:
            return ("", 1) if failure == "path" else ("czero/logical-id", 0)
        parts = shlex.split(command)
        action, data = parts[2], json.loads(parts[4])
        if action == "add-backup-repository":
            repositories.add("owned-repository")
            return json.dumps({"id": "owned-repository", "password": "inert"}), 0
        if action == "add-backup":
            if failure == "schedule":
                return "", 1
            schedules[8] = data["repository"]
            return "8", 0
        if action == "remove-backup-repository":
            repositories.remove(data["id"])
            removed.append(data["id"])
            return 0
        pytest.fail(f"Unexpected synthetic backup action {action}")

    adapter = tmp_path / "SSHLibrary.py"
    adapter.write_text(
        "from synthetic_backup_fixture import execute\n"
        "class SSHLibrary:\n"
        "    def execute_command(self, command, **kwargs):\n"
        "        return execute(command)\n"
        "    def cleanup_disposable_sso(self):\n"
        "        pass\n"
    )
    monkeypatch.setitem(sys.modules, "synthetic_backup_fixture", SimpleNamespace(execute=execute))
    suite = RobotSuite.from_file_system(ROOT / "tests" / "czero.robot")
    suite.resource.imports.clear()
    suite.resource.imports.library(str(adapter))
    suite.resource.imports.library(str(ROOT / "tests" / "CzeroBackup.py"))
    suite.tests.clear()
    test = suite.tests.create(name="Fail in backup setup")
    args = ("czero1", repository) if repository else ("czero1",)
    test.body.create_keyword(name="Create Disposable Backup", args=args)
    output = tmp_path / "output.xml"
    suite.run(output=output, report=None, log=None, console="none")
    result = ExecutionResult(output)

    expected_error = (
        "Cannot create disposable backup schedule" if failure == "schedule"
        else "Cannot resolve disposable backup path"
    )
    assert result.suite.tests[0].status == "FAIL"
    assert result.suite.tests[0].message == expected_error
    assert result.suite.teardown.status == "PASS", result.suite.teardown.message
    assert removed == ([] if repository else ["owned-repository"])
    assert repositories == ({repository} if repository else set())
    assert schedules == existing_schedules
