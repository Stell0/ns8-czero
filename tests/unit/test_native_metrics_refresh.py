# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest
from robot.api import TestSuite as RobotSuite


ROOT = Path(__file__).resolve().parents[2]
METRICS_CASE = "Verify the module ships its Grafana dashboard and exports instance statistics"


@pytest.mark.parametrize(
    "refresh_rc", [7, 0],
    ids=["failed-refresh-with-existing-healthy-file", "successful-refresh-with-existing-healthy-file"],
)
def test_native_metrics_case_requires_successful_refresh(monkeypatch, tmp_path, refresh_rc):
    calls = []
    sample = 'czero_database_metrics_up{module="czero1"} 1\n'
    textfile = tmp_path / "module-czero1.prom"
    textfile.write_text(sample)

    def execute(command, return_stdout=True, **kwargs):
        if command.startswith("redis-cli "):
            return json.dumps({"uid": "czero-czero1", "title": "C0 czero1"}), 0
        if command == "runagent -m czero1 export-metrics":
            return (
                'czero_database_metrics_up 1\nczero_service_up{service="app"} 1\n'
                'czero_source_versions{state="failed"} 0',
                0,
            )
        if command == "runagent -m node refresh-module-metrics":
            calls.append("refresh")
            return ("", refresh_rc) if return_stdout else refresh_rc
        if command == "cat /var/lib/nethserver/node/state/node_exporter/module-czero1.prom":
            calls.append("read")
            return textfile.read_text(), 0
        pytest.fail(f"Unexpected synthetic metrics command {command}")

    adapter = tmp_path / "SSHLibrary.py"
    adapter.write_text(
        "from synthetic_metrics_fixture import execute\n"
        "class SSHLibrary:\n"
        "    def execute_command(self, command, return_stdout: bool = True, **kwargs):\n"
        "        return execute(command, return_stdout=return_stdout, **kwargs)\n"
    )
    monkeypatch.setitem(sys.modules, "synthetic_metrics_fixture", SimpleNamespace(execute=execute))
    suite = RobotSuite.from_file_system(ROOT / "tests" / "czero.robot")
    suite.resource.imports.clear()
    suite.resource.imports.library(str(adapter))
    suite.teardown = None
    test = next(test for test in suite.tests if test.name == METRICS_CASE)
    suite.tests = [test]
    wait = next(step for step in test.body if step.name == "Wait Until Keyword Succeeds")
    wait.args = ("1x", "0s", *wait.args[2:])
    result = suite.run(
        variable=["module_id:czero1"], output=None, report=None, log=None, console="none"
    ).suite.tests[0]

    if refresh_rc:
        assert result.status == "FAIL"
        assert "Node metrics refresh failed" in result.message
    else:
        assert result.status == "PASS", result.message
    assert calls == (["refresh"] if refresh_rc else ["refresh", "read"])
