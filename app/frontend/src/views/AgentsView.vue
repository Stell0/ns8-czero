<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'
import { useMutation } from '@pinia/colada'
import {
  NeButton,
  NeLink,
  NeRadioSelection,
  NeSkeleton,
  NeTextInput,
  NeTextArea,
} from '@nethesis/vue-components'
import { useSession } from '../stores/session'
import { useDraftGuard } from '../composables/draft'
import { ApiError, request, localURL, StaleResponse } from '../api/client'
import { useResource } from '../api/queries'
import ResourceState from '../components/ResourceState.vue'
import ErrorNotice from '../components/ErrorNotice.vue'
const session = useSession()
const route = useRoute()
const signIn = computed(() => {
  const selected = route.query.space_id
  const target =
    selected === undefined
      ? 'agents'
      : 'agents?' +
        new URLSearchParams({
          space_id: typeof selected === 'string' ? selected : '',
        })
  return localURL('auth/sign-in?return_to=' + encodeURIComponent(target))
})
const spaceErrorKey = computed(() => {
  const error = session.error
  if (!(error instanceof ApiError)) return null
  if (error.code === 'space_unavailable') return 'errors.spaceDenied'
  if (error.code === 'invalid_space_request') return 'errors.invalid'
  return null
})
const { t } = useI18n(),
  appId = ref('')
const assistants = [
  {
    id: 'chatgpt',
    label: 'ChatGPT',
    url: 'https://chatgpt.com/plugins?directoryTab=personal',
    skills: 'https://chatgpt.com/skills',
    download: 'agents/c0-memory.skill',
  },
  {
    id: 'claude',
    label: 'Claude',
    url: 'https://claude.ai/',
    download: 'agents/c0-skill.zip',
  },
  {
    id: 'grok',
    label: 'Grok',
    url: 'https://grok.com/connectors',
    download: 'agents/c0-skill.md',
  },
  {
    id: 'gemini',
    label: 'Gemini',
    url: 'https://gemini.google.com/',
    download: 'agents/c0-skill.md',
  },
]
const assistant = ref('')
const provider = computed(() =>
  assistants.find(({ id }) => id === assistant.value),
)
const advanced = ref(false)
const { data, error, isPending, isLoading } = useResource(
  () => 'agent-connection',
  () =>
    request<{
      available: boolean
      mcp_url: string | null
      name: string
    }>('/agents/connection.json', {}, false),
  () => true,
  true,
)
const advertisedConnection = computed(() => {
  const value = data.value
  const url = value?.mcp_url
  if (
    value?.available !== true ||
    typeof url !== 'string' ||
    !/^https:\/\/[^/?#@\\\s]+\/mcp$/.test(url) ||
    !URL.canParse(url)
  )
    return null
  return { url, name: value.name }
})
// A cached advertisement identifies the context query while discovery refreshes.
const connection = computed(() =>
  isLoading.value ? null : advertisedConnection.value,
)
const packageAvailable = computed(() => {
  const url = connection.value?.url
  if (!url) return false

  // Instance packages require a canonical HTTPS DNS hostname on port 443.
  const host = new URL(url).hostname
  return (
    (url === `https://${host}/mcp` || url === `https://${host}:443/mcp`) &&
    host.length <= 253 &&
    host.includes('.') &&
    /[a-z]/.test(host.slice(host.lastIndexOf('.') + 1)) &&
    host
      .split('.')
      .every((label) => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label))
  )
})
const firstQuestion = computed(() => {
  if (!connection.value) return ''
  return t(
    packageAvailable.value
      ? 'agents.setup.firstQuestion'
      : 'agents.setup.firstQuestionConnection',
    {
      url: connection.value.url,
      space:
        session.ready && session.space
          ? t('agents.setup.useSpace', {
              name: session.space.name,
              id: session.space.id,
            })
          : t('agents.setup.chooseSpace'),
    },
  )
})
interface Workflow {
  id: string
  title: string
  steps: string[]
}
const capabilities = useResource(
  () => 'agent-capabilities',
  () =>
    request<{
      operations: { name: string }[]
      guidance: { rules: string[]; workflows: Workflow[] }
    }>('/agents/capabilities.json', {}, false),
  () => advanced.value,
)
const workflows = computed(
  () =>
    capabilities.data.value?.guidance.workflows.filter(
      (flow) =>
        session.canWrite ||
        [
          'research',
          'structured-research',
          'selective-context',
          'cross-space-navigation',
        ].includes(flow.id),
    ) || [],
)
const operationNames = computed(
  () => new Set(capabilities.data.value?.operations.map((op) => op.name)),
)
const compilerAvailable = computed(() =>
  ['compilation_policy_get', 'compilation_status_get'].every((name) =>
    operationNames.value.has(name),
  ),
)
const compilerView = useDraftGuard()
const compilerContext = useResource(
  () => `compiler-prompt-context:${advertisedConnection.value?.url ?? ''}`,
  async () => {
    const { space, account } = session
    const url = connection.value?.url
    const current = compilerView.current()
    const operations = operationNames.value
    if (!space) throw new ApiError(403, 'space_unavailable')
    if (!url) throw new StaleResponse()
    function checkConnection() {
      if (!current() || advertisedConnection.value?.url !== url)
        throw new StaleResponse()
    }
    const policy = await request<{
      space_id: string
      revision: number
      data: { enabled: boolean; timezone: string; publication_mode: string }
    }>('compilation/policy')
    checkConnection()
    if (policy.space_id !== space.id) throw new ApiError(409)
    let project = null
    const legacy =
      !space.shared &&
      (!operations.has('space_automation_get') ||
        (await request<{ legacy: boolean }>('space/automation')).legacy)
    checkConnection()
    if (legacy && operations.has('project_get')) {
      try {
        const stored = await request<{
          data: {
            version: number
            manifest: {
              project_id: string
              space_id: string
              timezone: string
              schedule: Record<string, unknown>
            }
          }
        }>('project')
        if (
          stored.data.manifest.space_id !== space.id ||
          stored.data.manifest.project_id !== space.id
        )
          throw new ApiError(409)
        project = {
          manifest_version: stored.data.version,
          ...stored.data.manifest,
        }
      } catch (cause) {
        if (!(cause instanceof ApiError && cause.status === 404)) throw cause
      }
    }
    return {
      connection: url,
      space_id: space.id,
      account_id: account,
      policy_revision: policy.revision,
      policy: policy.data,
      project,
    }
  },
  () =>
    advanced.value &&
    !!connection.value &&
    !capabilities.isLoading.value &&
    compilerAvailable.value,
)
const compilerLoading = computed(
  () =>
    capabilities.isLoading.value ||
    (compilerAvailable.value &&
      (compilerContext.isPending.value || compilerContext.isLoading.value)),
)
const compilerTasks = computed(() => {
  const url = connection.value?.url
  const context = compilerContext.data.value
  if (
    !url ||
    !compilerAvailable.value ||
    compilerLoading.value ||
    context?.connection !== url ||
    context.space_id !== session.space?.id ||
    context.account_id !== session.account
  )
    return []
  const kinds = session.canWrite
    ? [
        'compile',
        'bootstrap',
        'feedback',
        'daily',
        'weekly',
        'chatgpt',
        'external',
        'status',
      ]
    : ['status']
  const required: Record<string, string[]> = {
    compile: [
      'compilation_plan_validate',
      'compilation_apply',
      'compilation_verify',
    ],
    bootstrap: ['compilation_discover', 'compilation_assessment_complete'],
    feedback: [
      'compilation_propose',
      'compilation_source_bindings_get',
      'compilation_tasks_list',
      'compilation_tasks_get',
      'knowledge_search',
      'wiki_pages_get',
      'spaces_get',
    ],
    daily: [
      'compilation_discover',
      'compilation_assessment_complete',
      'compilation_verify',
    ],
    weekly: ['compilation_semantic_select', 'compilation_semantic_review'],
    chatgpt: [
      'compilation_discover',
      'compilation_assessment_complete',
      'compilation_verify',
    ],
    external: [
      'compilation_discover',
      'compilation_assessment_complete',
      'compilation_verify',
    ],
    status: ['compilation_status_get', 'compilation_discovery_get'],
  }
  return kinds
    .filter((id) =>
      required[id].every((name) => operationNames.value.has(name)),
    )
    .map((id) => ({
      id,
      title: t(`agents.compiler.${id}Title`),
      body:
        t('agents.compiler.binding') +
        '\n' +
        JSON.stringify(context, null, 2) +
        '\n\n' +
        t(`agents.compiler.${id}`) +
        (id === 'chatgpt'
          ? '\n\n' +
            t('agents.compiler.daily') +
            '\n\n' +
            t('agents.compiler.weekly')
          : '') +
        '\n\n' +
        t('agents.compiler.rules'),
    }))
})
const tasks = computed(() => [
  ...compilerTasks.value,
  { id: 'read', title: t('agents.read'), body: t('agents.readTask') },
  ...(session.canWrite
    ? ['create', 'update', 'ingest'].map((id) => ({
        id,
        title: t(`agents.${id}`),
        body: t(`agents.${id}Task`),
      }))
    : []),
  ...workflows.value
    .filter((flow) =>
      ['evidence', 'investigation', 'consolidate'].includes(flow.id),
    )
    .map((flow) => ({
      id: flow.id,
      title: flow.title,
      body: flow.steps.join('\n'),
    })),
])
function instructions(body: string) {
  const space = session.space
  const url = connection.value?.url
  if (!session.ready || !space || !url) return ''
  return (
    t('agents.taskConnection', {
      url,
      name: space.name,
      space: space.id,
    }) +
    '\n\n' +
    body +
    '\n\n' +
    t('agents.taskRules')
  )
}
const copied = ref('')
watch(
  () => [
    session.space?.id,
    session.account,
    session.generation,
    assistant.value,
    connection.value?.url,
    compilerContext.isLoading.value,
  ],
  () => {
    copied.value = ''
  },
)
function copyText(target: string) {
  if (target === 'url') return connection.value?.url
  if (target === 'question') return firstQuestion.value
  const task = tasks.value.find(({ id }) => id === target)
  return task && instructions(task.body)
}
async function copy(target: string) {
  const url = connection.value?.url
  const body = copyText(target)
  if (!url || !body) return
  copied.value = ''
  const current = draft.current()
  try {
    await navigator.clipboard.writeText(body)
    if (current() && connection.value?.url === url && copyText(target) === body)
      copied.value = target
  } catch {
    /* The read-only field remains selectable. */
  }
}
const draft = useDraftGuard([
  appId,
  assistant,
  advanced,
  () => connection.value?.url,
])
const download = useMutation({
  mutation: async () => {
    if (!session.ready || !packageAvailable.value) return
    const current = draft.current()
    const blob = await request<Blob>(
      '/agents/plugin.zip',
      {
        method: 'POST',
        data: { chatgpt_app_id: appId.value },
        responseType: 'blob',
      },
      false,
    )
    if (!current()) return
    if (blob.type !== 'application/zip') throw new ApiError(502)
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = 'c0-plugin.zip'
    anchor.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  },
})
</script>
<template>
  <div class="max-w-3xl space-y-6">
    <p v-if="spaceErrorKey" role="alert">{{ t(spaceErrorKey) }}</p>
    <ResourceState
      v-else
      :error="isLoading ? undefined : error"
      :loading="isPending || isLoading"
    >
      <NeSkeleton
        v-if="connection && session.loading"
        class="h-24"
        role="status"
        :aria-label="t('agents.setup.checkingSession')"
      />
      <template v-else-if="connection">
        <NeRadioSelection
          v-model="assistant"
          :label="t('agents.setup.assistant')"
          :options="assistants"
          card
          grid-style="grid-cols-2 gap-3 sm:grid-cols-4"
        />
        <ol
          v-if="provider"
          class="mt-6 space-y-6 rounded-lg border border-default p-4 sm:p-6"
        >
          <li class="space-y-3">
            <h2 class="text-lg">{{ t('agents.setup.connect') }}</h2>
            <p>
              {{
                t(`agents.setup.${assistant}.connect`, {
                  name: connection.name,
                })
              }}
            </p>
            <NeLink
              :href="provider.url"
              target="_blank"
              rel="noopener noreferrer"
            >
              {{ t('agents.setup.open', { name: provider.label }) }}
            </NeLink>
            <NeTextInput
              :model-value="connection.url"
              :label="t('agents.url')"
              readonly
            />
            <div class="flex flex-wrap items-center gap-3">
              <NeButton kind="secondary" @click="copy('url')">
                {{ t('agents.copyURL') }}
              </NeButton>
              <p role="status" class="text-sm">
                {{ copied === 'url' ? t('agents.setup.urlCopied') : '' }}
              </p>
            </div>
            <p class="text-sm text-text-secondary">
              {{ t('agents.setup.authorize') }}
            </p>
            <p class="text-sm text-text-secondary">
              {{
                t(
                  assistant === 'chatgpt' && !packageAvailable
                    ? 'agents.setup.chatgpt.connectionRequirements'
                    : `agents.setup.${assistant}.requirements`,
                )
              }}
            </p>
          </li>
          <li
            v-if="packageAvailable"
            class="space-y-3 border-t border-default pt-4"
          >
            <h2 class="text-lg">{{ t('agents.setup.installSkill') }}</h2>
            <p>{{ t(`agents.setup.${assistant}.install`) }}</p>
            <div class="flex flex-wrap gap-x-4 gap-y-2">
              <NeLink :href="localURL(provider.download)">{{
                t('agents.skill')
              }}</NeLink>
              <NeLink
                v-if="provider.skills"
                :href="provider.skills"
                target="_blank"
                rel="noopener noreferrer"
              >
                {{ t('agents.setup.openSkills') }}
              </NeLink>
            </div>
          </li>
          <li class="space-y-3 border-t border-default pt-4">
            <h2 class="text-lg">{{ t('agents.setup.try') }}</h2>
            <p>
              {{
                t(
                  packageAvailable
                    ? 'agents.setup.tryDescription'
                    : 'agents.setup.tryDescriptionConnection',
                )
              }}
            </p>
            <NeTextArea
              :model-value="firstQuestion"
              :label="t('agents.setup.question')"
              readonly
              :rows="5"
            />
            <div class="flex flex-wrap items-center gap-3">
              <NeButton kind="secondary" @click="copy('question')">
                {{ t('agents.setup.copyQuestion') }}
              </NeButton>
              <p role="status" class="text-sm">
                {{
                  copied === 'question' ? t('agents.setup.questionCopied') : ''
                }}
              </p>
            </div>
          </li>
        </ol>
      </template>
      <p v-else>{{ t('agents.unavailable') }}</p>
    </ResourceState>
    <RouterLink v-if="session.ready" to="/account" class="text-link">
      {{ t('agents.setup.manage') }}
    </RouterLink>
    <a v-else-if="!spaceErrorKey" :href="signIn" class="text-link">
      {{ t('account.signin') }}
    </a>
    <details
      v-if="session.ready"
      :open="advanced"
      class="rounded-lg border border-default p-4"
      @toggle="advanced = ($event.target as HTMLDetailsElement).open"
    >
      <summary>{{ t('agents.setup.advanced') }}</summary>
      <div v-if="advanced" class="mt-4 space-y-6">
        <form
          v-if="assistant === 'chatgpt' && packageAvailable"
          class="max-w-xl space-y-3"
          @submit.prevent="!download.isLoading.value && download.mutate()"
        >
          <h2 class="text-lg">{{ t('agents.setup.chatgpt.packageTitle') }}</h2>
          <p>{{ t('agents.setup.chatgpt.packageHelp') }}</p>
          <NeTextInput v-model="appId" :label="t('agents.appId')" />
          <NeButton
            type="submit"
            kind="secondary"
            :loading="download.isLoading.value"
            :disabled="download.isLoading.value || !appId.trim()"
          >
            {{ t('agents.plugin') }}
          </NeButton>
          <ErrorNotice
            v-if="download.error.value"
            :error="download.error.value"
          />
        </form>
        <RouterLink to="/account" class="text-link">
          {{ t('agents.automationKeys') }}
        </RouterLink>
        <ResourceState
          :error="capabilities.error.value"
          :loading="capabilities.isPending.value"
        >
          <section class="mt-4 space-y-4">
            <h2 class="text-lg">{{ t('agents.rules') }}</h2>
            <ul class="list-disc space-y-2 pl-5" lang="en">
              <li
                v-for="rule in capabilities.data.value?.guidance.rules"
                :key="rule"
              >
                {{ rule }}
              </li>
            </ul>
          </section>
          <section class="mt-4 space-y-4">
            <h2 class="text-lg">{{ t('agents.workflows') }}</h2>
            <p>
              {{ t('agents.currentAccess', { role: session.space?.role }) }}
            </p>
            <details
              v-for="flow in workflows"
              :key="flow.id"
              :data-workflow="flow.id"
              class="rounded-lg border border-default p-4"
              lang="en"
            >
              <summary>{{ flow.title }}</summary>
              <ol class="mt-3 list-decimal space-y-3 pl-5">
                <li v-for="step in flow.steps" :key="step">{{ step }}</li>
              </ol>
            </details>
          </section>
          <section v-if="connection" class="mt-4 space-y-4">
            <h2 class="text-lg">{{ t('agents.tasks') }}</h2>
            <ResourceState
              v-if="
                compilerLoading ||
                (compilerAvailable && compilerContext.error.value)
              "
              :error="compilerLoading ? undefined : compilerContext.error.value"
              :loading="compilerLoading"
            />
            <p
              v-else-if="
                !compilerAvailable ||
                (session.canWrite
                  ? compilerTasks.length < 8
                  : !compilerTasks.length)
              "
            >
              {{ t('agents.compiler.upgrade') }}
            </p>
            <details
              v-for="task in tasks"
              :key="task.id"
              :data-task="task.id"
              class="rounded-lg border border-default p-4"
            >
              <summary>{{ task.title }}</summary>
              <div class="mt-4 space-y-3">
                <NeTextArea
                  :model-value="instructions(task.body)"
                  readonly
                  :label="t('agents.instructions')"
                  :rows="8"
                />
                <NeButton kind="secondary" @click="copy(task.id)">
                  {{ t('agents.copy') }}
                </NeButton>
                <p role="status" class="text-sm">
                  {{ copied === task.id ? t('agents.copied') : '' }}
                </p>
              </div>
            </details>
          </section>
        </ResourceState>
      </div>
    </details>
  </div>
</template>
