# Copyright (C) 2026 C0 contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Space-scoped settings and fenced observations. Agents execute outside C0."""
from datetime import date, datetime, timedelta, timezone
import json
from zoneinfo import ZoneInfo

from sqlalchemy import text

from .compilation import CompilationConflict, CompilationService
from .compilation_schema import checked, digest, integer, key, policy, record, UUID
from .identity import PermissionDenied, Role
from .project_schema import DAYS, occurrence_on_day
from .projects import ProjectService
from .receipts import mutate, snapshot
from .spaces import SpaceBound, SpaceConflict, SpaceService, require_scope


PROMPTS = {
    'wiki': 'Aggiorna il Wiki usando le fonti dello spazio. Cita le fonti e segnala le contraddizioni.',
    'research': 'Approfondisci l’obiettivo dello spazio usando le sue fonti e il web pubblico. Cita le fonti.',
    'report': 'Segnalami solo ciò che merita attenzione per l’obiettivo dello spazio, emerso dalla manutenzione o dalla ricerca. Spiega perché conta e cita le fonti.',
}
CLOCK = {'type':'string', 'pattern':r'^([01][0-9]|2[0-3]):[0-5][0-9]$', 'maxLength':5}
FEATURE = {'enabled':{'type':'boolean'}, 'prompt':{'type':'string','minLength':1,'maxLength':4096},
           'time':CLOCK, 'weekday':{'enum':DAYS}}
SCHEDULE = record({**FEATURE, 'frequency':{'enum':['daily','weekly']}})
SETTINGS = record({
    'purpose':{'type':'string','maxLength':4096}, 'scope':{'type':'string','maxLength':56000},
    'language':{'type':'string','minLength':1,'maxLength':35}, 'timezone':{'type':'string','maxLength':100},
    'wiki':record({**FEATURE, 'weekly_time':CLOCK, 'publication_mode':{'enum':['queue_only','automatic_supported']}}),
    'research':SCHEDULE, 'report':SCHEDULE,
})
CYCLE = record({
    'feature':{'enum':['research','report']}, 'local_day':{'type':'string','format':'date'},
    'revision':integer(1,2147483647), 'policy_revision':integer(0,2147483647),
    'action':{'enum':['claim','complete','partial','blocked']}, 'generation':integer(0,2147483647),
    'lease_owner':{'type':'string','minLength':1,'maxLength':128},
    'chunk_ids':{'type':'array','items':UUID,'maxItems':100,'uniqueItems':True},
})


def legacy_required(connection, space_id, manifest):
    """Preserve configured project ownership. An empty draft is not a scheduler."""
    if not manifest:
        return False
    config = manifest['data']['manifest']
    if connection.execute(text('SELECT 1 FROM c0_space_automation WHERE space_id=:space'),
                          {'space':space_id}).scalar_one_or_none():
        return False
    return bool(config['state']['initialized'] or config['schedule']['enabled'] or config['connector_ids']
                or config['exclusions']
                or connection.execute(text("""SELECT 1 FROM c0_objects WHERE space_id=:space
                    AND type_name='c0_project_run_v1' LIMIT 1"""), {'space':space_id}).scalar_one_or_none())


def initial(manifest):
    old = manifest['data']['manifest'] if manifest else {}
    # Allow for the original scope plus all 100 exclusions (512 characters each).
    scope = old.get('scope','')
    if old.get('exclusions'):
        heading = 'Esclusioni' if old['language'].lower().split('-')[0] == 'it' else 'Exclusions'
        scope += '\n\n' + heading + '\n' + '\n'.join('- ' + item for item in old['exclusions'])
    schedule = old.get('schedule', {})
    daily = schedule.get('daily_local_time')
    weekly = schedule.get('weekly_local_time')
    weekday = schedule.get('weekly_day','sunday')
    return {'purpose':old.get('purpose',''), 'scope':scope, 'language':old.get('language','it'),
        'wiki':{'prompt':PROMPTS['wiki'], 'time':daily or '03:00', 'weekly_time':weekly or '05:00', 'weekday':weekday},
        'research':{'enabled':False,'prompt':PROMPTS['research'],'time':daily or '02:00','weekday':weekday,'frequency':'daily'},
        'report':{'enabled':False,'prompt':PROMPTS['report'],'time':weekly or '08:00','weekday':weekday,'frequency':'weekly'}}


def due(settings, feature, now, *, since=None):
    """Local cycle identity survives a DST fold. Never claim a future occurrence."""
    config = settings[feature]
    today = now.astimezone(ZoneInfo(settings['timezone'])).date()
    schedule = {'daily_local_time':config['time'], 'weekly_local_time':config.get('weekly_time', config['time']),
                'weekly_day':config['weekday']}
    kinds = ['daily','weekly'] if feature == 'wiki' else [config['frequency']]
    first = since.astimezone(ZoneInfo(settings['timezone'])).date() if since else today - timedelta(days=8)
    manifest = {'timezone':settings['timezone'], 'schedule':schedule}
    for offset in range(8, -1, -1):
        day = today - timedelta(days=offset)
        if day < first:
            continue
        for kind in kinds:
            if kind == 'weekly' and DAYS[day.weekday()] != config['weekday']:
                continue
            occurrence = occurrence_on_day(manifest, kind, day.isoformat())
            if now - timedelta(days=8) <= occurrence <= now:
                yield kind, day.isoformat()


class SpaceAutomation(SpaceBound):
    def __init__(self, database, access, *, clock=None):
        self.database, self.access = database, access
        self.clock = clock or (lambda:datetime.now(timezone.utc))

    def _authorize(self, connection, actor, role):
        if self._space_id is None or self._space_id == SpaceService.shared_id(connection):
            raise PermissionDenied()
        current = self._space_authorize(connection,actor,role)
        if role == Role.EDITOR:
            require_scope(current, Role.READER)
        return current

    def _compiler(self):
        return CompilationService(self.database,self.access,clock=self.clock).in_space(self._space_id)

    def _read(self, connection):
        compiler = self._compiler()._policy(connection)
        manifest = ProjectService(self.database,self.access).in_space(self._space_id)._find(
            connection,'manifest_v1','manifest',required=False)
        row = connection.execute(text('SELECT revision,settings,updated_at FROM c0_space_automation WHERE space_id=:space'),
            {'space':self._space_id}).mappings().one_or_none()
        config = row['settings'] if row else initial(manifest)
        config.pop('converted_inventory_limit', None)
        config['timezone'] = (manifest['data']['manifest']['timezone'] if manifest and not row
                              else compiler['data']['timezone'])
        config['wiki'].update(enabled=compiler['data']['enabled'], publication_mode=compiler['data']['publication_mode'])
        return {'space_id':str(self._space_id),'revision':row['revision'] if row else 0,
            'policy_revision':compiler['revision'], 'settings':config,
            'effective_from':row['updated_at'] if row else None,
            'legacy':legacy_required(connection,self._space_id,manifest),
            'project_revision':manifest['revision'] if manifest else 0,
            'legacy_schedule':bool(manifest and manifest['data']['manifest']['schedule']['enabled'])}

    def summary(self, connection):
        value = self._read(connection)
        return {'legacy':value['legacy'], **{name:value['settings'][name]['enabled'] for name in PROMPTS}}

    def get(self, actor):
        with self.database.engine.connect() as connection:
            self._authorize(connection, actor, Role.READER)
            info = self._read(connection)
            info.pop('effective_from')
            return info

    def update(self, actor, settings, *, expected_revision, policy_revision, project_revision,
               convert_legacy, authorization_ref, idempotency_key):
        config = checked(SETTINGS, settings, maximum=327680)
        if (any(type(v) is not int or v < 0 for v in (expected_revision,policy_revision,project_revision))
                or type(convert_legacy) is not bool or not config['language'].strip()
                or any(not config[name]['prompt'].strip() for name in PROMPTS)
                or (any(config[name]['enabled'] for name in PROMPTS) and not config['purpose'].strip())):
            raise ValueError('invalid_space_request')
        payload = [config, expected_revision, policy_revision, project_revision, convert_legacy, digest(key(authorization_ref))]
        def save(connection, current):
            old = self._read(connection)
            if ((old['revision'],old['policy_revision'],old['project_revision']) !=
                    (expected_revision,policy_revision,project_revision) or old['legacy'] != convert_legacy
                    or old['legacy_schedule']):
                raise SpaceConflict()
            if convert_legacy and connection.execute(text("""SELECT 1 FROM c0_objects WHERE space_id=:space
                    AND type_name='c0_project_run_v1' AND data->>'state'='running'
                    AND CAST(NULLIF(data->>'lease_expiry','') AS timestamptz)>:now LIMIT 1"""),
                    {'space':self._space_id,'now':self.clock()}).scalar_one_or_none():
                raise SpaceConflict()
            # One policy authority, one transaction. Preserve advanced limits and profile.
            compiler = self._compiler()
            data = compiler._policy(connection)['data']
            stored = snapshot(config)
            if convert_legacy:
                project = ProjectService(self.database,self.access).in_space(self._space_id)
                manifest = project._manifest(connection)['data']['manifest']
                from .compilation_runs import restrict_project_limits
                restrict_project_limits(data, manifest)
                stored['converted_inventory_limit'] = manifest['maintenance']['max_inventory']
            data['timezone'] = stored.pop('timezone')
            for name in ('enabled','publication_mode'):
                data[name] = stored['wiki'].pop(name)
            if not data['enabled']:
                data['retrieval_feedback'] = False
            try:
                result = compiler._save_policy(connection,current,policy(data),policy_revision,authorization_ref)
            except CompilationConflict:
                raise SpaceConflict() from None
            connection.execute(text("""INSERT INTO c0_space_automation(space_id,revision,settings,actor_id,updated_at)
                VALUES(:space,1,CAST(:settings AS jsonb),:account,:now) ON CONFLICT(space_id) DO UPDATE SET
                settings=c0_space_automation.settings || EXCLUDED.settings, revision=c0_space_automation.revision+1,
                actor_id=EXCLUDED.actor_id, updated_at=EXCLUDED.updated_at"""),
                {'space':self._space_id,'settings':json.dumps(stored),'account':current.user_id,'now':self.clock()})
            return {'space_id':str(self._space_id),'revision':expected_revision+1,
                    'policy_revision':result['policy']['revision']}
        return mutate(self.database, lambda c,a,_:self._authorize(c,a,Role.ADMIN),actor,
            'space.automation',payload,idempotency_key,save,conflict=SpaceConflict,lock_objects=True)

    def status(self, actor):
        with self.database.engine.connect() as connection:
            self._authorize(connection,actor,Role.READER)
            info = self._read(connection)
            settings, now = info['settings'], self.clock()
            query = {'space':self._space_id}
            epoch = self._compiler()._epoch(connection)
            rows = connection.execute(text("""SELECT feature,local_day::text,generation,state,updated_at,expires_at,
                chunk_ids,config_revision,policy_revision,epoch FROM c0_space_cycles WHERE space_id=:space
                ORDER BY local_day DESC,feature LIMIT 32"""),query).mappings()
            cycles = []
            for row in rows:
                cycle = dict(row)
                same_epoch = cycle.pop('epoch') == epoch
                if cycle['state']=='running' and (not same_epoch or cycle['expires_at']<=now
                        or cycle['config_revision']!=info['revision'] or cycle['policy_revision']!=info['policy_revision']):
                    cycle['state'] = 'partial'
                cycles.append(cycle)
            wiki = connection.execute(text("""SELECT kind,cycle_key,state,id,updated_at FROM c0_compilation_runs
                WHERE space_id=:space AND kind IN ('daily','weekly') ORDER BY updated_at DESC LIMIT 16"""),query).mappings()
            wiki = [dict(row) for row in wiki]
            pending = []
            if not info['legacy'] and info['revision']:
                for name in ('research','wiki','report'):
                    if not settings[name]['enabled']:
                        continue
                    for kind, day in due(settings,name,now,since=info['effective_from']):
                        if name == 'wiki':
                            if any(r['kind']==kind and r['cycle_key']==day and r['state']=='complete' for r in wiki):
                                continue
                        elif any(r['feature']==name and r['local_day']==day and r['state'] in ('running','complete') for r in cycles):
                            continue
                        pending.append({'feature':name,'kind':kind,'local_day':day})
            return snapshot({'space_id':self._space_id,'revision':info['revision'],'policy_revision':info['policy_revision'],
                             'due':pending,'cycles':cycles,'wiki_runs':wiki})

    def run(self, actor, data, *, idempotency_key):
        data = checked(CYCLE, data)
        owner = digest(key(data['lease_owner']))
        feature = data['feature']
        day = date.fromisoformat(data['local_day'])
        def apply(connection,current):
            now = self.clock()
            info = self._read(connection)
            config = info['settings']
            if (info['legacy'] or not config[feature]['enabled'] or info['revision'] != data['revision']
                    or info['policy_revision'] != data['policy_revision']):
                raise SpaceConflict()
            epoch = self._compiler()._epoch(connection)
            params = {'space':self._space_id,'day':day,'feature':feature,'actor':current.user_id,
                      'revision':info['revision'],'policy':info['policy_revision'],'owner':owner,'now':now,'epoch':epoch}
            row = connection.execute(text("""SELECT * FROM c0_space_cycles WHERE space_id=:space AND feature=:feature
                AND local_day=:day FOR UPDATE"""),params).mappings().one_or_none()
            action = data['action']
            generation = row['generation'] if row else 0
            if generation != data['generation'] or row and row['state']=='complete':
                raise SpaceConflict()
            if action == 'claim':
                if data['chunk_ids'] or not any(d == data['local_day'] for _,d in due(config,feature,now,since=info['effective_from'])):
                    raise SpaceConflict()
                if (row and row['state']=='running' and row['epoch']==epoch and row['expires_at']>now
                        and row['config_revision']==info['revision'] and row['policy_revision']==info['policy_revision']):
                    raise SpaceConflict()
                generation += 1
                connection.execute(text("""INSERT INTO c0_space_cycles(space_id,feature,local_day,generation,
                    config_revision,policy_revision,actor_id,owner_hash,epoch,expires_at,state,updated_at)
                    VALUES(:space,:feature,:day,:generation,:revision,:policy,:actor,:owner,:epoch,:expiry,'running',:now)
                    ON CONFLICT(space_id,feature,local_day) DO UPDATE SET generation=EXCLUDED.generation,
                    actor_id=:actor,owner_hash=:owner,config_revision=:revision,policy_revision=:policy,epoch=:epoch,
                    expires_at=:expiry,state='running',updated_at=:now"""),
                    {**params,'generation':generation,'expiry':now+timedelta(minutes=15)})
            else:
                if (not row or row['state']!='running' or row['expires_at']<=now or row['epoch']!=epoch
                        or row['owner_hash']!=owner or row['actor_id']!=current.user_id
                        or row['config_revision']!=info['revision'] or row['policy_revision']!=info['policy_revision']):
                    raise SpaceConflict()
                ids = data['chunk_ids']
                count = connection.execute(text("""SELECT count(*) FROM c0_chunks c
                    JOIN c0_documents d ON d.space_id=c.space_id AND d.id=c.document_id
                    JOIN c0_source_versions v ON v.space_id=c.space_id AND v.id=d.version_id
                    JOIN c0_sources s ON s.space_id=c.space_id AND s.id=v.source_id
                    WHERE c.space_id=:space AND c.id=ANY(CAST(:ids AS uuid[])) AND v.state='ready'
                        AND NOT s.deleted AND s.current_version_id=v.id"""),{**params,'ids':ids}).scalar_one()
                if count != len(ids):
                    raise SpaceConflict()
                connection.execute(text("""UPDATE c0_space_cycles SET state=:state,updated_at=:now,
                    chunk_ids=CAST(:ids AS uuid[]) WHERE space_id=:space AND feature=:feature AND local_day=:day"""),
                    {**params,'state':action,'ids':ids})
            return {'space_id':str(self._space_id),'feature':feature,'local_day':data['local_day'],
                    'generation':generation,'state':'running' if action=='claim' else action}
        def replay(connection,current,result):
            if data['action'] != 'claim':
                return
            info = self._read(connection)
            if (data['revision'] != info['revision'] or data['policy_revision'] != info['policy_revision']
                    or not connection.execute(text("""SELECT 1 FROM c0_space_cycles WHERE space_id=:space
                        AND feature=:feature AND local_day=:day AND generation=:generation AND state='running'
                        AND actor_id=:actor AND owner_hash=:owner AND epoch=:epoch AND expires_at>:now"""),
                        {'space':self._space_id,'feature':feature,'day':day,'generation':result['generation'],
                         'actor':current.user_id,'owner':owner,'epoch':self._compiler()._epoch(connection),
                         'now':self.clock()}).scalar_one_or_none()):
                raise SpaceConflict()
        return mutate(self.database,self._authorize,actor,'space.cycle',data,idempotency_key,
                      apply,conflict=SpaceConflict,authorize_replay=replay)
