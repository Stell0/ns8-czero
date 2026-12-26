# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the image build entry point with disposable checkouts and fake Buildah."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / 'build-images.sh'
BUILDER_IMAGE = re.compile(r'docker\.io/library/node:[\w.-]+')
UNRELATED_ID = 'f' * 64

FAKE_BUILDAH = r"""
import json
import os
from pathlib import Path
import shlex
import signal
import sys

command, *args = sys.argv[1:]
state_path = Path(os.environ['FAKE_BUILDAH_STATE'])
state = json.loads(state_path.read_text())
containers = state['containers']
events = state['events']
failure = os.environ.get('FAKE_BUILDAH_FAILURE')
status = 0

def identify(reference):
    return next(cid for cid, item in containers.items()
                if reference in (cid, item['name']))

def option(name):
    return args[args.index(name) + 1] if name in args else None

if command == 'containers':
    print(*(item['name'] for item in containers.values()), sep='\n')
elif command == 'from':
    image = args[-1]
    cid = f'{len(events) + 1:064x}'
    name = option('--name') or f'{image.split(":")[0].split("/")[-1]}-{cid[-4:]}'
    mounts = {}
    for index, value in enumerate(args):
        if value in ('-v', '--volume'):
            host, destination, _ = args[index + 1].split(':', 2)
            mounts[destination] = host
    containers[cid] = {'name': name, 'image': image, 'mounts': mounts}
    events.append({'command': command, 'id': cid, 'image': image, 'mounts': mounts})
    if cidfile := option('--cidfile'):
        Path(cidfile).write_text(cid)
    print(name)
    if image == 'scratch' and failure == 'scratch-from':
        status = 43
elif command == 'run':
    cid = identify(args[args.index('sh') - 1])
    builder = containers[cid]
    source = Path(builder['mounts']['/usr/src'])
    event = {'command': 'compile', 'id': cid, 'source': str(source), 'image': builder['image']}
    events.append(event)
    script = shlex.split(args[-1])
    if '--dest' in script:
        target = Path(script[script.index('--dest') + 1])
        mount = next(path for path in builder['mounts'] if target.is_relative_to(path))
        destination = Path(builder['mounts'][mount]) / target.relative_to(mount)
    else:
        destination = source / 'ui/dist'
    event['destination'] = str(destination)
    if failure != 'missing-output':
        destination.mkdir(parents=True, exist_ok=True)
        (destination / 'index.html').write_text(source.joinpath('checkout.txt').read_text() + '|' + builder['image'])
    if failure in ('compile', 'compile-and-cleanup'):
        status = 41
elif command == 'add':
    cid = identify(args[0])
    event = {'command': command, 'id': cid, 'destination': args[-1]}
    if args[-1] == '/ui':
        event['body'] = (Path(args[1]) / 'index.html').read_text()
        event['source'] = str(Path(args[1]).resolve())
    events.append(event)
    if failure and failure.startswith('assembly') and args[-1] == '/imageroot':
        status = 47
elif command in ('config', 'commit'):
    events.append({'command': command, 'arguments': args})
    if command == 'commit' and failure == 'commit':
        status = 49
elif command == 'rm':
    for reference in (value for value in args if value != '--'):
        cid = identify(reference)
        events.append({'command': command, 'id': cid})
        if failure in ('cleanup', 'assembly-and-cleanup', 'compile-and-cleanup'):
            status = 61
        else:
            del containers[cid]
elif command == 'build':
    events.append({'command': command, 'arguments': args})
else:
    sys.exit('unexpected Buildah operation')

state_path.write_text(json.dumps(state))
if command == 'run' and failure == 'termination':
    os.kill(os.getppid(), signal.SIGTERM)
if command == 'rm' and sum(event['command'] == 'rm' for event in events) == 1:
    if failure in ('cleanup-termination', 'assembly-and-cleanup-termination'):
        os.kill(os.getppid(), signal.SIGTERM)
    if failure == 'cleanup-interrupt':
        os.kill(os.getppid(), signal.SIGINT)
sys.exit(status)
"""


@pytest.fixture
def builds(tmp_path):
    source = SCRIPT.read_text()
    image = BUILDER_IMAGE.search(source)[0]
    binaries = tmp_path / 'bin'
    binaries.mkdir()
    scratch = tmp_path / 'temporary'
    scratch.mkdir()
    state = tmp_path / 'buildah.json'
    unrelated = {'name': 'unrelated-builder', 'image': 'unrelated-image', 'mounts': {}}
    state.write_text(json.dumps({'containers': {UNRELATED_ID: unrelated}, 'events': []}))

    def executable(name, content):
        script = binaries / name
        script.write_text(content)
        script.chmod(0o700)

    executable('buildah', f'#!{sys.executable}\n' + FAKE_BUILDAH)
    executable('go', '#!/bin/sh\nwhile [ "$1" != -o ]; do shift; done\nprintf resolver > "$2"\n')

    def checkout(label, selected_image=image):
        tree = tmp_path / label
        tree.mkdir()
        (tree / 'build-images.sh').write_text(source.replace(image, selected_image))
        (tree / 'checkout.txt').write_text(label)
        subprocess.run(['git', 'init', '-q', '--template=', str(tree)], check=True)
        subprocess.run(['git', 'add', '.'], cwd=tree, check=True)
        subprocess.run(['git', '-c', 'user.name=Build Fixture', '-c', 'user.email=fixture@example.test',
                        '-c', 'commit.gpgsign=false', '-c', 'core.hooksPath=/dev/null',
                        'commit', '-qm', 'Fixture checkout'], cwd=tree, check=True)
        legacy = tree / 'ui/dist'
        legacy.mkdir(parents=True)
        (legacy / 'index.html').write_text('legacy UI output')
        return tree

    def run(tree, *, failure='', revision=None):
        env = {**os.environ, 'PATH': str(binaries) + os.pathsep + os.environ['PATH'],
               'TMPDIR': str(scratch), 'FAKE_BUILDAH_STATE': str(state),
               'FAKE_BUILDAH_FAILURE': failure, 'CI': '', 'REPOBASE': 'example.invalid/build-fixture',
               'IMAGETAG': 'fixture', 'CZERO_CORE_SOURCE': 'released'}
        env.pop('GITHUB_SHA', None)
        if revision is not None:
            env['GITHUB_SHA'] = revision
        return subprocess.run(['bash', 'build-images.sh'], cwd=tree, env=env,
                              capture_output=True, text=True, timeout=20)

    return checkout, run, state, scratch, image


def test_build_uses_current_checkout_and_selected_node_image(builds):
    checkout, run, state, _, image = builds
    first = checkout('first worktree')
    second_image = 'docker.io/library/node:99.1.0-slim'
    second = checkout('other worktree', second_image)
    for tree in (first, second):
        result = run(tree)
        assert result.returncode == 0, result.stderr

    events = json.loads(state.read_text())['events']
    compiled = [event for event in events if event['command'] == 'compile']
    packaged = [event for event in events if event.get('destination') == '/ui']
    assert [(event['source'], event['image']) for event in compiled] == [
        (str(first), image), (str(second), second_image),
    ]
    assert [event['body'] for event in packaged] == [first.name + '|' + image, second.name + '|' + second_image]
    assert [event['source'] for event in packaged] == [event['destination'] for event in compiled]
    assert all((tree / 'ui/dist/index.html').read_text() == 'legacy UI output' for tree in (first, second))


@pytest.mark.parametrize('failure,expected_status', [
    ('', 0), ('compile', 41), ('scratch-from', 43), ('assembly', 47), ('commit', 49), ('termination', 143),
])
def test_build_removes_only_its_working_containers(builds, failure, expected_status):
    checkout, run, state, scratch, _ = builds
    tree = checkout('working container test')
    result = run(tree, failure=failure)
    assert result.returncode == expected_status, result.stderr
    records = json.loads(state.read_text())
    assert set(records['containers']) == {UNRELATED_ID}
    created = [event['id'] for event in records['events'] if event['command'] == 'from']
    removed = [event['id'] for event in records['events'] if event['command'] == 'rm']
    assert removed and set(removed) == set(created)
    assert not list(scratch.iterdir())


def test_legacy_named_builder_remains_owned_by_its_original_checkout(builds):
    checkout, run, state, _, image = builds
    legacy = checkout('legacy worktree')
    current = checkout('current worktree')
    records = json.loads(state.read_text())
    old_builder = {'name': 'nodebuilder-czero', 'image': 'legacy-node',
                   'mounts': {'/usr/src': str(legacy)}}
    records['containers'][UNRELATED_ID] = old_builder
    state.write_text(json.dumps(records))

    result = run(current)
    assert result.returncode == 0, result.stderr
    records = json.loads(state.read_text())
    assert records['containers'] == {UNRELATED_ID: old_builder}
    compile_event = next(event for event in records['events'] if event['command'] == 'compile')
    assert compile_event['source'] == str(current)
    assert compile_event['image'] == image
    assert (legacy / 'ui/dist/index.html').read_text() == 'legacy UI output'


def test_success_without_new_ui_cannot_package_prior_output(builds):
    checkout, run, state, scratch, _ = builds
    tree = checkout('missing build output')
    result = run(tree, failure='missing-output')
    assert result.returncode != 0
    records = json.loads(state.read_text())
    assert all(event.get('destination') != '/ui' and event['command'] != 'commit'
               for event in records['events'])
    assert set(records['containers']) == {UNRELATED_ID}
    assert (tree / 'ui/dist/index.html').read_text() == 'legacy UI output'
    assert not list(scratch.iterdir())


@pytest.mark.parametrize('failure,expected_status', [
    ('cleanup', 61), ('compile-and-cleanup', 41), ('assembly-and-cleanup', 47),
])
def test_cleanup_failure_does_not_replace_build_failure_status(builds, failure, expected_status):
    checkout, run, state, scratch, _ = builds
    result = run(checkout('cleanup error test'), failure=failure)
    assert result.returncode == expected_status, result.stderr
    records = json.loads(state.read_text())
    created = {event['id'] for event in records['events'] if event['command'] == 'from'}
    removed = {event['id'] for event in records['events'] if event['command'] == 'rm'}
    assert removed == created
    assert not list(scratch.iterdir())


@pytest.mark.parametrize('failure,expected_status', [
    ('cleanup-termination', 143), ('assembly-and-cleanup-termination', 47), ('cleanup-interrupt', 130),
])
def test_cleanup_finishes_if_signalled_during_first_removal(builds, failure, expected_status):
    checkout, run, state, scratch, _ = builds
    result = run(checkout('signalled cleanup test'), failure=failure)
    assert result.returncode == expected_status, result.stderr
    records = json.loads(state.read_text())
    assert set(records['containers']) == {UNRELATED_ID}
    assert len([event for event in records['events'] if event['command'] == 'rm']) == 2
    assert not list(scratch.iterdir())


def test_mismatching_ci_revision_fails_before_building_images(builds):
    checkout, run, state, _, _ = builds
    result = run(checkout('revision mismatch'), revision='a' * 40)
    assert result.returncode != 0
    assert not json.loads(state.read_text())['events']
