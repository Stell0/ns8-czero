<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import {
  NeButton,
  NeCheckbox,
  NeListbox,
  NeTextArea,
  NeTextInput,
} from '@nethesis/vue-components'
import { request, ApiError } from '../api/client'
import { useResource } from '../api/queries'
import { ReplayIdentity } from '../api/replay'
import { useDraftGuard } from '../composables/draft'
import { useSession } from '../stores/session'
import ResourceState from '../components/ResourceState.vue'
import ErrorNotice from '../components/ErrorNotice.vue'
import ProjectsView from './ProjectsView.vue'

const available =
  document
    .querySelector('meta[name="c0-space-automation"]')
    ?.getAttribute('content') !== 'false'
const session = useSession()
const { t, locale } = useI18n()
const features = ['wiki', 'research', 'report'] as const
const days = [
  'monday',
  'tuesday',
  'wednesday',
  'thursday',
  'friday',
  'saturday',
  'sunday',
]
type Feature = (typeof features)[number]
interface Routine {
  enabled: boolean
  prompt: string
  time: string
  weekday: string
}
interface Settings {
  purpose: string
  scope: string
  language: string
  timezone: string
  wiki: Routine & { weekly_time: string; publication_mode: string }
  research: Routine & { frequency: string }
  report: Routine & { frequency: string }
}
interface Configuration {
  space_id: string
  revision: number
  policy_revision: number
  project_revision: number
  legacy: boolean
  legacy_schedule: boolean
  settings: Settings
}
interface Run {
  feature: Feature
  state: string
  updated_at: string
}
interface Status {
  space_id: string
  revision: number
  policy_revision: number
  cycles: Run[]
  wiki_runs: Run[]
}
const path = 'space/automation'
const resource = useResource(
  () => 'space-automation',
  async () => {
    const config = await request<Configuration>(path)
    const status = await request<Status>(path + '/status')
    if (
      config.space_id !== session.space?.id ||
      status.space_id !== config.space_id ||
      status.revision !== config.revision ||
      status.policy_revision !== config.policy_revision
    )
      throw new ApiError(409)
    return { config, status }
  },
  () => available && !!session.space && !session.space.shared,
)
const latest = computed(() => resource.data.value?.config)
const config = ref<Configuration>()
const draft = ref<Settings>()
const converted = ref(false)
const history = ref(false)
const saved = ref(false)
const failure = ref<unknown>()
const saving = ref(false)
const replay = new ReplayIdentity()
const guard = useDraftGuard([() => session.generation, () => session.space?.id])
const dirty = computed(
  () => JSON.stringify(config.value?.settings) !== JSON.stringify(draft.value),
)
const admin = computed(() => session.isAdmin && session.space?.role === 'admin')
watch(
  [latest, () => session.generation, () => session.account, admin],
  (
    [value, generation, account, canEdit],
    [, priorGeneration, priorAccount, couldEdit],
  ) => {
    // Colada refreshes on visibility changes. Keep both the draft and the
    // revisions it was based on until the operator saves or discards it.
    if (
      value &&
      value.space_id === config.value?.space_id &&
      generation === priorGeneration &&
      account === priorAccount &&
      canEdit === couldEdit &&
      (saving.value || dirty.value || converted.value)
    ) {
      if (
        !saving.value &&
        (value.revision !== config.value.revision ||
          value.project_revision !== config.value.project_revision ||
          value.policy_revision !== config.value.policy_revision)
      ) {
        failure.value = new ApiError(409)
      }
      return
    }
    history.value = saving.value = saved.value = false
    discard()
  },
  { immediate: true, flush: 'sync' },
)
const allowed = computed(() => admin.value && !config.value?.legacy_schedule)
const enabled = computed(() =>
  features.some((name) => draft.value?.[name].enabled),
)
const valid = computed(() => {
  const form = draft.value
  if (
    !form ||
    (enabled.value && !form.purpose.trim()) ||
    !form.language.trim() ||
    !form.timezone.trim()
  )
    return false
  const time = /^([01]\d|2[0-3]):[0-5]\d$/
  return (
    time.test(form.wiki.weekly_time) &&
    features.every(
      (name) => form[name].prompt.trim() && time.test(form[name].time),
    )
  )
})
function last(name: Feature) {
  const status = resource.data.value?.status
  const run =
    name === 'wiki'
      ? status?.wiki_runs[0]
      : status?.cycles.find((row) => row.feature === name)
  if (!run) return t('automation.never')
  return t('automation.last', {
    state: t('automation.states.' + run.state),
    when: new Date(run.updated_at).toLocaleString(locale.value),
  })
}
function options(values: string[]) {
  return values.map((id) => ({ id, label: t('automation.' + id) }))
}
function discard() {
  config.value = latest.value
  draft.value = config.value
    ? JSON.parse(JSON.stringify(config.value.settings))
    : undefined
  replay.clear()
  converted.value = false
  failure.value = undefined
}
async function save() {
  const view = config.value
  if (
    !allowed.value ||
    !view ||
    !draft.value ||
    saving.value ||
    !valid.value ||
    view.space_id !== session.space?.id ||
    (view.legacy && !converted.value)
  )
    return
  const current = guard.start()
  failure.value = undefined
  saving.value = true
  saved.value = false
  try {
    const data = replay.data(path, {
      settings: draft.value,
      expected_revision: view.revision,
      policy_revision: view.policy_revision,
      project_revision: view.project_revision,
      convert_legacy: view.legacy && converted.value,
      authorization_ref:
        'space-settings:' + view.space_id + ':' + view.revision,
    })
    const result = await request<{ space_id: string; revision: number }>(path, {
      method: 'PUT',
      data,
    })
    if (!current()) return
    if (
      result.space_id !== view.space_id ||
      result.revision !== view.revision + 1
    )
      throw new ApiError(409)
    await resource.refetch()
    if (current() && latest.value?.revision === result.revision) {
      discard()
      saved.value = true
    }
  } catch (error) {
    if (current()) failure.value = error
  } finally {
    if (current()) saving.value = false
  }
}
const instructions = computed(() =>
  t('automation.handoff', {
    host: location.origin,
    account: session.account,
    space: config.value?.space_id,
  }),
)
</script>
<template>
  <ProjectsView v-if="!available" />
  <p v-else-if="session.space?.shared">{{ t('automation.choose') }}</p>
  <ResourceState
    v-else
    :error="resource.error.value"
    :loading="resource.isPending.value"
  >
    <div
      v-if="config && draft && config.space_id === session.space?.id"
      class="max-w-4xl space-y-6"
    >
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h2 class="text-xl">{{ session.space.name }}</h2>
          <p class="mt-1 text-sm text-text-secondary">
            {{ t('automation.description') }}
          </p>
        </div>
        <NeButton
          kind="secondary"
          :disabled="saving || dirty"
          @click="resource.refetch()"
          >{{ t('common.reload') }}</NeButton
        >
      </div>
      <p
        v-if="config.legacy"
        class="rounded-lg border border-default bg-elevation-1 p-4"
      >
        {{
          t(config.legacy_schedule ? 'automation.stop' : 'automation.legacy')
        }}
      </p>
      <form class="space-y-5" @submit.prevent="save">
        <fieldset :disabled="!allowed || saving" class="space-y-5">
          <div class="grid gap-4 sm:grid-cols-2">
            <NeTextArea
              v-model="draft.purpose"
              :label="t('automation.purpose')"
            />
            <NeTextArea v-model="draft.scope" :label="t('automation.scope')" />
            <NeTextInput
              v-model="draft.language"
              :label="t('automation.language')"
            />
            <NeTextInput
              v-model="draft.timezone"
              :label="t('automation.timezone')"
            />
          </div>
          <section
            v-for="name in features"
            :key="name"
            class="rounded-lg border border-default p-5"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h3 class="text-lg">{{ t('automation.' + name) }}</h3>
              <NeCheckbox
                v-model="draft[name].enabled"
                :label="t('automation.enabled')"
              />
            </div>
            <p class="mt-1 text-sm text-text-secondary">
              {{ t('automation.' + name + 'Help') }}
            </p>
            <p class="mt-2 text-sm">{{ last(name) }}</p>
            <div v-if="draft[name].enabled" class="mt-4 space-y-4">
              <NeTextArea
                v-model="draft[name].prompt"
                :label="t('automation.prompt')"
              />
              <div class="grid gap-4 sm:grid-cols-2">
                <NeListbox
                  v-if="name !== 'wiki'"
                  v-model="draft[name].frequency"
                  :options="options(['daily', 'weekly'])"
                  :label="t('automation.frequency')"
                  :no-options-label="t('common.options')"
                  :optional-label="t('common.optional')"
                />
                <NeListbox
                  v-else
                  v-model="draft.wiki.publication_mode"
                  :options="options(['queue_only', 'automatic_supported'])"
                  :label="t('automation.publish')"
                  :no-options-label="t('common.options')"
                  :optional-label="t('common.optional')"
                />
                <NeTextInput
                  v-model="draft[name].time"
                  :label="
                    t(
                      name === 'wiki'
                        ? 'automation.dailyTime'
                        : 'automation.time',
                    )
                  "
                />
                <NeListbox
                  v-if="name === 'wiki' || draft[name].frequency === 'weekly'"
                  v-model="draft[name].weekday"
                  :options="options(days)"
                  :label="t('automation.weekday')"
                  :no-options-label="t('common.options')"
                  :optional-label="t('common.optional')"
                />
                <NeTextInput
                  v-if="name === 'wiki'"
                  v-model="draft.wiki.weekly_time"
                  :label="t('automation.weeklyTime')"
                />
              </div>
              <p
                v-if="
                  name === 'wiki' &&
                  draft.wiki.publication_mode === 'automatic_supported'
                "
                class="text-sm"
              >
                {{ t('automation.review') }}
              </p>
            </div>
          </section>
          <NeCheckbox
            v-if="config.legacy && allowed"
            v-model="converted"
            :label="t('automation.convert')"
          />
        </fieldset>
        <p v-if="allowed && !valid" role="status">
          {{ t('automation.invalid') }}
        </p>
        <ErrorNotice v-if="failure" :error="failure" />
        <div v-if="allowed" class="flex flex-wrap items-center gap-4">
          <NeButton
            kind="primary"
            :disabled="
              saving ||
              !valid ||
              (config.legacy && !converted) ||
              (!dirty && !converted && config.revision > 0)
            "
            @click.prevent="save"
            >{{ t('common.save') }}</NeButton
          >
          <NeButton
            v-if="dirty || converted"
            kind="tertiary"
            :disabled="saving"
            @click.prevent="discard"
            >{{ t('common.cancel') }}</NeButton
          >
          <p v-if="saved && !dirty" role="status">
            {{ t('automation.saved') }}
          </p>
        </div>
      </form>
      <section
        v-if="
          enabled &&
          !dirty &&
          !config.legacy &&
          config.revision &&
          session.canWrite
        "
        class="space-y-3 rounded-lg bg-elevation-1 p-5"
      >
        <h3 class="text-lg">{{ t('automation.setup') }}</h3>
        <p>{{ t('automation.setupHelp') }}</p>
        <p
          class="select-all rounded-lg border border-default bg-elevation-0 p-4 text-sm"
        >
          {{ instructions }}
        </p>
      </section>
      <NeButton
        v-if="config.project_revision"
        kind="secondary"
        :aria-expanded="history"
        @click="history = !history"
        >{{ t('automation.history') }}</NeButton
      >
      <ProjectsView v-if="config.project_revision && history" />
    </div>
  </ResourceState>
</template>
