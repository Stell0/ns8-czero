# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
import json
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

import pytest


FIXTURE = Path(__file__).resolve().parents[1] / "current_content_fixture.py"


@pytest.mark.parametrize("stage", ["seed", "verify"])
@pytest.mark.parametrize("host", ["shared.invalid", "ci.test.shared.invalid", "", "[", "ci.test"])
def test_standalone_content_fixture_checks_origin_before_login(monkeypatch, tmp_path, stage, host):
    calls = []
    profile = {"csrf_token": "fixture-csrf"}
    expected = {"source_id": "fixture-source"}
    receipt = tmp_path / "predecessor-content.json"
    if stage == "verify":
        receipt.write_text(json.dumps(expected))

    class State:
        def __truediv__(self, name):
            if name == "personas.json":
                return SimpleNamespace(read_text=lambda: json.dumps({"host": host, "password": "inert"}))
            assert name == receipt.name
            return receipt

    class Browser:
        def __init__(self, origin):
            calls.append(("construct", origin))

        def login(self, username, password):
            calls.append(("login", username))
            return profile

        def logout(self, current_profile):
            assert current_profile is profile
            calls.append(("logout",))

    def seed(browser, current_profile):
        assert current_profile is profile
        calls.append(("seed",))
        return expected

    def verify(browser, current_profile, saved):
        assert current_profile is profile and saved == expected
        calls.append(("verify",))

    monkeypatch.setitem(sys.modules, "oidc_fixture", SimpleNamespace(STATE=State()))
    monkeypatch.setitem(sys.modules, "oidc_probe", SimpleNamespace(Browser=Browser))
    monkeypatch.setattr(sys, "argv", [str(FIXTURE), stage])
    main = runpy.run_path(str(FIXTURE))["main"]
    monkeypatch.setitem(main.__globals__, "seed", seed)
    monkeypatch.setitem(main.__globals__, "verify", verify)
    if host != "ci.test":
        with pytest.raises(AssertionError, match="Disposable host required"):
            main()
        assert calls == []
    else:
        main()
        work = [("seed",)] if stage == "seed" else []
        assert calls == [("construct", "https://ci.test"), ("login", "c0owner"), *work,
                         ("verify",), ("logout",)]
        assert json.loads(receipt.read_text()) == expected


@pytest.mark.parametrize(("stage", "args"), [("seed", ()), ("verify", ({},))])
def test_direct_content_fixture_calls_require_disposable_origin(stage, args):
    probe = runpy.run_path(str(FIXTURE))
    browser = SimpleNamespace(
        origin="https://shared.invalid",
        api=lambda *args: pytest.fail("fixture API called before checking the origin"),
    )
    with pytest.raises(AssertionError, match="Disposable host required"):
        probe[stage](browser, {"csrf_token": "fixture-csrf"}, *args)
