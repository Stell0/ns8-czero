# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
REVOCATION_SUCCESS = 'Real SSO owner, membership, revocation and logout assertions passed'


@pytest.fixture
def cli(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / 'tests'))
    import oidc_probe

    calls = []

    def stub(name):
        def handler(*args):
            calls.append((name, args))
            print(f'{name} evidence')
        return handler

    for name in ('probe', 'browser_reader', 'performance', 'persistence'):
        monkeypatch.setattr(oidc_probe, name, stub(name))
    return oidc_probe, calls


@pytest.mark.parametrize(('argv', 'handler', 'args'), [
    ([], 'probe', ()),
    (['browser-reader'], 'browser_reader', ()),
    (['performance'], 'performance', ()),
    (['seed'], 'persistence', ('seed',)),
    (['verify'], 'persistence', ('verify',)),
])
def test_revocation_success_requires_full_probe(cli, capsys, argv, handler, args):
    probe, calls = cli
    assert probe.main(argv) == 0
    assert calls == [(handler, args)]
    output = capsys.readouterr()
    expected = [f'{handler} evidence']
    if handler == 'probe':
        expected.append(REVOCATION_SUCCESS)
    assert output.out.splitlines() == expected
    assert output.err == ''


@pytest.mark.parametrize(('argv', 'handler'), [([], 'probe'), (['performance'], 'performance')])
def test_failed_handler_exits_unsuccessfully(cli, monkeypatch, capsys, argv, handler):
    probe, _ = cli

    def fail():
        raise AssertionError('Synthetic handler failure')

    monkeypatch.setattr(probe, handler, fail)
    assert probe.main(argv) == 1
    output = capsys.readouterr()
    assert output.out == ''
    assert output.err == 'Synthetic handler failure\n'
