# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
from contextlib import nullcontext
from types import SimpleNamespace

import czero_core.extraction_queue as extraction_queue
from czero_core.extraction import Extracted
from czero_core.extraction_queue import ExtractionWorker


def test_slow_page_backlog_does_not_starve_pending_publication(monkeypatch):
    now = 0
    remaining = 3600
    expires_at = 24 * 60 * 60
    expired = False
    published_at = None

    def cleanup():
        nonlocal expired
        expired = now >= expires_at and published_at is None

    def claim():
        nonlocal remaining
        assert remaining > 0
        remaining -= 1
        return SimpleNamespace(original={'media_type': 'application/pdf'},
                               locator={'kind': 'page'}, ordinal=1)

    def parse(path, ordinal):
        nonlocal now
        now += 16
        return Extracted('', [])

    def publish_pending(*, stop, deadline, limit=20):
        nonlocal published_at
        assert now < deadline
        if not expired and published_at is None:
            published_at = now

    queue = SimpleNamespace(enabled=True, cleanup=cleanup, claim=claim,
                            originals=SimpleNamespace(check=lambda original: 'fixture.pdf'),
                            database=SimpleNamespace(engine=SimpleNamespace(connect=nullcontext)),
                            cached=lambda claim: None, complete=lambda *args, **kwargs: True,
                            publish_pending=publish_pending)
    monkeypatch.setattr(extraction_queue, 'time', SimpleNamespace(monotonic=lambda: now))
    monkeypatch.setattr(extraction_queue, 'extract_page_isolated', parse)
    monkeypatch.setattr(extraction_queue.PdfAccess, 'get', lambda *args: None)

    worker = ExtractionWorker(queue)
    for tick in range(1, 556):
        assert worker.tick(budget_seconds=90) == 6
        if expired or published_at is not None:
            break
        now += 60

    assert published_at == 0, f'tick {tick}: {remaining} queued pages, staging expired={expired}'
    assert remaining == 3594
