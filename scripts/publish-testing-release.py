#!/usr/bin/env python3
# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Publish a numbered testing release from a fully accepted main merge."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from ci_policy import classify_source, push_diff_base, testing_release_on_push, verify_gate
from ci_release import AUTO_TAG_MESSAGE, automatic_tag_attempt

NUMBER = r'(0|[1-9][0-9]*)'
VERSION = re.compile(rf'{NUMBER}\.{NUMBER}\.{NUMBER}(?:-testing\.([1-9][0-9]*))?')
IMAGES = ('czero', 'czero-app', 'czero-postgres')


def version_key(tag):
    major, minor, patch, testing = VERSION.fullmatch(tag).groups()
    return int(major), int(minor), int(patch), testing is None, int(testing or 0)


def module_tags(remote):
    tags = {}
    for row in remote.splitlines():
        oid, ref = row.split('\t')
        name = ref.removeprefix('refs/tags/').removesuffix('^{}')
        if VERSION.fullmatch(name) and (name not in tags or ref.endswith('^{}')):
            tags[name] = oid
    return tags


def testing_tag(tags, source):
    versions = sorted((tag for tag in tags if VERSION.fullmatch(tag)), key=version_key)
    existing = [tag for tag in versions if tags[tag] == source]
    if any('-testing.' not in tag for tag in existing):
        return None
    if existing:
        return existing[-1]
    if not versions:
        return '0.1.0-testing.1'
    major, minor, patch, stable, testing = version_key(versions[-1])
    return f'{major}.{minor}.{patch + stable}-testing.{testing + 1}'


def output(*command):
    return subprocess.check_output(command, text=True)


def remote_tags():
    return module_tags(output('git', 'ls-remote', '--tags', 'origin'))


def release_record(repository, tag):
    result = subprocess.run(
        ['gh', 'api', f'repos/{repository}/releases/tags/{tag}'],
        capture_output=True, text=True,
    )
    if result.returncode and 'HTTP 404' in result.stderr:
        return None
    result.check_returncode()
    return json.loads(result.stdout)


def latest_published(repository, versions):
    for tag in sorted(versions, key=version_key, reverse=True):
        release = release_record(repository, tag)
        if release is not None and not release['draft']:
            return tag
    return None


def main():
    repository = os.environ['GITHUB_REPOSITORY']
    source = os.environ['GITHUB_SHA']
    proof = json.loads(Path('ci-proof.json').read_text())
    candidate = json.loads(Path('candidate-images.json').read_text())
    base = proof['base']
    actual = classify_source(base, source, pr=False)
    event = os.environ['GITHUB_EVENT_NAME']
    ref = os.environ['GITHUB_REF']
    run_id = int(os.environ['GITHUB_RUN_ID'])
    push = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    verify_gate(proof, source, base, actual['diff_hash'], require_full=True,
                native_required=actual['native_required'])
    if (proof['run_id'] != run_id or proof['event'] != event or proof['kind'] != actual['kind']
            or (push_diff_base(push.get('before')), push.get('after'), push.get('ref')) != (base, source, ref)
            or proof['testing_release'] is not True
            or not testing_release_on_push(repository, event, ref, actual)
            or output('git', 'rev-parse', 'HEAD').strip() != source):
        raise SystemExit('Testing publication requires this accepted main push')

    owner = repository.split('/')[0].lower()
    image_tag = candidate['tag']
    build = re.fullmatch(rf'ci-{source}-{run_id}-([1-9][0-9]*)', image_tag)
    if candidate['source'] != source or not build:
        raise SystemExit('Testing publication requires this run’s immutable images')
    build_attempt = int(build[1])
    expected_images = [f'ghcr.io/{owner}/{name}:{image_tag}' for name in IMAGES]
    images = candidate['images']
    if ([item['reference'] for item in images] != expected_images
            or images[0]['siblings'] != expected_images[1:]
            or any(item['revision'] != source or not re.fullmatch(r'sha256:[0-9a-f]{64}', item['digest'])
                   for item in images)):
        raise SystemExit('Invalid testing release image identities')

    tags = remote_tags()
    tag = testing_tag(tags, source)
    if tag is None:
        print('A stable module tag already covers this source')
        return
    newest = max(tags, key=version_key, default=None)
    if newest and tags[newest] != source:
        # Accepted runs can finish out of order. A reserved tag is not
        # evidence that a newer installable release actually exists.
        subprocess.run(['git', 'fetch', '--no-tags', 'origin', tags[newest]], check=True)
        ancestor = subprocess.run(['git', 'merge-base', '--is-ancestor', source, tags[newest]])
        if ancestor.returncode == 0:
            newer = (name for name in tags if tag not in tags or version_key(name) > version_key(tag))
            published = latest_published(repository, newer)
            if published and tags[published] != source and subprocess.run(
                    ['git', 'merge-base', '--is-ancestor', source, tags[published]]).returncode == 0:
                print(f'Testing release already superseded by {published}')
                return
            if tag not in tags:
                raise SystemExit(f'Newer reserved tag {newest} has not been published')
        else:
            subprocess.run(['git', 'merge-base', '--is-ancestor', tags[newest], source], check=True)

    if tag not in tags:
        tag_object = output(
            'gh', 'api', '--method', 'POST', f'repos/{repository}/git/tags',
            '-f', f'tag={tag}', '-f', f'message={AUTO_TAG_MESSAGE}{run_id} attempt {build_attempt}',
            '-f', f'object={source}', '-f', 'type=commit', '--jq', '.sha',
        ).strip()
        reservation = subprocess.run([
            'gh', 'api', '--method', 'POST', f'repos/{repository}/git/refs',
            '-f', f'ref=refs/tags/{tag}', '-f', f'sha={tag_object}',
        ], stdout=subprocess.DEVNULL)
        if remote_tags().get(tag) != source:
            reservation.check_returncode()
            raise SystemExit('Testing tag reservation differs from the accepted source')

    # A completed release remains immutable even if a new run rebuilt this source.
    release = release_record(repository, tag)
    if release is not None:
        if release['prerelease'] and not release['draft']:
            print(f'Testing release already published at {tag}')
            return
        raise SystemExit(f'Existing release {tag} requires maintainer review')

    reserved = automatic_tag_attempt(repository, tag)
    if reserved is None:
        print(f'Tag {tag} is reserved for manual publication')
        return
    if reserved != (run_id, build_attempt):
        run, attempt = reserved
        raise SystemExit(f'Use the accepted testing artifacts from Actions run {run}, attempt {attempt}')

    subprocess.run([sys.executable, 'scripts/promote-ci-images.py'], check=True,
                   env={**os.environ, 'C0_RELEASE_TAG': tag})

    if remote_tags().get(tag) != source or automatic_tag_attempt(repository, tag) != reserved:
        raise SystemExit('Testing tag reservation changed during image publication')

    notes = (
        'Testing release of C0 for NethServer 8. The source passed full acceptance '
        'on Debian and Rocky Linux.\n\n'
        f'Run this on the cluster leader, replacing `1` with the target node ID.\n\n'
        f'```sh\nadd-module ghcr.io/{owner}/czero:{tag} 1\n```\n\n'
        f'[Validation and image evidence](https://github.com/{repository}/actions/runs/{run_id}'
        f'/attempts/{proof["run_attempt"]})\n\nModule digest: `{images[0]["digest"]}`'
    )
    command = [
        'gh', 'release', 'create', tag, '--repo', repository, '--verify-tag', '--target', source,
        '--prerelease', '--latest=false', '--title', f'C0 {tag}', '--notes', notes,
    ]
    previous = latest_published(repository, (name for name in tags if version_key(name) < version_key(tag)))
    if previous:
        command.extend(['--generate-notes', '--notes-start-tag', previous])
    subprocess.run(command, check=True)


if __name__ == '__main__':
    main()
