<!--
  Copyright (C) 2023 Nethesis S.r.l.
  SPDX-License-Identifier: GPL-3.0-or-later
-->
<template>
  <cv-grid fullWidth>
    <cv-row>
      <cv-column class="page-title">
        <h2>{{ $t("status.title") }}</h2>
      </cv-column>
    </cv-row>
    <cv-row v-if="error.getStatus">
      <cv-column>
        <NsInlineNotification
          kind="error"
          :title="$t('action.get-status')"
          :description="error.getStatus"
          :showCloseButton="false"
        />
      </cv-column>
    </cv-row>
    <cv-row v-if="error.listBackupRepositories">
      <cv-column>
        <NsInlineNotification
          kind="error"
          :title="$t('action.list-backup-repositories')"
          :description="error.listBackupRepositories"
          :showCloseButton="false"
        />
      </cv-column>
    </cv-row>
    <cv-row v-if="error.listBackups">
      <cv-column>
        <NsInlineNotification
          kind="error"
          :title="$t('action.list-backups')"
          :description="error.listBackups"
          :showCloseButton="false"
        />
      </cv-column>
    </cv-row>
    <cv-row>
      <cv-column v-if="showInventory" :md="4" :max="4">
        <NsInfoCard
          light
          :title="(status && status.instance) || '-'"
          :description="$t('status.app_instance')"
          :icon="Application32"
          :loading="loading.getStatus"
          class="min-height-card"
        />
      </cv-column>
      <cv-column v-if="showInventory" :md="4" :max="4">
        <NsInfoCard
          light
          :title="installationNodeTitle"
          :titleTooltip="installationNodeTitleTooltip"
          :description="$t('status.installation_node')"
          :icon="Chip32"
          :loading="loading.getStatus"
          class="min-height-card"
        />
      </cv-column>
      <cv-column v-if="showBackups" :md="4" :max="4">
        <NsBackupCard
          :title="core.$t('backup.title')"
          :noBackupMessage="core.$t('backup.no_backup_configured')"
          :goToBackupLabel="core.$t('backup.go_to_backup')"
          :repositoryLabel="core.$t('backup.repository')"
          :statusLabel="core.$t('common.status')"
          :statusSuccessLabel="core.$t('common.success')"
          :statusNotRunLabel="core.$t('backup.backup_has_not_run_yet')"
          :statusErrorLabel="core.$t('error.error')"
          :completedLabel="core.$t('backup.completed')"
          :durationLabel="core.$t('backup.duration')"
          :totalSizeLabel="core.$t('backup.total_size')"
          :totalFileCountLabel="core.$t('backup.total_file_count')"
          :backupDisabledLabel="core.$t('common.disabled')"
          :showMoreLabel="core.$t('common.show_more')"
          :multipleUncertainStatusLabel="
            core.$t('backup.some_backups_failed_or_are_pending')
          "
          :moduleId="instanceName"
          :moduleUiName="instanceLabel"
          :repositories="backupRepositories"
          :backups="backups || []"
          :loading="backupLoading"
          :coreContext="core"
          light
        />
      </cv-column>
      <cv-column :md="4" :max="4">
        <NsSystemLogsCard
          :title="core.$t('system_logs.card_title')"
          :description="
            core.$t('system_logs.card_description', {
              name: instanceLabel || instanceName,
            })
          "
          :buttonLabel="core.$t('system_logs.card_button_label')"
          :router="core.$router"
          context="module"
          :moduleId="instanceName"
          light
        />
      </cv-column>
    </cv-row>
    <cv-row
      ><cv-column><RuntimeStatus /></cv-column
    ></cv-row>
    <!-- services -->
    <cv-row v-if="showInventory">
      <cv-column class="page-subtitle">
        <h4>{{ $tc("status.services", 2) }}</h4>
      </cv-column>
    </cv-row>
    <cv-row v-if="showInventory && !loading.getStatus">
      <cv-column v-if="!status.services.length">
        <cv-tile light>
          <NsEmptyState :title="$t('status.no_services')"> </NsEmptyState>
        </cv-tile>
      </cv-column>
      <cv-column
        v-else
        v-for="(service, index) in status.services"
        :key="index"
        :md="4"
        :max="4"
      >
        <NsSystemdServiceCard
          light
          class="min-height-card"
          :serviceName="service.name"
          :active="service.active"
          :failed="service.failed"
          :enabled="service.enabled"
          :icon="Cube32"
        />
      </cv-column>
    </cv-row>
    <cv-row v-else-if="showInventory">
      <cv-column :md="4" :max="4">
        <cv-tile light>
          <cv-skeleton-text
            :paragraph="true"
            :line-count="4"
          ></cv-skeleton-text>
        </cv-tile>
      </cv-column>
    </cv-row>
    <!-- images -->
    <cv-row v-if="showInventory">
      <cv-column class="page-subtitle">
        <h4>{{ $tc("status.app_images", 2) }}</h4>
      </cv-column>
    </cv-row>
    <cv-row v-if="showInventory">
      <cv-column>
        <cv-tile light>
          <div v-if="!loading.getStatus">
            <NsEmptyState
              v-if="!status.images.length"
              :title="$t('status.no_images')"
            >
            </NsEmptyState>
            <cv-structured-list v-else>
              <template slot="headings">
                <cv-structured-list-heading>{{
                  $t("status.name")
                }}</cv-structured-list-heading>
                <cv-structured-list-heading>{{
                  $t("status.size")
                }}</cv-structured-list-heading>
                <cv-structured-list-heading>{{
                  $t("status.created")
                }}</cv-structured-list-heading>
              </template>
              <template slot="items">
                <cv-structured-list-item
                  v-for="(image, index) in status.images"
                  :key="index"
                >
                  <cv-structured-list-data class="break-word">{{
                    image.name
                  }}</cv-structured-list-data>
                  <cv-structured-list-data>{{
                    image.size
                  }}</cv-structured-list-data>
                  <cv-structured-list-data class="break-word">{{
                    image.created
                  }}</cv-structured-list-data>
                </cv-structured-list-item>
              </template>
            </cv-structured-list>
          </div>
          <cv-skeleton-text
            v-else
            :paragraph="true"
            :line-count="5"
          ></cv-skeleton-text>
        </cv-tile>
      </cv-column>
    </cv-row>
    <!-- volumes -->
    <cv-row v-if="showInventory">
      <cv-column class="page-subtitle">
        <h4>{{ $tc("status.app_volumes", 2) }}</h4>
      </cv-column>
    </cv-row>
    <cv-row v-if="showInventory">
      <cv-column>
        <cv-tile light>
          <div v-if="!loading.getStatus">
            <NsEmptyState
              v-if="!status.volumes.length"
              :title="$t('status.no_volumes')"
            >
            </NsEmptyState>
            <cv-structured-list v-else>
              <template slot="headings">
                <cv-structured-list-heading>{{
                  $t("status.name")
                }}</cv-structured-list-heading>
                <cv-structured-list-heading>{{
                  $t("status.mount")
                }}</cv-structured-list-heading>
                <cv-structured-list-heading>{{
                  $t("status.created")
                }}</cv-structured-list-heading>
              </template>
              <template slot="items">
                <cv-structured-list-item
                  v-for="(volume, index) in status.volumes"
                  :key="index"
                >
                  <cv-structured-list-data>{{
                    volume.name
                  }}</cv-structured-list-data>
                  <cv-structured-list-data class="break-word">{{
                    volume.mount
                  }}</cv-structured-list-data>
                  <cv-structured-list-data>{{
                    volume.created
                  }}</cv-structured-list-data>
                </cv-structured-list-item>
              </template>
            </cv-structured-list>
          </div>
          <cv-skeleton-text
            v-else
            :paragraph="true"
            :line-count="5"
          ></cv-skeleton-text>
        </cv-tile>
      </cv-column>
    </cv-row>
  </cv-grid>
</template>

<script>
import { mapState } from "vuex";
import {
  QueryParamService,
  TaskService,
  IconService,
  NsBackupCard,
  UtilService,
  PageTitleService,
} from "@nethserver/ns8-ui-lib";

import RuntimeStatus from "../components/RuntimeStatus.vue";

export default {
  name: "Status",
  components: {
    RuntimeStatus,
    NsBackupCard: {
      extends: NsBackupCard,
      methods: {
        updateData() {
          NsBackupCard.methods.updateData.call(this);
          // The locked card retains an order-dependent summary across refreshes.
          const results = this.backupsContainingInstance.map(({ id }) =>
            this.status[id] ? this.status[id].success : null
          );
          let success = null;
          if (results.includes(false)) {
            success = false;
          } else if (
            results.length &&
            results.every((result) => result === true)
          ) {
            success = true;
          }
          this.summaryStatus = { success };
        },
      },
    },
  },
  mixins: [
    TaskService,
    QueryParamService,
    IconService,
    UtilService,
    PageTitleService,
  ],
  pageTitle() {
    return this.$t("status.title") + " - " + this.appName;
  },
  data() {
    return {
      q: {
        page: "status",
      },
      urlCheckInterval: null,
      isRedirectChecked: false,
      redirectTimeout: 0,
      status: null,
      pendingStatusTasks: {},
      backupRepositories: [],
      backups: null,
      loading: {
        getStatus: false,
        listBackupRepositories: false,
        listBackups: false,
      },
      error: {
        getStatus: "",
        listBackupRepositories: "",
        listBackups: "",
      },
    };
  },
  computed: {
    ...mapState(["instanceName", "instanceLabel", "core", "appName"]),
    showInventory() {
      return (
        !this.error.getStatus &&
        (this.loading.getStatus || this.status !== null)
      );
    },
    backupLoading() {
      return this.loading.listBackupRepositories || this.loading.listBackups;
    },
    showBackups() {
      return (
        !this.error.listBackupRepositories &&
        !this.error.listBackups &&
        (this.backupLoading || this.backups !== null)
      );
    },
    installationNodeTitle() {
      if (this.status && this.status.node) {
        if (this.status.node_ui_name) {
          return this.status.node_ui_name;
        } else {
          return this.$t("status.node") + " " + this.status.node;
        }
      } else {
        return "-";
      }
    },
    installationNodeTitleTooltip() {
      if (this.status && this.status.node_ui_name) {
        return this.$t("status.node") + " " + this.status.node;
      } else {
        return "";
      }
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
  mounted() {
    this.redirectTimeout = setTimeout(
      () => (this.isRedirectChecked = true),
      200
    );
  },
  beforeDestroy() {
    clearTimeout(this.redirectTimeout);
    clearInterval(this.urlCheckInterval);
    Object.values(this.pendingStatusTasks).forEach((settle) => settle());
  },
  created() {
    this.getStatus();
    this.listBackupRepositories();
  },
  methods: {
    async runStatusTask(action, stateKey, submit, onComplete) {
      const previous = this.pendingStatusTasks[action];
      if (previous) previous();

      this.loading[stateKey] = true;
      this.error[stateKey] = "";
      const eventId = this.getUuid();
      const bus = this.core.$root;
      const abortedEvent = `${action}-aborted-${eventId}`;
      const validationEvent = `${action}-validation-failed-${eventId}`;
      const completedEvent = `${action}-completed-${eventId}`;
      const fail = (error) => {
        if (!settle()) return;
        this.error[stateKey] =
          (error && this.getErrorMessage(error)) ||
          this.$t("error.generic_error");
        this.loading[stateKey] = false;
      };
      const onAborted = () => fail();
      const onCompleted = (taskContext, taskResult) => {
        if (!settle()) return;
        this.loading[stateKey] = false;
        onComplete(taskResult.output);
      };
      const settle = () => {
        if (this.pendingStatusTasks[action] !== settle) return false;
        delete this.pendingStatusTasks[action];
        bus.$off(abortedEvent, onAborted);
        bus.$off(validationEvent, onAborted);
        bus.$off(completedEvent, onCompleted);
        return true;
      };

      this.pendingStatusTasks[action] = settle;
      bus.$once(abortedEvent, onAborted);
      bus.$once(validationEvent, onAborted);
      bus.$once(completedEvent, onCompleted);

      try {
        await submit({
          action,
          extra: {
            title: this.$t("action." + action),
            isNotificationHidden: true,
            eventId,
          },
        });
      } catch (error) {
        fail(error);
      }
    },
    getStatus() {
      return this.runStatusTask(
        "get-status",
        "getStatus",
        (task) => this.createModuleTaskForApp(this.instanceName, task),
        this.getStatusCompleted
      );
    },
    getStatusCompleted(output) {
      this.status = output;
    },
    listBackupRepositories() {
      // A backup list belongs to the repository snapshot that requested it.
      const cancelBackups = this.pendingStatusTasks["list-backups"];
      if (cancelBackups) cancelBackups();
      this.loading.listBackups = false;
      this.error.listBackups = "";
      return this.runStatusTask(
        "list-backup-repositories",
        "listBackupRepositories",
        (task) => this.createClusterTaskForApp(task),
        this.listBackupRepositoriesCompleted
      );
    },
    listBackupRepositoriesCompleted(output) {
      this.backupRepositories = [...output.repositories].sort(
        this.sortByProperty("name")
      );
      this.listBackups();
    },
    listBackups() {
      return this.runStatusTask(
        "list-backups",
        "listBackups",
        (task) => this.createClusterTaskForApp(task),
        this.listBackupsCompleted
      );
    },
    listBackupsCompleted(output) {
      this.backups = output.backups
        .map((backup) => {
          const repo = this.backupRepositories.find(
            (r) => r.id == backup.repository
          );
          return repo ? { ...backup, repoName: repo.name } : backup;
        })
        .sort(this.sortByProperty("name"));
    },
  },
};
</script>

<style scoped lang="scss">
@import "../styles/carbon-utils";

.break-word {
  word-wrap: break-word;
  max-width: 30vw;
}
</style>
