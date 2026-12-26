# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).parents[2]
BASE, SHA = 'b' * 40, 'a' * 40


@pytest.fixture
def publisher(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    return runpy.run_path(str(ROOT / 'scripts/publish-testing-release.py'))


@pytest.mark.parametrize(('tags', 'expected'), [
    ({'core-v0.55.0': BASE}, '0.1.0-testing.1'),
    ({'0.1.0-testing.9': BASE, '0.1.0-testing.10': BASE,
      'core-v0.55.0': BASE}, '0.1.0-testing.11'),
    ({'0.1.3': BASE, '0.1.3-testing.10': BASE}, '0.1.4-testing.1'),
    ({'0.1.0-testing.2': SHA, '0.1.0-testing.1': BASE}, '0.1.0-testing.2'),
])
def test_testing_version_selection(publisher, tags, expected):
    select = publisher['testing_tag']
    assert select(tags, SHA) == expected


def test_never_releases_again_from_an_existing_stable_tag(publisher):
    select = publisher['testing_tag']
    assert select({'0.1.0': SHA}, SHA) is None


def test_tag_refs_peel_exact_source_and_ignore_other_tags(publisher):
    parse = publisher['module_tags']
    remote = f'{BASE}\trefs/tags/0.1.0-testing.2\n{SHA}\trefs/tags/0.1.0-testing.2^{{}}\n'
    remote += f'{BASE}\trefs/tags/core-v0.55.0\n{BASE}\trefs/tags/0.1.0-testing.01\n'
    assert parse(remote) == {'0.1.0-testing.2': SHA}


@pytest.mark.parametrize('scenario', ['resume', 'partial_conflict', 'competing_attempt', 'swapped_siblings'])
def test_numbered_promotion_checks_all_aliases_before_copying(tmp_path, monkeypatch, scenario):
    import json
    import subprocess
    from test_ci_policy import evidence

    tag = '0.1.0-testing.2'
    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    monkeypatch.setenv('C0_RELEASE_TAG', tag)
    monkeypatch.setenv('GITHUB_REPOSITORY', 'Stell0/ns8-czero')
    Path('ci-proof.json').write_text(json.dumps(evidence()))
    destinations = [f'docker://ghcr.io/stell0/{name}:{tag}' for name in ('czero', 'czero-app', 'czero-postgres')]
    expected = {destination: 'sha256:' + digit * 64 for destination, digit in zip(destinations, 'abc')}
    registry = {}
    if scenario == 'resume':
        registry[destinations[0]] = expected[destinations[0]]
    elif scenario == 'partial_conflict':
        registry[destinations[0]] = expected[destinations[1]]
    copies = []

    def select_candidate(digests):
        images = [{'reference': destination.removeprefix('docker://').rsplit(':', 1)[0] + ':ci-owned',
                   'digest': digests[destination]} for destination in destinations]
        Path('candidate-images.json').write_text(json.dumps({'source': SHA, 'images': images}))

    def output(args, **kwargs):
        if args[0] == 'gh':
            if '/git/ref/' in args[2]:
                return json.dumps({'object': {'type': 'commit'}})
            return json.dumps({'sha': SHA})
        if args[:2] == ['skopeo', 'list-tags']:
            names = [tag] if f'{args[-1]}:{tag}' in registry else []
            return json.dumps({'Tags': names})
        assert args[:2] == ['skopeo', 'inspect']
        return json.dumps({'Digest': registry[args[-1]], 'Labels': {'org.opencontainers.image.revision': SHA}})

    def run(args, **kwargs):
        assert args[:2] == ['skopeo', 'copy']
        copies.append(args[-1])
        registry[args[-1]] = args[-2].split('@')[1]
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, 'check_output', output)
    monkeypatch.setattr(subprocess, 'run', run)
    select_candidate(expected)
    if scenario in ('competing_attempt', 'swapped_siblings'):
        runpy.run_path(str(ROOT / 'scripts/promote-ci-images.py'))
        assert registry == expected
        copies.clear()
        if scenario == 'swapped_siblings':
            module, app, postgres = destinations
            select_candidate({module: expected[module], app: expected[postgres], postgres: expected[app]})
        else:
            select_candidate(dict.fromkeys(destinations, 'sha256:' + 'd' * 64))
    if scenario != 'resume':
        before = registry.copy()
        with pytest.raises(SystemExit, match='already points to a different image'):
            runpy.run_path(str(ROOT / 'scripts/promote-ci-images.py'))
        assert registry == before
        assert copies == []
    else:
        runpy.run_path(str(ROOT / 'scripts/promote-ci-images.py'))
        assert copies == destinations[1:]
        assert registry == expected


@pytest.mark.parametrize('tag', ['main', 'latest'])
def test_moving_aliases_cannot_be_module_release_tags(tmp_path, monkeypatch, tag):
    import json
    import subprocess
    from test_ci_policy import evidence

    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    monkeypatch.setenv('C0_RELEASE_TAG', tag)
    monkeypatch.setenv('GITHUB_REPOSITORY', 'example/ns8-czero')
    Path('ci-proof.json').write_text(json.dumps(evidence()))
    Path('candidate-images.json').write_text(json.dumps({'source': SHA, 'images': []}))

    def unexpected_command(*args, **kwargs):
        pytest.fail('Reserved aliases must be rejected before accessing GitHub or the registry')

    monkeypatch.setattr(subprocess, 'check_output', unexpected_command)
    with pytest.raises(SystemExit, match='Invalid module release tag'):
        runpy.run_path(str(ROOT / 'scripts/promote-ci-images.py'))


@pytest.mark.parametrize('scenario', [
    'new', 'resume', 'manual', 'published', 'failed_acceptance', 'wrong_attempt',
    'newer_reservation', 'newer_release',
])
def test_release_entry_point_requires_owned_tag_and_promotes_before_release(publisher, tmp_path, monkeypatch, scenario):
    import json
    import subprocess
    from test_ci_policy import evidence

    monkeypatch.chdir(tmp_path)
    repository = 'Stell0/ns8-czero'
    ref = 'refs/heads/main'
    event = Path('event.json')
    event.write_text(json.dumps({'before': BASE, 'after': SHA, 'ref': ref}))
    for name, value in {
        'GITHUB_REPOSITORY': repository, 'GITHUB_SHA': SHA, 'GITHUB_EVENT_NAME': 'push',
        'GITHUB_REF': ref, 'GITHUB_RUN_ID': '12', 'GITHUB_EVENT_PATH': str(event),
    }.items():
        monkeypatch.setenv(name, value)
    proof = {**evidence(), 'event': 'push', 'testing_release': True}
    if scenario == 'failed_acceptance':
        proof['native_verified'] = False
    Path('ci-proof.json').write_text(json.dumps(proof))
    image_tag = f'ci-{SHA}-12-1'
    refs = [f'ghcr.io/stell0/{name}:{image_tag}' for name in publisher['IMAGES']]
    images = [{'reference': name, 'digest': 'sha256:' + 'c' * 64, 'revision': SHA} for name in refs]
    images[0]['siblings'] = refs[1:]
    Path('candidate-images.json').write_text(json.dumps({'source': SHA, 'tag': image_tag, 'images': images}))

    version = '0.1.0-testing.1'
    tags = {} if scenario in {'new', 'failed_acceptance'} else {version: SHA}
    next_version = '0.1.0-testing.2'
    if scenario in {'newer_reservation', 'newer_release'}:
        tags[next_version] = 'e' * 40
    calls = []
    main = publisher['main']
    monkeypatch.setitem(main.__globals__, 'classify_source', lambda *a, **kw: {
        'diff_hash': proof['diff_hash'], 'kind': 'runtime', 'native_required': True,
        'paths': ['imageroot/apply.sh'],
    })
    monkeypatch.setitem(main.__globals__, 'remote_tags', lambda: tags.copy())
    monkeypatch.setitem(main.__globals__, 'release_record', lambda repo, tag: (
        {'prerelease': True, 'draft': False}
        if scenario == 'published' or (scenario == 'newer_release' and tag == next_version) else None
    ))
    monkeypatch.setitem(main.__globals__, 'automatic_tag_attempt', lambda repo, tag: (
        None if scenario == 'manual' else (12, 2 if scenario == 'wrong_attempt' else 1)
    ))

    def output(*args):
        if args[0] == 'git':
            assert args == ('git', 'rev-parse', 'HEAD')
            return SHA
        assert args[4] == f'repos/{repository}/git/tags'
        assert f'object={SHA}' in args and 'message=C0 automatic testing release from Actions run 12 attempt 1' in args
        calls.append('annotate')
        return 'd' * 40

    def run(args, **kwargs):
        if args[0] == 'git':
            assert args[1] == 'fetch' or args == ['git', 'merge-base', '--is-ancestor', SHA, 'e' * 40]
        elif args[:2] == ['gh', 'api']:
            assert f'ref=refs/tags/{version}' in args and 'sha=' + 'd' * 40 in args
            tags[version] = SHA
            calls.append('reserve')
        elif args[1] == 'scripts/promote-ci-images.py':
            assert tags[version] == SHA
            assert kwargs['env']['C0_RELEASE_TAG'] == version
            calls.append('images')
        else:
            assert args[:4] == ['gh', 'release', 'create', version]
            assert '--verify-tag' in args and '--prerelease' in args and '--latest=false' in args
            calls.append('release')
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setitem(main.__globals__, 'output', output)
    monkeypatch.setattr(subprocess, 'run', run)
    if scenario == 'failed_acceptance':
        with pytest.raises(ValueError, match='full_artifacts_not_verified'):
            main()
        assert calls == []
    elif scenario == 'wrong_attempt':
        with pytest.raises(SystemExit, match='Actions run 12, attempt 2'):
            main()
        assert calls == []
    else:
        main()
        assert calls == {
            'new': ['annotate', 'reserve', 'images', 'release'],
            'resume': ['images', 'release'],
            'manual': [],
            'published': [],
            'newer_reservation': ['images', 'release'],
            'newer_release': [],
        }[scenario]


@pytest.mark.parametrize('publisher_before', ['creation', 'missing', 'previous_commit'])
def test_new_main_push_keeps_its_diff_base_through_testing_publication(tmp_path, monkeypatch, publisher_before):
    import json
    import subprocess
    import sys

    monkeypatch.chdir(tmp_path)
    monkeypatch.syspath_prepend(str(ROOT / 'scripts'))
    from ci_policy import EMPTY_TREE, required_jobs

    def git(*args):
        return subprocess.check_output(['git', *args], text=True).strip()

    git('init', '-q', '--initial-branch=main')
    git('config', 'user.name', 'Fixture')
    git('config', 'user.email', 'fixture@example.test')
    git('config', 'commit.gpgsign', 'false')
    Path('runtime.py').write_text('pass\n')
    git('add', 'runtime.py')
    git('commit', '-qm', 'runtime')
    previous_commit = git('rev-parse', 'HEAD')
    Path('README.md').write_text('Documentation\n')
    git('add', 'README.md')
    git('commit', '-qm', 'documentation')
    source = git('rev-parse', 'HEAD')

    repository, ref = 'Stell0/ns8-czero', 'refs/heads/main'
    event_path = Path('event.json')
    event = {'before': '0' * 40, 'after': source, 'ref': ref}
    event_path.write_text(json.dumps(event))
    for key, value in {
        'GITHUB_REPOSITORY': repository, 'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF': ref,
        'GITHUB_EVENT_PATH': str(event_path), 'GITHUB_SHA': source, 'GITHUB_OUTPUT': 'output',
        'GITHUB_RUN_ID': '12', 'GITHUB_RUN_ATTEMPT': '1',
        'CI_NEEDS': json.dumps({job: {'result': 'success'} for job in required_jobs('runtime', 'full')}),
    }.items():
        monkeypatch.setenv(key, value)
    runpy.run_path(str(ROOT / 'scripts/select-ci.py'), run_name='__main__')

    build = f'ci-{source}-12-1'
    refs = [f'ghcr.io/stell0/{name}:{build}' for name in ('czero', 'czero-app', 'czero-postgres')]
    images = [{'reference': image, 'revision': source, 'digest': 'sha256:' + 'a' * 64} for image in refs]
    images[0]['siblings'] = refs[1:]
    Path('candidate-images.json').write_text(json.dumps({'source': source, 'tag': build, 'images': images}))
    Path('native-acceptance.json').write_text(json.dumps({'source': source, 'accepted': True}))
    runpy.run_path(str(ROOT / 'scripts/ci-gate.py'), run_name='__main__')
    proof = json.loads(Path('ci-proof.json').read_text())
    assert proof['base'] == EMPTY_TREE and proof['mode'] == 'full' and proof['testing_release'] is True

    if publisher_before == 'missing':
        event.pop('before')
    elif publisher_before == 'previous_commit':
        event['before'] = previous_commit
    event_path.write_text(json.dumps(event))

    tag = '0.1.0-testing.1'
    tag_object = 'd' * 40
    calls = []
    actual_run = subprocess.run

    def run(args, **kwargs):
        command = list(args)
        if command[0] == 'git' and command[1] in {'rev-parse', 'diff', 'hash-object'}:
            return actual_run(args, **kwargs)
        assert publisher_before == 'creation', command
        if command == ['git', 'ls-remote', '--tags', 'origin']:
            remote = f'{source}\trefs/tags/{tag}\n' if 'reserve' in calls else ''
            return subprocess.CompletedProcess(args, 0, stdout=remote)
        if command[:4] == ['gh', 'api', '--method', 'POST']:
            if command[4] == f'repos/{repository}/git/tags':
                assert f'object={source}' in command
                calls.append('annotate')
                return subprocess.CompletedProcess(args, 0, stdout=tag_object)
            assert command[4] == f'repos/{repository}/git/refs'
            assert f'ref=refs/tags/{tag}' in command and f'sha={tag_object}' in command
            calls.append('reserve')
        elif command == ['gh', 'api', f'repos/{repository}/releases/tags/{tag}']:
            return subprocess.CompletedProcess(args, 1, stderr='HTTP 404')
        elif command == ['gh', 'api', f'repos/{repository}/git/ref/tags/{tag}']:
            return subprocess.CompletedProcess(args, 0, stdout=json.dumps({
                'object': {'type': 'tag', 'sha': tag_object}}))
        elif command == ['gh', 'api', f'repos/{repository}/git/tags/{tag_object}']:
            message = 'C0 automatic testing release from Actions run 12 attempt 1'
            return subprocess.CompletedProcess(args, 0, stdout=json.dumps({'message': message}))
        elif command == [sys.executable, 'scripts/promote-ci-images.py']:
            assert kwargs['env']['C0_RELEASE_TAG'] == tag
            calls.append('images')
        else:
            assert command[:4] == ['gh', 'release', 'create', tag] and source in command
            calls.append('release')
        return subprocess.CompletedProcess(args, 0)

    monkeypatch.setattr(subprocess, 'run', run)
    publisher_path = str(ROOT / 'scripts/publish-testing-release.py')
    if publisher_before == 'creation':
        runpy.run_path(publisher_path, run_name='__main__')
        assert calls == ['annotate', 'reserve', 'images', 'release']
    else:
        with pytest.raises(SystemExit, match='Testing publication requires this accepted main push'):
            runpy.run_path(publisher_path, run_name='__main__')
        assert calls == []
