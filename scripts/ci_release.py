# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Read the Actions attempt reserved by an automatic module tag."""
import json
import re
import subprocess

AUTO_TAG_MESSAGE = 'C0 automatic testing release from Actions run '


def automatic_tag_attempt(repository, tag):
    ref = json.loads(subprocess.check_output(
        ['gh', 'api', f'repos/{repository}/git/ref/tags/{tag}'], text=True,
    ))['object']
    if ref['type'] != 'tag':
        return None
    annotation = json.loads(subprocess.check_output(
        ['gh', 'api', f'repos/{repository}/git/tags/{ref["sha"]}'], text=True,
    ))['message'].strip()
    if not annotation.startswith(AUTO_TAG_MESSAGE):
        return None
    attempt = re.fullmatch(r'([1-9][0-9]*) attempt ([1-9][0-9]*)',
                           annotation.removeprefix(AUTO_TAG_MESSAGE))
    if not attempt:
        raise ValueError('Invalid automated testing tag annotation')
    return tuple(map(int, attempt.groups()))
