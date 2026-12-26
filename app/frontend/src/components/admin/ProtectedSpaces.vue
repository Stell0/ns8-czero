<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { useMutation } from '@pinia/colada'
import { NeButton, NeTextInput, NeListbox } from '@nethesis/vue-components'
import { useDraftGuard } from '../../composables/draft'
import { ReplayIdentity } from '../../api/replay'
import { request } from '../../api/client'
import { useResource } from '../../api/queries'
import { useSession } from '../../stores/session'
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
let observedAudience = 'restricted',
  observedSpace = ''
watch(
  () => session.space,
  (space) => {
    if (!space) return
    const next = space?.readable_by_all ? 'all' : 'restricted'
    if (
      observedSpace !== (space?.id || '') ||
      existingAudience.value === observedAudience
    ) {
      existingAudience.value = next
      audienceRevision.value = space?.revision || 0
    }
    observedSpace = space?.id || ''
    observedAudience = next
  },
  { immediate: true },
)
const audienceOptions = () => [
  { id: 'restricted', label: t('admin.selectedPeople') },
  { id: 'all', label: t('admin.allSignedIn') },
]
const replay = new ReplayIdentity()
interface Grant {
  account_id: string
  role: string | null
  revision: number
}
interface Account {
  id: string
  username: string
  role: string
  is_owner: boolean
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
      after = cursor.value,
      accounts = await request<{
        accounts: Account[]
        has_more: boolean
        next_cursor: string | null
      }>(
        `access/accounts?page_size=100${after ? `&after=${after}` : ''}`,
        {},
        false,
      )
    const params = new URLSearchParams()
    for (const account of accounts.accounts)
      params.append('account_ids', account.id)
    const grants = accounts.accounts.length
      ? await request<{ grants: Grant[] }>(
          `spaces/${space}/grants/selected?${params}`,
          {},
          false,
        )
      : { grants: [] }
    const byAccount = new Map(
      grants.grants.map((grant) => [grant.account_id, grant]),
    )
    return {
      space,
      generation,
      after,
      accounts: accounts.accounts.map((account) => ({
        ...account,
        grant: byAccount.get(account.id),
      })),
      has_more: accounts.has_more,
      next_cursor: accounts.next_cursor,
    }
  },
  () => !!session.space && !session.space.shared,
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
  () => [session.space?.id, session.generation],
  () => {
    cursors.value = [null]
    pageIndex.value = 0
    choices.value = {}
    grantRevisions.value = {}
    observed.value = {}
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
      choices.value[account.id] === role
    ) {
      choices.value[account.id] = role
      delete grantRevisions.value[account.id]
    }
    nextObserved[account.id] = { role, revision }
  }
  observed.value = nextObserved
})
function chooseGrant(account: string, role: string) {
  choices.value[account] = role
  if (role === observed.value[account]?.role)
    delete grantRevisions.value[account]
  else grantRevisions.value[account] ??= observed.value[account]?.revision ?? 0
}
const draft = useDraftGuard([name, audience, existingAudience])
const create = useMutation({
  mutation: async () => {
    const current = draft.current()
    const space = await request<{ id: string }>(
      'spaces',
      {
        method: 'POST',
        data: replay.data('spaces', {
          name: name.value.trim(),
          readable_by_all: audience.value === 'all',
        }),
      },
      false,
    )
    if (current())
      await router.push({
        path: '/admin/spaces',
        query: { space_id: space.id },
      })
  },
})
const saveAudience = useMutation({
  mutation: async () => {
    const space = session.space!
    const current = draft.current()
    await request(
      `spaces/${space.id}/access`,
      {
        method: 'PUT',
        data: replay.data(`spaces/${space.id}/access`, {
          readable_by_all: existingAudience.value === 'all',
          expected_revision: audienceRevision.value,
        }),
      },
      false,
    )
    if (!current()) return
    observedAudience = existingAudience.value
    replay.clear()
    await session.load()
  },
})
const save = useMutation({
  mutation: async (account: string) => {
    const space = session.space?.id
    const generation = session.generation
    const choice = choices.value[account]
    if (
      !space ||
      !observed.value[account] ||
      choice === observed.value[account].role
    )
      return
    await request(
      `spaces/${space}/grants/${account}`,
      {
        method: 'PUT',
        data: replay.data(`spaces/${space}/grants/${account}`, {
          role: choice === 'none' ? null : choice,
          expected_revision:
            grantRevisions.value[account] ?? observed.value[account].revision,
        }),
      },
      false,
    )
    if (session.space?.id !== space || session.generation !== generation) return
    replay.clear()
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
      v-if="session.space && !session.space.shared"
      class="space-y-4"
      @submit.prevent="!saveAudience.isLoading.value && saveAudience.mutate()"
    >
      <NeListbox
        v-model="existingAudience"
        :label="t('admin.audience')"
        :options="audienceOptions()"
        :disabled="saveAudience.isLoading.value"
        :no-options-label="t('common.options')"
        :optional-label="t('common.optional')"
      />
      <p>{{ t('admin.audienceHelp') }}</p>
      <NeButton
        type="submit"
        :loading="saveAudience.isLoading.value"
        :disabled="saveAudience.isLoading.value"
        >{{ t('admin.saveAudience') }}</NeButton
      >
    </form>
    <ErrorNotice
      v-if="create.error.value || save.error.value || saveAudience.error.value"
      :error="
        create.error.value || save.error.value || saveAudience.error.value
      "
    /><ResourceState
      v-if="!session.space?.shared"
      :error="error"
      :loading="isPending"
      ><ul class="space-y-5">
        <li
          v-for="account in data?.accounts"
          :key="account.id"
          class="flex flex-wrap items-end gap-4"
        >
          <NeListbox
            :model-value="choices[account.id]"
            :label="account.username"
            :disabled="
              account.role === 'admin' ||
              account.is_owner ||
              save.isLoading.value
            "
            :options="[
              { id: 'none', label: t('admin.noGrant') },
              { id: 'reader', label: t('account.read') },
              { id: 'editor', label: t('admin.readWrite') },
            ]"
            :no-options-label="t('common.options')"
            :optional-label="t('common.optional')"
            @update:model-value="chooseGrant(account.id, $event)"
          /><NeButton
            v-if="account.role !== 'admin' && !account.is_owner"
            kind="secondary"
            :loading="save.isLoading.value"
            :disabled="
              save.isLoading.value ||
              !observed[account.id] ||
              choices[account.id] === observed[account.id].role
            "
            @click="save.mutate(account.id)"
            >{{ t('admin.grant') }}</NeButton
          >
        </li>
      </ul></ResourceState
    >
    <div
      v-if="
        session.space && !session.space.shared && (pageIndex || data?.has_more)
      "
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
