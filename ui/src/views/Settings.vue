<!--
  Copyright (C) 2023 Nethesis S.r.l.
  SPDX-License-Identifier: GPL-3.0-or-later
-->
<template>
  <cv-grid fullWidth>
    <cv-row>
      <cv-column class="page-title">
        <h2>{{ $t("settings.title") }}</h2>
      </cv-column>
    </cv-row>
    <cv-row v-if="error.getConfiguration">
      <cv-column>
        <NsInlineNotification
          kind="error"
          :title="$t('action.get-configuration')"
          :description="error.getConfiguration"
          :showCloseButton="false"
        />
        <NsButton kind="secondary" type="button" @click="getConfiguration">
          {{ $t("settings.retry_load") }}
        </NsButton>
      </cv-column>
    </cv-row>
    <cv-row>
      <cv-column>
        <cv-tile light>
          <cv-form @submit.prevent="configureModule">
            <p>{{ $t("settings.description") }}</p>
            <NsTextInput
              v-model.trim="host"
              ref="host"
              :label="$t('settings.host')"
              :helper-text="$t('settings.host_help')"
              :invalid-message="error.host"
              :disabled="configurationDisabled"
            />
            <NsToggle
              v-model="letsEncrypt"
              :label="$t('settings.lets_encrypt')"
              :disabled="configurationDisabled"
            />
            <p>{{ $t("settings.certificate_help") }}</p>
            <NsToggle
              v-model="ssoEnabled"
              data-c0-sso-switch="true"
              :label="$t('settings.enable_sso')"
              :disabled="configurationDisabled"
            />
            <div v-if="ssoEnabled">
              <NsComboBox
                v-model="idp"
                ref="idp"
                :title="$t('settings.idp')"
                :label="$t('settings.choose_idp')"
                :options="identityProviders"
                :invalid-message="error.idp"
                :disabled="configurationDisabled || loading.authOptions"
              />
              <NsComboBox
                v-model="userDomain"
                ref="userDomain"
                :title="$t('settings.user_domain')"
                :label="$t('settings.choose_domain')"
                :options="userDomains"
                :invalid-message="error.user_domain"
                :disabled="configurationDisabled || loading.authOptions"
              />
              <NsTextInput
                v-model.trim="owner"
                ref="owner"
                :label="$t('settings.owner')"
                :helper-text="$t('settings.owner_help')"
                :invalid-message="error.owner"
                :disabled="configurationDisabled"
              />
              <p>{{ $t("settings.sharing_help") }}</p>
              <h3>{{ $t("settings.session_policy_title") }}</h3>
              <p>{{ $t("settings.session_policy_help") }}</p>
              <NsTextInput
                v-model="sessionPolicy.absolute_seconds"
                ref="sessionPolicyAbsolute"
                type="number"
                min="60"
                max="86400"
                step="1"
                :label="$t('settings.session_absolute')"
                :disabled="configurationDisabled"
              />
              <NsTextInput
                v-model="sessionPolicy.idle_seconds"
                type="number"
                min="60"
                max="86400"
                step="1"
                :label="$t('settings.session_idle')"
                :disabled="configurationDisabled"
              />
              <NsInlineNotification
                v-if="error.session_policy"
                kind="error"
                :description="error.session_policy"
                :showCloseButton="false"
              />
              <NsInlineNotification
                v-if="error.authOptions"
                kind="warning"
                :description="error.authOptions"
                :showCloseButton="false"
              />
              <h3>{{ $t("settings.connection_policy_title") }}</h3>
              <p>{{ $t("settings.connection_policy_help") }}</p>
              <NsTextInput
                v-model="connectionIdleDays"
                ref="connectionIdleDays"
                type="number"
                min="1"
                max="365"
                step="1"
                :label="$t('settings.connection_idle_days')"
                :disabled="configurationDisabled"
              />
              <NsInlineNotification
                v-if="error.connection_idle_seconds"
                kind="error"
                :description="error.connection_idle_seconds"
                :showCloseButton="false"
              />
            </div>
            <RetrievalSettings
              :value="retrieval"
              :error="error.retrieval"
              :disabled="configurationDisabled"
            />
            <p v-if="savedHost">
              <a
                :href="'https://' + savedHost + '/'"
                target="_blank"
                rel="noopener noreferrer"
              >
                {{ $t("settings.open_application") }}
              </a>
            </p>
            <NsProgressBar
              v-if="loading.configureModule"
              :value="progress"
              :indeterminate="!progress"
            />
            <cv-row v-if="error.configureModule">
              <cv-column>
                <NsInlineNotification
                  kind="error"
                  :title="$t('action.configure-module')"
                  :description="error.configureModule"
                  :showCloseButton="false"
                />
              </cv-column>
            </cv-row>
            <NsButton
              kind="primary"
              :icon="Save20"
              :loading="loading.configureModule"
              :disabled="configurationDisabled"
              >{{ $t("settings.save") }}</NsButton
            >
          </cv-form>
        </cv-tile>
      </cv-column>
    </cv-row>
  </cv-grid>
</template>

<script>
import to from "await-to-js";
import { mapState } from "vuex";
import RetrievalSettings from "../components/RetrievalSettings.vue";
import { sessionPolicyForm, sessionPolicyPayload } from "../session-policy.mjs";
import {
  connectionPolicyForm,
  connectionPolicyPayload,
} from "../connection-policy.mjs";
import {
  retrievalForm,
  retrievalPayload,
  clearRetrievalKeys,
} from "../retrieval-settings.mjs";
import {
  QueryParamService,
  UtilService,
  TaskService,
  IconService,
  PageTitleService,
} from "@nethserver/ns8-ui-lib";

export default {
  name: "Settings",
  components: { RetrievalSettings },
  mixins: [
    TaskService,
    IconService,
    UtilService,
    QueryParamService,
    PageTitleService,
  ],
  pageTitle() {
    return this.$t("settings.title") + " - " + this.appName;
  },
  data() {
    return {
      q: {
        page: "settings",
      },
      urlCheckInterval: null,
      host: "",
      savedHost: "",
      letsEncrypt: false,
      ssoEnabled: false,
      idp: "",
      userDomain: "",
      owner: "",
      retrieval: retrievalForm(),
      sessionPolicy: sessionPolicyForm(),
      connectionIdleDays: connectionPolicyForm(),
      identityProviders: [],
      userDomains: [],
      pendingIdentity: null,
      progress: 0,
      configurationLoaded: false,
      taskListeners: [],
      loading: {
        getConfiguration: false,
        configureModule: false,
        authOptions: false,
      },
      error: {
        getConfiguration: "",
        configureModule: "",
        host: "",
        idp: "",
        user_domain: "",
        owner: "",
        authOptions: "",
        retrieval: "",
        session_policy: "",
        connection_idle_seconds: "",
      },
    };
  },
  computed: {
    ...mapState(["instanceName", "core", "appName"]),
    configurationDisabled() {
      return (
        !this.configurationLoaded ||
        Boolean(this.pendingIdentity) ||
        this.loading.getConfiguration ||
        this.loading.configureModule
      );
    },
  },
  beforeRouteEnter(to, from, next) {
    next((vm) => {
      vm.watchQueryData(vm);
      vm.urlCheckInterval = vm.initUrlBindingForApp(vm, vm.q.page);
    });
  },
  beforeRouteLeave(to, from, next) {
    clearInterval(this.urlCheckInterval);
    next();
  },
  beforeDestroy() {
    this.pendingIdentity = null;
    clearRetrievalKeys(this.retrieval);
    clearInterval(this.urlCheckInterval);
    this.clearTaskListeners();
  },
  created() {
    this.getAuthOptions();
    this.getConfiguration();
  },
  methods: {
    getAuthOptions() {
      this.loading.authOptions = true;
      this.error.authOptions = "";
      const failed = () => {
        this.loading.authOptions = false;
        this.error.authOptions = this.$t("settings.auth_options_failed");
        this.applyIdentitySelection();
      };
      return this.readSettings(
        "get-auth-options",
        (output) => {
          this.identityProviders = output.providers.map((provider) => ({
            name: provider.id,
            value: provider.id,
            label: provider.label,
          }));
          this.userDomains = output.domains.map((domain) => ({
            name: domain,
            value: domain,
            label: domain,
          }));
          this.loading.authOptions = false;
          this.applyIdentitySelection();
        },
        failed
      );
    },
    applyIdentitySelection() {
      if (!this.pendingIdentity || this.loading.authOptions) return;
      const selection = this.pendingIdentity;
      // The combo boxes need matching options before applying the saved values.
      const includeSavedOption = (options, value) => {
        if (value && !options.some((option) => option.value === value)) {
          options.push({ name: value, value, label: value });
        }
      };
      includeSavedOption(this.identityProviders, selection.idp);
      includeSavedOption(this.userDomains, selection.userDomain);
      this.$nextTick(() => {
        if (this.pendingIdentity !== selection) return;
        this.idp = selection.idp;
        this.userDomain = selection.userDomain;
        this.pendingIdentity = null;
      });
    },
    listenTask(event, handler, repeated = false) {
      this.taskListeners.push({ event, handler });
      this.core.$root[repeated ? "$on" : "$once"](event, handler);
    },
    clearTaskListeners(action = "") {
      this.taskListeners = this.taskListeners.filter(({ event, handler }) => {
        if (!action || event.startsWith(action + "-")) {
          this.core.$root.$off(event, handler);
          return false;
        }
        return true;
      });
    },
    async readSettings(action, onComplete, onError) {
      this.clearTaskListeners(action);
      const eventId = this.getUuid();
      const completedEvent = `${action}-completed-${eventId}`;
      const settle = () => {
        if (!this.taskListeners.some(({ event }) => event === completedEvent)) {
          return false;
        }
        this.clearTaskListeners(action);
        return true;
      };
      const aborted = () => {
        if (settle()) onError(this.$t("error.generic_error"));
      };
      this.listenTask(`${action}-aborted-${eventId}`, aborted);
      this.listenTask(`${action}-validation-failed-${eventId}`, aborted);
      this.listenTask(completedEvent, (context, result) => {
        if (settle()) onComplete(result.output);
      });
      try {
        await this.createModuleTaskForApp(this.instanceName, {
          action,
          extra: {
            title: this.$t("action." + action),
            isNotificationHidden: true,
            eventId,
          },
        });
      } catch (error) {
        if (settle()) {
          onError(
            this.getErrorMessage(error) || this.$t("error.generic_error")
          );
        }
      }
    },
    getConfiguration() {
      this.configurationLoaded = false;
      this.pendingIdentity = null;
      this.loading.getConfiguration = true;
      this.error.getConfiguration = "";
      return this.readSettings(
        "get-configuration",
        this.getConfigurationCompleted,
        (error) => {
          this.error.getConfiguration = error;
          this.loading.getConfiguration = false;
        }
      );
    },
    getConfigurationCompleted(output) {
      this.host = output.host;
      this.savedHost = this.host;
      this.letsEncrypt = output.lets_encrypt;
      this.owner = output.owner;
      this.retrieval = retrievalForm(output.retrieval);
      this.sessionPolicy = sessionPolicyForm(output.session_policy);
      this.connectionIdleDays = connectionPolicyForm(
        output.connection_idle_seconds
      );
      this.ssoEnabled = Boolean(output.user_domain);
      if (this.ssoEnabled) {
        this.pendingIdentity = {
          idp: output.idp,
          userDomain: output.user_domain,
        };
        this.applyIdentitySelection();
      } else {
        this.idp = "";
        this.userDomain = "";
      }
      this.configurationLoaded = true;
      this.loading.getConfiguration = false;
    },
    configureModuleValidationFailed(validationErrors) {
      this.clearTaskListeners("configure-module");
      this.loading.configureModule = false;
      for (const validationError of validationErrors) {
        if (
          validationError.parameter === "host" ||
          validationError.field === "host"
        ) {
          const messages = {
            domain_already_used_in_traefik:
              "settings.domain_already_used_in_traefik",
            newcert_acme_error: "settings.certificate_failed",
          };
          this.error.host = this.$t(
            messages[validationError.error] || "settings.host_invalid"
          );
          this.focusElement("host");
        } else {
          const field = validationError.parameter || validationError.field;
          if (field === "retrieval") {
            this.error.retrieval = this.$t("settings.retrieval_invalid");

          } else if (field === "session_policy") {
            this.error.session_policy = this.$t(
              "settings.session_policy_invalid"
            );
          } else if (field === "connection_idle_seconds") {
            this.error.connection_idle_seconds = this.$t("settings.connection_policy_invalid");
          } else if (["idp", "user_domain", "owner"].includes(field)) {
            this.error[field] = this.$t("settings.identity_invalid");
          } else {
            this.error.configureModule = this.$t("error.validation_error");
          }
        }
      }
    },
    configureModuleProgressUpdated(progress) {
      this.progress = progress;
    },
    async configureModule() {
      if (this.configurationDisabled) return;
      this.error.host = "";
      this.error.configureModule = "";
      this.error.idp = "";
      this.error.user_domain = "";
      this.error.owner = "";
      this.error.retrieval = "";
      this.error.session_policy = "";
      this.error.connection_idle_seconds = "";
      // Omitted policy fields keep their saved values when the editors are hidden.
      const policyUpdates = {};
      if (this.ssoEnabled) {
        try {
          policyUpdates.connection_idle_seconds = connectionPolicyPayload(
            this.connectionIdleDays
          );
        } catch (_) {
          this.error.connection_idle_seconds = this.$t(
            "settings.connection_policy_invalid"
          );
          this.$nextTick(() => this.$refs.connectionIdleDays?.focus());
          return;
        }
        try {
          policyUpdates.session_policy = sessionPolicyPayload(
            this.sessionPolicy
          );
        } catch (_) {
          this.error.session_policy = this.$t(
            "settings.session_policy_invalid"
          );
          this.$nextTick(() => this.$refs.sessionPolicyAbsolute?.focus());
          return;
        }
      }
      if (!this.host) {
        this.error.host = this.$t("common.required");
        this.focusElement("host");
        return;
      }
      if (this.ssoEnabled && (!this.idp || !this.userDomain || !this.owner)) {
        this.error.configureModule = this.$t("settings.identity_required");
        return;
      }
      this.progress = 0;
      this.loading.configureModule = true;
      const taskAction = "configure-module";
      const eventId = this.getUuid();

      // register to task error
      this.listenTask(
        `${taskAction}-aborted-${eventId}`,
        this.configureModuleAborted
      );

      this.listenTask(
        `${taskAction}-progress-${eventId}`,
        this.configureModuleProgressUpdated,
        true
      );

      // register to task validation
      this.listenTask(
        `${taskAction}-validation-failed-${eventId}`,
        this.configureModuleValidationFailed
      );

      // register to task completion
      this.listenTask(
        `${taskAction}-completed-${eventId}`,
        this.configureModuleCompleted
      );

      const res = await to(
        this.createModuleTaskForApp(this.instanceName, {
          action: taskAction,
          data: {
            host: this.host.toLowerCase(),
            lets_encrypt: this.letsEncrypt,
            idp: this.ssoEnabled ? this.idp : "",
            user_domain: this.ssoEnabled ? this.userDomain : "",
            owner: this.ssoEnabled ? this.owner : "",
            retrieval: retrievalPayload(this.retrieval),
            ...policyUpdates,
          },
          extra: {
            title: this.$t("settings.configure_instance", {
              instance: this.instanceName,
            }),
            description: this.$t("common.processing"),
            isProgressNotified: true,
            eventId,
          },
        })
      );
      const err = res[0];

      if (err) {
        clearRetrievalKeys(this.retrieval);
        this.error.configureModule = this.getErrorMessage(err);
        this.loading.configureModule = false;
        this.clearTaskListeners(taskAction);
        return;
      }
    },
    configureModuleAborted() {
      this.clearTaskListeners("configure-module");
      this.error.configureModule = this.$t("error.generic_error");
      this.loading.configureModule = false;
    },
    configureModuleCompleted() {
      clearRetrievalKeys(this.retrieval);
      this.clearTaskListeners("configure-module");
      this.loading.configureModule = false;

      // reload configuration
      this.getConfiguration();
    },
  },
};
</script>

<style scoped lang="scss">
@import "../styles/carbon-utils";
</style>
