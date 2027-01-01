// Copyright (C) 2027 C0 contributors
// SPDX-License-Identifier: GPL-3.0-or-later
const assert = require("node:assert/strict");
const { EventEmitter } = require("node:events");
const { readFileSync } = require("node:fs");
const { test } = require("node:test");
const vm = require("node:vm");

const source = readFileSync(require.resolve("../../ui/src/views/Settings.vue"), "utf8");
const script = source.split("<script>")[1].split("</script>")[0]
  .replace(/import[\s\S]*?from\s+["'][^"']+["'];/g, "")
  .replace("export default", "module.exports =");
const helpers = Promise.all([
  import("../../ui/src/session-policy.mjs"),
  import("../../ui/src/connection-policy.mjs"),
  import("../../ui/src/retrieval-settings.mjs"),
]);

const saved = {
  host: "saved.invalid", lets_encrypt: true,
  idp: "provider", user_domain: "fixture.invalid", owner: "fixture-owner",
  session_policy: { absolute_seconds: 31337, idle_seconds: 901 },
  connection_idle_seconds: 47 * 86400,
  retrieval: {
    embedding: { enabled: true, timeout: 1.17, api_key_configured: true },
    scorer: { mode: "rerank", timeout: 2.31, threshold: 0.713 },
  },
};

async function setup() {
  const module = { exports: {} };
  vm.runInNewContext(script, {
    module, mapState: () => ({}), TaskService: {}, UtilService: {},
    QueryParamService: {}, IconService: {}, PageTitleService: {},
    RetrievalSettings: {}, console: { error() {} },
    to: async (promise) => {
      try { return [null, await promise]; } catch (error) { return [error]; }
    },
    ...Object.assign({}, ...await helpers),
  });
  const def = module.exports;
  const bus = new EventEmitter();
  const requests = [];
  const view = {
    ...def.data(),
    instanceName: "czero7",
    core: { $root: { $once: bus.once.bind(bus), $on: bus.on.bind(bus), $off: bus.off.bind(bus) } },
    $t: (key) => key,
    $nextTick: (fn) => Promise.resolve().then(fn),
    $refs: {},
    getUuid: () => String(requests.length + 1),
    getErrorMessage: () => "Read failed",
    focusElement(ref) {
      if (!this.ssoEnabled && ref !== "host") throw new Error("Missing editor");
    },
    createModuleTaskForApp(instance, task) {
      assert.equal(instance, this.instanceName);
      return new Promise((resolve, reject) => requests.push({ ...task, resolve, reject }));
    },
  };
  for (const [name, method] of Object.entries(def.methods)) view[name] = method.bind(view);
  for (const [name, getter] of Object.entries(def.computed)) {
    Object.defineProperty(view, name, { get: getter.bind(view) });
  }
  function emit(index, outcome, output) {
    const request = requests[index];
    return bus.emit(`${request.action}-${outcome}-${request.extra.eventId}`, {}, { output });
  }
  return { view, requests, emit };
}

for (const outcome of ["rejected", "aborted"]) {
  test(`settings ${outcome} read blocks saving and retry preserves saved fields`, async () => {
    const { view, requests, emit } = await setup();
    const active = outcome === "rejected";
    const fixture = {
      ...saved,
      retrieval: {
        embedding: { ...saved.retrieval.embedding, enabled: active },
        scorer: { ...saved.retrieval.scorer, mode: active ? "rerank" : "off" },
      },
    };
    const auth = view.getAuthOptions();
    const read = view.getConfiguration();
    const disabledWhileReading = view.configurationDisabled;
    if (outcome === "rejected") requests[1].reject(new Error("synthetic read"));
    else {
      emit(1, "aborted");
      requests[1].resolve();
    }
    await read;

    view.host = "blocked.invalid";
    const blockedSave = view.configureModule();
    requests[2]?.resolve();
    await blockedSave;
    assert.ok(view.error.getConfiguration);
    assert.equal(requests.length, 2, "configure-module must not be submitted");
    assert.equal(disabledWhileReading, true, "editors are disabled while reading");
    assert.equal(view.configurationDisabled, true);

    view.getConfiguration();
    emit(2, "completed", fixture);
    requests[0].reject(new Error("synthetic option discovery"));
    await auth;
    assert.equal(view.configurationDisabled, false);
    assert.equal(view.identityProviders[0].value, saved.idp);
    assert.equal(view.userDomains[0].value, saved.user_domain);
    view.host = "changed.invalid";
    view.configureModule();
    const { action, data } = requests[3];
    assert.equal(action, "configure-module");
    assert.equal(data.host, "changed.invalid");
    for (const field of ["lets_encrypt", "idp", "user_domain", "owner",
      "session_policy", "connection_idle_seconds"]) {
      assert.deepEqual({ value: data[field] }, { value: saved[field] });
    }
    assert.equal(data.retrieval.embedding.timeout, 1.17);
    assert.equal(data.retrieval.embedding.enabled, active);
    assert.equal(data.retrieval.scorer.timeout, 2.31);
    assert.equal(data.retrieval.scorer.threshold, 0.713);
    assert.equal(data.retrieval.scorer.mode, fixture.retrieval.scorer.mode);
    assert.equal(data.retrieval.embedding.api_key, "");
    assert.equal(data.retrieval.embedding.clear_api_key, false);
  });
}

test("settings can save a hostname after a successful empty configuration read", async () => {
  const { view, requests, emit } = await setup();
  view.getConfiguration();
  emit(0, "completed", { host: "", idp: "", user_domain: "", owner: "", lets_encrypt: false });
  view.host = "first.invalid";
  view.configureModule();
  assert.equal(requests[1].action, "configure-module");
  assert.equal(requests[1].data.host, "first.invalid");
});

test("settings keeps a successful read when submission rejection arrives late", async () => {
  const { view, requests, emit } = await setup();
  const read = view.getConfiguration();
  emit(0, "completed", { host: "saved.invalid", idp: "", user_domain: "", owner: "" });
  requests[0].reject(new Error("late synthetic rejection"));
  await read;
  assert.equal(view.error.getConfiguration, "");
  assert.equal(view.host, "saved.invalid");
  assert.equal(view.configurationDisabled, false);
});

for (const [draft, errorKey] of [
  [(view) => { view.sessionPolicy.absolute_seconds = "120"; }, "session_policy"],
  [(view) => { view.connectionIdleDays = "0"; }, "connection_idle_seconds"],
]) {
  test(`settings rejects invalid ${errorKey} with SSO on and preserves saved policies when disabling it`, async () => {
    const { view, requests, emit } = await setup();
    view.getAuthOptions();
    emit(0, "completed", { providers: [{ id: saved.idp, label: "Fixture provider" }], domains: [saved.user_domain] });
    view.getConfiguration();
    emit(1, "completed", saved);
    await view.$nextTick(() => {});
    draft(view);
    await view.configureModule();
    assert.match(view.error[errorKey], /^settings\..*_invalid$/);
    assert.match(source, new RegExp(`v-if="error\\.${errorKey}"`));
    assert.equal(requests.length, 2);

    view.ssoEnabled = false;
    const disabling = view.configureModule();
    requests[2]?.resolve();
    await disabling;
    assert.equal(requests.length, 3);
    const { action, data } = requests[2];
    assert.equal(action, "configure-module");
    assert.deepEqual([data.idp, data.user_domain, data.owner], ["", "", ""]);
    assert.deepEqual({ ...saved.session_policy, ...data.session_policy }, saved.session_policy);
    assert.equal(data.connection_idle_seconds ?? saved.connection_idle_seconds, saved.connection_idle_seconds);
  });
}

test("retrieval fields accept fractional steps and retain their native range attributes", () => {
  const retrieval = readFileSync(require.resolve("../../ui/src/components/RetrievalSettings.vue"), "utf8");
  for (const [binding, min, max] of [
    ["value[section].timeout", "0.05", "5"],
    ["value.scorer.threshold", "0", "1"],
  ]) {
    const field = retrieval.split("<NsTextInput").find((part) => part.includes(`v-model="${binding}"`));
    assert.match(field, /type="number"/);
    assert.ok(field.includes(`min="${min}"`) && field.includes(`max="${max}"`));
    assert.match(field, /step="any"/);
  }
});
