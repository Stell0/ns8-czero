#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Build a private, per-instance web plugin source tree and reproducible archive."""
import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'app/src'))
from czero_app.agent_packages import TEMPLATE, mcp_url, app_id, json_bytes, plugin_payload, zip_bytes


def publish_directory(staging, output):
    """Make the complete directory visible in one operation without replacing a destination."""
    if os.name == 'nt':
        os.rename(staging, output)  # On Windows rename fails if the destination exists.
        return

    libc = ctypes.CDLL(None, use_errno=True)
    source, target = os.fsencode(staging), os.fsencode(output)
    if sys.platform == 'linux':
        at_fdcwd, rename_noreplace = -100, 1
        rename = getattr(libc, 'renameat2', None)
        arguments = (at_fdcwd, source, at_fdcwd, target, rename_noreplace)
        argument_types = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    elif sys.platform == 'darwin':
        rename_excl = 4
        rename = getattr(libc, 'renamex_np', None)
        arguments = (source, target, rename_excl)
        argument_types = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint)
    else:
        rename = None
    if rename is None:
        raise OSError(errno.ENOTSUP, 'Atomic no-replace directory rename is unavailable', str(output))
    rename.argtypes = argument_types
    rename.restype = ctypes.c_int
    if rename(*arguments) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(output))


def build(url, connection, name, output, *, template=TEMPLATE, license_file=ROOT / 'LICENSE', starting_space=None, compact_search=False):
    url, connection = mcp_url(url), app_id(connection)
    if not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*', name) or len(name) > 64:
        raise ValueError('Use a unique lowercase kebab-case plugin name, at most 64 characters')
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new output directory; existing output is never replaced')
    base = 'plugins/' + name + '/'
    payload = {base + path: content for path, content in plugin_payload(url, connection, name,
        template=template, license_file=license_file, starting_space=starting_space, compact_search=compact_search).items()}
    manifest = json.loads(payload[base + 'plugin.json'])
    payload['.agents/plugins/marketplace.json'] = json_bytes({
        'name': name + '-marketplace', 'interface': {'displayName': name},
        'plugins': [{'name': name, 'source': {'source': 'local', 'path': './plugins/' + name},
                     'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
                     'category': 'Productivity'}],
    })
    payload['INSTALL.md'] = (
        '# Private ChatGPT web package\n\n'
        f'Package: {name} {manifest["version"]}\n\n'
        f'Instance: `{url}`\n\n'
        f'Required registered app: `{connection}`\n\n'
        'First verify this URL/app association in ChatGPT and complete C0 CIMD approval '
        'and sign-in. Generation does not connect accounts or grant permissions.\n\n'
        '## Single-plugin upload\n\n'
        'Where ChatGPT offers a plugin archive upload, use plugin.zip. Its manifest, '
        'app reference and skills are at the archive root. Do not upload a ZIP of the '
        'whole marketplace tree: that is not a single plugin archive. Verify the '
        'imported app binding and all five skills before relying on the upload.\n\n'
        '## Individual/private setup\n\n'
        'In ChatGPT web, invoke Plugin Creator where your account permits it. Attach '
        'the packaged skill and reference files (or the source archive if the creator '
        'can inspect it). Ask it to create a private plugin from those instructions '
        'and include the exact registered C0 app above. Review the saved skills and '
        'app binding. Preserve all five distinct named skills and resolve their linked '
        'reference material if attachments are flattened or renamed. Install it and '
        'test in a new conversation. Do not assume ZIP '
        'attachment alone installs a plugin. Keep it private until verified.\n\n'
        '## Managed workspace setup\n\n'
        'Put the generated tree in an operator-controlled GitHub repository. A workspace '
        'admin uses Admin > Plugins > Add > Import marketplace with the repository URL '
        'and a reviewed commit. Use the generated root as Path if nested. Enable the '
        'required app for the intended test role; each user completes their own login. '
        'This tree references .app.json and contains no inline MCP declaration.\n\n'
        '## Acceptance\n\n'
        'Confirm the packaged skills are available in ChatGPT web, invoke c0-setup, '
        'check account/space, and research a known topic with original citations. '
        'If project tools are available, test a read-only `project_get` and missing-tool refusal without a fallback. Test permitted maintenance in an owned fixture and Reader denial. Record '
        'actual web evidence for both routes; directory/ZIP validation or desktop '
        'execution alone does not establish web readiness. No public submission is performed.\n'
    ).encode()
    parent = output.parent
    if not parent.is_dir() or parent.is_symlink():
        raise ValueError('Choose an existing non-symlink output parent')
    # A private directory on the destination filesystem is cleaned even when publication fails.
    with tempfile.TemporaryDirectory(prefix='.c0-plugin-', dir=parent) as scratch:
        staging = Path(scratch) / 'handoff'
        staging.mkdir(mode=0o700)
        for name_in_zip, content in sorted(payload.items()):
            destination = staging / name_in_zip
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            destination.chmod(0o644)
        archive = staging / 'plugin.zip'
        archive.write_bytes(zip_bytes({path.removeprefix(base): content
            for path, content in payload.items() if path.startswith(base)}))
        sums = {path: hashlib.sha256(content).hexdigest() for path, content in payload.items()}
        sums['plugin.zip'] = hashlib.sha256(archive.read_bytes()).hexdigest()
        (staging / 'SHA256SUMS').write_text(''.join(digest + '  ' + path + '\n' for path, digest in sorted(sums.items())))
        publish_directory(staging, output)
    return {'name': manifest['name'], 'version': manifest['version'],
            'archive_sha256': sums['plugin.zip'], 'output': str(output)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mcp-url', required=True)
    p.add_argument('--chatgpt-app-id', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--compact-search', action='store_true', help='Prefer compact evidence in this private package')
    p.add_argument('--starting-space', help='Explicit default research space UUID for this private package')
    args = p.parse_args()
    try:
        result = build(args.mcp_url, args.chatgpt_app_id, args.name, args.output, starting_space=args.starting_space,
                       compact_search=args.compact_search)
    except (ValueError, OSError, json.JSONDecodeError):
        p.exit(2, 'Package not created: check inputs, template and new output directory.\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
