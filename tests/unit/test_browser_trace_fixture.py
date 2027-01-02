# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import contextmanager
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import zipfile

import pytest


FIXTURE = Path(__file__).resolve().parents[1] / "e2e" / "conftest.py"


@pytest.mark.parametrize("failure", [None, "screenshot", "capture", "archive", "publish"])
def test_browser_failure_trace_is_private_until_export_succeeds(tmp_path, monkeypatch, failure):
    events = []
    raw = tmp_path / "private-trace.zip"
    artifacts = tmp_path / "artifacts"
    published = artifacts / "fixture.zip"
    test_key = b"c0k_" + b"x" * 43

    def stop_tracing(*, path):
        events.append("stop trace")
        if failure == "capture":
            Path(path).write_bytes(b"synthetic partial capture")
            raise OSError("synthetic capture failure")
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("0.trace", test_key)
            archive.writestr("1.trace", b"second action")
            archive.writestr("0.network", b"synthetic private network data")

    write_entry = zipfile.ZipFile.writestr

    def write_or_fail(archive, name, data, *args, **kwargs):
        if failure == "archive" and Path(archive.filename) != raw and name == "1.trace":
            raise OSError("synthetic archive failure")
        return write_entry(archive, name, data, *args, **kwargs)

    def screenshot(**kwargs):
        if failure == "screenshot":
            raise OSError("synthetic screenshot failure")

    replace = Path.replace

    def replace_or_fail(path, target):
        if failure == "publish" and target == published:
            raise OSError("synthetic publish failure")
        return replace(path, target)

    origin = "https://browser.invalid"
    page = SimpleNamespace(
        goto=lambda *args: SimpleNamespace(status=200),
        url=origin + "/",
        wait_for_url=lambda *args: None,
        get_by_role=lambda *args, **kwargs: SimpleNamespace(wait_for=lambda **kwargs: None),
        locator=lambda *args: object(),
        screenshot=screenshot,
    )
    context = SimpleNamespace(
        add_cookies=lambda *args: None,
        new_page=lambda: page,
        tracing=SimpleNamespace(start=lambda **kwargs: None, stop=stop_tracing),
        close=lambda: events.append("close context"),
    )
    browser = SimpleNamespace(
        new_context=lambda **kwargs: context,
        close=lambda: events.append("close browser"),
    )

    @contextmanager
    def sync_playwright():
        try:
            yield SimpleNamespace(chromium=SimpleNamespace(launch=lambda **kwargs: browser))
        finally:
            events.append("exit Playwright")

    monkeypatch.setitem(sys.modules, "playwright.sync_api", SimpleNamespace(sync_playwright=sync_playwright))
    monkeypatch.setattr(zipfile.ZipFile, "writestr", write_or_fail)
    monkeypatch.setattr(Path, "replace", replace_or_fail)
    monkeypatch.setenv("CZERO_BROWSER_ARTIFACTS", str(artifacts))
    monkeypatch.setenv("ROBOT_FRAMEWORK_BROWSER_PINO_LOG_LEVEL", "silent")
    monkeypatch.setattr(sys, "path", sys.path.copy())
    request = SimpleNamespace(node=SimpleNamespace(name="fixture", rep_call=SimpleNamespace(failed=True)))
    fixture = runpy.run_path(str(FIXTURE))["browser"].__wrapped__(SimpleNamespace(origin=origin), request, tmp_path)
    assert next(fixture) is page
    if failure:
        with pytest.raises(OSError, match=f"synthetic {failure} failure"):
            next(fixture)
    else:
        with pytest.raises(StopIteration):
            next(fixture)

    expected_events = [] if failure == "screenshot" else ["stop trace"]
    assert (raw.exists(), events) == (
        False, [*expected_events, "close context", "close browser", "exit Playwright"],
    )
    if failure:
        assert list(artifacts.iterdir()) == []
    else:
        assert list(artifacts.iterdir()) == [published]
        with zipfile.ZipFile(published) as archive:
            assert archive.namelist() == ["0.trace", "1.trace"]
            assert archive.read("0.trace") == b"<redacted-api-key>"
            assert archive.read("1.trace") == b"second action"
