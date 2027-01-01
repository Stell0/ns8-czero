// Copyright (C) 2027 C0 contributors
// SPDX-License-Identifier: GPL-3.0-or-later
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const { mkdtempSync, readFileSync, rmSync, writeFileSync } = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const ui = path.join(__dirname, "../../ui");
const read = (file) => readFileSync(path.join(ui, file), "utf8");
const catalog = (locale) => JSON.parse(read(`public/i18n/${locale}/translation.json`));
const english = catalog("en");
const main = read("src/main.js");
const loader = read("src/i18n/index.js")
  .replace(/^import .*;$/m, "")
  .replace("export async function loadLanguage", "module.exports = async function loadLanguage")
  .replace(/await import\(\s*\/\*.*?\*\/\s*`[^\n]*?\$\{(\w+)\}[^\n]*?`\s*\)/, "await importCatalog($1)");

async function startup(language) {
  const module = { exports: {} };
  vm.runInNewContext(loader, {
    module, english, console: { warn() {} },
    importCatalog: async (locale) => ({ default: catalog(locale) }),
  });
  let i18n;
  const Vue = class {
    static use() {}
    static filter() {}
    static config = {};
    constructor(options) { i18n = options.i18n; }
    $mount() {}
  };
  class VueI18n {
    constructor(options) { Object.assign(this, { messages: {} }, options); }
    setLocaleMessage(locale, messages) { this.messages[locale] = messages; }
  }
  const start = vm.runInNewContext(
    main.replace(/^import .*;$/gm, "").replace(/^loadI18n\(\);$/m, "") + "\nloadI18n",
    { Vue, VueI18n, navigator: { language }, loadLanguage: module.exports,
      CarbonComponentsVue: {}, axios: { defaults: {} }, VueAxios: {}, ns8Lib: {},
      VueDateFns: {}, LottieAnimation: {}, vueDebounce: {}, Filters: {},
      router: {}, store: {}, App: {} },
  );
  await start();
  return i18n;
}

for (const [language, locale, file] of [
  ["it-IT", "it", "it"],
  ["uk-UA", "uk", "uk"],
  ["en-US", "en", "en"],
  ["fr-FR", "en", "en"],
  ["pt-BR", "pt-BR", "pt_BR"],
]) {
  test(`native startup selects ${locale} and supplies per-key fallback for ${language}`, async () => {
    const { locale: actual, fallbackLocale, messages } = await startup(language);
    assert.equal(actual, locale);
    assert.deepEqual(messages[actual], catalog(file));
    if (locale !== "en") assert.equal(fallbackLocale, "en");
    const translate = (section, key) =>
      messages[actual][section]?.[key] ?? messages[fallbackLocale]?.[section]?.[key];
    assert.equal(translate("settings", "save"), catalog(file).settings?.save ?? english.settings.save);
    assert.equal(translate("settings", "host"), english.settings.host);
    assert.equal(translate("settings", "auth_options_failed"), english.settings.auth_options_failed);
    assert.equal(translate("status", "runtime"), english.status.runtime);
  });
}

test("native UI retains Lottie, router and store dependencies without startup Lottie registration", () => {
  const pkg = JSON.parse(read("package.json"));
  for (const name of ["lottie-web-vue", "vue-router", "vuex"]) assert.ok(pkg.dependencies[name]);
  assert.match(read("src/router/index.js"), /from "vue-router"/);
  assert.match(read("src/store/index.js"), /from "vuex"/);
  assert.doesNotMatch(main, /from "lottie-web-vue"/);
});

test("native setup help describes verified Read access and later administrator changes", () => {
  assert.match(english.settings.sharing_help, /automatically.*\bRead\b.*\bShared\b.*verified/i);
  assert.match(english.settings.sharing_help, /Admins?.*change.*permissions.*People and applications/i);
});

test("native entrypoint rejects invalid modes and returns Yarn failures for valid modes", (t) => {
  const dir = mkdtempSync(path.join(os.tmpdir(), "c0-entrypoint-"));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  writeFileSync(path.join(dir, "yarn"), [
    "#!/bin/bash",
    'echo "$1"',
    'if [[ "$1" == install ]]; then exit "$TEST_INSTALL"; fi',
    'exit "$TEST_MODE"',
  ].join("\n"), { mode: 0o700 });
  const invoke = (args, install, mode) => {
    const result = spawnSync("/bin/bash", [path.join(ui, "container-entrypoint.sh"), ...args], {
      cwd: dir, timeout: 5000, encoding: "utf8",
      env: { PATH: dir, TEST_INSTALL: String(install), TEST_MODE: String(mode) },
    });
    assert.ifError(result.error);
    return [result.status, result.stdout.trim()];
  };
  for (const mode of ["build", "watch"]) {
    assert.deepEqual(invoke([mode], 0, 0), [0, `install\n${mode}`]);
    assert.deepEqual(invoke([mode], 19, 0), [19, "install"]);
    assert.deepEqual(invoke([mode], 0, 37), [37, `install\n${mode}`]);
  }
  for (const args of [[], ["serve"]]) assert.deepEqual(invoke(args, 0, 0), [2, ""]);
});
