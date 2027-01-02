# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""The offline handoff must bind one instance, preserve bytes and never overwrite."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import struct
import subprocess
import sys
from threading import Barrier
import zipfile

import pytest

from czero_app.agent_packages import mcp_url, package_name, plugin_payload, zip_bytes

ROOT = Path(__file__).parents[2]
PACKAGE = runpy.run_path(str(ROOT / 'scripts/package-chatgpt-plugin.py'))
DOCS = runpy.run_path(str(ROOT / 'scripts/documentation.py'))


def build(output, **kwargs):
    return PACKAGE['build'](kwargs.pop('url', 'https://knowledge.example.org/mcp'),
        kwargs.pop('connection', 'asdk_app_fixture'), kwargs.pop('name', 'acme-knowledge'), output, **kwargs)


def files(directory):
    return {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob('*') if p.is_file()}


def assert_package_checksums(directory):
    generated = files(directory)
    assert 'plugin.zip' in generated
    checksums = [line.split('  ', 1) for line in generated.pop('SHA256SUMS').decode().splitlines()]
    assert sorted(path for _, path in checksums) == sorted(generated)
    for digest, path in checksums:
        assert hashlib.sha256(generated[path]).hexdigest() == digest


def test_reproducible_archive_binding_checksums_and_web_dependencies(tmp_path):
    a, b = tmp_path/'a', tmp_path/'b'
    one, two = build(a), build(b)
    assert one['archive_sha256'] == two['archive_sha256']
    assert files(a) == files(b)
    with zipfile.ZipFile(a/'plugin.zip') as archive:
        payload = {n: archive.read(n) for n in archive.namelist()}
        assert list(payload) == sorted(payload)
        assert all(i.date_time == (1980,1,1,0,0,0) and i.external_attr >> 16 == 0o100644 for i in archive.infolist())
    assert b'compilation_assessment_complete' in payload['references/compiler.md']
    assert b'Bootstrap, daily and weekly' in payload['references/compiler.md']
    prefix='plugins/acme-knowledge/'
    assert payload == {n.removeprefix(prefix):v for n,v in files(a).items() if n.startswith(prefix)}
    assert 'plugin.json' in payload and '.app.json' in payload
    assert not any(n.startswith(('plugins/','.agents/')) for n in payload)
    assert_package_checksums(a)
    manifest = json.loads(payload['plugin.json'])
    extension = manifest['extensions']['com.openai']
    base = a/'plugins/acme-knowledge'
    binding = json.loads((base/extension['apps']).read_text())
    assert binding == {'apps': {'c0': {'id':'asdk_app_fixture','required':True}}}
    assert (base/extension['onboardingSkill']).is_file()
    assert not any(Path(n).name in ('mcp.json','.mcp.json') for n in payload)
    assert not any('mcpServers' in v.decode() for n,v in payload.items() if n.endswith('.json'))
    assert payload['LICENSE'] == (ROOT/'LICENSE').read_bytes()
    assert {name for name in payload if name.startswith('skills/') and name.endswith('/SKILL.md')} == {
        'skills/c0-setup/SKILL.md', 'skills/c0-research/SKILL.md',
        'skills/c0-maintain-knowledge/SKILL.md', 'skills/c0-projects/SKILL.md',
        'skills/c0-knowledge-compiler/SKILL.md'}
    assert b'project_get' in payload['skills/c0-projects/SKILL.md']
    assert manifest['version']=='1.11.0'
    research=payload['skills/c0-research/SKILL.md']
    assert all(name.encode() in research for name in ('source_document_outline_get','source_document_sections_get','source_document_references_get','context_bundle_get'))
    assert b'project_run_claim' in payload['references/projects.md']
    assert b'{{' not in payload['references/projects.md']
    market = json.loads((a/'.agents/plugins/marketplace.json').read_text())
    assert a.joinpath(market['plugins'][0]['source']['path']).resolve() == base
    assert DOCS['check']([str(p.relative_to(a)) for p in a.rglob('*.md')], root=a) > 0


@pytest.mark.parametrize('defect', ['missing-archive-entry', 'missing-archive-and-entry', 'missing-manifest', 'duplicate', 'empty', 'wrong-digest'])
def test_package_checksum_assertion_rejects_incomplete_or_invalid_manifest(tmp_path, defect):
    output = tmp_path / 'handoff'
    build(output)
    assert_package_checksums(output)

    checksums = output / 'SHA256SUMS'
    entries = checksums.read_text().splitlines(keepends=True)
    archive_entry = next(line for line in entries if line.endswith('  plugin.zip\n'))
    manifest_entry = next(line for line in entries if line.endswith('  plugins/acme-knowledge/plugin.json\n'))
    if defect in ('missing-archive-entry', 'missing-archive-and-entry'):
        entries.remove(archive_entry)
        if defect == 'missing-archive-and-entry':
            (output / 'plugin.zip').unlink()
    elif defect == 'missing-manifest':
        entries.remove(manifest_entry)
    elif defect == 'duplicate':
        entries.append(archive_entry)
    elif defect == 'empty':
        entries.clear()
    else:
        entries[entries.index(archive_entry)] = '0' * 64 + '  plugin.zip\n'

    checksums.write_text(''.join(entries))
    with pytest.raises(AssertionError):
        assert_package_checksums(output)


@pytest.mark.parametrize('host,slug', [
    pytest.param('c0.example.test', 'c0-example-test', id='ordinary'),
    pytest.param('docs-eu.example.test', 'docs-eu-example-test', id='single-hyphen'),
    pytest.param('docs--eu.example.test', 'docs-eu-example-test', id='double-hyphen'),
    pytest.param('xn--bcher-kva.example.test', 'xn-bcher-kva-example-test', id='ascii-idn'),
    pytest.param('a' * 28 + '--bc.example.test', 'a' * 28 + '-bc', id='double-hyphen-in-truncated-slug'),
    pytest.param('a' * 30 + '--b.example.test', 'a' * 30, id='truncated-trailing-hyphens'),
])
def test_hostname_package_identity_is_valid_and_instance_bound(host, slug):
    url = f'https://{host}/mcp'
    app_id = 'asdk_app_fixture'
    assert mcp_url(url) == url
    expected = f'c0-knowledge-{slug}-{hashlib.sha256(host.encode()).hexdigest()[:8]}'
    name = package_name(url)
    archive = zip_bytes(plugin_payload(url, app_id, name))
    # Keep historical valid names byte-for-byte, using the same inputs so
    # unrelated template edits do not change the identity comparison.
    assert archive == zip_bytes(plugin_payload(url, app_id, expected))
    with zipfile.ZipFile(BytesIO(archive)) as package:
        manifest = json.loads(package.read('plugin.json'))
        assert manifest['name'] == name == expected
        assert json.loads(package.read('.app.json')) == {'apps': {'c0': {'id': app_id, 'required': True}}}
        assert f'Canonical MCP URL: `{url}`'.encode() in package.read('references/instance.md')


def test_distinct_instance_never_reuses_other_binding(tmp_path):
    build(tmp_path/'a')
    build(tmp_path/'b', url='https://other.example.net/mcp', connection='plugin_connector_second', name='other-knowledge')
    a, b = files(tmp_path/'a'), files(tmp_path/'b')
    assert a['plugin.zip'] != b['plugin.zip']
    for path, content in b.items():
        assert b'knowledge.example.org' not in content and b'asdk_app_fixture' not in content
    assert json.loads(b['plugins/other-knowledge/.app.json'])['apps']['c0']['id'] == 'connector_second'
    assert b'https://other.example.net/mcp' in b['plugins/other-knowledge/references/instance.md']


@pytest.mark.parametrize('url', [
    'http://knowledge.example.org/mcp','https://user:secret@knowledge.example.org/mcp',
    'https://knowledge.example.org/mcp?token=x','https://knowledge.example.org/mcp#x',
    'https://knowledge.example.org/mcp?','https://knowledge.example.org/mcp#',
    'https://knowledge.example.org/czero/x/mcp','https://knowledge.example.org/mcp/',
    'https://127.00.0.1/mcp','https://localhost/mcp','https://127.0.0.1/mcp','https://[::1]/mcp',
    'https://knowledge.example.org:8443/mcp','https://-bad.example.org/mcp',
    'https://bad-.example.org/mcp','https://bad..example.org/mcp',
    'https://knowledge.example.org./mcp','https://Knowledge.example.org/mcp',
    'https://knowledge.example.org/\\mcp','https://knowledge.example.org/mcp\n',
])
def test_bad_url_is_rejected_before_any_output(tmp_path, url):
    with pytest.raises(ValueError): build(tmp_path/'output', url=url)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('connection', ['plugin_random','https://chatgpt.com/connector/x','asdk_app_','asdk_app_x\n','../connector_x'])
def test_invalid_registered_app_identity(tmp_path, connection):
    with pytest.raises(ValueError): build(tmp_path/'output', connection=connection)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('kind', ['directory','file','symlink','dangling'])
def test_existing_output_is_never_touched(tmp_path, kind):
    output=tmp_path/'output'
    if kind=='directory':
        output.mkdir(); (output/'draft').write_text('keep')
    elif kind=='file': output.write_text('keep')
    else:
        target=tmp_path/'target'
        if kind=='symlink': target.mkdir(); (target/'draft').write_text('keep')
        output.symlink_to(target, target_is_directory=True)
    before={str(p.relative_to(tmp_path)):p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    with pytest.raises(ValueError): build(output)
    assert before == {str(p.relative_to(tmp_path)):p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    assert output.exists() or output.is_symlink()


@pytest.mark.skipif(sys.platform != 'linux', reason='Linux inotify observes how the handoff first appears')
def test_cli_exposes_complete_handoff_in_one_publication_event(tmp_path):
    output = tmp_path / 'handoff'
    libc = ctypes.CDLL(None, use_errno=True)
    created, moved_to = 0x100, 0x80
    events_of_interest = created | moved_to
    fd = libc.inotify_init1(os.O_CLOEXEC | os.O_NONBLOCK)
    assert fd >= 0
    try:
        assert libc.inotify_add_watch(fd, os.fsencode(tmp_path), events_of_interest) >= 0
        result = subprocess.run(
            [sys.executable, '-B', str(ROOT / 'scripts/package-chatgpt-plugin.py'),
             '--mcp-url', 'https://knowledge.example.test/mcp', '--chatgpt-app-id', 'asdk_app_fixture',
             '--name', 'acme-knowledge', '--output', str(output)],
            text=True, capture_output=True, check=True, timeout=15,
        )
        events = os.read(fd, 65536)
    finally:
        os.close(fd)

    header = struct.Struct('iIII')
    appearances = []
    offset = 0
    while offset < len(events):
        _, mask, _, size = header.unpack_from(events, offset)
        offset += header.size
        name = events[offset:offset + size].partition(b'\0')[0]
        offset += size
        if name == os.fsencode(output.name):
            appearances.append(mask & events_of_interest)

    assert {path.name for path in output.iterdir()} == {
        '.agents', 'plugins', 'INSTALL.md', 'plugin.zip', 'SHA256SUMS',
    }
    assert_package_checksums(output)
    assert json.loads(result.stdout)['archive_sha256'] == hashlib.sha256((output / 'plugin.zip').read_bytes()).hexdigest()
    assert list(tmp_path.iterdir()) == [output]
    assert appearances == [moved_to]


def after_staged_checksums(monkeypatch, action):
    write_text = Path.write_text

    def write(path, *args, **kwargs):
        count = write_text(path, *args, **kwargs)
        if path.name == 'SHA256SUMS':
            action()
        return count

    monkeypatch.setattr(Path, 'write_text', write)


def test_competing_handoff_builders_leave_one_complete_winner(tmp_path, monkeypatch):
    output = tmp_path / 'handoff'
    ready = Barrier(2, timeout=10)
    after_staged_checksums(monkeypatch, ready.wait)

    winners = []
    failures = []
    with ThreadPoolExecutor(max_workers=2) as builders:
        pending = [builders.submit(build, output, name=name) for name in ('first-fixture', 'second-fixture')]
        for future in pending:
            try:
                winners.append(future.result(timeout=15))
            except FileExistsError as error:
                failures.append(error)

    assert len(failures) == 1
    winner, = winners
    with zipfile.ZipFile(output / 'plugin.zip') as archive:
        assert json.loads(archive.read('plugin.json'))['name'] == winner['name']
    assert [path.name for path in (output / 'plugins').iterdir()] == [winner['name']]
    assert_package_checksums(output)
    assert list(tmp_path.iterdir()) == [output]


def test_empty_handoff_destination_created_during_staging_is_never_replaced(tmp_path, monkeypatch):
    output = tmp_path / 'handoff'
    reserved = []

    def reserve_destination():
        output.mkdir()
        reserved.append(output.stat().st_ino)

    after_staged_checksums(monkeypatch, reserve_destination)
    with pytest.raises(FileExistsError):
        build(output)
    assert reserved == [output.stat().st_ino]
    assert not list(output.iterdir())
    assert list(tmp_path.iterdir()) == [output]


def test_handoff_failure_after_staging_leaves_no_final_directory(tmp_path, monkeypatch):
    output = tmp_path / 'handoff'

    def fail_before_publication():
        assert not output.exists()
        raise OSError('fixture interrupted before publication')

    after_staged_checksums(monkeypatch, fail_before_publication)
    with pytest.raises(OSError, match='interrupted before publication'):
        build(output)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize('failure', ['missing','symlink'])
def test_unsafe_template_preflight_has_no_partial_output(tmp_path, failure):
    template=tmp_path/'template';shutil.copytree(ROOT/'plugins/c0-knowledge',template)
    target=template/'skills/c0-setup/SKILL.md';target.unlink()
    if failure=='symlink': target.symlink_to(ROOT/'plugins/c0-knowledge/skills/c0-setup/SKILL.md')
    with pytest.raises(ValueError):build(tmp_path/'output',template=template)
    assert {p.name for p in tmp_path.iterdir()} == {'template'}


def test_cli_failure_does_not_echo_private_input(tmp_path):
    result=subprocess.run(['python3',str(ROOT/'scripts/package-chatgpt-plugin.py'),
        '--mcp-url','https://secret:private@knowledge.example.org/mcp','--chatgpt-app-id','asdk_app_fixture',
        '--name','acme-knowledge','--output',str(tmp_path/'output')],capture_output=True,text=True)
    assert result.returncode == 2 and 'private' not in result.stderr and not result.stdout


def test_model_input_is_only_generated_skills_and_references(tmp_path):
    result=build(tmp_path/'package')
    root=tmp_path/'package/plugins/acme-knowledge'
    loader=runpy.run_path(str(ROOT/'tests/evaluation/skill_input.py'))['load_plugin']
    (root/'grader-secret.txt').write_text('THIS_ORACLE_MUST_STAY_OUT')
    instructions, proof=loader(root)
    assert 'THIS_ORACLE_MUST_STAY_OUT' not in instructions
    expected={'plugin.json','.app.json',*runpy.run_path(str(ROOT/'tests/evaluation/skill_input.py'))['FILES']}
    assert set(proof['files'])==expected
    assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest for name,digest in proof['files'].items())
    assert proof['automatic_skill_activation_proven'] is False
    (root/'plugin.json').unlink()
    (root/'plugin.json').symlink_to(ROOT/'plugins/c0-knowledge/plugin.json')
    with pytest.raises(ValueError): loader(root)


def test_packaged_consolidation_explains_current_and_superseded_replay(tmp_path):
    output = tmp_path / 'handoff'
    build(output)
    with zipfile.ZipFile(output / 'plugin.zip') as archive:
        guide = archive.read('references/maintenance.md').decode()

    consolidation = ' '.join(guide.split('## Consolidation\n', 1)[1].split('\n## ', 1)[0].split()).lower()
    assert re.search(r'unchanged retry.*(?:same|original) key', consolidation)
    assert re.search(r'(?:whole|complete) result.*(?:revisions|members).*current', consolidation)
    assert re.search(r'superseded.*`content_superseded` \(410\)', consolidation)
    assert re.search(r'read.*reconcile.*current members.*(?:before|decid).*writ', consolidation)


def test_packaged_connection_guide_distinguishes_renewal_lifetimes(tmp_path):
    output = tmp_path / 'handoff'
    build(output)
    with zipfile.ZipFile(output / 'plugin.zip') as archive:
        guide = archive.read('references/connection.md').decode()
    labels = json.loads((ROOT / 'app/frontend/src/locales/en.json').read_text())
    paragraphs = [' '.join(p.split()) for p in guide.split('\n\n')]

    interactive = next((p.lower() for p in paragraphs if 'interactive connections' in p.lower()), '')
    assert 'access tokens are short-lived' in interactive
    assert re.search(r'renew.*(?:session|grant).*(?:idle|inactivity).*absolute', interactive)

    background = next((p for p in paragraphs if 'no fixed end date' in p), '')
    assert f"**{labels['consent']['background']}**" in background
    assert re.search(r'explicitly (?:authorize|consent)|separate consent', background, re.I)
    assert re.search(r'qualifying use.*(?:resets|renews).*inactivity', background, re.I)
    assert 'inactivity period shown on the consent page' in background
    assert 'while qualifying use continues' in background and 'access remains authorized' in background
    consent_help = labels['consent']['backgroundHelp']
    assert '{days}' in consent_help
    assert 'no fixed end date' in consent_help
    end_condition = consent_help.split('{days} days ', 1)[1].rstrip('.')
    assert end_condition in background
    assert not re.search(r'\b\d+[-\s]+(?:days?|weeks?|months?)\b', background)

    disconnect = next((p for p in paragraphs if f"**{labels['account']['disconnect']}**" in p), '')
    assert labels['account']['connections'] in disconnect
    assert re.search(r'(?:chosen|selected|that) connection', disconnect, re.I)


def test_standalone_memory_skill_is_deterministic_and_instance_specific():
    from czero_app.agent_packages import skill_payload, zip_bytes
    first = skill_payload('https://knowledge.example.org/mcp')
    second = skill_payload('https://other.example.net/mcp')
    assert set(first) == {'SKILL.md', 'agents/openai.yaml', 'LICENSE', 'references/compiler.md', 'references/scheduling.md'}
    assert zip_bytes(first) == zip_bytes(skill_payload('https://knowledge.example.org/mcp'))
    assert zip_bytes(first) != zip_bytes(second)
    for content in second.values():
        assert b'knowledge.example.org' not in content and b'{{' not in content
    frontmatter = second['SKILL.md'].decode().split('---', 2)[1]
    metadata = dict(line.split(': ', 1) for line in frontmatter.strip().splitlines())
    assert metadata['name'].startswith('c0-memory-other-example-net-') and len(metadata['name']) <= 64
    assert 'other.example.net' in metadata['description']
    assert b'https://other.example.net/mcp' in second['agents/openai.yaml']
    assert b'transport: "streamable_http"' in second['agents/openai.yaml']
    assert second['LICENSE'] == (ROOT/'LICENSE').read_bytes()


def test_private_starting_space_is_optional_and_validated(tmp_path):
    selected = 'a61ca63d-68d4-42a0-bc4a-a2c1d66cf149'
    build(tmp_path/'default')
    build(tmp_path/'selected', starting_space=selected, compact_search=True)
    for name in ('default', 'selected'):
        with zipfile.ZipFile(tmp_path/name/'plugin.zip') as archive:
            binding = archive.read('references/instance.md').decode()
            assert ('selects compact search' in binding) == (name == 'selected')
            assert (selected in binding) == (name == 'selected')
    with pytest.raises(ValueError):
        build(tmp_path/'bad', starting_space='invalid')
    assert not (tmp_path/'bad').exists()
