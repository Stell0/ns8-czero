<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useMutation } from '@pinia/colada'
import { NeButton, NeTextInput, NeListbox } from '@nethesis/vue-components'
import { useDraftGuard } from '../../composables/draft'
import { ReplayIdentity } from '../../api/replay'
import { ApiError, request } from '../../api/client'
import { useResource } from '../../api/queries'
import { useSession, type Space } from '../../stores/session'
import ErrorNotice from '../ErrorNotice.vue'
import ResourceState from '../ResourceState.vue'
const session = useSession(),
  router = useRouter(),
  { t } = useI18n(),
  name = ref(''),
  audience = ref('restricted'),
  existingAudience = ref('restricted'),
  choices = ref<Record<string, string>>({}),
  grantRevisions = ref<Record<string, number>>({}),
  audienceRevision = ref(0)
type AudiencePolicy = Pick<Space, 'id' | 'readable_by_all' | 'revision'>
let audiencePending = false
function adoptAudience(policy: AudiencePolicy) {
  audiencePending = false
  existingAudience.value = policy.readable_by_all ? 'all' : 'restricted'
  audienceRevision.value = policy.revision
}
watch(
  () => session.space,
  (space, previous) => {
    if (!space) return
    if (
      space.id !== previous?.id ||
      (!audiencePending && space.revision >= audienceRevision.value)
    )
      adoptAudience(space)
  },
  { immediate: true },
)
const audienceOptions = () => [
  { id: 'restricted', label: t('admin.selectedPeople') },
  { id: 'all', label: t('admin.allSignedIn') },
]
const canManagePolicy = computed(
  () => !!session.space && !session.space.shared && !session.space.personal,
)
const createReplay = new ReplayIdentity()
const audienceReplay = new ReplayIdentity()
const grantReplays = new Map<string, ReplayIdentity>()
watch([() => name.value.trim(), audience], () => createReplay.clear(), {
  flush: 'sync',
})
watch(existingAudience, () => audienceReplay.clear(), { flush: 'sync' })
interface Grant {
  account_id: string
  role: string | null
  revision: number
}
interface Account {
  id: string
  username: string
  role: string | null
  is_owner: boolean
}
interface AccountPage {
  accounts: Account[]
  has_more: boolean
  next_cursor: string | null
  limited?: boolean
}
async function loadGrantPage(space: string, after: string | null) {
  const params = new URLSearchParams({ page_size: '100' })
  if (after) params.set('after', after)
  let page: AccountPage
  try {
    page = await request<AccountPage>(`access/accounts?${params}`, {}, false)
  } catch (error) {
    if (
      after ||
      !(error instanceof ApiError) ||
      error.status !== 501 ||
      error.code !== 'space_directory_core_upgrade_required'
    )
      throw error
    // The pinned released Core supports the legacy directory and grant list.
    const [legacy, grants] = await Promise.all([
      request<{ accounts: Account[] }>('access/accounts?limit=1000', {}, false),
      (async () => {
        const grants: Grant[] = []
        for (let offset = 0; ; offset += 100) {
          const batch = await request<{ grants: Grant[] }>(
            `spaces/${space}/grants?limit=100&offset=${offset}`,
            {},
            false,
          )
          grants.push(...batch.grants)
          if (batch.grants.length < 100) return grants
        }
      })(),
    ])
    return {
      page: {
        ...legacy,
        has_more: false,
        next_cursor: null,
        limited: legacy.accounts.length === 1000,
      },
      grants,
    }
  }
  if (!page.accounts.length) return { page, grants: [] }
  const selection = new URLSearchParams()
  for (const account of page.accounts)
    selection.append('account_ids', account.id)
  const { grants } = await request<{ grants: Grant[] }>(
    `spaces/${space}/grants/selected?${selection}`,
    {},
    false,
  )
  return { page, grants }
}
const cursors = ref<(string | null)[]>([null]),
  pageIndex = ref(0),
  cursor = computed(() => cursors.value[pageIndex.value])
const {
  data: result,
  error,
  isPending,
  refetch,
} = useResource(
  () => `grants:${cursor.value}`,
  async () => {
    const space = session.space!.id,
      generation = session.generation,
      after = cursor.value
    const { page, grants } = await loadGrantPage(space, after)
    const byAccount = new Map(grants.map((grant) => [grant.account_id, grant]))
    return {
      space,
      generation,
      after,
      accounts: page.accounts.map((account) => ({
        ...account,
        grant: byAccount.get(account.id),
      })),
      has_more: page.has_more,
      next_cursor: page.next_cursor,
      limited: page.limited,
    }
  },
  () => canManagePolicy.value,
)
const data = computed(() =>
  result.value?.space === session.space?.id &&
  result.value?.generation === session.generation &&
  result.value?.after === cursor.value
    ? result.value
    : undefined,
)
function nextPage() {
  if (!data.value?.has_more || !data.value.next_cursor) return
  cursors.value = [
    ...cursors.value.slice(0, pageIndex.value + 1),
    data.value.next_cursor,
  ]
  pageIndex.value++
}
function previousPage() {
  if (pageIndex.value) pageIndex.value--
}
const observed = ref<Record<string, { role: string; revision: number }>>({})
watch(
  [() => session.space?.id, () => session.generation],
  () => {
    cursors.value = [null]
    pageIndex.value = 0
    choices.value = {}
    grantRevisions.value = {}
    observed.value = {}
    grantReplays.clear()
  },
  { flush: 'sync' },
)
watch(data, (page) => {
  const nextObserved: typeof observed.value = {}
  for (const account of page?.accounts || []) {
    const role = account.grant?.role || 'none'
    const revision = account.grant?.revision ?? 0
    if (
      !(account.id in grantRevisions.value) ||
      choices.value[account.id] === role ||
      !canChooseGrant(account, choices.value[account.id])
    ) {
      choices.value[account.id] = role
      delete grantRevisions.value[account.id]
      grantReplays.delete(account.id)
    }
    nextObserved[account.id] = { role, revision }
  }
  observed.value = nextObserved
})
function canChooseGrant(account: Account, role: string) {
  if (account.role === 'admin' || account.is_owner) return false
  if (role === 'none') return true
  if (role === 'reader')
    return account.role === 'reader' || account.role === 'editor'
  return role === 'editor' && account.role === 'editor'
}
function grantOptions(account: Account) {
  const persisted = observed.value[account.id]?.role
  return [
    { id: 'none', label: t('admin.noGrant') },
    { id: 'reader', label: t('account.read') },
    { id: 'editor', label: t('admin.readWrite') },
  ]
    .map((option) => ({
      ...option,
      disabled: !canChooseGrant(account, option.id),
    }))
    .filter(
      (option) =>
        !option.disabled || option.id === persisted || option.id === 'none',
    )
}
function canEditGrant(account: Account) {
  return (
    !account.is_owner &&
    (account.role === 'reader' ||
      account.role === 'editor' ||
      (account.role === null &&
        !!observed.value[account.id] &&
        observed.value[account.id].role !== 'none'))
  )
}
const createDraft = useDraftGuard([name, audience])
const audienceDraft = useDraftGuard([existingAudience])
function chooseAudience(choice: string) {
  const space = session.space
  if (!space || !canManagePolicy.value || choice === existingAudience.value)
    return
  createDraft.clear()
  if (
    space.revision >= audienceRevision.value &&
    choice === (space.readable_by_all ? 'all' : 'restricted')
  ) {
    adoptAudience(space)
  } else {
    audiencePending = true
    existingAudience.value = choice
  }
}
function chooseGrant(account: Account, role: string) {
  const { id } = account
  if (
    !canManagePolicy.value ||
    !canChooseGrant(account, role) ||
    role === choices.value[id]
  )
    return
  createDraft.clear()
  grantReplays.delete(id)
  choices.value[id] = role
  if (role === observed.value[id]?.role) delete grantRevisions.value[id]
  else grantRevisions.value[id] ??= observed.value[id]?.revision ?? 0
}
const create = useMutation({
  mutation: async () => {
    const current = createDraft.current()
    const space = await request<{ id: string }>(
      'spaces',
      {
        method: 'POST',
        data: createReplay.data('spaces', {
          name: name.value.trim(),
          readable_by_all: audience.value === 'all',
        }),
      },
      false,
    )
    // An unchanged retry can recover the space after a newer draft kept this view open.
    if (!current()) return
    createReplay.clear()
    await router.push({
      path: '/admin/spaces',
      query: { space_id: space.id },
    })
  },
})
const saveAudience = useMutation({
  mutation: async () => {
    const space = session.space
    if (!space || !canManagePolicy.value) return
    const current = audienceDraft.current()
    // Keep the submitted revision until the response resolves the attempt.
    audiencePending = true
    const saved = await request<AudiencePolicy>(
      `spaces/${space.id}/access`,
      {
        method: 'PUT',
        data: audienceReplay.data(`spaces/${space.id}/access`, {
          readable_by_all: existingAudience.value === 'all',
          expected_revision: audienceRevision.value,
        }),
      },
      false,
    )
    audienceReplay.clear()
    const latest = session.space
    if (!current() || latest?.id !== space.id) return
    adoptAudience(latest.revision >= saved.revision ? latest : saved)
    await session.verify()
  },
})
const save = useMutation({
  mutation: async (account: Account) => {
    const space = session.space?.id
    const generation = session.generation
    const { id } = account
    const choice = choices.value[id]
    if (
      !space ||
      !canManagePolicy.value ||
      !observed.value[id] ||
      choice === observed.value[id].role ||
      !canChooseGrant(account, choice)
    )
      return
    const replay = grantReplays.get(id) ?? new ReplayIdentity()
    grantReplays.set(id, replay)
    const path = `spaces/${space}/grants/${id}`
    await request(
      path,
      {
        method: 'PUT',
        data: replay.data(path, {
          role: choice === 'none' ? null : choice,
          expected_revision:
            grantRevisions.value[id] ?? observed.value[id].revision,
        }),
      },
      false,
    )
    if (session.space?.id !== space || session.generation !== generation) return
    if (grantReplays.get(id) === replay) grantReplays.delete(id)
    await refetch()
  },
})
</script>
<template>
  <div class="space-y-6">
    <form
      class="flex flex-wrap items-end gap-4"
      @submit.prevent="!create.isLoading.value && create.mutate()"
    >
      <NeTextInput
        v-model="name"
        :label="t('common.name')"
        :disabled="create.isLoading.value"
      />
      <NeListbox
        v-model="audience"
        :label="t('admin.audience')"
        :options="audienceOptions()"
        :disabled="create.isLoading.value"
        :no-options-label="t('common.options')"
        :optional-label="t('common.optional')"
      />
      <NeButton
        type="submit"
        kind="primary"
        :loading="create.isLoading.value"
        :disabled="create.isLoading.value"
        >{{ t('admin.createSpace') }}</NeButton
      >
    </form>
    <form
      v-if="canManagePolicy"
      class="space-y-4"
      @submit.prevent="!saveAudience.isLoading.value && saveAudience.mutate()"
    >
      <NeListbox
        :model-value="existingAudience"
        :label="t('admin.audience')"
        :options="audienceOptions()"
        :disabled="saveAudience.isLoading.value"
        :no-options-label="t('common.options')"
        :optional-label="t('common.optional')"
        @update:model-value="chooseAudience"
      />
      <p>{{ t('admin.audienceHelp') }}</p>
      <NeButton
        type="submit"
        :loading="saveAudience.isLoading.value"
        :disabled="saveAudience.isLoading.value"
        >{{ t('admin.saveAudience') }}</NeButton
      >
    </form>
    <p v-else-if="session.space?.personal">
      {{ t('admin.personalSpacePolicy') }}
    </p>
    <ErrorNotice
      v-if="create.error.value || save.error.value || saveAudience.error.value"
      :error="
        create.error.value || save.error.value || saveAudience.error.value
      "
    /><ResourceState v-if="canManagePolicy" :error="error" :loading="isPending"
      ><p v-if="data?.limited" role="status" class="mb-4">
        {{ t('admin.spaceDirectoryLimited') }}
      </p>
      <ul class="space-y-5">
        <li
          v-for="account in data?.accounts"
          :key="account.id"
          class="flex flex-wrap items-end gap-4"
        >
          <NeListbox
            :model-value="choices[account.id]"
            :label="account.username"
            :disabled="!canEditGrant(account) || save.isLoading.value"
            :options="grantOptions(account)"
            :no-options-label="t('common.options')"
            :optional-label="t('common.optional')"
            @update:model-value="chooseGrant(account, $event)"
          /><NeButton
            v-if="canEditGrant(account)"
            kind="secondary"
            :loading="save.isLoading.value"
            :disabled="
              save.isLoading.value ||
              !observed[account.id] ||
              choices[account.id] === observed[account.id].role
            "
            @click="save.mutate(account)"
            >{{ t('admin.grant') }}</NeButton
          >
        </li>
      </ul></ResourceState
    >
    <div
      v-if="canManagePolicy && (pageIndex || data?.has_more)"
      class="flex gap-3"
    >
      <NeButton
        kind="secondary"
        :disabled="!pageIndex || save.isLoading.value"
        @click="previousPage"
        >{{ t('common.previous') }}</NeButton
      ><NeButton
        kind="secondary"
        :disabled="!data?.has_more || save.isLoading.value"
        @click="nextPage"
        >{{ t('common.next') }}</NeButton
      >
    </div>
  </div>
</template>
