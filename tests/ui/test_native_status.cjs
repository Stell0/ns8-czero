// Copyright (C) 2026 C0 contributors; SPDX-License-Identifier: GPL-3.0-or-later
const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const { EventEmitter } = require('node:events');
const tick=()=>new Promise(resolve=>setImmediate(resolve));
const NsBackupCard = { methods: {
  updateData() {
    this.backupsContainingInstance = this.backups.filter((backup) =>
      backup.instances.some((instance) => instance.module_id === this.moduleId));
    for (const backup of this.backupsContainingInstance) {
      const { status } = backup.instances.find((instance) => instance.module_id === this.moduleId);
      this.status[backup.id] = status;
      this.summaryStatus ??= status;
    }
  },
} };
function definition(file){
  let source=fs.readFileSync(path.join(__dirname,'../../ui/src/'+file),'utf8').split('<script>')[1].split('</script>')[0];
  source=source.replace(/import[\s\S]*?from\s+["'][^"']+["'];/g,'').replace('export default','module.exports =');
  const module={exports:{}};vm.runInNewContext(source,{module,mapState:()=>({}),TaskService:{},UtilService:{},QueryParamService:{},IconService:{},PageTitleService:{},RuntimeStatus:{},NsBackupCard,Settings20:{},Information20:{},Activity20:{},console:{error(){}},setTimeout,clearTimeout,clearInterval,to:async promise=>{try{return [null,await promise];}catch(error){return [error];}}});return module.exports;
}
function setup(file='components/RuntimeStatus.vue'){
  const def=definition(file),events=new Map(),requests=[],removed=[];let id=0;
  const ctx={...def.data(),$t:key=>key,instanceName:'czero7',core:{$root:{
    $once(event,callback){events.set(event,callback);},$off(event,callback){assert.equal(events.get(event),callback);events.delete(event);removed.push(event);}}},
    $set(obj,key,value){obj[key]=value;},$delete(obj,key){delete obj[key];},getUuid(){return 'task-'+(++id);},
    createModuleTaskForApp(instance,task){return new Promise((resolve,reject)=>requests.push({instance,task,resolve,reject}));},
    createClusterTaskForApp(task){return new Promise((resolve,reject)=>requests.push({task,resolve,reject}));},
    getErrorMessage(){return 'generic';},sortByProperty(key){return (a,b)=>a[key].localeCompare(b[key]);}};
  for(const [key,fn] of Object.entries(def.methods))ctx[key]=fn.bind(ctx);
  for(const [key,fn] of Object.entries(def.computed))Object.defineProperty(ctx,key,{get:()=>fn.call(ctx)});
  return{def,ctx,events,requests,removed};
}
function complete(h,index,output){const task=h.requests[index].task;const event=task.action+'-completed-'+task.extra.eventId;h.events.get(event)({}, {output});}
test('native readiness uses only the three safe module actions and cleans terminal listeners',()=>{
  const h=setup();h.def.created.call(h.ctx);assert.equal(h.events.size,6);assert.equal(h.ctx.busy,true);
  assert.deepEqual(h.requests.map(r=>r.task.action),['get-runtime-status','get-authentication-status','get-scheduler-status']);
  complete(h,0,{database:{status:'ok',schema_revision:'0013',vector_version:'0.8.7'},retrieval:{configuration_valid:true,embeddings_configured:false,scorer_mode:'off'}});
  assert.equal(h.events.size,4);assert.equal(h.ctx.cards[0].title,'status.database_ready');assert.equal(h.ctx.cards[3].title,'status.text_search');
  complete(h,1,{status:'disabled'});complete(h,2,{timer_active:true,worker_running:false,worker_failed:false});
  assert.equal(h.events.size,0);assert.equal(h.ctx.busy,false);assert.equal(h.ctx.cards[2].title,'status.timer_ready');
});
test('late native completion and creation failures cannot affect a newer refresh',async()=>{
  const h=setup();h.ctx.refresh();const old=[...h.events.values()][0];h.ctx.refresh();
  assert.equal(h.events.size,6);old({}, {output:{database:{status:'ok'}}});assert.equal(h.ctx.values['get-runtime-status'],undefined);
  h.requests[0].reject(new Error('old private task error'));await tick();assert.equal(h.events.size,6);assert.equal(h.ctx.errors['get-runtime-status'],false);
  h.requests[3].reject(new Error('new private task error'));await tick();assert.equal(h.events.size,4);assert.equal(h.ctx.errors['get-runtime-status'],true);assert.equal(h.ctx.cards[0].title,'status.unknown');
});
test('Vue 2 destruction removes every native readiness listener and ignores callbacks',()=>{
  const h=setup();h.ctx.refresh();const old=[...h.events.values()][0];h.def.beforeDestroy.call(h.ctx);
  assert.equal(h.events.size,0);old({}, {output:{database:{status:'ok'}}});h.ctx.refresh();assert.equal(h.requests.length,3);assert.equal(h.ctx.values['get-runtime-status'],undefined);
});
test('native aborted status is unknown and worker idle differs from failure or pause',()=>{
  const h=setup();h.ctx.refresh();const task=h.requests[0].task;h.events.get('get-runtime-status-aborted-'+task.extra.eventId)({private:'must not be shown'});
  assert.equal(h.ctx.errors['get-runtime-status'],true);assert.equal(h.ctx.cards[0].title,'status.unknown');
  for(const [scheduler,expected] of [[{worker_failed:true},'worker_failed'],[{worker_running:true},'worker_running'],[{timer_active:false},'timer_paused'],[{timer_active_state:'failed'},'timer_failed']]){
    h.ctx.values['get-scheduler-status']=scheduler;assert.equal(h.ctx.cards[2].title,'status.'+expected);
  }
});
test('existing Status task listeners clean on failure completion and Vue 2 destruction',async()=>{
  const h=setup('views/Status.vue');h.ctx.getStatus();
  assert.ok(h.events.has('get-status-aborted-task-1'));
  assert.ok(h.events.has('get-status-completed-task-1'));
  h.requests[0].reject(new Error('private'));await tick();assert.equal(h.events.size,0);assert.equal(h.ctx.loading.getStatus,false);
  h.ctx.listBackupRepositories();complete(h,1,{repositories:[]});
  assert.ok(h.events.has('list-backups-aborted-task-3'));
  assert.ok(h.events.has('list-backups-completed-task-3'));
  complete(h,2,{backups:[]});assert.equal(h.events.size,0);
  h.ctx.getStatus();h.def.beforeDestroy.call(h.ctx);assert.equal(h.events.size,0);
});

test('a late task-creation rejection cannot undo a completed readiness result',async()=>{
  const h=setup();h.ctx.refresh();complete(h,0,{database:{status:'ok',schema_revision:'0013',vector_version:'0.8.7'},retrieval:{configuration_valid:true,embeddings_configured:false,scorer_mode:'off'}});
  h.requests[0].reject(new Error('late'));await tick();assert.equal(h.ctx.cards[0].title,'status.database_ready');assert.equal(h.ctx.errors['get-runtime-status'],false);
});

const inventory = { instance: 'czero7', services: [], images: [{ name: 'fixture' }], volumes: [] };
const repository = { id: 'repo', name: 'Fixture repository' };
const backup = { id: 'job', name: 'Fixture job', repository: 'repo' };

test('Status settles a successful empty read for inventory and both backup actions', () => {
  const h = setup('views/Status.vue');
  const { ctx } = h;
  assert.equal(ctx.showInventory, false);
  assert.equal(ctx.showBackups, false);
  h.def.created.call(ctx);
  assert.equal(ctx.loading.getStatus, true);
  assert.equal(ctx.backupLoading, true);
  complete(h, 0, { instance: 'czero7', services: [], images: [], volumes: [] });
  complete(h, 1, { repositories: [] });
  assert.equal(ctx.backupLoading, true, 'waiting for backup jobs after repositories');
  complete(h, 2, { backups: [] });
  assert.equal(ctx.loading.getStatus, false);
  assert.equal(ctx.backupLoading, false);
  assert.equal(ctx.showInventory, true);
  assert.equal(ctx.showBackups, true);
  assert.deepEqual(ctx.status.services, []);
  assert.equal(ctx.backups.length, 0);
});

for (const [method, output, section] of [
  ['getStatus', inventory, 'showInventory'],
  ['listBackupRepositories', { repositories: [repository] }, 'showBackups'],
  ['listBackups', { backups: [backup] }, 'showBackups'],
]) {
  for (const mode of ['reject', 'abort', 'late-reject']) {
    test(`Status ${method} settles ${mode} and accepts successful data`, async () => {
      const h = setup('views/Status.vue');
      const { ctx, events, requests } = h;
      if (method === 'getStatus') {
        ctx.listBackupRepositories();
        complete(h, 0, { repositories: [repository] });
        complete(h, 1, { backups: [backup] });
      } else {
        ctx.getStatus();
        complete(h, 0, inventory);
        if (method === 'listBackups') ctx.backupRepositories = [repository];
      }
      const index = requests.length;
      const pending = ctx[method]();
      const { task, reject, resolve } = requests[index];
      const independent = method === 'getStatus' ? 'showBackups' : 'showInventory';
      assert.equal(ctx.loading[method], true);
      if (mode === 'late-reject') {
        complete(h, index, output);
        reject(new Error('late synthetic rejection'));
        await pending;
      } else {
        if (mode === 'abort') {
          events.get(`${task.action}-aborted-${task.extra.eventId}`)();
          resolve();
        } else reject(new Error('synthetic rejection'));
        await pending;
        assert.ok(ctx.error[method]);
        assert.equal(ctx[section], false, 'failed reads must hide the affected empty state');
        assert.equal(ctx[independent], true, 'keep independently loaded data visible');
        ctx[method]();
        complete(h, index + 1, output);
      }
      if (method === 'listBackupRepositories') {
        complete(h, requests.length - 1, { backups: [backup] });
      }
      assert.equal(ctx.error[method], '');
      assert.equal(ctx.loading[method], false);
      assert.equal(ctx[section], true);
      assert.equal(ctx[independent], true);
      assert.equal(events.size, 0);
      if (method === 'getStatus') assert.equal(ctx.status.images[0].name, 'fixture');
      else if (method === 'listBackupRepositories') assert.equal(ctx.backupRepositories[0].name, repository.name);
      else assert.equal(ctx.backups[0].repoName, repository.name);
    });
  }
}

test('Status recomputes the backup card summary for every replacement in either order', () => {
  const h = setup('views/Status.vue');
  const card = { moduleId: h.ctx.instanceName, status: {} };
  // The stub supplies the locked component's matching and status fields.
  const updateData = (h.def.components.NsBackupCard || NsBackupCard).methods.updateData;
  const job = (id, name, success, module_id = card.moduleId) => ({
    id, name, enabled: true, instances: [{ module_id, status: { success } }],
  });
  for (const [index, [left, right, swapNames, expected]] of [
    [true, true, false, true], [true, null, false, null], [true, null, true, null],
    [false, true, false, false], [false, true, true, false], [true, true, false, true],
  ].entries()) {
    h.ctx.listBackups();
    complete(h, index, { backups: [
      job('1', swapNames ? 'Zulu' : 'Alpha', left),
      job('2', swapNames ? 'Alpha' : 'Zulu', right),
      job('3', 'Other', false, 'czero8'),
    ] });
    card.backups = h.ctx.backups;
    updateData.call(card);
    assert.equal(card.summaryStatus.success, expected);
    assert.deepEqual(card.backupsContainingInstance.map(({ id }) => id), swapNames ? ['2', '1'] : ['1', '2']);
  }
});

test('About settles and releases both version listeners across repeated visits', async () => {
  const h = setup('views/About.vue');
  const { ctx, def, events, requests } = h;
  for (const [index, outcome] of ['complete', 'abort', 'reject', 'leave'].entries()) {
    const pending = ctx.listInstalledModules();
    assert.equal(events.size, 2);
    const { task, resolve, reject } = requests[index];
    if (outcome === 'reject') reject(new Error('synthetic rejection'));
    else {
      resolve();
      if (outcome === 'complete') complete(h, index, { czero: [{ id: 'czero7', version: '1.2.3' }] });
      else if (outcome === 'abort') events.get(`${task.action}-aborted-${task.extra.eventId}`)({}, task);
      else def.beforeDestroy?.call(ctx);
    }
    await pending;
    assert.equal(events.size, 0);
    if (outcome === 'complete') assert.equal(ctx.version, '1.2.3');
    if (outcome === 'abort' || outcome === 'reject') assert.ok(ctx.error.version);
    if (outcome !== 'leave') assert.equal(ctx.loading.version, false);
  }
});

for (const output of [{}, { czero: [{ id: 'czero8', version: 'other' }] }]) {
  test(`About shows an unavailable version for ${Object.keys(output).length ? 'other instances' : 'empty inventory'}`, () => {
    const h = setup('views/About.vue');
    h.ctx.listInstalledModules();
    complete(h, 0, output);
    assert.equal(h.ctx.loading.version, false);
    assert.equal(h.ctx.version, 'about.version_unavailable');
  });
}

test('closing the mobile menu leaves the desktop navigation callback active', () => {
  const def = definition('components/AppSideMenuContent.vue');
  const bus = new EventEmitter();
  const root = {
    $on: bus.on.bind(bus),
    $off(event, fn) {
      if (fn) bus.off(event, fn);
      else bus.removeAllListeners(event);
    },
  };
  const mount = () => {
    const ctx = { $root: root, updates: 0, $forceUpdate() { this.updates++; } };
    ctx.onAppNavigation = def.methods.onAppNavigation.bind(ctx);
    def.created.call(ctx);
    return ctx;
  };
  const desktop = mount();
  const mobile = mount();
  bus.emit('appNavigation');
  assert.deepEqual([desktop.updates, mobile.updates], [1, 1]);
  def.beforeDestroy.call(mobile);
  bus.emit('appNavigation');
  assert.deepEqual([desktop.updates, mobile.updates], [2, 1]);
  def.beforeDestroy.call(desktop);
  assert.equal(bus.listenerCount('appNavigation'), 0);
});
