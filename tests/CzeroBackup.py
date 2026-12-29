# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Disposable backup setup; never return/log the generated encryption password."""
import json
import re
import shlex
from pathlib import Path
from uuid import uuid4

from robot.api.deco import keyword
from robot.libraries.BuiltIn import BuiltIn


def _snapshot_ids(ids, error):
    if (not isinstance(ids, list)
            or any(not isinstance(value, str) or not re.fullmatch(r'[0-9a-f]{64}', value) for value in ids)
            or len(set(ids)) != len(ids)):
        raise AssertionError(error)
    return ids


class CzeroBackup:
    @keyword
    def begin_disposable_backup_observer(self, module_id):
        ssh = BuiltIn().get_library_instance('SSHLibrary')
        ssh.put_file(str(Path(__file__).with_name('backup_observer.py')), '/tmp/czero-backup-observer.py', mode='0644')
        token = uuid4().hex
        background = 'python3 /tmp/czero-backup-observer.py observe ' + token + ' </dev/null >/dev/null 2>&1 &'
        _, rc = ssh.execute_command('runagent -m ' + shlex.quote(module_id) + ' sh -c ' + shlex.quote(background), return_rc=True, timeout='15 seconds')
        if rc: raise AssertionError('Cannot start disposable native backup observer')
        return token

    @keyword
    def verify_disposable_backup_observer(self, token):
        ssh = BuiltIn().get_library_instance('SSHLibrary')
        _, errors, rc = ssh.execute_command('python3 /tmp/czero-backup-observer.py verify ' + shlex.quote(token),
            return_stderr=True, return_rc=True, timeout='20 seconds')
        if rc:
            raise AssertionError('Disposable backup observation: ' + errors.strip())

    @keyword
    def create_disposable_backup(self, module_id, repository=None):
        builtin=BuiltIn()
        ssh=builtin.get_library_instance('SSHLibrary')
        previous=builtin.set_log_level('NONE')
        try:
            if repository is None:
                # Read only the public VPN address required by Core's cluster provider.
                address,rc=ssh.execute_command("runagent -m node python3 -c \"import agent,os; print(agent.redis_connect().hget('node/'+os.environ['NODE_ID']+'/vpn','ip_address'))\"",return_rc=True,timeout='180 seconds')
                if rc != 0: raise AssertionError('Cannot resolve disposable backup node')
                request={'provider':'cluster','name':'Czero disposable backup','url':'webdav:http://'+address.strip()+':4694','password':'','parameters':{}}
                output,rc=ssh.execute_command('api-cli run add-backup-repository --data '+shlex.quote(json.dumps(request)),return_rc=True,timeout='180 seconds')
                if rc != 0: raise AssertionError('Cannot create disposable backup destination')
                repository=json.loads(output)['id']
                builtin.set_global_variable('${backup_repository}',repository)
            output,rc=ssh.execute_command("runagent -m "+shlex.quote(module_id)+" python3 -c \"import os; print('czero/'+os.environ['MODULE_UUID'])\"",return_rc=True,timeout='180 seconds')
            if rc != 0: raise AssertionError('Cannot resolve disposable backup path')
            path=output.strip()
            request={'name':'Czero disposable backup','repository':repository,'schedule':'2099-01-01 00:00:00','retention':2,'instances':[module_id],'enabled':True}
            output,rc=ssh.execute_command('api-cli run add-backup --data '+shlex.quote(json.dumps(request)),return_rc=True,timeout='180 seconds')
            if rc != 0: raise AssertionError('Cannot create disposable backup schedule')
            backup_id=int(json.loads(output))
            return {'repository':repository,'backup_id':backup_id,'path':path}
        finally:
            builtin.set_log_level(previous)

    def _snapshot_probe(self, module_id, repository, path, podman_args, restic_args, result, error):
        builtin = BuiltIn()
        ssh = builtin.get_library_instance('SSHLibrary')
        code = ("import agent,json,subprocess; r=agent.redis_connect(privileged=True,use_replica=True); "
                f"p=agent.run_restic(r,{repository!r},{path!r},{podman_args!r},{restic_args!r},"
                "text=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True); "
                f"{result}")
        previous = builtin.set_log_level('NONE')
        try:
            output, _, rc = ssh.execute_command(
                'runagent -m ' + shlex.quote(module_id) + ' python3 -c ' + shlex.quote(code),
                return_stderr=True, return_rc=True, timeout='180 seconds')
            if rc != 0:
                raise AssertionError(error)
            return output
        finally:
            builtin.set_log_level(previous)

    @keyword
    def list_disposable_snapshot_ids(self, module_id, repository, path):
        error = 'Native backup snapshot inventory could not be verified'
        output = self._snapshot_probe(module_id, repository, path, [], ['snapshots', '--json'],
            "rows=json.loads(p.stdout); print(json.dumps([row['id'] for row in rows] if isinstance(rows,list) else None))",
            error)
        try:
            ids = json.loads(output)
        except ValueError:
            raise AssertionError(error) from None
        return _snapshot_ids(ids, error)

    @keyword
    def verify_disposable_snapshot(self, module_id, repository, path, previous_snapshot_ids,
                                   require_lets_encrypt: bool = False):
        previous_ids = _snapshot_ids(previous_snapshot_ids, 'Invalid pre-backup snapshot inventory')
        current_ids = self.list_disposable_snapshot_ids(module_id, repository, path)
        new_ids = set(current_ids).difference(previous_ids)
        if len(new_ids) != 1:
            raise AssertionError('Expected exactly one new native backup snapshot')
        snapshot_id, = new_ids
        if require_lets_encrypt:
            self._snapshot_probe(module_id, repository, path, ['--workdir=/srv'],
                ['dump', snapshot_id, 'state/environment'],
                "raise SystemExit(0 if 'CZERO_LETS_ENCRYPT=true' in p.stdout.splitlines() else 1)",
                'Native backup snapshot did not verify the enabled certificate preference')
        return snapshot_id
