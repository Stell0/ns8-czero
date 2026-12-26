<script setup lang="ts">
import { computed, ref, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useMutation } from '@pinia/colada'
import {
  NeButton,
  NeTextInput,
  NeProgressBar,
  NeInlineNotification,
  NeModal,
  NeTable,
  NeTableHead,
  NeTableHeadCell,
  NeTableBody,
  NeTableRow,
  NeTableCell,
} from '@nethesis/vue-components'
import {
  automaticSourcesAvailable,
  ingestionDiagnosticsAvailable,
} from '../api/features'
import { ReplayIdentity } from '../api/replay'
import { ApiError, request } from '../api/client'
import {
  knowledge,
  type FullDocument,
  type Source,
  type Version,
  type Citation,
} from '../api/knowledge'
import { useResource } from '../api/queries'
import { useSession } from '../stores/session'
import SourceUpload from '../components/SourceUpload.vue'
import ResourceState from '../components/ResourceState.vue'
import SourceDocument from '../components/SourceDocument.vue'
import PdfRetry from '../components/PdfRetry.vue'
import ErrorNotice from '../components/ErrorNotice.vue'
const route = useRoute(),
  router = useRouter(),
  session = useSession(),
  { t } = useI18n()
const id = computed(() => String(route.params.id || ''))
const offset = computed(() => Math.max(0, Number(route.query.offset) || 0))
const query = computed(() => String(route.query.query || ''))
const filter = ref(query.value),
  upload = ref(false),
  replacement = ref<Source>(),
  confirmRevision = ref<number>()
const reviewVersion = ref<Version>()
const list = useResource(
  () => `sources:${offset.value}`,
  () => knowledge.sources(offset.value),
  () => !id.value && !query.value,
)
interface IngestionItem {
  source_id: string
  title: string
  state: string
  current_available: boolean
  next_step: string
  error_code: string | null
  original: string
  possible_duplicate: boolean
}
const diagnosticsAvailable = ingestionDiagnosticsAvailable()
const reviewIngestion = ref(false)
const diagnosticsOffset = ref(0)
const diagnostics = useResource(
  () => `ingestion-diagnostics:${diagnosticsOffset.value}`,
  () =>
    request<{ items: IngestionItem[] }>(
      `ingestion-diagnostics?offset=${diagnosticsOffset.value}`,
    ),
  () => diagnosticsAvailable && reviewIngestion.value && !id.value,
)
watch(
  () => session.generation,
  () => {
    reviewIngestion.value = false
    diagnosticsOffset.value = 0
  },
)
const matches = useResource(
  () => `source-search:${query.value}:${offset.value}`,
  () =>
    request<{ citations: Citation[] }>(
      `sources/search?${new URLSearchParams({ query: query.value, limit: '50', offset: String(offset.value) })}`,
    ),
  () => !id.value && !!query.value,
)
const entries = computed(() => list.data.value?.documents || [])
watch(query, (value) => {
  filter.value = value
})
function search() {
  void router.push({
    query: {
      ...route.query,
      query: filter.value || undefined,
      offset: undefined,
    },
  })
}
const document = useResource(
  () =>
    `document:${id.value}:${route.query.version || ''}:${route.query.reference || ''}:${route.query.revision_id || ''}`,
  async () => {
    const { reference, version, revision_id: revision } = route.query
    const selectors = [reference, version, revision].filter(
      (value) => value !== undefined,
    )
    if (
      selectors.length > 1 ||
      selectors.some((value) => typeof value !== 'string' || !value) ||
      (reference !== undefined && reference !== 'document')
    )
      throw new ApiError(422)
    return reference === 'document'
      ? request<FullDocument>(
          `source-versions/${(await request<{ data: { version_id: string } }>(`references/document/${encodeURIComponent(id.value)}`)).data.version_id}/full-document`,
        )
      : typeof route.query.version === 'string'
        ? request<FullDocument>(
            `source-versions/${encodeURIComponent(route.query.version)}/full-document`,
          )
        : knowledge.document(
            id.value,
            typeof route.query.revision_id === 'string'
              ? route.query.revision_id
              : undefined,
          )
  },
  () => !!id.value,
)
const sourceId = computed(() =>
  document.data.value && !document.data.value.multipart
    ? document.data.value.parts[0]?.source_id || id.value
    : '',
)
const source = useResource(
  () => `source:${sourceId.value}`,
  () => knowledge.source(sourceId.value),
  () => !!sourceId.value,
)
const versions = useResource(
  () => `versions:${sourceId.value}`,
  () => knowledge.versions(sourceId.value),
  () => !!sourceId.value,
)
interface Progress {
  version_id: string
  generation: number
  state: string
  error_code: string | null
  current_available: boolean
  can_retry_version?: boolean
  run: {
    id: string
    state: string
    revision: number
    failed: number
    completed: number
    expected_units: number
    error_code: string | null
  } | null
}
const progress = useResource(
  () => `progress:${sourceId.value}`,
  () => request<Progress>(`sources/${sourceId.value}/extraction`),
  () => !!sourceId.value,
)
const exactSelection = computed(() =>
  ['version', 'reference', 'revision_id'].some(
    (key) => route.query[key] !== undefined,
  ),
)
function matchesViewedVersion(versionId?: string) {
  const viewed = document.data.value
  return (
    !!viewed &&
    !viewed.multipart &&
    (!exactSelection.value || (!!versionId && versionId === viewed.revision_id))
  )
}
const viewedProgress = computed(() =>
  matchesViewedVersion(progress.data.value?.version_id)
    ? progress.data.value
    : undefined,
)
const extractionFailure = computed(() => {
  const viewed = document.data.value
  if (!viewed || viewed.multipart) return
  const current = viewedProgress.value
  if (current) {
    return current.state === 'failed'
      ? current.error_code || viewed.error_code || ''
      : undefined
  }
  return viewed.error_code || undefined
})
const recoveryVersion = computed(() => {
  const latest = versions.data.value?.versions[0]
  const current = progress.data.value
  if (
    !session.canWrite ||
    !latest ||
    source.data.value?.id !== latest.source_id ||
    !matchesViewedVersion(latest.id) ||
    (current?.version_id &&
      (latest.id !== current.version_id ||
        latest.generation !== current.generation))
  )
    return undefined
  return latest
})
const needsPdfReview = computed(() =>
  [
    'encrypted_pdf',
    'pdf_password_required',
    'pdf_password_incorrect',
    'pdf_extraction_approval_required',
    'pdf_unlock_unavailable',
  ].includes(
    recoveryVersion.value?.error_code || viewedProgress.value?.error_code || '',
  ),
)
const retryable = computed(() => {
  const version = recoveryVersion.value
  const current = viewedProgress.value
  if (!version?.original_present) return false
  if (current?.error_code === 'staging_expired')
    return (
      current.state === 'failed' &&
      current.can_retry_version === true &&
      current.generation === version.generation
    )
  if (current?.run) {
    return current.run.state === 'failed' && current.run.failed > 0
  }
  return (
    version.state === 'failed' &&
    ![
      'unsupported_scan',
      'no_text',
      'invalid_pdf',
      'too_large',
      'extraction_units_disabled',
      'extraction_manifest_exceeds_queue_limit',
    ].includes(version.error_code || '')
  )
})
const cancellable = computed(() => {
  const run = viewedProgress.value?.run
  return (
    !!recoveryVersion.value &&
    !!run &&
    !['ready', 'superseded', 'failed'].includes(run.state)
  )
})
const reprocessable = computed(
  () =>
    // Reindex selects the live original. Publication can change it without a new source revision.
    !exactSelection.value &&
    !!viewedProgress.value &&
    !!recoveryVersion.value?.original_present &&
    recoveryVersion.value.state === 'ready',
)
const reprocessConfirmed = computed(
  () =>
    reprocessable.value &&
    confirmRevision.value !== undefined &&
    confirmRevision.value === source.data.value?.revision,
)
function canRetryPdf() {
  const selected = recoveryVersion.value
  const captured = reviewVersion.value
  return (
    !!selected &&
    !!captured &&
    retryable.value &&
    needsPdfReview.value &&
    selected.id === captured.id &&
    selected.generation === captured.generation
  )
}
const replay = new ReplayIdentity()
watch([() => route.fullPath, () => session.generation], () => {
  closeUpload()
  confirmRevision.value = undefined
  reviewVersion.value = undefined
  replay.clear()
  recovery.reset()
})
function closeUpload() {
  upload.value = false
  replacement.value = undefined
}
function openUpload() {
  const selected = source.data.value
  if (
    !session.canWrite ||
    (id.value && (!selected || selected.id !== sourceId.value))
  )
    return
  replacement.value = id.value && selected ? { ...selected } : undefined
  upload.value = true
}
async function retryQueued() {
  reviewVersion.value = undefined
  await reload()
}
const recovery = useMutation({
  mutation: async (action: 'reprocess' | 'retry' | 'cancel') => {
    const version = recoveryVersion.value
    if (!version) return
    const current = viewedProgress.value
    const run = current?.run
    let path: string, data: object
    if (action === 'reprocess') {
      if (!reprocessConfirmed.value) return
      path = `sources/${sourceId.value}/reindex`
      data = {
        expected_revision: confirmRevision.value,
      }
    } else if (action === 'cancel') {
      if (!cancellable.value || !run) return
      path = `extraction-runs/${run.id}/${action}`
      data = { expected_revision: run.revision }
    } else {
      if (!retryable.value || needsPdfReview.value) return
      if (run && current?.error_code !== 'staging_expired') {
        path = `extraction-runs/${run.id}/retry`
        data = { expected_revision: run.revision }
      } else {
        path = `source-versions/${version.id}/retry`
        data = { expected_generation: version.generation }
      }
    }
    const routePath = route.fullPath
    const generation = session.generation
    await request(path, {
      method: 'POST',
      data:
        action === 'reprocess' ||
        (path.endsWith('/retry') && path.startsWith('extraction-runs/'))
          ? replay.data(path, data)
          : data,
    })
    if (routePath !== route.fullPath || generation !== session.generation)
      return
    replay.clear()
    confirmRevision.value = undefined
    await reload()
  },
})
async function reload() {
  await Promise.all([
    reviewIngestion.value ? diagnostics.refetch() : undefined,
    document.refetch(),
    sourceId.value ? source.refetch() : Promise.resolve(),
    sourceId.value ? versions.refetch() : Promise.resolve(),
    sourceId.value ? progress.refetch() : Promise.resolve(),
  ])
}
let polling = true
let timer: ReturnType<typeof setTimeout>
async function poll() {
  try {
    if (
      session.ready &&
      id.value &&
      !window.document.hidden &&
      !exactSelection.value &&
      [progress.data.value?.state, document.data.value?.state].some((state) =>
        ['queued', 'processing', 'retrying', 'incomplete'].includes(
          state || '',
        ),
      )
    )
      await reload()
  } finally {
    if (polling) timer = setTimeout(() => void poll(), 2500)
  }
}
timer = setTimeout(() => void poll(), 2500)
onUnmounted(() => {
  polling = false
  clearTimeout(timer)
})
async function uploaded(version: Version) {
  closeUpload()
  if (id.value) await reload()
  else await router.push(`/sources/${version.source_id}`)
}
</script>
<template>
  <div class="space-y-6">
    <div class="flex flex-wrap gap-3">
      <NeButton
        kind="secondary"
        v-if="automaticSourcesAvailable()"
        @click="
          router.push({
            path: '/automatic-sources',
            query: { space_id: route.query.space_id },
          })
        "
        >{{ t('automatic.title') }}</NeButton
      >
      <NeButton
        v-if="session.canWrite && (!id || source.data.value)"
        kind="primary"
        @click="openUpload"
        >{{ t(id ? 'sources.replace' : 'sources.upload') }}</NeButton
      >
      <NeButton
        kind="secondary"
        @click="id ? reload() : query ? matches.refetch() : list.refetch()"
        >{{ t('common.reload') }}</NeButton
      >
    </div>
    <section v-if="!id && diagnosticsAvailable" class="space-y-3">
      <NeButton
        kind="secondary"
        :aria-expanded="reviewIngestion"
        @click="reviewIngestion = !reviewIngestion"
      >
        {{ t('sources.reconciliation.title') }}
      </NeButton>
      <ResourceState
        v-if="reviewIngestion"
        :error="diagnostics.error.value"
        :loading="diagnostics.isPending.value"
      >
        <NeTable
          :aria-label="t('sources.reconciliation.title')"
          card-breakpoint="md"
        >
          <NeTableHead>
            <NeTableHeadCell>{{ t('common.title') }}</NeTableHeadCell>
            <NeTableHeadCell>{{ t('common.status') }}</NeTableHeadCell>
            <NeTableHeadCell>{{
              t('sources.reconciliation.nextStep')
            }}</NeTableHeadCell>
          </NeTableHead>
          <NeTableBody>
            <NeTableRow
              v-for="entry in diagnostics.data.value?.items"
              :key="entry.source_id"
            >
              <NeTableCell :data-label="t('common.title')">
                <RouterLink
                  :to="{
                    path: `/sources/${entry.source_id}`,
                    query: route.query,
                  }"
                  class="text-link"
                >
                  {{ entry.title }}
                </RouterLink>
              </NeTableCell>
              <NeTableCell :data-label="t('common.status')">
                <p>{{ t(`sources.reconciliation.${entry.state}`) }}</p>
                <p v-if="entry.current_available && entry.state !== 'ready'">
                  {{ t('sources.reconciliation.currentAvailable') }}
                </p>
                <p v-if="entry.error_code">
                  {{
                    t(
                      `sources.extractionErrors.${entry.error_code}`,
                      entry.error_code,
                    )
                  }}
                </p>
                <p v-if="entry.possible_duplicate">
                  {{ t('sources.reconciliation.possibleDuplicate') }}
                </p>
              </NeTableCell>
              <NeTableCell :data-label="t('sources.reconciliation.nextStep')">
                {{ t(`sources.reconciliation.${entry.next_step}`) }}
              </NeTableCell>
            </NeTableRow>
          </NeTableBody>
        </NeTable>
        <div class="flex gap-3">
          <NeButton
            kind="secondary"
            :disabled="diagnosticsOffset === 0"
            @click="diagnosticsOffset -= 50"
            >{{ t('common.previous') }}</NeButton
          >
          <NeButton
            kind="secondary"
            :disabled="
              diagnostics.data.value?.items.length !== 50 ||
              diagnosticsOffset >= 10000
            "
            @click="diagnosticsOffset += 50"
            >{{ t('common.next') }}</NeButton
          >
        </div>
      </ResourceState>
    </section>
    <template v-if="!id">
      <form class="flex items-end gap-3" @submit.prevent="search">
        <NeTextInput
          v-model="filter"
          :label="t('nav.search')"
          :is-search="true"
          :clear-search-label="t('common.clear')"
        /><NeButton type="submit" kind="primary">{{
          t('nav.search')
        }}</NeButton>
      </form>
      <ResourceState
        v-if="query"
        :error="matches.error.value"
        :loading="matches.isPending.value"
        :empty="!matches.data.value?.citations.length"
      >
        <ul class="space-y-5">
          <li v-for="hit in matches.data.value?.citations" :key="hit.chunk_id">
            <RouterLink :to="`/evidence/${hit.chunk_id}`" class="text-link">{{
              hit.title
            }}</RouterLink>
            <p class="mt-2 whitespace-pre-wrap">{{ hit.body }}</p>
          </li>
        </ul>
      </ResourceState>
      <ResourceState
        v-else
        :error="list.error.value"
        :loading="list.isPending.value"
        :empty="!entries.length"
      >
        <NeTable :aria-label="t('nav.sources')" card-breakpoint="md">
          <NeTableHead
            ><NeTableHeadCell>{{ t('common.title') }}</NeTableHeadCell
            ><NeTableHeadCell>{{
              t('common.status')
            }}</NeTableHeadCell></NeTableHead
          >
          <NeTableBody
            ><NeTableRow v-for="entry in entries" :key="entry.id"
              ><NeTableCell :data-label="t('common.title')"
                ><RouterLink :to="`/sources/${entry.id}`" class="text-link">{{
                  entry.title
                }}</RouterLink></NeTableCell
              ><NeTableCell :data-label="t('common.status')">{{
                t(
                  entry.error_code
                    ? `sources.documentDiagnostics.${entry.error_code}`
                    : `sources.states.${entry.state}`,
                  t('sources.states.incomplete'),
                )
              }}</NeTableCell></NeTableRow
            ></NeTableBody
          >
        </NeTable>
      </ResourceState>
      <div class="flex gap-3">
        <NeButton
          :disabled="offset === 0"
          kind="secondary"
          @click="
            router.push({
              query: { ...route.query, offset: Math.max(0, offset - 50) },
            })
          "
          >{{ t('common.previous') }}</NeButton
        ><NeButton
          :disabled="
            (query
              ? matches.data.value?.citations.length
              : list.data.value?.documents.length) !== 50
          "
          kind="secondary"
          @click="
            router.push({ query: { ...route.query, offset: offset + 50 } })
          "
          >{{ t('common.next') }}</NeButton
        >
      </div>
    </template>
    <ResourceState
      v-else
      :error="document.error.value"
      :loading="document.isPending.value"
    >
      <template v-if="document.data.value">
        <h2 class="text-2xl font-medium">{{ document.data.value.title }}</h2>
        <div v-if="viewedProgress" role="status" class="space-y-2">
          <p>
            {{
              t(
                `sources.states.${viewedProgress.state}`,
                t('sources.states.incomplete'),
              )
            }}
          </p>
          <p
            v-if="
              viewedProgress.run &&
              viewedProgress.error_code !== 'staging_expired'
            "
          >
            {{
              t('sources.units', {
                completed: viewedProgress.run.completed,
                total: viewedProgress.run.expected_units,
              })
            }}
          </p>
        </div>
        <NeInlineNotification
          v-if="extractionFailure !== undefined"
          role="alert"
          kind="error"
          :title="t('sources.extractionFailed')"
          :description="
            t(
              `sources.extractionErrors.${extractionFailure}`,
              t('sources.failedHelp'),
            )
          "
        />
        <NeInlineNotification
          v-if="
            viewedProgress?.current_available &&
            ['queued', 'processing', 'retrying'].includes(viewedProgress.state)
          "
          kind="info"
          :title="t('sources.progress')"
          :description="t('reader.replacement')"
        />
        <NeProgressBar
          v-if="
            viewedProgress?.run &&
            !['ready', 'failed', 'cancelled'].includes(viewedProgress.state)
          "
          :label="t('sources.progress')"
          :progress="
            Math.round(
              (100 * viewedProgress.run.completed) /
                (viewedProgress.run.expected_units || 1),
            )
          "
        />
        <div v-if="recoveryVersion" class="flex flex-wrap gap-3">
          <NeButton
            v-if="reprocessable"
            kind="secondary"
            @click="confirmRevision = source.data.value?.revision"
            >{{ t('sources.reprocess') }}</NeButton
          >
          <NeButton
            v-if="retryable"
            kind="secondary"
            :loading="recovery.isLoading.value"
            :disabled="recovery.isLoading.value"
            @click="
              needsPdfReview
                ? (reviewVersion = recoveryVersion)
                : recovery.mutate('retry')
            "
            >{{
              t(needsPdfReview ? 'sources.pdf.reviewRetry' : 'sources.retry')
            }}</NeButton
          >
          <NeButton
            v-if="cancellable"
            kind="tertiary"
            :loading="recovery.isLoading.value"
            :disabled="recovery.isLoading.value"
            @click="recovery.mutate('cancel')"
            >{{ t('sources.cancel') }}</NeButton
          >
        </div>
        <ErrorNotice
          v-if="recoveryVersion && recovery.error.value"
          :error="recovery.error.value"
        />
        <SourceDocument
          :document="document.data.value"
          :versions="versions.data.value?.versions"
        />
      </template>
    </ResourceState>
    <SourceUpload
      v-if="upload && session.canWrite"
      :source="replacement"
      @close="closeUpload"
      @uploaded="uploaded"
    />
    <PdfRetry
      v-if="reviewVersion && canRetryPdf()"
      :version="reviewVersion"
      :title="source.data.value?.title || ''"
      :can-retry="canRetryPdf"
      @close="reviewVersion = undefined"
      @queued="retryQueued"
    />
    <NeModal
      :visible="reprocessConfirmed"
      :title="t('sources.reprocess')"
      :primary-label="t('sources.reprocess')"
      :cancel-label="t('common.cancel')"
      :close-aria-label="t('common.close')"
      :primary-button-loading="recovery.isLoading.value"
      :primary-button-disabled="recovery.isLoading.value"
      @close="confirmRevision = undefined"
      @primary-click="recovery.mutate('reprocess')"
      ><p>{{ t('sources.confirmReprocess') }}</p></NeModal
    >
  </div>
</template>
