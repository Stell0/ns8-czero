# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the publisher's workflow steps against local release fixtures."""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
import yaml

ROOT=Path(__file__).resolve().parents[2]
WORKFLOW=yaml.safe_load((ROOT/'.github/workflows/publish-core.yml').read_text())


@pytest.mark.parametrize('tag,remote,accepted',[
    ('core-v0.37.0','checkout',True),
    ('core-v0.37.0','other',False),
    ('main','checkout',False),
    ('core-v0.37.0-testing.1','checkout',False),
    ('core-v0.37.0;exit 0','checkout',False),
])
def test_selected_tag_must_resolve_to_actual_checkout(tmp_path,tag,remote,accepted):
    subprocess.run(['git','init','-q',str(tmp_path)],check=True)
    subprocess.run(['git','-c','user.name=Fixture','-c','user.email=fixture@example.test',
        '-c','commit.gpgsign=false','commit','--allow-empty','-qm','Fixture'],cwd=tmp_path,check=True)
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=tmp_path,text=True).strip()
    executable=tmp_path/'bin';executable.mkdir()
    stub=executable/'gh';stub.write_text('#!/bin/sh\nprintf "%s\\n" "$MOCK_REMOTE_SOURCE"\n');stub.chmod(0o700)
    output=tmp_path/'output'
    step=next(s for s in WORKFLOW['jobs']['verify']['steps'] if s.get('id')=='source')
    environment={**os.environ,'PATH':str(executable)+os.pathsep+os.environ['PATH'],
        'CORE_TAG':tag,'GITHUB_REPOSITORY':'example/czero','GITHUB_OUTPUT':str(output),
        # Dispatch's workflow commit is deliberately different from Core source.
        'GITHUB_SHA':'b'*40,'MOCK_REMOTE_SOURCE':source if remote=='checkout' else 'c'*40}
    result=subprocess.run(['bash','-c',step['run']],cwd=tmp_path,env=environment,capture_output=True,text=True)
    assert (result.returncode==0) is accepted
    assert (output.read_text() if output.exists() else '')==(
        f'source={source}\ntag={tag}\n' if accepted else '')


def test_dispatch_preserves_native_checks_and_frozen_source_binding():
    verify=WORKFLOW['jobs']['verify'];steps=verify['steps']
    check=next(s for s in steps if s.get('name')=='Require verified source and matching version')
    assert '--source "$CORE_SOURCE" --full' in check['run']
    assert 'GITHUB_SHA="$CORE_SOURCE" GITHUB_REF_NAME="$CORE_TAG"' in check['run']
    runtime=next(i for i,s in enumerate(steps) if s.get('name')=='Install acceptance parser runtime')
    packaging=next(i for i,s in enumerate(steps) if s.get('name')=='Verify exact artifacts and packaged migrations')
    assert runtime<packaging
    assert all(package in steps[runtime]['run'] for package in (
        'poppler-utils','tesseract-ocr-eng','tesseract-ocr-ita','fonts-dejavu-core'))
    publish=next(s for s in WORKFLOW['jobs']['publish']['steps'] if s.get('name')=='Publish immutable Core artifacts')
    assert publish['env']['CORE_SOURCE']=='${{ needs.verify.outputs.source }}'
    assert publish['env']['CORE_TAG']=='${{ needs.verify.outputs.tag }}'
    assert 'test "$tag_commit" = "$CORE_SOURCE"' in publish['run']
    assert '--clobber' not in publish['run']
    assert 'cmp SHA256SUMS ../published/SHA256SUMS' in publish['run']


@pytest.fixture
def core_release(tmp_path):
    executable = tmp_path / 'bin'
    executable.mkdir()
    stub = executable / 'gh'
    stub.write_text(f'#!{sys.executable}\n' + """
from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
import shutil
import sys

args = sys.argv[1:]
root = Path(os.environ['MOCK_RELEASE_ROOT'])
release = root / 'release'
draft = root / 'draft'
if args[0] == 'api':
    print(os.environ['CORE_SOURCE'])
    sys.exit(0)
assert args[0] == 'release'
command = args[1]
assets = sorted(path.name for path in release.iterdir())
if command == 'view':
    if '--jq' in args:
        print(draft.read_text())
        if '.assets' in args[args.index('--jq') + 1]:
            print(*assets, sep='\\n')
elif command == 'download':
    patterns = [args[i + 1] for i, flag in enumerate(args) if flag == '--pattern']
    if patterns:
        assets = [asset for asset in assets if any(fnmatchcase(asset, p) for p in patterns)]
    if not assets:
        sys.exit('no assets to download')
    destination = Path(args[args.index('--dir') + 1])
    destination.mkdir(parents=True, exist_ok=True)
    for asset in assets:
        shutil.copyfile(release / asset, destination / asset)
else:
    with (root / 'writes').open('a') as log:
        log.write(json.dumps(args[1:]) + '\\n')
    if command == 'upload':
        assert draft.read_text() == 'true' and '--clobber' not in args
        files = args[args.index('--repo') + 2:]
        for file in files:
            path = Path(file)
            with (release / path.name).open('xb') as output:
                output.write(b'incomplete upload' if os.environ.get('MOCK_CORRUPT_UPLOAD')
                             else path.read_bytes())
    elif command == 'edit':
        assert '--draft=false' in args
        draft.write_text('false')
    else:
        sys.exit(f'unexpected release command: {command}')
""")
    stub.chmod(0o700)

    dist = tmp_path / 'dist'
    dist.mkdir()
    wheel = 'czero_core-0.37.0-py3-none-any.whl'
    archive = 'czero_core-0.37.0.tar.gz'
    (dist / wheel).write_bytes(b'wheel fixture')
    (dist / archive).write_bytes(b'archive fixture')
    with (dist / 'SHA256SUMS').open('w') as manifest:
        subprocess.run(['sha256sum', './' + wheel, './' + archive],
                       cwd=dist, stdout=manifest, check=True)
    verified = {path.name: path.read_bytes() for path in dist.iterdir()}
    release = tmp_path / 'release'
    release.mkdir()
    publish = next(s for s in WORKFLOW['jobs']['publish']['steps']
                   if s.get('name') == 'Publish immutable Core artifacts')

    def run(*, draft, missing=(), changed=(), corrupt_upload=False):
        (tmp_path / 'draft').write_text('true' if draft else 'false')
        (release / 'existing-notes.txt').write_bytes(b'preserved')
        for asset, body in verified.items():
            if asset not in missing:
                (release / asset).write_bytes(b'different bytes' if asset in changed else body)
        env = {**os.environ, 'PATH': str(executable) + os.pathsep + os.environ['PATH'],
               'MOCK_RELEASE_ROOT': str(tmp_path), 'CORE_SOURCE': 'a' * 40,
               'CORE_TAG': 'core-v0.37.0', 'GITHUB_REPOSITORY': 'example/czero'}
        if corrupt_upload:
            env['MOCK_CORRUPT_UPLOAD'] = '1'
        result = subprocess.run(['bash', '-c', publish['run']], cwd=tmp_path, env=env,
                                capture_output=True, text=True)
        log = tmp_path / 'writes'
        writes = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, writes, {path.name: path.read_bytes() for path in release.iterdir()}

    return run, verified


@pytest.mark.parametrize('missing', ['whl', 'tar.gz', 'SHA256SUMS', 'all'])
def test_core_draft_retry_uploads_only_missing_verified_assets(core_release, missing):
    run, verified = core_release
    absent = [name for name in verified if missing == 'all' or name.endswith(missing)]
    result, writes, assets = run(draft=True, missing=absent)
    assert result.returncode == 0, result.stderr
    assert [args[0] for args in writes] == ['upload', 'edit']
    assert {Path(path).name for path in writes[0][4:]} == set(absent)
    assert assets == {**verified, 'existing-notes.txt': b'preserved'}


@pytest.mark.parametrize('draft,missing,changed,successful', [
    (True, '', '', True),
    (True, 'whl', 'tar.gz', False),
    (True, 'whl', 'SHA256SUMS', False),
    (False, '', '', True),
    (False, 'whl', '', False),
    (False, '', 'tar.gz', False),
])
def test_core_release_verifies_existing_bytes_before_writing(
        core_release, draft, missing, changed, successful):
    run, verified = core_release
    absent = [name for name in verified if missing and name.endswith(missing)]
    different = [name for name in verified if changed and name.endswith(changed)]
    result, writes, assets = run(draft=draft, missing=absent, changed=different)
    assert (result.returncode == 0) == successful, result.stderr
    assert [args[0] for args in writes] == (['edit'] if draft and successful else [])
    assert assets == {
        'existing-notes.txt': b'preserved',
        **{asset: b'different bytes' if asset in different else body
           for asset, body in verified.items() if asset not in absent},
    }


def test_core_draft_retry_checks_uploaded_bytes_before_publish(core_release):
    run, verified = core_release
    wheel = next(asset for asset in verified if asset.endswith('.whl'))
    result, writes, assets = run(draft=True, missing=[wheel], corrupt_upload=True)
    assert result.returncode != 0
    assert [args[0] for args in writes] == ['upload']
    assert assets == {**verified, wheel: b'incomplete upload', 'existing-notes.txt': b'preserved'}
