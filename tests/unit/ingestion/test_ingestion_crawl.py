# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Run both full crawl entry paths with an independent synthetic GitHub API."""
import base64
import hashlib
import io
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
import pytest
from c0_ingest.errors import C0Error
from c0_ingest.jobs import init_job
from c0_ingest.state import atomic, digest, read
from github_vault.config import load, parser
from github_vault.discover import repository
from github_vault.scrape import scrape
from github_vault.models import validate
from github_vault.sync import sync


REPOSITORY = '/repos/acme/example-project'
DOCUMENT = b'# Example\n\nIndependent original GitHub evidence.\n'


@pytest.fixture
def github_crawl(tmp_path, monkeypatch):
    job = tmp_path / 'job'
    init_job(job)
    config = load(job / 'config/source.toml')
    config['github']['external_discovery'] = False
    calls = []
    repo = {'id': 7, 'full_name': 'acme/example-project', 'html_url': 'https://github.com/acme/example-project',
            'owner': {'id': 8, 'login': 'acme', 'type': 'Organization'}, 'private': False, 'visibility': 'public',
            'fork': False, 'archived': False, 'default_branch': 'main', 'stargazers_count': 0}
    detail = dict(repo)

    replies = {
        '/user': {'id': 1, 'login': 'alice'},
        '/orgs/acme/repos': [repo],
        REPOSITORY: detail,
        f'{REPOSITORY}/commits/main': {'sha': 'a' * 40},
        f'{REPOSITORY}/readme': {'path': 'README.md'},
        f'{REPOSITORY}/git/trees/' + 'a' * 40: {
            'tree': [{'type': 'blob', 'path': 'README.md', 'sha': 'b' * 40, 'size': len(DOCUMENT)}],
        },
        f'{REPOSITORY}/git/blobs/' + 'b' * 40: {
            'encoding': 'base64', 'content': base64.b64encode(DOCUMENT).decode(),
        },
        f'{REPOSITORY}/languages': {'Python': 10},
        f'{REPOSITORY}/commits': [{
            'sha': 'c' * 40, 'author': {'id': 1, 'login': 'alice', 'type': 'User', 'html_url': 'https://github.com/alice'},
            'html_url': 'https://github.com/acme/example-project/commit/' + 'c' * 40,
            'commit': {'author': {'date': '2025-01-01T00:00:00Z'}, 'committer': {'date': '2025-01-01T00:00:00Z'}},
        }],
        '/search/issues': {'items': [], 'total_count': 0, 'incomplete_results': False},
        '/search/commits': {'items': [], 'total_count': 0, 'incomplete_results': False},
    }

    def open_fixture(request, *, timeout):
        path = urlsplit(request.full_url).path
        calls.append((path, request.get_header('Authorization')))
        headers = {}
        if '_core_remaining' in replies:
            if replies['_core_remaining'] == 0:
                raise HTTPError(request.full_url, 403, 'Rate limit',
                                {'X-RateLimit-Remaining': '0', 'Retry-After': '120'}, None)
            replies['_core_remaining'] -= 1
            headers = {'X-RateLimit-Resource': 'core', 'X-RateLimit-Remaining': str(replies['_core_remaining'])}
        if path not in replies:
            pytest.fail('unexpected GitHub request ' + path)
        response = replies[path]
        if callable(response):
            response = response()
        if response is None:
            raise HTTPError(request.full_url, 404, 'Not Found', {}, None)
        stream = io.BytesIO(json.dumps(response).encode())
        stream.headers = headers
        return stream

    monkeypatch.setenv('GITHUB_TOKEN', 'synthetic-github-credential')
    monkeypatch.setattr('github_vault.github_client.open_url', open_fixture)

    def crawl(*, pilot=False, dry_run=False, limit_repos=1, max_requests=300, external_discovery=False):
        config['github']['external_discovery'] = external_discovery
        flags = ['--config', str(job / 'config/source.toml'), '--resume',
                 '--limit-repos', str(limit_repos), '--max-requests', str(max_requests)]
        if pilot:
            flags.append('--pilot')
        if dry_run:
            flags.append('--dry-run')
        return scrape(config, parser('fixture', 'scrape').parse_args(flags))

    return crawl, calls, replies, Path(config['paths']['snapshots'])


@pytest.mark.parametrize('pilot', [False, True])
def test_crawl_uses_configured_pilot_snapshot_hashes_and_resume(github_crawl, pilot):
    crawl, calls, _, snapshots = github_crawl
    first, code = crawl(pilot=pilot)
    assert code == 2 and first['status'] == 'partial'
    manifest, records = validate(first['snapshot'])
    assert manifest['counts']['repositories'] == 1 and manifest['counts']['documents'] == 1
    assert records['documents'][0]['sha256'] == hashlib.sha256(DOCUMENT).hexdigest()
    assert (Path(first['snapshot']) / records['documents'][0]['content_path']).read_bytes() == DOCUMENT
    assert records['people'][0]['login'] == 'alice'
    assert all(authorization is None for _, authorization in calls)
    assert any('/git/blobs/' in path for path, _ in calls)
    calls.clear()
    second, code = crawl(pilot=pilot)
    assert code == 2 and second['snapshot'] != first['snapshot']
    assert calls == [(REPOSITORY, None)]
    _, records = validate(second['snapshot'])
    assert (Path(second['snapshot']) / records['documents'][0]['content_path']).read_bytes() == DOCUMENT
    assert read(snapshots / 'latest.json')['snapshot_id'] == Path(second['snapshot']).name


@pytest.mark.parametrize(('decision', 'pilot'), [
    ('inaccessible', True), ('unknown_visibility', False), ('different_repository', True),
])
def test_resume_rechecks_public_identity_before_reading_or_admitting_repository_evidence(github_crawl, decision, pilot):
    crawl, calls, replies, _ = github_crawl
    first, _ = crawl(pilot=pilot)
    assert validate(first['snapshot'])[0]['counts']['documents'] == 1
    confirmed = replies[REPOSITORY].copy()
    if decision == 'inaccessible':
        replies[REPOSITORY] = None
    elif decision == 'unknown_visibility':
        del replies[REPOSITORY]['private']
        del replies[REPOSITORY]['visibility']
    else:
        replies[REPOSITORY]['id'] = 9
    calls.clear()

    second, code = crawl(pilot=pilot)

    manifest, records = validate(second['snapshot'])
    assert records['documents'] == records['contributions'] == records['people'] == []
    assert records['repositories'][0]['coverage'] == 'unavailable'
    assert manifest['errors'][0]['stage'] == 'public_repository_access'
    assert calls == [(REPOSITORY, None)]
    assert validate(first['snapshot'])[0]['counts']['documents'] == 1
    assert code == 1

    replies[REPOSITORY] = confirmed
    calls.clear()
    recovered, _ = crawl(pilot=pilot)
    assert validate(recovered['snapshot'])[0]['counts']['documents'] == 1
    assert calls == [(REPOSITORY, None)]


def test_resume_rebuilds_checkpoints_from_before_anonymous_collection(github_crawl):
    crawl, calls, replies, snapshots = github_crawl
    preview, _ = crawl(dry_run=True)
    work = snapshots.parent / 'state' / 'crawl' / digest(preview['scope'])[:20]
    inventory = 'https://api.github.com/orgs/acme/repos?per_page=100&type=public&sort=full_name&direction=asc'
    atomic(work / 'pages' / (digest(inventory) + '.json'), {'body': [], 'next': None})
    atomic(work / 'repos' / '7.json', {
        'repo': repository(replies[REPOSITORY], 'https://github.com/acme', ['acme']),
        'measurement_version': 2, 'documentation_version': 2,
        'documents': [], 'contributions': [], 'unlinked': [], 'people': [], 'errors': [],
    })

    result, _ = crawl()

    assert validate(result['snapshot'])[0]['counts']['documents'] == 1
    assert ('/orgs/acme/repos', None) in calls
    assert any('/git/blobs/' in path for path, _ in calls)


def add_repository(replies, name, repo_id, login, user_id, *, owner='acme'):
    path = f'/repos/{owner}/{name}'
    raw = {**replies[REPOSITORY], 'id': repo_id, 'full_name': f'{owner}/{name}',
           'html_url': f'https://github.com/{owner}/{name}', 'owner': {'id': 8, 'login': owner, 'type': 'Organization'}}
    replies[path] = raw
    for key, value in list(replies.items()):
        if key.startswith(REPOSITORY + '/'):
            replies[path + key.removeprefix(REPOSITORY)] = value
    commit = replies[f'{REPOSITORY}/commits'][0]
    replies[f'{path}/commits'] = [{**commit, 'html_url': f"{raw['html_url']}/commit/{commit['sha']}",
                                 'author': {'id': user_id, 'login': login, 'type': 'User',
                                            'html_url': f'https://github.com/{login}'}}]
    return path, raw


def test_root_checkpoint_people_only_include_admitted_repository_provenance(github_crawl):
    crawl, _, replies, _ = github_crawl
    _, second = add_repository(replies, 'other', 9, 'bob', 2)
    replies['/orgs/acme/repos'].append(second)
    before, _ = crawl(limit_repos=2)
    assert {p['login'] for p in validate(before['snapshot'])[1]['people']} == {'alice', 'bob'}
    replies[REPOSITORY] = None

    after, _ = crawl(limit_repos=2)

    _, records = validate(after['snapshot'])
    assert [p['login'] for p in records['people']] == ['bob']
    assert all('/acme/other/' in url for p in records['people'] for url in p['provenance'])


def test_changed_repository_identity_drops_staged_evidence(github_crawl):
    crawl, calls, replies, snapshots = github_crawl
    current = replies[REPOSITORY]
    decisions = iter([current, {**current, 'id': 99}])
    replies[REPOSITORY] = lambda: next(decisions)

    incomplete, _ = crawl()

    manifest, records = validate(incomplete['snapshot'])
    assert records['documents'] == records['contributions'] == records['people'] == []
    assert manifest['errors'][0]['stage'] == 'public_repository_access'
    assert not (snapshots / 'latest.json').exists()
    replies[REPOSITORY] = current
    calls.clear()
    recovered, _ = crawl()
    assert validate(recovered['snapshot'])[0]['counts']['documents'] == 1
    assert (f'{REPOSITORY}/commits/main', None) in calls
    assert any('/git/blobs/' in path for path, _ in calls)


def test_bounded_resume_prioritizes_unfinished_work_and_preserves_latest(github_crawl):
    crawl, calls, replies, snapshots = github_crawl
    second_path, second = add_repository(replies, 'other', 9, 'bob', 2)
    replies['/orgs/acme/repos'].append(second)
    first, _ = crawl(limit_repos=2, max_requests=11)
    assert validate(first['snapshot'])[0]['counts']['documents'] == 1
    assert not (snapshots / 'latest.json').exists()
    calls.clear()

    resumed, _ = crawl(limit_repos=2, max_requests=10)

    assert calls[0] == (second_path, None)
    assert [d['repo_id'] for d in validate(resumed['snapshot'])[1]['documents']] == [9]
    complete, _ = crawl(limit_repos=2)
    assert validate(complete['snapshot'])[0]['counts']['documents'] == 2
    partial, _ = crawl(limit_repos=2, max_requests=1)
    assert read(snapshots / 'latest.json')['snapshot_id'] == Path(complete['snapshot']).name
    config_path = snapshots.parents[1] / 'config/source.toml'
    args = parser('fixture', 'sync').parse_args([
        '--config', str(config_path), '--input', partial['snapshot'], '--apply',
    ])
    config = load(config_path)
    with pytest.raises(C0Error, match='diagnostic crawl'):
        sync(config, args)
    args.validate_only = True
    assert sync(config, args)[0]['status'] == 'validated'


def test_ordinary_partial_snapshot_retains_existing_sync_selection(github_crawl):
    crawl, _, replies, snapshots = github_crawl
    replies[f'{REPOSITORY}/languages'] = None

    result, _ = crawl()

    assert result['status'] == 'partial'
    manifest, _ = validate(result['snapshot'])
    assert manifest['errors'][0]['stage'] == 'documentation'
    assert read(snapshots / 'latest.json')['snapshot_id'] == manifest['snapshot_id']


def test_remote_core_quota_leaves_room_to_confirm_resumable_pages(github_crawl):
    crawl, calls, replies, snapshots = github_crawl
    replies['_core_remaining'] = 4
    partial, _ = crawl()
    assert partial['status'] == 'diagnostic'
    assert not (snapshots / 'latest.json').exists()
    assert calls == [('/orgs/acme/repos', None), (REPOSITORY, None),
                     (f'{REPOSITORY}/commits/main', None), (REPOSITORY, None)]

    calls.clear()
    replies['_core_remaining'] = 30
    result, _ = crawl()
    assert validate(result['snapshot'])[0]['counts']['documents'] == 1
    assert (f'{REPOSITORY}/commits/main', None) not in calls


@pytest.mark.parametrize('missing', [False, True])
def test_three_request_resumes_make_progress_past_readme_lookup(github_crawl, missing):
    crawl, calls, replies, snapshots = github_crawl
    inline_payload = 'synthetic README response content'
    readme_path = f'{REPOSITORY}/readme'
    if missing:
        replies[readme_path] = None
        replies[f'{REPOSITORY}/git/trees/' + 'a' * 40]['tree'][0]['path'] = 'docs/guide.md'
    else:
        replies[readme_path]['content'] = inline_payload

    for _ in range(10):
        result, code = crawl(max_requests=3)
        assert result['requests'] <= 3
        if code == 2:
            break

    assert code == 2
    assert validate(result['snapshot'])[0]['counts']['documents'] == 1
    assert calls.count((readme_path, None)) == 1
    cache_files = list((snapshots.parent / 'state' / 'crawl').rglob('*.json'))
    assert all(inline_payload not in path.read_text() for path in cache_files)


@pytest.mark.parametrize(('rejected', 'reason'), [
    (b'synthetic invalid UTF-8: \xff', 'not_utf8'),
    (b'synthetic binary marker: \x00', 'binary_or_potential_secret'),
])
def test_three_request_resumes_skip_rejected_blob_without_saving_its_body(github_crawl, rejected, reason):
    crawl, calls, replies, snapshots = github_crawl
    rejected_path = f'{REPOSITORY}/git/blobs/' + 'b' * 40
    accepted_sha = 'e' * 40
    encoded_rejection = base64.b64encode(rejected)
    replies[rejected_path] = {'encoding': 'base64', 'content': encoded_rejection.decode()}
    replies[f'{REPOSITORY}/git/blobs/{accepted_sha}'] = {
        'encoding': 'base64', 'content': base64.b64encode(DOCUMENT).decode(),
    }
    tree = replies[f'{REPOSITORY}/git/trees/' + 'a' * 40]['tree']
    tree[0]['size'] = len(rejected)
    tree.append({'type': 'blob', 'path': 'docs/guide.md', 'sha': accepted_sha, 'size': len(DOCUMENT)})

    for _ in range(12):
        result, code = crawl(max_requests=3)
        assert result['requests'] <= 3
        if code == 2:
            break

    assert code == 2
    _, records = validate(result['snapshot'])
    assert [(d['path'], d['sha256']) for d in records['documents']] == [
        ('docs/guide.md', hashlib.sha256(DOCUMENT).hexdigest()),
    ]
    assert records['repositories'][0]['documentation']['skipped'] == [{'path': 'README.md', 'reason': reason}]
    assert calls.count((rejected_path, None)) == 1
    for path in snapshots.parent.rglob('*'):
        if path.is_file():
            content = path.read_bytes()
            assert rejected not in content
            assert encoded_rejection not in content


def test_uncached_unavailable_pilot_preserves_latest_snapshot(github_crawl):
    crawl, calls, replies, snapshots = github_crawl
    previous, _ = crawl()
    replies[REPOSITORY] = None
    calls.clear()

    result, code = crawl(pilot=True)

    assert code == 1 and result['status'] == 'diagnostic'
    assert validate(result['snapshot'])[0]['publication'] == 'diagnostic'
    assert calls == [(REPOSITORY, None)]
    assert read(snapshots / 'latest.json')['snapshot_id'] == Path(previous['snapshot']).name


@pytest.mark.parametrize('alice_available', [True, False])
def test_external_checkpoint_replay_uses_current_person_frontier(github_crawl, alice_available):
    crawl, calls, replies, _ = github_crawl
    _, second = add_repository(replies, 'other', 9, 'bob', 2)
    path, external = add_repository(replies, 'community', 10, 'bob', 2, owner='outside')
    replies['/orgs/acme/repos'].append(second)
    for login in ('alice', 'bob'):
        replies[f'/users/{login}/repos'] = [external]
    alice = replies[f'{REPOSITORY}/commits'][0]
    replies[f'{path}/commits'].append({**alice, 'sha': 'd' * 40,
                                      'html_url': f"{external['html_url']}/commit/" + ('d' * 40)})
    confirmed = replies[REPOSITORY]
    if not alice_available:
        replies[REPOSITORY] = None
    before, _ = crawl(limit_repos=3, external_discovery=True)
    before_people = {1, 2} if alice_available else {2}
    assert {c['github_id'] for c in validate(before['snapshot'])[1]['contributions'] if c['repo_id'] == 10} == before_people
    replies[REPOSITORY] = None if alice_available else confirmed
    calls.clear()

    after, _ = crawl(limit_repos=3, external_discovery=True)

    records = validate(after['snapshot'])[1]
    after_people = {2} if alice_available else {1, 2}
    assert {c['github_id'] for c in records['contributions'] if c['repo_id'] == 10} == after_people
    assert (f'{path}/commits', None) not in calls
