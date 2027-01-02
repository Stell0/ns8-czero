<script setup lang="ts">
import { computed, onScopeDispose, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useMutation } from '@pinia/colada'
import {
  NeButton,
  NeInlineNotification,
  NeTextInput,
  NeTextArea,
  NeCheckbox,
  NeSideDrawer,
  NeListbox,
} from '@nethesis/vue-components'
import { useDraftGuard } from '../../composables/draft'
import { boundary, request, StaleResponse } from '../../api/client'
import { useResource } from '../../api/queries'
import ResourceState from '../ResourceState.vue'
import ErrorNotice from '../ErrorNotice.vue'
interface Client {
  client_id: string
  client_name: string
  redirect_uris: string[]
  allowed_scopes: string[]
  enabled: boolean
  revision: number
}
interface MetadataClient extends Omit<Client, 'redirect_uris'> {
  metadata_url: string
  metadata_digest: string
  review_required: boolean
}
type Registration = Pick<Client, 'client_id' | 'enabled' | 'revision'> &
  Partial<Pick<MetadataClient, 'metadata_url' | 'review_required'>>
interface Review {
  descriptor: {
    client_name: string
    client_id: string
    redirect_uris: string[]
    scope_ceiling: string[] | null
  }
  metadata_digest: string
}
const { t } = useI18n(),
  drawer = ref(false),
  name = ref(''),
  callbacks = ref(''),
  mode = ref('uuid'),
  url = ref(''),
  selected = ref<MetadataClient>(),
  reviewed = ref<Review>(),
  scopes = ref<Record<string, boolean>>({ 'c0:read': true })
const reviewPolicyRevision = ref<number>()
const showUnchangedReview = ref(false)
const registered = ref<
  Registration & {
    guidanceCurrent: boolean
    policyRevision: number | undefined
  }
>()
const registeredId = computed(
  () => registered.value?.metadata_url || registered.value?.client_id || '',
)
const copied = ref(false)
const view = useDraftGuard()
const identities = reactive(new Map<string, { id: string; revision: number }>())
onScopeDispose(boundary.onClear(() => identities.clear()))
function rememberIdentity(
  client: Pick<Client, 'client_id' | 'revision'>,
  id: string,
) {
  const known = identities.get(client.client_id)
  if (!known || client.revision >= known.revision)
    identities.set(client.client_id, { id, revision: client.revision })
}
async function copyId() {
  const result = registered.value
  if (!result) return
  const current = draft.current()
  try {
    await navigator.clipboard.writeText(registeredId.value)
    if (current() && registered.value === result) copied.value = true
  } catch {
    if (current()) copied.value = false
  }
}
const allowed = computed(() =>
  Object.keys(scopes.value).filter((scope) => scopes.value[scope]),
)
const clients = useResource(
  () => 'clients',
  () => request<{ clients: Client[] }>('oauth/clients', {}, false),
)
const cimd = useResource(
  () => 'cimd',
  async () => {
    const active = view.current()
    // Only absence from a status read started after a list snapshot proves
    // that a client in that snapshot has a public UUID.
    while (active() && clients.isLoading.value) await clients.refresh()
    if (!active()) throw new StaleResponse()
    const listed =
      clients.data.value?.clients.map(({ client_id, revision }) => ({
        client_id,
        revision,
      })) ?? []
    const status = await request<{
      enabled: boolean
      revision: number
      clients: MetadataClient[]
    }>('oauth/cimd', {}, false)
    return { ...status, listed }
  },
)
const refreshClients = () => Promise.all([clients.refetch(), cimd.refetch()])
const snapshotsLoading = computed(
  () => clients.isLoading.value || cimd.isLoading.value,
)
const metadataReady = computed(
  () => !cimd.isLoading.value && cimd.data.value?.enabled === true,
)
const canReview = computed(
  () =>
    metadataReady.value && !snapshotsLoading.value && !toggle.isLoading.value,
)
const receiptGuidance = computed(() => {
  const receipt = registered.value
  const policy = cimd.data.value
  if (
    !receipt?.guidanceCurrent ||
    clients.error.value ||
    (receipt.metadata_url &&
      (policy?.enabled !== true || receipt.policyRevision !== policy.revision))
  )
    return undefined
  return receipt
})
const readyToConnect = computed(
  () =>
    receiptGuidance.value?.enabled && !receiptGuidance.value.review_required,
)
function reconcileGuidance(client: Registration) {
  const receipt = registered.value
  if (
    !receipt ||
    client.client_id !== receipt.client_id ||
    client.revision < receipt.revision ||
    (client.metadata_url && client.metadata_url !== receipt.metadata_url)
  )
    return
  // Keep the ID and retire contradictory instructions even at the same revision.
  if (
    client.revision > receipt.revision ||
    client.enabled !== receipt.enabled ||
    (client.review_required !== undefined &&
      client.review_required !== receipt.review_required)
  )
    receipt.guidanceCurrent = false
}
watch(
  clients.data,
  (list) => {
    if (!list) showUnchangedReview.value = false
    const client = list?.clients.find(
      (client) => client.client_id === registered.value?.client_id,
    )
    if (client) reconcileGuidance(client)
  },
  { flush: 'sync' },
)
watch(
  cimd.data,
  (status, previous) => {
    if (!status?.enabled || status.revision !== previous?.revision)
      showUnchangedReview.value = false
    if (!status) return
    for (const client of status.clients) {
      rememberIdentity(client, client.metadata_url)
      reconcileGuidance(client)
    }
    // The binding is fixed at creation. Keep established IDs through refresh
    // errors and ignore snapshots that omit an already confirmed binding.
    for (const client of status.listed) {
      if (!identities.has(client.client_id))
        rememberIdentity(client, client.client_id)
    }
  },
  { flush: 'sync' },
)
const rows = computed(() => {
  const status = cimd.data.value
  const approvals = new Map(
    status?.clients.map((client) => [client.client_id, client]),
  )
  return clients.data.value?.clients.map((client) => {
    const identity = identities.get(client.client_id)
    const approval = approvals.get(client.client_id)
    const current =
      approval &&
      identity?.id === approval.metadata_url &&
      approval.revision === client.revision &&
      approval.revision === identity.revision &&
      approval.enabled === client.enabled &&
      sameScopes(approval.allowed_scopes, client.allowed_scopes)
    const metadataClient = identity && identity.id !== client.client_id
    const metadataMismatch =
      !!status && !!(approval || metadataClient) && !current
    // Registration and updates can return a newer revision than the list.
    const staleRevision = !!identity && client.revision < identity.revision
    return {
      client,
      publicId: identity?.id,
      approval: current ? approval : undefined,
      metadataMismatch,
      manualMismatch: staleRevision && !metadataClient,
      canToggle:
        !clients.isLoading.value &&
        !staleRevision &&
        !metadataMismatch &&
        (!cimd.isLoading.value || identity?.id === client.client_id) &&
        (!metadataClient || !cimd.error.value),
    }
  })
})
const snapshotsMismatch = computed(() => {
  const listed = rows.value
  const status = cimd.data.value
  return (
    !!listed &&
    !!status &&
    (listed.some((row) => row.metadataMismatch) ||
      status.clients.some(
        (approval) =>
          !listed.some(({ client }) => client.client_id === approval.client_id),
      ))
  )
})
const manualMismatch = computed(() =>
  rows.value?.some((row) => row.manualMismatch),
)
watch(
  snapshotsLoading,
  (loading) => {
    if (loading) showUnchangedReview.value = false
  },
  { flush: 'sync' },
)
watch([url, mode], () => {
  reviewed.value = undefined
})
const draft = useDraftGuard([drawer, url, mode, selected, scopes])
const preview = useMutation({
  mutation: async () => {
    const policy = cimd.data.value
    if (!metadataReady.value || !policy) return
    reviewed.value = undefined
    const current = draft.start()
    const result = await request<Review>(
      'oauth/cimd/preview',
      { method: 'POST', data: { metadata_url: url.value } },
      false,
    )
    if (current()) {
      if (!selected.value) reviewPolicyRevision.value = policy.revision
      if (result.descriptor.scope_ceiling)
        scopes.value = Object.fromEntries(
          Object.entries(scopes.value).filter(([scope]) =>
            result.descriptor.scope_ceiling!.includes(scope),
          ),
        )
      reviewed.value = result
    }
  },
})
function sameScopes(left: string[], right: string[]) {
  return (
    left.length === right.length && left.every((scope) => right.includes(scope))
  )
}
const selectedRow = computed(() =>
  rows.value?.find(
    ({ client }) => client.client_id === selected.value?.client_id,
  ),
)
const currentApproval = computed(() => {
  const existing = selected.value
  const policy = cimd.data.value
  if (
    !existing ||
    !canReview.value ||
    policy?.revision !== reviewPolicyRevision.value
  )
    return undefined
  const approval = selectedRow.value?.approval
  if (
    approval &&
    approval.metadata_url === existing.metadata_url &&
    approval.revision === existing.revision &&
    approval.enabled === existing.enabled &&
    approval.metadata_digest === existing.metadata_digest &&
    sameScopes(approval.allowed_scopes, existing.allowed_scopes) &&
    reviewed.value?.descriptor.client_id === approval.metadata_url
  )
    return approval
  return undefined
})
const unchangedReviewNotice = computed(() => {
  if (!showUnchangedReview.value) return undefined
  const approval = currentApproval.value
  if (!approval || approval.review_required) return undefined
  return t(
    approval.enabled
      ? 'admin.metadataApprovalUnchanged'
      : 'admin.metadataApprovalUnchangedDisabled',
  )
})
const staleReview = computed(
  () =>
    !!selected.value &&
    !!reviewed.value &&
    !snapshotsLoading.value &&
    !cimd.error.value &&
    !clients.error.value &&
    !currentApproval.value,
)
const canSave = computed(() => {
  if (!drawer.value || preview.isLoading.value || !allowed.value.length)
    return false
  if (mode.value === 'uuid') return !selected.value
  return (
    metadataReady.value &&
    cimd.data.value?.revision === reviewPolicyRevision.value &&
    !!reviewed.value &&
    (!selected.value || !!currentApproval.value)
  )
})
const save = useMutation({
  mutation: async () => {
    if (!canSave.value) return
    const active = view.current()
    const current = draft.current()
    const allowed_scopes = [...allowed.value]
    const policyRevision = cimd.data.value?.revision
    showUnchangedReview.value = false
    let client: Registration
    if (mode.value === 'uuid') {
      client = await request<Client>(
        'oauth/clients',
        {
          method: 'POST',
          data: {
            client_name: name.value,
            redirect_uris: callbacks.value
              .split('\n')
              .map((value) => value.trim())
              .filter(Boolean),
            allowed_scopes,
          },
        },
        false,
      )
    } else {
      const result = reviewed.value
      if (!result) return
      const existing = selected.value
      if (existing) {
        // A preview can set review_required without changing the revision.
        await cimd.refetch()
        if (!current() || reviewed.value !== result || !canSave.value) return
      }
      const approval = currentApproval.value
      if (
        approval &&
        !approval.review_required &&
        approval.metadata_digest === result.metadata_digest &&
        sameScopes(approval.allowed_scopes, allowed_scopes)
      ) {
        drawer.value = false
        showUnchangedReview.value = true
        return
      }
      client = await request<MetadataClient>(
        `oauth/cimd/clients${existing ? `/${existing.client_id}` : ''}`,
        {
          method: existing ? 'PUT' : 'POST',
          data: {
            metadata_digest: result.metadata_digest,
            allowed_scopes,
            ...(existing
              ? { expected_revision: existing.revision }
              : { metadata_url: url.value }),
          },
        },
        false,
      )
    }
    if (!active()) return
    rememberIdentity(client, client.metadata_url ?? client.client_id)
    if (current()) {
      registered.value = { ...client, guidanceCurrent: true, policyRevision }
      drawer.value = false
      reviewed.value = undefined
    }
    await refreshClients()
  },
})
const toggle = useMutation({
  mutation: async (client: Client) => {
    const row = rows.value?.find((row) => row.client === client)
    if (!row?.canToggle) return
    const active = view.current()
    const current = draft.current()
    const receipt = registered.value
    if (selected.value?.client_id === client.client_id)
      showUnchangedReview.value = false
    const updated = await request<Client>(
      `oauth/clients/${client.client_id}`,
      {
        method: 'PUT',
        data: { enabled: !client.enabled, expected_revision: client.revision },
      },
      false,
    )
    if (!active()) return
    const known = identities.get(client.client_id)
    if (known) rememberIdentity(updated, known.id)
    if (
      current() &&
      receipt?.client_id === client.client_id &&
      registered.value === receipt
    ) {
      registered.value = undefined
      copied.value = false
    }
    await refreshClients()
  },
})
function create() {
  draft.clear()
  scopes.value = { 'c0:read': true }
  selected.value = undefined
  registered.value = undefined
  showUnchangedReview.value = false
  copied.value = false
  name.value = ''
  callbacks.value = ''
  url.value = ''
  mode.value = 'uuid'
  reviewed.value = undefined
  drawer.value = true
}
function review(client: MetadataClient) {
  const policy = cimd.data.value
  if (
    !policy ||
    !canReview.value ||
    !rows.value?.some(({ approval }) => approval === client)
  )
    return
  draft.clear()
  registered.value = undefined
  copied.value = false
  showUnchangedReview.value = false
  selected.value = client
  reviewPolicyRevision.value = policy.revision
  url.value = client.metadata_url
  mode.value = 'metadata'
  scopes.value = Object.fromEntries(
    client.allowed_scopes.map((scope) => [scope, true]),
  )
  reviewed.value = undefined
  drawer.value = true
  preview.mutate()
}
</script>
<template>
  <div class="space-y-6">
    <p v-if="unchangedReviewNotice" role="status">
      {{ unchangedReviewNotice }}
    </p>
    <div
      v-if="registered"
      class="space-y-3 rounded-lg border border-default p-4"
    >
      <div role="status">
        <p v-if="!registered.metadata_url">
          {{ t('admin.registrationSaved') }}
        </p>
        <p v-else-if="readyToConnect">
          {{ t('admin.approvalSaved') }}
        </p>
        <p v-if="receiptGuidance?.review_required">
          {{ t('admin.registrationNeedsReview') }}
        </p>
        <p v-if="receiptGuidance && !receiptGuidance.enabled">
          {{ t('admin.registrationNeedsEnable') }}
        </p>
      </div>
      <NeTextInput
        :model-value="registeredId"
        :label="t('admin.publicClientId')"
        readonly
      />
      <p v-if="readyToConnect" class="text-sm text-text-secondary">
        {{ t('admin.publicClientHelp') }}
      </p>
      <NeButton kind="secondary" @click="copyId">{{
        t('admin.copyClientId')
      }}</NeButton>
      <p v-if="copied" role="status">{{ t('admin.clientIdCopied') }}</p>
    </div>
    <NeButton kind="primary" @click="create">{{
      t('admin.createClient')
    }}</NeButton>
    <div
      v-if="
        cimd.error.value ||
        clients.error.value ||
        snapshotsMismatch ||
        manualMismatch
      "
      class="space-y-3"
    >
      <ErrorNotice
        v-if="cimd.error.value"
        :error="cimd.error.value"
        title-key="admin.metadataStatusError"
      />
      <NeInlineNotification
        v-else-if="(snapshotsMismatch || manualMismatch) && !snapshotsLoading"
        role="alert"
        kind="warning"
        :title="
          t(
            snapshotsMismatch
              ? 'admin.metadataApprovalChanged'
              : 'admin.clientListChanged',
          )
        "
        :description="
          t(
            snapshotsMismatch
              ? 'admin.refreshMetadataApproval'
              : 'admin.refreshClientList',
          )
        "
      />
      <NeButton
        kind="secondary"
        :loading="snapshotsLoading"
        :disabled="snapshotsLoading"
        @click="refreshClients()"
      >
        {{
          t(
            manualMismatch && !snapshotsMismatch && !cimd.error.value
              ? 'admin.retryClientList'
              : 'admin.retryMetadataStatus',
          )
        }}
      </NeButton>
    </div>
    <ResourceState v-if="!cimd.error.value" :loading="cimd.isPending.value">
      <p v-if="cimd.data.value?.enabled === false">
        {{ t('admin.metadataDisabled') }}
      </p>
    </ResourceState>
    <ErrorNotice
      v-if="toggle.error.value"
      :error="toggle.error.value"
    /><ResourceState
      :error="clients.error.value"
      :loading="clients.isPending.value"
      ><ul class="space-y-4">
        <li
          v-for="{ client, publicId, approval, canToggle } in rows"
          :key="client.client_id"
          class="space-y-3 rounded-lg border border-default p-4"
        >
          <h2 class="break-all text-lg font-medium">
            {{ client.client_name }}
          </h2>
          <dl class="space-y-1 break-all text-sm">
            <template v-if="publicId">
              <dt class="font-medium">{{ t('admin.publicClientId') }}</dt>
              <dd>{{ publicId }}</dd>
            </template>
            <dt class="font-medium">{{ t('consent.callback') }}</dt>
            <dd v-for="uri in client.redirect_uris" :key="uri">{{ uri }}</dd>
            <dt class="font-medium">{{ t('admin.clientPermissions') }}</dt>
            <dd>
              {{
                client.allowed_scopes
                  .map((scope) =>
                    t(
                      `account.${scope === 'c0:admin' ? 'manage' : scope.slice(3)}`,
                    ),
                  )
                  .join(', ')
              }}
            </dd>
          </dl>
          <div class="flex flex-wrap gap-3">
            <NeButton
              kind="secondary"
              :loading="toggle.isLoading.value"
              :disabled="toggle.isLoading.value || !canToggle"
              @click="!toggle.isLoading.value && toggle.mutate(client)"
              >{{
                t(client.enabled ? 'admin.disable' : 'admin.enable')
              }}</NeButton
            ><NeButton
              v-if="approval"
              kind="secondary"
              :disabled="!canReview"
              @click="review(approval)"
              >{{ t('admin.approve') }}</NeButton
            >
          </div>
        </li>
      </ul></ResourceState
    >
    <NeSideDrawer
      :is-shown="drawer"
      :title="t(selected ? 'admin.approve' : 'admin.createClient')"
      :close-aria-label="t('common.close')"
      @close="drawer = false"
      ><form
        class="space-y-5"
        @submit.prevent="!save.isLoading.value && canSave && save.mutate()"
      >
        <ErrorNotice
          v-if="save.error.value || preview.error.value"
          :error="save.error.value || preview.error.value"
        />
        <ErrorNotice
          v-if="mode === 'metadata' && cimd.error.value"
          :error="cimd.error.value"
          title-key="admin.metadataStatusError"
        />
        <ErrorNotice
          v-if="selected && clients.error.value"
          :error="clients.error.value"
        />
        <NeInlineNotification
          v-if="staleReview"
          role="alert"
          kind="warning"
          :title="t('admin.metadataApprovalChanged')"
          :description="
            snapshotsMismatch
              ? t('admin.refreshMetadataApproval')
              : selectedRow?.approval && metadataReady
                ? t('admin.reopenMetadataApproval')
                : undefined
          "
        />
        <NeButton
          v-if="
            mode === 'metadata' &&
            (cimd.error.value ||
              (selected && (clients.error.value || snapshotsMismatch)))
          "
          kind="secondary"
          :loading="snapshotsLoading"
          :disabled="snapshotsLoading || save.isLoading.value"
          @click="refreshClients()"
          >{{ t('admin.retryMetadataStatus') }}</NeButton
        >
        <NeListbox
          v-model="mode"
          :label="t('admin.registrationMethod')"
          :disabled="
            !!selected || save.isLoading.value || preview.isLoading.value
          "
          :options="[
            { id: 'uuid', label: t('admin.manualRegistration') },
            {
              id: 'metadata',
              label: t('admin.metadataRegistration'),
              disabled: !metadataReady,
            },
          ]"
          :no-options-label="t('common.options')"
          :optional-label="t('common.optional')"
        /><template v-if="mode === 'uuid'"
          ><NeTextInput
            v-model="name"
            :label="t('common.name')"
            :disabled="save.isLoading.value" /><NeTextArea
            v-model="callbacks"
            :label="t('consent.callback')"
            :disabled="save.isLoading.value" /></template
        ><template v-else
          ><NeTextInput
            v-model="url"
            :label="t('admin.metadataUrl')"
            :disabled="
              !!selected || save.isLoading.value || preview.isLoading.value
            "
          /><NeButton
            v-if="!selected || preview.error.value"
            kind="secondary"
            :loading="preview.isLoading.value"
            :disabled="
              preview.isLoading.value || save.isLoading.value || !metadataReady
            "
            @click="preview.mutate()"
            >{{ t('admin.loadApplication') }}</NeButton
          >
          <div v-if="reviewed" class="space-y-3">
            <p>{{ reviewed.descriptor.client_name }}</p>
            <details>
              <summary>{{ t('common.details') }}</summary>
              <pre class="overflow-auto text-sm">{{
                JSON.stringify(reviewed.descriptor, null, 2)
              }}</pre>
            </details>
          </div></template
        ><NeCheckbox
          v-for="scope in ['c0:read', 'c0:write', 'c0:admin']"
          :key="scope"
          v-model="scopes[scope]"
          :label="
            t(`account.${scope === 'c0:admin' ? 'manage' : scope.slice(3)}`)
          "
          :disabled="
            save.isLoading.value ||
            preview.isLoading.value ||
            (!!reviewed?.descriptor.scope_ceiling &&
              !reviewed.descriptor.scope_ceiling.includes(scope))
          "
        />
        <p v-if="selected" class="text-sm text-text-secondary">
          {{ t('admin.approvalHelp') }}
        </p>
        <NeButton
          kind="primary"
          type="submit"
          :loading="save.isLoading.value"
          :disabled="save.isLoading.value || !canSave"
          >{{
            t(mode === 'uuid' ? 'admin.createClient' : 'admin.approve')
          }}</NeButton
        >
      </form></NeSideDrawer
    >
  </div>
</template>
