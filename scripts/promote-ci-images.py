#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Publish canonical main aliases only from a fully accepted immutable candidate."""
import json
import os
from pathlib import Path
import re
import subprocess

from ci_policy import classify, git_changes, verify_gate
from ci_release import automatic_tag_attempt

proof = json.loads(Path('ci-proof.json').read_text())
candidate = json.loads(Path('candidate-images.json').read_text())
verify_gate(proof, proof['source'], proof['base'], proof['diff_hash'], require_full=True)
assert candidate['source'] == proof['source']


def skip_main(current, reason, message):
    Path('main-publication.json').write_text(json.dumps({
        'source': proof['source'], 'publication_ref_commit': current,
        'canonical_aliases_verified': False, 'reason': reason,
    }, indent=2) + '\n')
    print(message)
    raise SystemExit(0)


def existing_aliases(repository, aliases):
    tags = json.loads(subprocess.check_output(['skopeo', 'list-tags', repository], text=True))['Tags']
    return [f'{repository}:{alias}' for alias in aliases if alias in tags]


def inspect_alias(destination):
    return json.loads(subprocess.check_output(['skopeo', 'inspect', destination], text=True))


tag = os.environ.get('C0_RELEASE_TAG', '')
if tag:
    if (tag in {'main', 'latest'} or tag.startswith('core-v')
            or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}', tag)):
        raise SystemExit('Invalid module release tag')
    reservation = automatic_tag_attempt(os.environ['GITHUB_REPOSITORY'], tag)
    if reservation is not None:
        run, attempt = reservation
        expected = f'ci-{proof["source"]}-{run}-{attempt}'
        if str(run) != os.environ['GITHUB_RUN_ID'] or candidate.get('tag') != expected:
            raise SystemExit(f'Use the accepted testing artifacts from Actions run {run}, attempt {attempt}')
    current = json.loads(subprocess.check_output(['gh', 'api', 'repos/'+os.environ['GITHUB_REPOSITORY']+
        '/commits/'+tag], text=True))['sha']
else:
    current = json.loads(subprocess.check_output(['gh', 'api', 'repos/'+os.environ['GITHUB_REPOSITORY']+
        '/git/ref/heads/main'], text=True))['object']['sha']
if current != proof['source']:
    if tag:
        raise SystemExit('Release tag changed: canonical publication blocked')
    # A lightweight documentation merge must not strand an in-flight accepted
    # runtime candidate. Its runtime/build tree remains exactly the accepted one.
    subprocess.run(['git', '-c', 'credential.helper=', '-c',
        'credential.helper=!gh auth git-credential', 'fetch', '--no-tags', 'origin', current], check=True)
    subprocess.run(['git', 'merge-base', '--is-ancestor', proof['source'], current], check=True)
    if classify(git_changes(proof['source'], current, pr=False))['kind'] != 'docs':
        skip_main(current, 'main_runtime_advanced', 'Main runtime advanced. Moving aliases were not published.')
    # A fully validated documentation descendant may already have published.
    # Keep any of its moving aliases, including an interrupted promotion.
    newer_sources = set(subprocess.check_output(
        ['git', 'rev-list', '--ancestry-path', f'{proof["source"]}..{current}'], text=True).splitlines())
    for image in candidate['images']:
        repository = 'docker://' + image['reference'].rsplit(':', 1)[0]
        for destination in existing_aliases(repository, ('main', 'latest')):
            labels = inspect_alias(destination).get('Labels') or {}
            if labels.get('org.opencontainers.image.revision') in newer_sources:
                skip_main(current, 'main_aliases_advanced', 'Moving aliases already include a newer accepted source.')


def verify_alias(destination, image):
    result = inspect_alias(destination)
    if result['Digest'] != image['digest'] or result['Labels']['org.opencontainers.image.revision'] != proof['source']:
        raise SystemExit(f'{destination} already points to a different image')


# Dependency aliases first, module last. The module itself keeps immutable
# candidate sibling tags; another main run cannot replace its tested inputs.
images = [*candidate['images'][1:], candidate['images'][0]]
existing = set()
if tag:
    # Preflight the entire version before making any registry changes. Failure
    # to list tags is different from a confirmed missing destination.
    for image in images:
        repository = 'docker://' + image['reference'].rsplit(':', 1)[0]
        for destination in existing_aliases(repository, (tag,)):
            verify_alias(destination, image)
            existing.add(destination)

for image in images:
    repository = 'docker://' + image['reference'].rsplit(':', 1)[0]
    for alias in ((tag,) if tag else ('main', 'latest')):
        destination = repository + ':' + alias
        if destination not in existing:
            subprocess.run(['skopeo', 'copy', '--all', '--preserve-digests',
                repository + '@' + image['digest'], destination], check=True)
    verify_alias(repository + ':' + (tag or 'main'), image)
Path('main-publication.json').write_text(json.dumps({'source': proof['source'], 'images': candidate['images'],
    'publication_ref_commit': current, 'documentation_descendant': current != proof['source'],
    'aliases': [tag] if tag else ['main', 'latest'], 'canonical_aliases_verified': True}, indent=2)+'\n')
print('Canonical aliases match fully accepted candidate identities')
