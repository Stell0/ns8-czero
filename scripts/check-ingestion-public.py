#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Check a complete contribution for common private artifacts; still review its diff."""
import argparse
import os
from pathlib import Path
import re
import stat
import subprocess
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 2 * 1024 * 1024
DIFF_OPTIONS = ('-z', '--no-renames', '--no-ext-diff', '--ignore-submodules=none', '--diff-filter=d')
SECRET = re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b|\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b')
LITERAL = re.compile(r'''["']?(?:access_token|refresh_token|client_secret|password)["']?\s*[:=]\s*["']([^"'\n]+)["']''', re.I)
URL = re.compile(r'https?://[^\s<>"\'`)]+')


def issues(path, text, forbidden=()):
    result = set()
    p = Path(path)
    if any(part in ('.local', '.cache') for part in p.parts) or p.name in ('.env', 'oauth.json', 'auth.json', 'credentials.json'):
        result.add('private artifact')
    if SECRET.search(text):
        result.add('credential-shaped material')
    for match in LITERAL.finditer(text):
        if not (path.startswith('tests/') and re.search(r'synthetic|fixture|unit-only|test-', match[1], re.I)):
            result.add('literal credential; inspect manually')
    for match in URL.finditer(text):
        try:
            url = urlsplit(match[0].rstrip('.,;'))
        except ValueError:
            result.add('malformed URL requires explicit review')
            continue
        if url.username or url.password:
            result.add('URL credentials')
        host = url.hostname or ''
        if url.path == '/mcp' and not any(host == suffix or host.endswith('.' + suffix) for suffix in ('example.org', 'example.com', 'example.net', 'example', 'test', 'invalid')):
            result.add('non-example instance URL')
    if any(value and value in text for value in forbidden):
        result.add('private value from operator denylist')
    return sorted(result)


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args], cwd=ROOT)


def git_versions(*revisions):
    records = git('diff', *DIFF_OPTIONS, '--raw', '--no-abbrev', *revisions, '--').split(b'\0')[:-1]
    for header, path in zip(records[::2], records[1::2], strict=True):
        _, mode, _, oid, _ = header.decode('ascii').split()
        data = None
        if mode in ('100644', '100755') and int(git('cat-file', '-s', oid)) <= MAX_FILE_BYTES:
            data = git('cat-file', 'blob', oid)
        yield os.fsdecode(path), data


def working_versions():
    tracked = git('diff', *DIFF_OPTIONS, '--name-only', '--')
    untracked = git('ls-files', '--others', '--exclude-standard', '-z')
    for relative in sorted(set(os.fsdecode(tracked + untracked).split('\0')) - {''}):
        path = ROOT / relative
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        data = None
        if stat.S_ISREG(info.st_mode) and info.st_size <= MAX_FILE_BYTES:
            with path.open('rb') as stream:
                data = stream.read(MAX_FILE_BYTES + 1)
        yield relative, data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base', default='origin/main', help='Verified original C0 main ref/full SHA')
    p.add_argument('--forbidden-file', type=Path, help='Private mode-0600 file: one value per line; values never printed')
    args = p.parse_args()
    base = git('rev-parse', '--verify', '--end-of-options', f'{args.base}^{{tree}}').decode().strip()
    head = git('rev-parse', '--verify', 'HEAD').decode().strip()
    forbidden = []
    if args.forbidden_file:
        if args.forbidden_file.stat().st_mode & 0o077:
            raise SystemExit('Private denylist must have mode 0600')
        forbidden = args.forbidden_file.read_text().splitlines()
    snapshots = ((f'committed {head}', git_versions(base, head)),
                 ('staged', git_versions('--cached', head)),
                 ('working tree', working_versions()))
    failures, checked = [], {}
    for scope, versions in snapshots:
        checked[scope] = 0
        for path, data in versions:
            checked[scope] += 1
            if data is None or len(data) > MAX_FILE_BYTES:
                problem = ['unexpected file type/size']
            else:
                try:
                    problem = issues(path, data.decode(), forbidden)
                except UnicodeError:
                    problem = ['binary input requires explicit review']
            if problem:
                failures.append((scope, path, problem))
    for scope, path, problem in failures:
        print(f'[{scope}] {path}: ' + '; '.join(problem))
    if failures:
        raise SystemExit('Public contribution needs privacy review; no private values printed')
    counts = ', '.join(f'{scope}: {count}' for scope, count in checked.items())
    print(f'Public contribution checks pass for {sum(checked.values())} file versions ({counts}); '
          'complete diff review is still required')


if __name__ == '__main__':
    main()
