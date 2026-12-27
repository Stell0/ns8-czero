# Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
"""Explicit private-job CLI; no scheduler, migration or interactive auth fallback."""
import argparse
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import sys
from uuid import uuid4

from c0_ingest.auth import locked, login, disconnect
from c0_ingest.cli import bind_account
from c0_ingest.client import C0
from c0_ingest.config import connection_settings
from c0_ingest.errors import C0Error
from c0_ingest.jobs import check_job
from c0_ingest.state import atomic, encoded, read, safe_path
from github_vault.github_client import GitHub, GitHubError
from .adapters import collect, safe_read
from .model import load_config, Item, Batch, now, sha
from .workflow import SourceWorkflow
from .agent_packages import save_package
from .reports import save_report,validate_plan
from .maintenance import check_release,validate_release_plan
from .private_sources import load_authorization,require_snapshot_permission
from .publish import approved, listing, publication_parts, sync_part, verify, prior_receipt, locate, save_snapshot


SCAN_MANIFEST_MAX_BYTES = 4 * 1024 * 1024


def save_scan(directory,batches,*,prepared=False):
    if prepared:
        from .website_state import prepared_scan
        prepared_scan(directory)
    elif directory.exists():raise C0Error('scan_identity_already_exists')
    manifest={'schema_version':1,'created_at':now(),'sources':[]}
    payloads=[]
    for connector,batch in batches:
        entries=[]
        for index,item in enumerate(batch.items):
            name=connector['id']+'-'+str(index)+'.bin'
            payloads.append((directory/name,item.content))
            entries.append({**item.metadata(),'path':name})
        manifest['sources'].append({'connector_id':connector['id'],'definition_hash':sha(connector),'adapter':connector['adapter'],
            'items':entries,'status':batch.status,'errors':batch.errors,'cursor':batch.cursor,'retry_after':batch.retry_after,'attempted':batch.attempted})
    data=encoded(manifest)+b'\n'
    if len(data)>SCAN_MANIFEST_MAX_BYTES:raise C0Error('scan_manifest_too_large')
    if not prepared:directory.mkdir(parents=True,mode=0o700)
    for path,body in payloads:atomic(path,body)
    manifest=_validate_scan(directory,json.loads(data))
    # Website recovery treats this file as the marker for a fully staged scan.
    atomic(directory/'manifest.json',data)
    return manifest


def load_scan(directory):
    path=directory/'manifest.json'
    if path.stat().st_size>SCAN_MANIFEST_MAX_BYTES:raise C0Error('scan_manifest_too_large')
    return _validate_scan(directory,json.loads(safe_read(directory,'manifest.json',SCAN_MANIFEST_MAX_BYTES)))


def _validate_scan(directory,manifest):
    if manifest.get('schema_version')!=1 or len(manifest['sources'])>100:
        raise C0Error('invalid_scan_manifest')
    total=0
    for source in manifest['sources']:
        for entry in source['items']:
            target=safe_path(directory,entry['path'])
            if target.is_symlink() or target.stat().st_size>16*1024*1024:
                raise C0Error('invalid_scan_content')
            content=safe_read(directory,entry['path'],16*1024*1024);total+=len(content)
            if total>64*1024*1024 or sha(content)!=entry['content_hash']:
                raise C0Error('scan_content_hash_or_limit_mismatch')
    return manifest


def item_from(directory,entry,connector):
    return Item(connector,entry['external_id'],entry['title'],safe_read(directory,entry['path'],16*1024*1024),
        entry['media_type'],entry['original_url'],entry['canonical_url'],entry['published_at'],entry['updated_at'],
        entry['retrieved_at'],entry['provenance'])


def connector_status(client,definition,batch,verified,discovered,verified_receipt_ids=None):
    existing=[r for r in listing(client,'project_records_list','objects',kind='connector_sync_v1') if r['data']['connector_id']==definition['id']]
    if len(existing)>1:raise C0Error('ambiguous_connector_state')
    status='complete' if batch.status=='complete' and verified==discovered else 'partial'
    cursor=json.dumps(batch.cursor,sort_keys=True,separators=(',',':'))
    data={'connector_id':definition['id'],'definition_hash':sha(definition),'last_attempt_at':now(),'last_success_at':'',
        'status':status,'last_error':batch.errors[0] if batch.errors else '', 'retry_after':batch.retry_after,'attempt_count':0,
        'remote_cursor':cursor,'progress_cursor':cursor,
        'verified_items':verified,'discovered_items':discovered}
    return client.call('project_connector_status_set',data={'data':data,'verified_receipt_ids':verified_receipt_ids or [],
        'expected_revision':existing[0]['revision'] if existing else 0,'idempotency_key':sha(['connector-status',data])})


def _verify_completed_coverage(publisher,definition,batch,verified,discovered):
    run=publisher.run
    if batch.status!='complete' or verified!=discovered or not run['result_refs']:
        raise C0Error('completed_source_coverage_missing')
    coverage=publisher.call('project_record_get',kind='connector_sync_v1',identity=definition['id'])
    saved=coverage['data']
    cursor=json.dumps(batch.cursor,sort_keys=True,separators=(',',':'))
    attempt=datetime.fromisoformat(saved['last_attempt_at'])
    if (coverage['type_name']!='c0_project_connector_sync_v1' or coverage['id'] not in run['result_refs']
            or saved['connector_id']!=definition['id'] or saved['definition_hash']!=sha(definition)
            or saved['status']!='complete' or saved['verified_items']!=verified or saved['discovered_items']!=discovered
            or saved['progress_cursor']!=cursor or saved['remote_cursor']!=cursor
            or not datetime.fromisoformat(run['started_at'])<=attempt<=datetime.fromisoformat(run['finished_at'])):
        raise C0Error('completed_source_coverage_mismatch')


def bootstrap(client,config,authorization_ref):
    current=client.call('project_get');manifest=current['data']['manifest'];writes=[]
    existing=listing(client,'project_records_list','objects',kind='connector_v1')
    for definition in config['sources']:
        previous=next((r for r in existing if r['data']['connector_id']==definition['id']),None)
        if previous and previous['data']['definition_hash']==sha(definition):continue
        result=client.call('project_connector_set',data={'definition':definition,'authorization_ref':authorization_ref,
            'expected_revision':previous['revision'] if previous else 0,
            'idempotency_key':sha(['source-approval',sha(definition),previous['revision'] if previous else 0])})
        writes.append(result['id'])
    identifiers=sorted(set(manifest['connector_ids'])|{d['id'] for d in config['sources']})
    if identifiers!=manifest['connector_ids']:
        result=client.call('project_configure',data={'manifest':{**manifest,'connector_ids':identifiers},
            'expected_revision':current['revision'],'authorization_ref':authorization_ref,
            'idempotency_key':sha(['source-configure',current['revision'],identifiers])})
        writes.append(result['id'])
    return {'status':'SAVED','resource_ids':writes,'connectors':len(config['sources'])}


def state_directory(job,relative='data/c0-projects'):
    parts=Path(relative).parts
    if len(parts)<2 or parts[0]!='data':raise C0Error('state_directory_requires_private_data_subdirectory')
    candidate=job/relative
    if any(path.is_symlink() for path in (candidate,*candidate.parents)):
        raise C0Error('unsafe_private_state_path')
    return safe_path(job,relative)


def _load_selected_scan(state,latest):
    if not latest:raise C0Error('no_saved_scan_to_resume')
    directory=Path(latest['directory'])
    if not directory.resolve().is_relative_to(state.resolve()) or directory.is_symlink():raise C0Error('unsafe_scan_binding')
    manifest=load_scan(directory)
    if sha(manifest)!=latest['manifest_hash']:raise C0Error('scan_manifest_hash_mismatch')
    return directory,manifest


def run(args, *, client_factory=C0):
    if args.group=='wikiplant':
        from .legacy import validate_snapshot
        if args.operation!='validate' or not args.input or not args.output or args.apply:raise C0Error('offline_legacy_validation_requires_input_output')
        result=validate_snapshot(args.input,args.output,max_files=args.max_records,max_bytes=args.max_bytes)
        return result,0 if result['status']=='VALIDATED' else 2
    if args.group=='export' and args.operation=='static':
        from .static_export import export_static
        from .formats import load_data
        if not args.input or not args.output or not args.selection or args.apply:raise C0Error('explicit_offline_static_selection_required')
        selection=load_data(safe_read(args.selection.parent,args.selection.name,65536).decode(),args.selection.suffix.lstrip('.'))
        return export_static(args.input,selection,args.output),0
    if args.group=='export' and args.operation=='verify':
        from .exporting import verify_export
        if not args.input or args.apply:raise C0Error('offline_export_validation_requires_input')
        return verify_export(args.input),0
    if not args.config:raise C0Error('explicit_project_configuration_required')
    config=load_config(args.config,allow_empty_sources=args.group=='project') # Validate before network.
    private_authorizations=load_authorization(getattr(args,'private_github_authorization',None),config)
    if args.group=='project' and args.operation=='export':
        from .exporting import validate_export_limits
        validate_export_limits(args.max_records,args.max_bytes)
        if not args.output or args.apply or args.output.exists() or any(path.is_symlink() for path in (args.output,*args.output.absolute().parents)):
            raise C0Error('exclusive_private_export_output_required')
    report_plan=None
    if args.group=='project' and args.operation=='report':
        if args.dry_run or not args.apply or not args.input:raise C0Error('explicit_report_plan_and_apply_required')
        if args.input.is_symlink() or args.input.stat().st_size>262144:raise C0Error('invalid_report_input_file')
        report_plan=validate_plan(json.loads(args.input.read_text()))
    release_plan=None
    if args.group=='project' and args.operation=='release-check':
        if not args.input or (not args.apply and not args.dry_run) or (args.apply and args.dry_run):raise C0Error('explicit_release_plan_and_mode_required')
        if args.input.is_symlink() or args.input.stat().st_size>16384:raise C0Error('invalid_release_input_file')
        release_plan=validate_release_plan(json.loads(args.input.read_text()))
    job=(args.job or (args.config.parent.parent if args.config.parent.name=='config' else args.config.parent)).absolute()
    if args.operation=='validate':return {'status':'validated','connectors':len(config['sources']),'writes_c0':0},0
    check_job(job)
    connection=connection_settings(job)
    if connection['space_id']!=config['project_space_id'] or connection['url']!=config['server_url']:
        raise C0Error('configured_instance_or_space_binding_mismatch')
    state=state_directory(job,getattr(args,'state_directory','data/c0-projects'))
    if (job/'data').is_symlink() or state.is_symlink():raise C0Error('unsafe_private_state_path')
    state.mkdir(parents=True,exist_ok=True,mode=0o700)
    with locked(job/'job.lock'):
        if args.group=='auth':
            if args.operation=='login':return login(connection),0
            if args.operation=='disconnect':return disconnect(connection),0
            return bind_account(connection,job),0
        if args.operation=='status':
            with ExitStack() as stack:
                client=client_factory(connection);stack.callback(client.close)
                selected=client.select_space(connection['space_id'],writable=False)
                if selected['name']!=connection['space_name']:raise C0Error('target_space_name_changed')
                return {'status':'observed','connectors':listing(client,'project_records_list','objects',kind='connector_sync_v1')},0
        with ExitStack() as stack:
            client=None
            if args.operation not in ('scan',):
                client=client_factory(connection,bootstrap=args.operation=='bootstrap');stack.callback(client.close)
                selected=client.select_space(connection['space_id'],writable=(args.group!='project' or args.operation in ('report','release-check')) and not args.dry_run and args.operation!='verify')
                if selected['name']!=connection['space_name']:raise C0Error('target_space_name_changed')
            if args.group=='project':
                if args.operation=='export':
                    from .exporting import export_project
                    result=export_project(client,args.output,max_records=args.max_records,max_bytes=args.max_bytes)
                    return result,0 if result['status']=='VALIDATED' else 2
                if args.operation=='release-check':
                    observation=check_release(client,release_plan,dry_run=args.dry_run)
                    return observation,2 if observation['status'] in ('BLOCKED','PARTIAL') else 0
                if args.operation=='report':return save_report(client,report_plan),0
                if args.operation=='schedule':return client.call('project_schedule_get'),0
                if args.operation=='skill':
                    if not args.output:raise C0Error('explicit_package_output_required')
                    return save_package(client,args.output,format=args.format,connection=args.chatgpt_app_id),0
                raise C0Error('invalid_project_command')
            if args.operation=='bootstrap':
                if not args.apply or not args.authorization_ref:raise C0Error('explicit_admin_approval_required')
                return bootstrap(client,config,args.authorization_ref),0
            if (state/'latest.json').is_symlink() or (state/'publication.json').is_symlink() or (state/'scans').is_symlink():raise C0Error('unsafe_private_state_path')
            website_only=bool(config['sources']) and all(source['adapter']=='website' for source in config['sources'])
            if any(source['adapter']=='website' for source in config['sources']) and not website_only:
                raise C0Error('website_requires_dedicated_private_job')
            if website_only:
                from .website_state import recover_scan,commit_scan_frontiers
                recover_scan(state)
            latest=read(state/'latest.json',{})
            reuse_pending=website_only and latest and not latest.get('verified')
            deferred_scan=None
            if reuse_pending or args.operation not in ('scan','sync'):
                directory,manifest=_load_selected_scan(state,latest)
                if (reuse_pending and args.operation=='sync' and not args.dry_run
                        and manifest['sources'] and all(
                            source.get('adapter')=='website' and source.get('attempted') is False
                            and source['status']=='partial' and source['errors']==['retry_deferred'] and not source['items']
                            for source in manifest['sources'])):
                    deferred_scan=directory
                    reuse_pending=False
            private_verified=set()
            if args.operation in ('scan','sync') and not reuse_pending:
                directory=None
                if website_only:
                    from .website_state import prepare_scan,select_scan
                batches=[];total=0
                for definition in config['sources']:
                    if not definition['enabled']:continue
                    if client:approved(client,definition)
                    kwargs={};cursor={}
                    if client:
                        prior=[r for r in listing(client,'project_records_list','objects',kind='connector_sync_v1') if r['data']['connector_id']==definition['id'] and r['data']['definition_hash']==sha(definition)]
                        if prior and prior[0]['data']['progress_cursor']:cursor=json.loads(prior[0]['data']['progress_cursor'])
                        if prior and prior[0]['data']['retry_after']:
                            if datetime.fromisoformat(prior[0]['data']['retry_after'])>datetime.fromisoformat(now()):
                                batches.append((definition,Batch(cursor=cursor,status='partial',errors=['retry_deferred'],retry_after=prior[0]['data']['retry_after'],attempted=False)));continue
                    kwargs['cursor']=cursor
                    if definition['adapter']=='github':
                        cycle=cursor.get('cache_id') if cursor.get('complete') is False else uuid4().hex
                        import re
                        if not isinstance(cycle,str) or not re.fullmatch('[0-9a-f]{32}',cycle):raise C0Error('invalid_github_cache_binding')
                        cache=state/'github'/cycle
                        if cursor.get('complete') is False and not cache.exists():
                            # Lost frozen pages cannot justify resuming a mutable
                            # remote page offset. Re-enumerate and deduplicate.
                            cursor={};kwargs['cursor']=cursor;cycle=uuid4().hex;cache=state/'github'/cycle
                        cache.mkdir(parents=True,exist_ok=True,mode=0o700)
                        private_ref=private_authorizations.get(definition['repository'].casefold(),'')
                        try:
                            kwargs['github']=GitHub(cache,{'max_requests':definition['max_requests'],'max_retries':2,'max_wait_seconds':30},
                                resume=True,anonymous=not bool(private_ref),preserve_bodies=True,max_response_bytes=definition['max_bytes'],
                                request_timeout=definition['timeout'],authorized_private_repository=definition['repository'] if private_ref else None)
                            kwargs['private_authorization_ref']=private_ref
                        except GitHubError:
                            batches.append((definition,Batch(cursor=cursor,status='partial',errors=['private_source_authentication_required'])));continue
                    if website_only and directory is None:
                        directory=prepare_scan(state,replaces=deferred_scan)
                    try:
                        if definition['adapter']=='c0_space':
                            source=client_factory(connection);stack.callback(source.close)
                            source.select_space(definition['source_space_id'],writable=False);kwargs['source_client']=source
                        batch=collect(definition,root=job,**kwargs)
                        if definition['adapter']=='github' and any(item.provenance.get('source_visibility')=='private' for item in batch.items):
                            private_verified.add(definition['repository'].casefold())
                        if definition['adapter']=='github':batch.cursor['cache_id']=cycle
                    except (C0Error,GitHubError):batch=Batch(cursor=cursor,status='partial',errors=['source_collection_failed'])
                    total+=sum(len(item.content) for item in batch.items)
                    if total>64*1024*1024:raise C0Error('scan_aggregate_limit')
                    batches.append((definition,batch))
                if website_only and directory is None:
                    if args.operation=='scan':return {'status':'scanned','items':0,'partial':False,'writes_c0':0},0
                    status='PARTIAL' if batches else ('dry_run' if args.dry_run else 'SAVED')
                    metrics=[batch.cursor.get('metrics',{}) for _,batch in batches]
                    return {'status':status,'timings':{},'crawl_metrics':metrics,'items':0,'verified':0,'resource_refs':[]},2 if batches else 0
                if not website_only:directory=state/'scans'/uuid4().hex
                manifest=save_scan(directory,batches,prepared=website_only)
                if website_only:
                    select_scan(state,directory,manifest)
                    commit_scan_frontiers(job,manifest)
                else:
                    atomic(state/'latest.json',{'directory':str(directory),'manifest_hash':sha(manifest)})
                if args.operation=='scan':return {'status':'scanned','items':sum(len(b.items) for _,b in batches),'partial':any(b.status!='complete' for _,b in batches),'writes_c0':0},0 if all(b.status=='complete' for _,b in batches) else 2
            else:
                if website_only:commit_scan_frontiers(job,manifest)
                if args.operation=='scan':return {'status':'saved_pending_scan','items':sum(len(source['items']) for source in manifest['sources']),'writes_c0':0},2 if any(source['status']!='complete' for source in manifest['sources']) else 0
            results=[];partial=False;timings={};acknowledged=set()
            for source in manifest['sources']:
                definition=next((d for d in config['sources'] if d['id']==source['connector_id']),None)
                if not definition or sha(definition)!=source['definition_hash']:raise C0Error('scan_configuration_changed')
                if args.operation!='verify':
                    def private_preflight():
                        cache=state/'private-preflight'/definition['id'];cache.mkdir(parents=True,exist_ok=True,mode=0o700)
                        try:
                            api=GitHub(cache,{'max_requests':definition['max_requests'],'max_retries':2,'max_wait_seconds':30},
                                anonymous=False,authorized_private_repository=definition['repository'],max_response_bytes=definition['max_bytes'],request_timeout=definition['timeout'])
                            return api.get('/repos/'+definition['repository'])[0]
                        except GitHubError:raise C0Error('private_source_access_not_current') from None
                    require_snapshot_permission(definition,source['items'],private_authorizations,
                        preflight=None if definition.get('repository','').casefold() in private_verified else private_preflight)
                approved(client,definition);verified=0;count=0;verified_refs=[]
                publisher=client
                if not args.dry_run and args.operation!='verify' and source.get('attempted',True):
                    publisher=SourceWorkflow(client,definition['id'],sha(manifest))
                verify_mode=args.operation=='verify' or (isinstance(publisher,SourceWorkflow) and publisher.completed)
                if getattr(args,'batch_extraction',False) and not args.dry_run and not verify_mode:
                    staged=0
                    for entry in source['items']:
                        item=item_from(directory,entry,source['connector_id'])
                        for part in publication_parts(client,item):
                            staged+=1
                            if staged>1000:raise C0Error('publication_batch_limit')
                            sync_part(publisher,part,state/'publication.json',definition_hash=sha(definition),stage_only=True,timings=timings)
                for entry in source['items']:
                    item=item_from(directory,entry,source['connector_id'])
                    item_results=[]
                    for part in publication_parts(client,item):
                        count+=1
                        if count>1000:raise C0Error('publication_batch_limit')
                        if verify_mode:
                            previous=prior_receipt(client,part);stored,version=locate(client,part,previous)
                            if not previous or not version:raise C0Error('source_receipt_missing')
                            if previous['data']['sync_status']!='verified':raise C0Error('publication_pending_resume_required')
                            verify(client,part,version,attempts=connection['poll_attempts'],seconds=connection['poll_seconds']);verified+=1
                            results.append({'status':'verified','source_id':version['source_id'],'version_id':version['id'],'receipt_id':previous['id']})
                        else:
                            try:
                                result=sync_part(publisher,part,state/'publication.json',definition_hash=sha(definition),dry_run=args.dry_run,
                                    attempts=connection['poll_attempts'],seconds=connection['poll_seconds'],timings=timings)
                            except C0Error:
                                result={'status':'BLOCKED','external_id':part.external_id,'error':'publication_pending_resume'}
                                partial=True
                            results.append(result);item_results.append(result)
                    if not args.dry_run and not verify_mode and item_results and all(r['status']=='verified' for r in item_results):
                        try:
                            save_snapshot(publisher,item,item_results,timings=timings)
                            verified+=len(item_results);verified_refs.extend(r['receipt_id'] for r in item_results)
                        except C0Error:
                            results.append({'status':'BLOCKED','external_id':item.external_id,'error':'source_snapshot_pending_resume'})
                    if verify_mode:
                        from .publish import verify_snapshot
                        try:verify_snapshot(client,item,timings=timings)
                        except C0Error:results.append({'status':'BLOCKED','external_id':item.external_id,'error':'current_snapshot_readback_failed'});partial=True
                batch=Batch(cursor=source['cursor'],status=source['status'],errors=source['errors'],retry_after=source['retry_after'])
                partial|=batch.status!='complete' or (not args.dry_run and verified!=count)
                if isinstance(publisher,SourceWorkflow):
                    if not verify_mode:
                        coverage=connector_status(publisher,definition,batch,verified,count,verified_refs)
                        publisher.finish(coverage,batch.status=='complete' and verified==count)
                        acknowledged.add(source['connector_id'])
                    elif website_only:
                        _verify_completed_coverage(publisher,definition,batch,verified,count)
                        acknowledged.add(source['connector_id'])
            attempted={source['connector_id'] for source in manifest['sources'] if source.get('attempted',True)}
            if website_only and attempted and acknowledged==attempted and all(result['status']=='verified' for result in results):
                from .website_state import verified_scan
                verified_scan(state,directory,manifest)
            status='PARTIAL' if partial else ('dry_run' if args.dry_run else 'SAVED')
            return {'timings':timings,'crawl_metrics':[source['cursor'].get('metrics',{}) for source in manifest['sources']],'status':status,'items':len(results),'verified':sum(r['status']=='verified' for r in results),'resource_refs':results},2 if partial else 0


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group',choices=['sources','auth','project','export','wikiplant'])
    parser.add_argument('operation',choices=['validate','scan','sync','status','verify','resume','bootstrap','login','bind-account','disconnect','skill','schedule','report','release-check','export','static'])
    parser.add_argument('--config',type=Path)
    parser.add_argument('--job',type=Path)
    parser.add_argument('--state-directory',default='data/c0-projects',help='Private relative data subdirectory')
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--report-format',choices=['json','human'],default='json')
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--batch-extraction',action='store_true',help='Queue the bounded saved batch before verifying complete publication')
    parser.add_argument('--authorization-ref')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--input',type=Path)
    parser.add_argument('--selection',type=Path)
    parser.add_argument('--private-github-authorization',type=Path)
    parser.add_argument('--max-records',type=int,default=10000)
    parser.add_argument('--max-bytes',type=int,default=100*1024*1024)
    parser.add_argument('--format',choices=['skill','plugin'],default='skill')
    parser.add_argument('--chatgpt-app-id',default='')
    args=parser.parse_args(argv)
    if args.group=='auth' and args.operation not in ('login','bind-account','disconnect'):parser.error('Choose an auth operation')
    if args.group=='sources' and args.operation in ('login','bind-account','disconnect'):parser.error('Choose a source operation')
    if args.group=='sources' and args.operation in ('skill','schedule','report','release-check','export','static'):parser.error('Choose a source operation')
    if args.group=='project' and args.operation not in ('validate','skill','schedule','report','release-check','export'):parser.error('Choose a project operation')
    if args.group=='export' and args.operation not in ('verify','static'):parser.error('Choose export verify/static')
    if args.group=='wikiplant' and args.operation!='validate':parser.error('Choose wikiplant validate')
    if args.operation in ('sync','resume') and not args.dry_run and not args.apply:parser.error('Choose --dry-run or --apply explicitly')
    try:
        result,code=run(args)
        if args.report_format=='human':
            print('C0 source job: '+str(result.get('status','observed')))
            for field in ('items','verified','writes_c0','partial'):
                if field in result:print(field+': '+str(result[field]))
            for field,value in result.get('timings',{}).items():print(field+': '+format(value,'.3f'))
            if code==2:print('Coverage is partial. Inspect the private checkpoint and retry status.')
        else:print(json.dumps(result,ensure_ascii=False,sort_keys=True))
        return code
    except (C0Error,OSError,ValueError,KeyError,TypeError):
        print(json.dumps({'status':'BLOCKED','error':'operation_failed_inspect_private_state_and_authority'}));return 1


if __name__=='__main__':sys.exit(main())
