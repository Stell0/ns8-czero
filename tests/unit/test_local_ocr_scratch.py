# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""OCR scratch is private and is removed even when the coordinator is killed."""
import hashlib
import json
from pathlib import Path
import sys

import pytest

from czero_core.extraction import ExtractionError
import czero_core.local_ocr as ocr


PROFILE = {
    'adapter': 'local-tesseract', 'revision': 1,
    'engine_sha256': '0' * 64, 'renderer_sha256': '0' * 64,
    'engine_build_sha256': '0' * 64, 'renderer_build_sha256': '0' * 64,
    'models': {'eng': '0' * 64}, 'language': 'eng', 'dpi': 150, 'scale': 2400,
}


@pytest.mark.parametrize('outcome', ['success', 'failure', 'timeout'])
def test_ocr_scratch_removed_after_coordinator_exit(monkeypatch, tmp_path, outcome):
    record = tmp_path / 'scratch-path'
    body = 'OCR evidence'
    result = {
        'text': body,
        'locations': [{'kind': 'page', 'index': 1, 'start': 0, 'end': len(body)}],
        'provenance': {
            'adapter': 'local-tesseract', 'page': 1, 'language': 'eng',
            'confidence': 80, 'words': 2,
            'profile_sha256': hashlib.sha256(
                json.dumps(PROFILE, sort_keys=True, separators=(',', ':')).encode()
            ).hexdigest(),
        },
    }
    monkeypatch.setattr('tempfile.tempdir', str(tmp_path))
    code = (
        'import sys,tempfile,time;from pathlib import Path;'
        'fallback=tempfile.TemporaryDirectory(dir=sys.argv[3]) if not sys.argv[1] else None;'
        'd=Path(sys.argv[1] or fallback.name);'
        f'Path({str(record)!r}).write_text(str(d)+"|"+oct(d.stat().st_mode & 0o777));'
        '(d/"raster.png").write_bytes(b"private raster");'
        'time.sleep(60) if sys.argv[2]=="timeout" else None;'
        'sys.exit(1) if sys.argv[2]=="failure" else None;'
        f'print({json.dumps(result)!r})'
    )
    actual = ocr.subprocess.Popen

    def launch(command, **kwargs):
        assert kwargs['start_new_session'] is True
        # Older coordinators allocate scratch themselves. Keep that path
        # in the stub so the timeout regression also exercises the base.
        scratch = next(iter(command[6:]), '')
        return actual([sys.executable, '-c', code, scratch, outcome, str(tmp_path)], **kwargs)

    monkeypatch.setattr(ocr.subprocess, 'Popen', launch)
    monkeypatch.setattr(ocr, 'PARENT_SECONDS', 1)
    if outcome == 'success':
        assert ocr.extract_unit(tmp_path / 'unused.pdf', 1, PROFILE).evidence.text == body
    else:
        with pytest.raises(ExtractionError, match='parser_timeout' if outcome == 'timeout' else 'resource_limit'):
            ocr.extract_unit(tmp_path / 'unused.pdf', 1, PROFILE)
    scratch, mode = record.read_text().split('|')
    assert mode == '0o700'
    assert not Path(scratch).exists()


def test_ocr_scratch_allocation_failure_has_safe_error(monkeypatch, tmp_path):
    def fail(**_kwargs):
        raise OSError('private scratch location')

    monkeypatch.setattr(ocr, 'TemporaryDirectory', fail)
    with pytest.raises(ExtractionError, match='^parser_failed$') as error:
        ocr.extract_unit(tmp_path / 'unused.pdf', 1, PROFILE)
    assert 'private scratch location' not in str(error.value)
