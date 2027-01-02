import { expect, test, type Page, type Request } from '@playwright/test'
import { api } from './fixtures'

const manual = {
  client_id: '11111111-1111-4111-8111-111111111115',
  client_name: 'Fixture manual client',
  redirect_uris: ['https://manual.example.test/callback'],
  allowed_scopes: ['c0:read'],
  token_endpoint_auth_method: 'none',
  enabled: false,
  revision: 2,
  created_at: '2026-01-01T12:00:00Z',
}
const metadataClient = {
  ...manual,
  client_id: '11111111-1111-4111-8111-111111111116',
  client_name: 'Fixture metadata client',
  redirect_uris: ['https://metadata.example.test/callback'],
  enabled: true,
}
const descriptor = {
  client_id: 'https://metadata.example.test/client.json',
  client_name: metadataClient.client_name,
  redirect_uris: metadataClient.redirect_uris,
  token_endpoint_auth_method: 'none',
  grant_types: ['authorization_code', 'refresh_token'],
  response_types: ['code'],
  scope_ceiling: ['c0:read'],
}
const metadata = {
  client_id: metadataClient.client_id,
  client_name: metadataClient.client_name,
  allowed_scopes: metadataClient.allowed_scopes,
  enabled: metadataClient.enabled,
  revision: metadataClient.revision,
  metadata_url: descriptor.client_id,
  approved_descriptor: descriptor,
  metadata_digest: 'a'.repeat(64),
  review_required: true,
  verified_at: '2026-01-01T12:00:00Z',
  fresh_until: '2026-01-01T12:00:00Z',
}
const clientsPath = '**/api/v1/oauth/clients'
const metadataPath = '**/api/v1/oauth/cimd'

async function mockPreview(page: Page, reviewedDescriptor = descriptor) {
  await page.route(`${metadataPath}/preview`, (route) => {
    expect(route.request().method()).toBe('POST')
    expect(route.request().postDataJSON()).toEqual({
      metadata_url: metadata.metadata_url,
    })
    return route.fulfill({
      json: {
        descriptor: reviewedDescriptor,
        metadata_digest: metadata.metadata_digest,
      },
    })
  })
}

function watchOAuthUpdates(page: Page) {
  const updates: string[] = []
  page.on('request', (request) => {
    const path = new URL(request.url()).pathname
    if (request.method() === 'PUT' && path.startsWith('/api/v1/oauth/'))
      updates.push(path)
  })
  return updates
}

test('P119-09 unchanged technical-client review cannot submit after only the list refresh fails', async ({
  page,
}) => {
  await api(page, 'admin')
  await mockPreview(page)
  const approval = { ...metadata, review_required: false }
  let listFails = false
  let statusFails = false
  await page.route(clientsPath, (route) => {
    expect(route.request().method()).toBe('GET')
    return listFails
      ? route.fulfill({ status: 500, json: { detail: 'fixture_list_failure' } })
      : route.fulfill({ json: { clients: [metadataClient] } })
  })
  await page.route(metadataPath, (route) => {
    expect(route.request().method()).toBe('GET')
    return statusFails
      ? route.fulfill({
          status: 500,
          json: { detail: 'fixture_status_failure' },
        })
      : route.fulfill({
          json: { enabled: true, revision: 1, clients: [approval] },
        })
  })
  const updates = watchOAuthUpdates(page)
  const reconnect = () =>
    page.evaluate(() => window.dispatchEvent(new Event('online')))
  await page.goto('/admin/advanced')
  const main = page.getByRole('main', { includeHidden: true })
  const approve = { name: 'Approve application', exact: true }
  const preview = page.waitForResponse(`${metadataPath}/preview`)
  await main.getByRole('button', approve).click()
  expect((await preview).status()).toBe(200)
  const dialog = page.getByRole('dialog')
  const submit = dialog.getByRole('button', approve)
  await expect(
    dialog.getByText(descriptor.client_name, { exact: true }),
  ).toBeVisible()
  await expect(submit).toBeEnabled()

  // The earlier error gives a DOM witness that the next CIMD reply was applied.
  const statusError = main.getByText('Cannot retrieve client metadata status', {
    exact: true,
  })
  statusFails = true
  const failedStatus = page.waitForResponse(metadataPath)
  await submit.click()
  expect((await failedStatus).status()).toBe(500)
  await expect(statusError).toBeVisible()
  await expect(
    dialog
      .getByRole('alert')
      .getByText('Cannot retrieve client metadata status', {
        exact: true,
      }),
  ).toBeVisible()
  await expect(submit).toBeDisabled()
  expect(updates).toEqual([])

  listFails = true
  statusFails = false
  const failedList = page.waitForResponse(clientsPath)
  const refreshedStatus = page.waitForResponse(metadataPath)
  await reconnect()
  expect((await failedList).status()).toBe(500)
  expect((await refreshedStatus).status()).toBe(200)
  const listError = main.getByText('Cannot load content', { exact: true })
  await expect(listError).toBeVisible()
  await expect(statusError).toHaveCount(0)
  await expect(submit).toBeDisabled()
  await dialog.locator('form').dispatchEvent('submit', { cancelable: true })
  expect(updates).toEqual([])

  listFails = false
  const recoveredList = page.waitForResponse(clientsPath)
  await reconnect()
  expect((await recoveredList).status()).toBe(200)
  await expect(listError).toHaveCount(0)
  await submit.click()
  await expect(dialog).toHaveCount(0)
  await expect(
    main.getByText('No application permissions changed.', { exact: true }),
  ).toBeVisible()
  expect(updates).toEqual([])
})

test('P119-09 a pending clients refresh and a newer revision block an open review', async ({
  page,
}) => {
  await api(page, 'admin')
  const reviewDescriptor = {
    ...descriptor,
    scope_ceiling: ['c0:read', 'c0:write'],
  }
  const approval = {
    ...metadata,
    approved_descriptor: reviewDescriptor,
    review_required: false,
  }
  await mockPreview(page, reviewDescriptor)
  const releaseList = Promise.withResolvers<void>()
  const updated = { revision: metadata.revision + 1, enabled: false }
  let listRequests = 0
  let listReplies = 0
  let refreshing = false
  await page.route(clientsPath, async (route) => {
    expect(route.request().method()).toBe('GET')
    listRequests++
    const client = refreshing
      ? { ...metadataClient, ...updated }
      : metadataClient
    if (refreshing) await releaseList.promise
    listReplies++
    await route.fulfill({ json: { clients: [client] } })
  })
  await page.route(metadataPath, (route) => {
    expect(route.request().method()).toBe('GET')
    return route.fulfill({
      json: {
        enabled: true,
        revision: 1,
        clients: [refreshing ? { ...approval, ...updated } : approval],
      },
    })
  })
  const updates = watchOAuthUpdates(page)
  await page.goto('/admin/advanced')
  const main = page.getByRole('main', { includeHidden: true })
  const approve = { name: 'Approve application', exact: true }
  const listApproval = main.getByRole('button', {
    ...approve,
    includeHidden: true,
  })
  const preview = page.waitForResponse(`${metadataPath}/preview`)
  await listApproval.click()
  expect((await preview).status()).toBe(200)
  const dialog = page.getByRole('dialog', { includeHidden: true })
  const submit = dialog.getByRole('button', approve)
  const write = dialog.getByRole('checkbox', { name: 'Write', exact: true })
  await expect(submit).toBeEnabled()
  await write.check()
  await expect(write).toBeChecked()
  // Keep the original form for both submissions, even if a refresh resets the drawer.
  const staleForm = await dialog.locator('form').elementHandle()

  try {
    refreshing = true
    const pendingList = page.waitForRequest(clientsPath)
    const refreshedList = page.waitForResponse(clientsPath)
    const refreshedStatus = page.waitForResponse(metadataPath)
    await page.evaluate(() => window.dispatchEvent(new Event('online')))
    expect((await pendingList).method()).toBe('GET')
    await expect(submit).toBeDisabled()
    await expect.poll(() => [listRequests, listReplies]).toEqual([2, 1])
    await staleForm.dispatchEvent('submit', { cancelable: true })
    await expect(write).toBeChecked()
    expect([listRequests, listReplies]).toEqual([2, 1])
    expect(updates).toEqual([])

    releaseList.resolve()
    expect((await refreshedList).status()).toBe(200)
    expect((await refreshedStatus).status()).toBe(200)
    const enable = main.getByRole('button', {
      name: 'Enable',
      exact: true,
      includeHidden: true,
    })
    await expect(enable).toBeVisible()
    await expect(listApproval).toBeEnabled()
    expect([listRequests, listReplies]).toEqual([2, 2])
    await staleForm.dispatchEvent('submit', { cancelable: true })
    // Dismiss a blocked draft before opening a fresh review from the updated card.
    await page.keyboard.press('Escape')
    await expect(dialog).toHaveCount(0)
    await expect(enable).toBeVisible()
    expect([listRequests, listReplies]).toEqual([2, 2])
    await expect(
      main.getByRole('textbox', { name: 'Public client ID', exact: true }),
    ).toHaveCount(0)
    await expect(
      main.getByText(
        /No application permissions changed|Application approval saved/i,
      ),
    ).toHaveCount(0)
    expect(updates).toEqual([])

    const freshPreview = page.waitForResponse(`${metadataPath}/preview`)
    await listApproval.click()
    expect((await freshPreview).status()).toBe(200)
    await expect(
      dialog.getByRole('textbox', { name: 'Client metadata URL', exact: true }),
    ).toHaveValue(metadata.metadata_url)
    await expect(
      dialog.getByRole('checkbox', { name: 'Read', exact: true }),
    ).toBeChecked()
    await expect(write).not.toBeChecked()
    await expect(submit).toBeEnabled()
    expect(updates).toEqual([])
  } finally {
    releaseList.resolve()
    await staleForm.dispose()
  }
})

test('P119-10 metadata status failure leaves manual controls usable and can be retried', async ({
  page,
}) => {
  await api(page, 'admin')
  await mockPreview(page)
  await page.route(clientsPath, (route) =>
    route.fulfill({ json: { clients: [manual, metadataClient] } }),
  )
  let metadataReads = 0
  await page.route(metadataPath, (route) => {
    expect(route.request().method()).toBe('GET')
    metadataReads++
    return metadataReads === 1
      ? route.fulfill({
          status: 500,
          json: { detail: 'fixture_metadata_failure' },
        })
      : route.fulfill({
          json: { enabled: true, revision: 1, clients: [metadata] },
        })
  })
  const failure = page.waitForResponse(metadataPath)
  await page.goto('/admin/advanced')
  expect((await failure).status()).toBe(500)
  const main = page.getByRole('main')
  const manualRow = main.getByRole('listitem').filter({
    has: page.getByRole('heading', { name: manual.client_name, exact: true }),
  })
  await expect(
    manualRow.getByRole('button', { name: 'Enable', exact: true }),
  ).toBeEnabled()
  const alert = main.getByRole('alert')
  await expect(alert).toBeVisible()
  await expect(alert).toContainText(/metadata/i)
  await expect(alert).not.toContainText('fixture_metadata_failure')
  await main
    .getByRole('button', { name: 'Register client', exact: true })
    .click()
  const dialog = page.getByRole('dialog')
  await expect(
    dialog.getByRole('textbox', { name: 'Name', exact: true }),
  ).toBeEditable()
  await expect(
    dialog.getByRole('textbox', { name: 'Callback', exact: true }),
  ).toBeEditable()
  await dialog.getByRole('button', { name: 'Close', exact: true }).click()

  const retry = page.waitForResponse(metadataPath)
  await main.getByRole('button', { name: /^Retry\b/i }).click()
  expect((await retry).status()).toBe(200)
  expect(metadataReads).toBe(2)
  await expect(alert).toHaveCount(0)
  const metadataRow = main.getByRole('listitem').filter({
    has: page.getByRole('heading', {
      name: metadataClient.client_name,
      exact: true,
    }),
  })
  await expect(
    metadataRow.getByText(metadata.metadata_url, { exact: true }),
  ).toBeVisible()
  await expect(
    metadataRow.getByText(metadata.client_id, { exact: true }),
  ).toHaveCount(0)
  const preview = page.waitForResponse(`${metadataPath}/preview`)
  await metadataRow
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  expect((await preview).status()).toBe(200)
  await expect(
    dialog.getByRole('textbox', { name: 'Client metadata URL' }),
  ).toHaveValue(metadata.metadata_url)
  await expect(
    dialog.getByText(descriptor.client_name, { exact: true }),
  ).toBeVisible()
})

test('refresh-regression P119-10/11 a successful mismatched approval snapshot can be retried', async ({
  page,
}) => {
  await api(page, 'admin')
  await mockPreview(page)
  const newer = { ...metadata, enabled: false, revision: metadata.revision + 1 }
  const releaseStatus = Promise.withResolvers<void>()
  let approval = metadata
  await page.route(clientsPath, (route) => {
    expect(route.request().method()).toBe('GET')
    const { enabled, revision } = approval
    return route.fulfill({
      json: { clients: [{ ...metadataClient, enabled, revision }] },
    })
  })
  await page.route(metadataPath, async (route) => {
    expect(route.request().method()).toBe('GET')
    const snapshot = approval
    if (snapshot === newer) await releaseStatus.promise
    await route.fulfill({
      json: { enabled: true, revision: 1, clients: [snapshot] },
    })
  })
  const updatePath = `${metadataPath}/clients/${metadata.client_id}`
  await page.route(updatePath, (route) => {
    const request = route.request()
    expect(request.method()).toBe('PUT')
    expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(request.postDataJSON()).toEqual({
      metadata_digest: newer.metadata_digest,
      allowed_scopes: newer.allowed_scopes,
      expected_revision: newer.revision,
    })
    approval = {
      ...newer,
      revision: newer.revision + 1,
      review_required: false,
    }
    return route.fulfill({ json: approval })
  })
  const updates = watchOAuthUpdates(page)
  const approve = { name: 'Approve application', exact: true }
  const card = page
    .getByRole('listitem')
    .filter({ hasText: metadata.client_name })
  const review = card.getByRole('button', approve)
  const drawer = page.getByRole('dialog')
  const submit = drawer.getByRole('button', approve)
  const initialList = page.waitForResponse(clientsPath)
  await page.goto('/admin/advanced')
  const initial = await initialList
  expect(initial.status()).toBe(200)
  expect((await initial.json()).clients).toEqual([metadataClient])
  await expect(
    card.getByRole('button', { name: 'Disable', exact: true }),
  ).toBeEnabled()
  await review.click()
  await expect(submit).toBeEnabled()

  try {
    // A concurrent disable advances the server revision after the list was read.
    approval = newer
    const refreshing = page.waitForRequest(metadataPath)
    await submit.click()
    expect((await refreshing).method()).toBe('GET')
    await expect(submit).toBeDisabled()
    const refreshed = page.waitForResponse(metadataPath)
    releaseStatus.resolve()
    const mismatched = await refreshed
    expect(mismatched.status()).toBe(200)
    expect((await mismatched.json()).clients).toEqual([newer])
    await expect(submit).toBeDisabled()
    expect(updates).toEqual([])

    await drawer.getByRole('button', { name: 'Close', exact: true }).click()
    await expect(drawer).toHaveCount(0)
    await expect(
      card.getByRole('button', { name: 'Disable', exact: true }),
    ).toBeDisabled()
    const retry = page.getByRole('button', {
      name: 'Retry loading metadata status',
      exact: true,
    })
    await expect(retry).toBeEnabled()
    const list = page.waitForResponse(clientsPath)
    const status = page.waitForResponse(metadataPath)
    await retry.click()
    const [reloaded, reconciled] = await Promise.all([list, status])
    expect(reloaded.status()).toBe(200)
    expect(reconciled.status()).toBe(200)
    expect((await reloaded.json()).clients).toEqual([
      { ...metadataClient, enabled: newer.enabled, revision: newer.revision },
    ])
    expect((await reconciled.json()).clients).toEqual([newer])
    await expect(
      card.getByRole('button', { name: 'Enable', exact: true }),
    ).toBeEnabled()
    await review.click()
    await expect(submit).toBeEnabled()
    expect(updates).toEqual([])

    const saved = page.waitForResponse(updatePath)
    await submit.click()
    expect((await saved).status()).toBe(200)
    await expect(drawer).toHaveCount(0)
    await expect(
      page.getByRole('textbox', { name: 'Public client ID', exact: true }),
    ).toHaveValue(metadata.metadata_url)
    await expect(
      page.getByText('Select Enable on the client before connecting.', {
        exact: true,
      }),
    ).toBeVisible()
    expect(updates).toEqual([
      `/api/v1/oauth/cimd/clients/${metadata.client_id}`,
    ])
  } finally {
    releaseStatus.resolve()
  }
})

test('setup-regression metadata retry reconciles the client revision before approval', async ({
  page,
}) => {
  await api(page, 'admin')
  await mockPreview(page)
  const releaseRetry = Promise.withResolvers<void>()
  const current = { ...metadata, revision: metadata.revision + 1 }
  let approval = current
  let recovering = false
  let statusFails = true
  await page.route(clientsPath, (route) => {
    expect(route.request().method()).toBe('GET')
    const { enabled, revision } = recovering
      ? approval
      : { enabled: false, revision: metadata.revision }
    return route.fulfill({
      json: { clients: [{ ...metadataClient, enabled, revision }] },
    })
  })
  await page.route(metadataPath, async (route) => {
    expect(route.request().method()).toBe('GET')
    if (statusFails)
      return route.fulfill({ status: 500, json: { detail: 'fixture_failure' } })
    await releaseRetry.promise
    await route.fulfill({
      json: { enabled: true, revision: 1, clients: [approval] },
    })
  })
  const updatePath = `${metadataPath}/clients/${metadata.client_id}`
  await page.route(updatePath, (route) => {
    const request = route.request()
    expect(request.method()).toBe('PUT')
    expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(request.postDataJSON()).toEqual({
      metadata_digest: current.metadata_digest,
      allowed_scopes: current.allowed_scopes,
      expected_revision: current.revision,
    })
    approval = {
      ...current,
      revision: current.revision + 1,
      review_required: false,
    }
    return route.fulfill({ json: approval })
  })
  const updates = watchOAuthUpdates(page)
  await page.goto('/admin/advanced')
  const row = page.getByRole('listitem', { includeHidden: true }).filter({
    hasText: metadataClient.client_name,
  })
  const toggle = (name: string) =>
    row.getByRole('button', { name, exact: true, includeHidden: true })
  const approve = { name: 'Approve application', exact: true }
  const review = row.getByRole('button', { ...approve, includeHidden: true })
  await expect(toggle('Enable')).toBeEnabled()
  const retry = page.getByRole('button', {
    name: 'Retry loading metadata status',
  })
  try {
    await expect(retry).toBeVisible()
    recovering = true
    const failed = page.waitForResponse(metadataPath)
    await retry.click()
    expect((await failed).status()).toBe(500)
    await expect(retry).toBeEnabled()
    await expect(toggle('Disable')).toBeEnabled()
    await expect(review).toHaveCount(0)
    statusFails = false
    const started = page.waitForRequest(metadataPath)
    await retry.click()
    expect((await started).method()).toBe('GET')
    await expect(
      row.getByRole('button', { ...approve, disabled: false }),
    ).toHaveCount(0)
    expect(updates).toEqual([])

    const recovered = page.waitForResponse(metadataPath)
    releaseRetry.resolve()
    const status = await recovered
    expect(status.status()).toBe(200)
    expect((await status.json()).clients).toEqual([current])
    const preview = page.waitForResponse(`${metadataPath}/preview`)
    await review.click()
    expect((await preview).status()).toBe(200)
    const drawer = page.getByRole('dialog')
    await expect(
      drawer.getByText(descriptor.client_name, { exact: true }),
    ).toBeVisible()
    const submit = drawer.getByRole('button', approve)
    await expect(submit).toBeEnabled()
    // The full client list now reflects the concurrent enable.
    await expect(toggle('Disable')).toBeVisible()
    expect(updates).toEqual([])

    const saved = page.waitForResponse(updatePath)
    await submit.click()
    expect((await saved).status()).toBe(200)
    await expect(drawer).toHaveCount(0)
    await expect(page.getByText(/^Application approval saved\./)).toBeVisible()
    expect(updates).toEqual([
      `/api/v1/oauth/cimd/clients/${metadata.client_id}`,
    ])
  } finally {
    releaseRetry.resolve()
  }
})

for (const transition of [
  'disable client',
  'enable client',
  'disable metadata policy',
] as const) {
  test(`P119-11 unchanged metadata review reports current state before ${transition}`, async ({
    page,
  }) => {
    await api(page, 'admin')
    await mockPreview(page)
    const initiallyEnabled = transition !== 'enable client'
    let client = { ...metadataClient, enabled: initiallyEnabled }
    let policyEnabled = true
    let policyRevision = 1
    await page.route(clientsPath, (route) => {
      expect(route.request().method()).toBe('GET')
      return route.fulfill({ json: { clients: [manual, client] } })
    })
    await page.route(metadataPath, (route) => {
      expect(route.request().method()).toBe('GET')
      return route.fulfill({
        json: {
          enabled: policyEnabled,
          revision: policyRevision,
          clients: [
            {
              ...metadata,
              enabled: client.enabled,
              revision: client.revision,
              review_required: false,
            },
          ],
        },
      })
    })
    const togglePath = `${clientsPath}/${metadata.client_id}`
    await page.route(togglePath, (route) => {
      const request = route.request()
      expect(request.method()).toBe('PUT')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(request.postDataJSON()).toEqual({
        enabled: !initiallyEnabled,
        expected_revision: metadata.revision,
      })
      client = {
        ...client,
        enabled: !initiallyEnabled,
        revision: client.revision + 1,
      }
      return route.fulfill({ json: client })
    })
    const updates = watchOAuthUpdates(page)
    await page.goto('/admin/advanced')
    const main = page.getByRole('main')
    const row = main.getByRole('listitem').filter({
      has: page.getByRole('heading', {
        name: metadata.client_name,
        exact: true,
      }),
    })
    const publicId = row.getByText(metadata.metadata_url, { exact: true })
    const approve = { name: 'Approve application', exact: true }
    const toggle = (enabled: boolean) =>
      row.getByRole('button', {
        name: enabled ? 'Disable' : 'Enable',
        exact: true,
      })
    await expect(publicId).toBeVisible()
    await expect(toggle(initiallyEnabled)).toBeEnabled()
    const preview = page.waitForResponse(`${metadataPath}/preview`)
    await row.getByRole('button', approve).click()
    expect((await preview).status()).toBe(200)
    const dialog = page.getByRole('dialog', { includeHidden: true })
    await dialog.getByRole('button', approve).click()
    await expect(dialog).toHaveCount(0)

    const unchanged = main
      .getByRole('status')
      .filter({ hasText: 'No application permissions changed.' })
    await expect(unchanged).toHaveText(
      initiallyEnabled
        ? 'No application permissions changed.'
        : 'No application permissions changed. This client is disabled.',
    )
    await expect(toggle(initiallyEnabled)).toBeEnabled()
    expect(updates).toEqual([])

    const statusReply = page.waitForResponse(metadataPath)
    if (transition === 'disable metadata policy') {
      policyEnabled = false
      policyRevision++
      await page.evaluate(() => window.dispatchEvent(new Event('online')))
      expect((await statusReply).status()).toBe(200)
      await expect(
        main.getByText('HTTPS client metadata registration is disabled.', {
          exact: true,
        }),
      ).toBeVisible()
      await expect(row.getByRole('button', approve)).toBeDisabled()
      await expect(toggle(true)).toBeEnabled()
      expect(updates).toEqual([])
    } else {
      const toggled = page.waitForResponse(togglePath)
      const listReply = page.waitForResponse(clientsPath)
      await toggle(initiallyEnabled).click()
      expect((await toggled).status()).toBe(200)
      expect((await listReply).status()).toBe(200)
      expect((await statusReply).status()).toBe(200)
      await expect(toggle(!initiallyEnabled)).toBeEnabled()
      await expect(row.getByRole('button', approve)).toBeEnabled()
      expect(updates).toEqual([`/api/v1/oauth/clients/${metadata.client_id}`])
    }
    await expect(unchanged).toHaveCount(0)
    await expect(publicId).toBeVisible()
    await expect(
      row.getByText(metadata.client_id, { exact: true }),
    ).toHaveCount(0)
  })
}

for (const copy of [
  {
    language: 'en',
    approve: 'Approve application',
    close: 'Close',
    metadataUrl: 'Client metadata URL',
    read: 'Read',
    publicId: 'Public client ID',
    unchanged: 'No application permissions changed.',
    saved:
      'Application approval saved. Return to your assistant and connect again to finish authorization.',
    warning:
      'Changing permissions or reapproving client metadata (even if permissions stay the same) disconnects all current connections to this application. Anyone affected must reconnect in their assistant.',
  },
  {
    language: 'it',
    approve: 'Approva applicazione',
    close: 'Chiudi',
    metadataUrl: 'URL dei metadati del client',
    read: 'Lettura',
    publicId: 'ID client pubblico',
    unchanged: 'Nessuna modifica ai permessi dell’applicazione.',
    saved:
      'L’applicazione è stata approvata. Torna al tuo assistente e connettiti di nuovo per completare l’autorizzazione.',
    warning:
      'Modificare i permessi o approvare di nuovo i metadati del client (anche se i permessi non cambiano) interrompe tutte le connessioni attive a questa applicazione. Chi perde la connessione deve riconnettersi dal proprio assistente.',
  },
])
  test(`P119-09 P119-11 reverted metadata discloses client-wide reconnect before approval in ${copy.language}`, async ({
    page,
  }) => {
    await page.addInitScript(
      (language) => localStorage.setItem('c0-language', language),
      copy.language,
    )
    await api(page, 'admin')
    const original = { descriptor, metadata_digest: metadata.metadata_digest }
    const changed = {
      descriptor: {
        ...descriptor,
        client_name: 'Changed fixture metadata client',
      },
      metadata_digest: 'b'.repeat(64),
    }
    const initialApproval = { ...metadata, review_required: false }
    const renewedApproval = {
      ...initialApproval,
      revision: initialApproval.revision + 1,
    }
    let remotePreview = original
    let approval = initialApproval
    let holdStatus = false
    const releaseStatus = Promise.withResolvers<void>()
    const approvalPath = `/api/v1/oauth/cimd/clients/${metadata.client_id}`
    await page.route(clientsPath, (route) => {
      expect(route.request().method()).toBe('GET')
      return route.fulfill({
        json: { clients: [{ ...metadataClient, revision: approval.revision }] },
      })
    })
    await page.route(metadataPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      const snapshot = { enabled: true, revision: 1, clients: [approval] }
      if (holdStatus) await releaseStatus.promise
      await route.fulfill({ json: snapshot })
    })
    await page.route(`${metadataPath}/preview`, (route) => {
      const request = route.request()
      expect(request.method()).toBe('POST')
      expect(request.postDataJSON()).toEqual({
        metadata_url: metadata.metadata_url,
      })
      // A changed preview requires review at the existing approval revision.
      if (remotePreview.metadata_digest !== approval.metadata_digest)
        approval = { ...approval, review_required: true }
      return route.fulfill({ json: remotePreview })
    })
    await page.route(`**${approvalPath}`, (route) => {
      const request = route.request()
      expect(request.method()).toBe('PUT')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(approval).toEqual({ ...initialApproval, review_required: true })
      expect(request.postDataJSON()).toEqual({
        metadata_digest: original.metadata_digest,
        allowed_scopes: initialApproval.allowed_scopes,
        expected_revision: initialApproval.revision,
      })
      approval = renewedApproval
      return route.fulfill({ json: approval })
    })

    const updates = watchOAuthUpdates(page)
    await page.goto('/admin/advanced')
    await expect(page.locator('html')).toHaveAttribute('lang', copy.language)
    const main = page.getByRole('main')
    const row = main.getByRole('listitem').filter({
      has: page.getByRole('heading', {
        name: metadata.client_name,
        exact: true,
      }),
    })
    const publicId = row.getByText(metadata.metadata_url, { exact: true })
    const approve = { name: copy.approve, exact: true }
    const dialog = page.getByRole('dialog')
    const submit = dialog.getByRole('button', approve)
    const warning = dialog.getByText(copy.warning, { exact: true })
    const openReview = async (expected: typeof original) => {
      const preview = page.waitForResponse(`${metadataPath}/preview`)
      await row.getByRole('button', approve).click()
      const response = await preview
      expect(response.status()).toBe(200)
      expect(await response.json()).toEqual(expected)
      await expect(
        dialog.getByText(expected.descriptor.client_name, { exact: true }),
      ).toBeVisible()
    }

    await expect(publicId).toBeVisible()
    await openReview(original)
    await expect(warning).toBeVisible()
    await submit.click()
    await expect(dialog).toHaveCount(0)
    await expect(main.getByText(copy.unchanged, { exact: true })).toBeVisible()
    expect(updates).toEqual([])

    remotePreview = changed
    await openReview(changed)
    await dialog.getByRole('button', { name: copy.close, exact: true }).click()
    await expect(dialog).toHaveCount(0)
    expect(updates).toEqual([])

    remotePreview = original
    await openReview(original)
    await expect(
      dialog.getByRole('textbox', { name: copy.metadataUrl, exact: true }),
    ).toHaveValue(metadata.metadata_url)
    await expect(
      dialog.getByRole('checkbox', { name: copy.read, exact: true }),
    ).toBeChecked()
    await expect(dialog.getByRole('checkbox', { checked: true })).toHaveCount(1)
    await expect(submit).toBeEnabled()
    // The reverted descriptor and unchanged scopes still require reapproval.
    await expect(warning).toBeVisible()
    expect(updates).toEqual([])
    holdStatus = true
    try {
      const requested = page.waitForRequest(metadataPath)
      const checked = page.waitForResponse(metadataPath)
      await submit.click()
      expect((await requested).method()).toBe('GET')
      await expect(submit).toBeDisabled()
      await dialog.locator('form').dispatchEvent('submit', { cancelable: true })
      expect(updates).toEqual([])

      const saved = page.waitForResponse(`**${approvalPath}`)
      releaseStatus.resolve()
      const status = await checked
      expect(status.status()).toBe(200)
      expect(await status.json()).toEqual({
        enabled: true,
        revision: 1,
        clients: [{ ...initialApproval, review_required: true }],
      })
      const response = await saved
      expect(response.status()).toBe(200)
      expect(await response.json()).toEqual(renewedApproval)
      await expect(dialog).toHaveCount(0)
    } finally {
      releaseStatus.resolve()
    }
    await expect(
      main.getByRole('textbox', { name: copy.publicId, exact: true }),
    ).toHaveValue(metadata.metadata_url)
    await expect(main.getByText(copy.saved, { exact: true })).toBeVisible()
    await expect(publicId).toBeVisible()
    await expect(row).not.toContainText(metadata.client_id)
    expect(updates).toEqual([approvalPath])
  })

for (const state of ['disabled', 'review required'] as const) {
  test(`P119-11 ${state} metadata approval at the same revision retires connect guidance`, async ({
    page,
  }) => {
    await api(page, 'admin')
    await mockPreview(page)
    const approval = { ...metadata, review_required: false }
    // The conflicting flags must take effect even without a newer revision.
    const refreshed = {
      ...approval,
      enabled: state !== 'disabled',
      review_required: state === 'review required',
    }
    const approvalPath = `${metadataPath}/clients`
    const releaseRefresh = Promise.withResolvers<void>()
    let registered = false
    await page.route(clientsPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      if (registered) await releaseRefresh.promise
      await route.fulfill({
        json: {
          clients: registered
            ? [manual, { ...metadataClient, enabled: refreshed.enabled }]
            : [manual],
        },
      })
    })
    await page.route(metadataPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      if (registered) await releaseRefresh.promise
      await route.fulfill({
        json: {
          enabled: true,
          revision: 1,
          clients: registered ? [refreshed] : [],
        },
      })
    })
    await page.route(approvalPath, (route) => {
      const request = route.request()
      expect(request.method()).toBe('POST')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(request.postDataJSON()).toEqual({
        metadata_url: metadata.metadata_url,
        metadata_digest: metadata.metadata_digest,
        allowed_scopes: metadata.allowed_scopes,
      })
      registered = true
      return route.fulfill({ status: 201, json: approval })
    })
    const updates = watchOAuthUpdates(page)
    await page.goto('/admin/advanced')
    const main = page.getByRole('main')
    await expect(
      main.getByText(manual.client_id, { exact: true }),
    ).toBeVisible()
    const register = { name: 'Register client', exact: true }
    const approve = { name: 'Approve application', exact: true }
    await main.getByRole('button', register).click()
    const dialog = page.getByRole('dialog')
    await dialog.getByRole('button', { name: /Registration method/ }).click()
    await page
      .getByRole('option', { name: 'HTTPS client metadata', exact: true })
      .click()
    await dialog
      .getByRole('textbox', { name: 'Client metadata URL', exact: true })
      .fill(metadata.metadata_url)
    await dialog
      .getByRole('button', { name: 'Load application', exact: true })
      .click()

    const connectHelp = main.getByText(
      'Enter this ID in the application, then start its connection flow.',
      { exact: true },
    )
    const reconnectHelp = main.getByText(
      'Application approval saved. Return to your assistant and connect again to finish authorization.',
      { exact: true },
    )
    try {
      const saved = page.waitForResponse(approvalPath)
      const refreshedList = page.waitForResponse(clientsPath)
      const refreshedStatus = page.waitForResponse(metadataPath)
      await dialog.getByRole('button', approve).click()
      expect((await saved).status()).toBe(201)
      await expect(dialog).not.toBeVisible()
      await expect(
        main.getByRole('textbox', { name: 'Public client ID', exact: true }),
      ).toHaveValue(metadata.metadata_url)
      await expect(connectHelp).toBeVisible()
      await expect(reconnectHelp).toBeVisible()

      releaseRefresh.resolve()
      expect((await refreshedList).status()).toBe(200)
      expect((await refreshedStatus).status()).toBe(200)
      const row = main.getByRole('listitem').filter({
        has: page.getByRole('heading', {
          name: metadataClient.client_name,
          exact: true,
        }),
      })
      await expect(row.getByRole('button', approve)).toBeEnabled()
      await expect(
        row.getByRole('button', {
          name: refreshed.enabled ? 'Disable' : 'Enable',
          exact: true,
        }),
      ).toBeEnabled()
      await expect(
        row.getByText(metadata.metadata_url, { exact: true }),
      ).toBeVisible()
      await expect(
        row.getByText(metadata.client_id, { exact: true }),
      ).toHaveCount(0)
      await expect(connectHelp).toHaveCount(0)
      await expect(reconnectHelp).toHaveCount(0)
      await expect(
        main.getByRole('textbox', { name: 'Public client ID', exact: true }),
      ).toHaveValue(metadata.metadata_url)
      await expect(
        main.getByText(manual.client_id, { exact: true }),
      ).toBeVisible()
      expect(updates).toEqual([])
    } finally {
      releaseRefresh.resolve()
    }
  })
}

for (const { kind, pending } of [
  { kind: 'manual', pending: true },
  { kind: 'manual', pending: false },
  { kind: 'metadata', pending: true },
  { kind: 'metadata', pending: false },
]) {
  test(`P119-11 ${kind} registration reconciles the returned ${pending ? 'pending action' : 'ready state'}`, async ({
    page,
  }) => {
    await api(page, 'admin')
    const isMetadata = kind === 'metadata'
    const endpoint = isMetadata
      ? '/api/v1/oauth/cimd/clients'
      : '/api/v1/oauth/clients'
    const client = isMetadata
      ? metadataClient
      : { ...manual, enabled: !pending, revision: pending ? 2 : 3 }
    const result = isMetadata
      ? { ...metadata, review_required: pending }
      : client
    const olderClient = {
      ...client,
      revision: client.revision - 1,
      enabled: isMetadata || pending,
    }
    const olderApproval = {
      ...metadata,
      revision: olderClient.revision,
      review_required: !pending,
    }
    // A second manual entry makes application of the stale list visible in the UI.
    const otherClient = {
      ...manual,
      client_id: '11111111-1111-4111-8111-111111111117',
      client_name: 'Other fixture manual client',
      enabled: true,
      revision: 1,
    }
    const staleClients = isMetadata ? [olderClient] : [olderClient, otherClient]
    const currentClients = isMetadata ? [client] : [client, otherClient]
    const releaseStaleList = Promise.withResolvers<void>()
    let phase: 'initial' | 'stale' | 'current' = 'initial'
    const isList = (request: Request) =>
      request.method() === 'GET' &&
      new URL(request.url()).pathname === '/api/v1/oauth/clients'
    const listReply = () =>
      page.waitForResponse((response) => isList(response.request()))
    await page.route(clientsPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      const snapshot = phase
      if (snapshot === 'stale') await releaseStaleList.promise
      await route.fulfill({
        json: {
          clients:
            snapshot === 'initial'
              ? [olderClient]
              : snapshot === 'stale'
                ? staleClients
                : currentClients,
        },
      })
    })
    await page.route(metadataPath, (route) => {
      expect(route.request().method()).toBe('GET')
      return route.fulfill({
        json: {
          enabled: isMetadata,
          revision: 1,
          clients: isMetadata
            ? [phase === 'current' ? result : olderApproval]
            : [],
        },
      })
    })
    if (isMetadata) await mockPreview(page)
    await page.route(`**${endpoint}`, (route) => {
      if (route.request().method() !== 'POST') return route.fallback()
      expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(route.request().postDataJSON()).toEqual(
        isMetadata
          ? {
              metadata_url: metadata.metadata_url,
              metadata_digest: metadata.metadata_digest,
              allowed_scopes: metadata.allowed_scopes,
            }
          : {
              client_name: manual.client_name,
              redirect_uris: manual.redirect_uris,
              allowed_scopes: manual.allowed_scopes,
            },
      )
      phase = 'stale'
      return route.fulfill({ status: 201, json: result })
    })
    const updatePath = `${clientsPath}/${client.client_id}`
    const updatedClient = {
      ...client,
      enabled: !client.enabled,
      revision: client.revision + 1,
    }
    if (!isMetadata) {
      await page.route(updatePath, (route) => {
        const request = route.request()
        expect(request.method()).toBe('PUT')
        expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
        expect(request.postDataJSON()).toEqual({
          enabled: updatedClient.enabled,
          expected_revision: client.revision,
        })
        currentClients[0] = updatedClient
        return route.fulfill({ json: updatedClient })
      })
    }
    const updates = watchOAuthUpdates(page)
    await page.goto('/admin/advanced')
    const main = page.getByRole('main')
    const row = main.getByRole('listitem').filter({
      has: page.getByRole('heading', { name: client.client_name, exact: true }),
    })
    const id = isMetadata ? metadata.metadata_url : client.client_id
    const cardId = row.getByText(id, { exact: true })
    await expect(cardId).toBeVisible()
    const toggle = (enabled: boolean) =>
      row.getByRole('button', {
        name: enabled ? 'Disable' : 'Enable',
        exact: true,
      })
    const staleToggle = toggle(olderClient.enabled).and(row.locator(':enabled'))
    await expect(staleToggle).toBeVisible()
    const approve = row.getByRole('button', {
      name: 'Approve application',
      exact: true,
    })
    if (isMetadata) {
      await expect(approve).toBeEnabled()
    } else {
      await expect(
        main.getByText('HTTPS client metadata registration is disabled.', {
          exact: true,
        }),
      ).toBeVisible()
    }
    await page
      .getByRole('button', { name: 'Register client', exact: true })
      .click()
    const dialog = page.getByRole('dialog')
    if (isMetadata) {
      await dialog.getByRole('button', { name: /Registration method/ }).click()
      await page
        .getByRole('option', { name: 'HTTPS client metadata', exact: true })
        .click()
      await dialog
        .getByRole('textbox', { name: 'Client metadata URL' })
        .fill(metadata.metadata_url)
      await dialog
        .getByRole('button', { name: 'Load application', exact: true })
        .click()
      await expect(
        dialog.getByText(descriptor.client_name, { exact: true }),
      ).toBeVisible()
    } else {
      await dialog
        .getByRole('textbox', { name: 'Name', exact: true })
        .fill(manual.client_name)
      await dialog
        .getByRole('textbox', { name: 'Callback', exact: true })
        .fill(manual.redirect_uris[0])
    }
    const receipt = main.getByRole('textbox', {
      name: 'Public client ID',
      exact: true,
    })
    const alert = main.getByRole('alert')
    const help = main.getByText(
      'Enter this ID in the application, then start its connection flow.',
      { exact: true },
    )
    const status = main.getByRole('status').filter({ hasText: /\S/ })
    const nextStep = isMetadata
      ? 'Review the client metadata and approve the application again before connecting.'
      : 'Select Enable on the client before connecting.'
    const assertReceipt = async () => {
      await expect(receipt).toHaveValue(id)
      await expect(status).toBeVisible()
      if (pending) {
        await expect(status).toContainText(nextStep)
        await expect(help).toHaveCount(0)
      } else {
        await expect(status).not.toContainText(nextStep)
        await expect(help).toBeVisible()
      }
    }

    try {
      const saved = page.waitForResponse(
        (response) =>
          response.request().method() === 'POST' &&
          new URL(response.url()).pathname === endpoint,
      )
      const listRequested = page.waitForRequest(isList)
      const delayedList = listReply()
      const delayedStatus = page.waitForResponse(metadataPath)
      await dialog
        .getByRole('button', {
          name: isMetadata ? 'Approve application' : 'Register client',
          exact: true,
        })
        .click()
      const savedReply = await saved
      expect(savedReply.status()).toBe(201)
      expect(await savedReply.json()).toEqual(result)
      await listRequested
      await expect(dialog).not.toBeVisible()
      await assertReceipt()
      await expect(staleToggle).toHaveCount(0)
      if (isMetadata) await expect(alert).toHaveCount(0)

      releaseStaleList.resolve()
      const [list, metadataStatus] = await Promise.all([
        delayedList,
        delayedStatus,
      ])
      expect(list.status()).toBe(200)
      expect(await list.json()).toEqual({ clients: staleClients })
      expect(metadataStatus.status()).toBe(200)
      expect((await metadataStatus.json()).clients).toEqual(
        isMetadata ? [olderApproval] : [],
      )
      if (isMetadata) {
        await expect(
          alert.getByText('Client approval details changed', { exact: true }),
        ).toBeVisible()
        await expect(approve).toHaveCount(0)
        await expect(
          row.getByText(client.client_id, { exact: true }),
        ).toHaveCount(0)
      } else {
        await expect(
          main.getByRole('heading', {
            name: otherClient.client_name,
            exact: true,
          }),
        ).toBeVisible()
      }
      await expect(cardId).toBeVisible()
      await assertReceipt()
      await expect(staleToggle).toHaveCount(0)
      expect(updates).toEqual([])

      const reconciledList = listReply()
      const reconciledStatus = page.waitForResponse(metadataPath)
      phase = 'current'
      if (isMetadata) {
        await main
          .getByRole('button', {
            name: 'Retry loading metadata status',
            exact: true,
          })
          .click()
      } else {
        await page.evaluate(() => window.dispatchEvent(new Event('online')))
      }
      const [latestList, latestStatus] = await Promise.all([
        reconciledList,
        reconciledStatus,
      ])
      expect(latestList.status()).toBe(200)
      expect(await latestList.json()).toEqual({ clients: currentClients })
      expect(latestStatus.status()).toBe(200)
      expect((await latestStatus.json()).clients).toEqual(
        isMetadata ? [result] : [],
      )
      await expect(toggle(client.enabled)).toBeEnabled()
      await expect(cardId).toBeVisible()
      await assertReceipt()
      expect(updates).toEqual([])
      if (isMetadata) {
        await expect(alert).toHaveCount(0)
        await expect(approve).toBeEnabled()
      } else {
        await expect(staleToggle).toHaveCount(0)
        const toggled = page.waitForResponse(updatePath)
        await toggle(client.enabled).click()
        const updated = await toggled
        expect(updated.status()).toBe(200)
        expect(await updated.json()).toEqual(updatedClient)
        await expect(toggle(updatedClient.enabled)).toBeEnabled()
        await expect(receipt).toHaveCount(0)
        expect(updates).toEqual([`/api/v1/oauth/clients/${client.client_id}`])
      }
    } finally {
      releaseStaleList.resolve()
    }
  })
}

for (const state of ['available', 'failed', 'policy disabled'] as const) {
  const policyDisabled = state === 'policy disabled'
  const refreshStatus = state === 'failed' ? 500 : 200
  const title = policyDisabled
    ? 'P119-11 metadata policy disabled after registration retires connect guidance'
    : `P119-11 new metadata client keeps its internal UUID off the card with a delayed ${refreshStatus} status`
  test(title, async ({ page }) => {
    await api(page, 'admin')
    await mockPreview(page)
    const newClient = { ...metadataClient, revision: 1 }
    const approval = { ...metadata, revision: 1, review_required: false }
    const approvalPath = `${metadataPath}/clients`
    const manualPath = `${clientsPath}/${manual.client_id}`
    const clientsRefresh = Promise.withResolvers<void>()
    const metadataRefresh = Promise.withResolvers<void>()
    let registered = false
    let policyEnabled = true
    let policyRevision = 1
    let status = refreshStatus
    let manualClient = manual

    await page.route(clientsPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      if (registered) await clientsRefresh.promise
      await route.fulfill({
        json: {
          clients: registered ? [manualClient, newClient] : [manualClient],
        },
      })
    })
    await page.route(metadataPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      if (registered) {
        await metadataRefresh.promise
        if (status === 500) {
          await route.fulfill({
            status,
            json: { detail: 'fixture_metadata_failure' },
          })
          return
        }
      }
      await route.fulfill({
        json: {
          enabled: policyEnabled,
          revision: policyRevision,
          clients: registered ? [approval] : [],
        },
      })
    })
    await page.route(approvalPath, (route) => {
      const request = route.request()
      expect(request.method()).toBe('POST')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(request.postDataJSON()).toEqual({
        metadata_url: metadata.metadata_url,
        metadata_digest: metadata.metadata_digest,
        allowed_scopes: metadata.allowed_scopes,
      })
      registered = true
      return route.fulfill({ status: 201, json: approval })
    })
    await page.route(manualPath, (route) => {
      const request = route.request()
      expect(request.method()).toBe('PUT')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(request.postDataJSON()).toEqual({
        enabled: true,
        expected_revision: manual.revision,
      })
      manualClient = { ...manual, enabled: true, revision: manual.revision + 1 }
      return route.fulfill({ json: manualClient })
    })

    const updates = watchOAuthUpdates(page)
    await page.goto('/admin/advanced')
    const main = page.getByRole('main')
    const card = (name: string) =>
      main.getByRole('listitem').filter({
        has: page.getByRole('heading', { name, exact: true }),
      })
    const manualRow = card(manual.client_name)
    const manualId = manualRow.getByText(manual.client_id, { exact: true })
    const metadataRow = card(newClient.client_name)
    const metadataId = metadataRow.getByText(metadata.metadata_url, {
      exact: true,
    })
    const approve = metadataRow.getByRole('button', {
      name: 'Approve application',
      exact: true,
    })
    const receipt = main.getByRole('textbox', {
      name: 'Public client ID',
      exact: true,
    })
    await expect(manualId).toBeVisible()
    await main
      .getByRole('button', { name: 'Register client', exact: true })
      .click()
    const dialog = page.getByRole('dialog')
    await dialog.getByRole('button', { name: /Registration method/ }).click()
    await page
      .getByRole('option', { name: 'HTTPS client metadata', exact: true })
      .click()
    await dialog
      .getByRole('textbox', { name: 'Client metadata URL' })
      .fill(metadata.metadata_url)
    await dialog
      .getByRole('button', { name: 'Load application', exact: true })
      .click()
    await expect(
      dialog.getByText(descriptor.client_name, { exact: true }),
    ).toBeVisible()

    try {
      const saved = page.waitForResponse(approvalPath)
      const listRequested = page.waitForRequest(clientsPath)
      const listed = page.waitForResponse(clientsPath)
      const statusRequested = page.waitForRequest(metadataPath)
      const statusReply = page.waitForResponse(metadataPath)
      await dialog
        .getByRole('button', { name: 'Approve application', exact: true })
        .click()
      expect((await saved).status()).toBe(201)
      await expect(dialog).toHaveCount(0)
      await expect(receipt).toHaveValue(metadata.metadata_url)
      expect((await listRequested).method()).toBe('GET')
      await expect(metadataRow).toHaveCount(0)

      clientsRefresh.resolve()
      expect((await listed).status()).toBe(200)
      expect((await statusRequested).method()).toBe('GET')
      await expect(metadataRow).toBeVisible()
      await expect(manualId).toBeVisible()
      await expect(metadataRow).not.toContainText(newClient.client_id)
      await expect(metadataId).toBeVisible()
      await expect(approve).toHaveCount(0)

      const connectHelp = main.getByText(
        'Enter this ID in the application, then start its connection flow.',
        { exact: true },
      )
      const reconnectHelp = main.getByText(
        'Application approval saved. Return to your assistant and connect again to finish authorization.',
        { exact: true },
      )
      await expect(connectHelp).toBeVisible()
      await expect(reconnectHelp).toBeVisible()
      if (policyDisabled) {
        policyEnabled = false
        policyRevision++
      }

      metadataRefresh.resolve()
      expect((await statusReply).status()).toBe(refreshStatus)
      if (policyDisabled) {
        await expect(
          main.getByText('HTTPS client metadata registration is disabled.', {
            exact: true,
          }),
        ).toBeVisible()
        await expect(approve).toBeDisabled()
        await expect(
          metadataRow.getByRole('button', { name: 'Disable', exact: true }),
        ).toBeEnabled()
        await expect(metadataId).toBeVisible()
        await expect(metadataRow).not.toContainText(newClient.client_id)
        await expect(receipt).toHaveValue(metadata.metadata_url)
        await expect(connectHelp).toHaveCount(0)
        await expect(reconnectHelp).toHaveCount(0)
        await expect(manualId).toBeVisible()
        await expect(
          manualRow.getByRole('button', { name: 'Enable', exact: true }),
        ).toBeEnabled()
        await main
          .getByRole('button', { name: 'Register client', exact: true })
          .click()
        await expect(
          dialog.getByRole('textbox', { name: 'Name', exact: true }),
        ).toBeEditable()
        await expect(
          dialog.getByRole('textbox', { name: 'Callback', exact: true }),
        ).toBeEditable()
        expect(updates).toEqual([])
        return
      }
      if (refreshStatus === 500) {
        const alert = main.getByRole('alert')
        await expect(alert).toContainText(
          'Cannot retrieve client metadata status',
        )
        await expect(receipt).toHaveValue(metadata.metadata_url)
        await expect(connectHelp).toHaveCount(0)
        await expect(reconnectHelp).toHaveCount(0)
        await expect(metadataRow).toBeVisible()
        await expect(metadataRow).not.toContainText(newClient.client_id)
        await expect(metadataId).toBeVisible()
        await expect(manualId).toBeVisible()
        await expect(approve).toHaveCount(0)
        await main
          .getByRole('button', { name: 'Register client', exact: true })
          .click()
        await expect(
          dialog.getByRole('textbox', { name: 'Name', exact: true }),
        ).toBeEditable()
        await dialog.getByRole('button', { name: 'Close', exact: true }).click()
        await expect(receipt).toHaveCount(0)
        await expect(metadataId).toBeVisible()

        const updated = page.waitForResponse(manualPath)
        const manualRefresh = page.waitForResponse(clientsPath)
        const failedAgain = page.waitForResponse(metadataPath)
        await manualRow
          .getByRole('button', { name: 'Enable', exact: true })
          .click()
        expect((await updated).status()).toBe(200)
        expect((await manualRefresh).status()).toBe(200)
        expect((await failedAgain).status()).toBe(500)
        await expect(
          manualRow.getByRole('button', { name: 'Disable', exact: true }),
        ).toBeEnabled()
        await expect(alert).toBeVisible()
        await expect(metadataRow).toBeVisible()
        await expect(metadataRow).not.toContainText(newClient.client_id)
        await expect(metadataId).toBeVisible()

        status = 200
        const retried = page.waitForResponse(metadataPath)
        await main
          .getByRole('button', {
            name: 'Retry loading metadata status',
            exact: true,
          })
          .click()
        expect((await retried).status()).toBe(200)
        await expect(alert).toHaveCount(0)
      }
      await expect(metadataId).toBeVisible()
      await expect(approve).toBeEnabled()
      await expect(metadataRow).not.toContainText(newClient.client_id)
      await expect(manualId).toBeVisible()
    } finally {
      clientsRefresh.resolve()
      metadataRefresh.resolve()
    }
  })
}

for (const state of [
  {
    enabled: false,
    language: 'en',
    register: 'Register client',
    name: 'Name',
    publicId: 'Public client ID',
    toggle: 'Enable',
    updated: 'Disable',
    guidance: 'Select Enable on the client before connecting.',
  },
  {
    enabled: true,
    language: 'it',
    register: 'Registra client',
    name: 'Nome',
    publicId: 'ID client pubblico',
    toggle: 'Disabilita',
    updated: 'Abilita',
    guidance:
      'Inserisci questo ID nell’applicazione, poi avvia la connessione.',
  },
]) {
  test(`P119-11 ${state.enabled ? 'Disable' : 'Enable'} clears stale registration guidance`, async ({
    page,
  }) => {
    await page.addInitScript(
      (value) => localStorage.setItem('c0-language', value),
      state.language,
    )
    await api(page, 'admin')
    const registration = {
      ...manual,
      enabled: state.enabled,
      revision: state.enabled ? 1 : manual.revision,
    }
    const updated = {
      ...registration,
      enabled: !registration.enabled,
      revision: registration.revision + 1,
    }
    // Re-registering a previously disabled manual client returns that client.
    let listed = registration.enabled ? [] : [registration]
    await page.route(clientsPath, (route) => {
      const request = route.request()
      if (request.method() === 'GET')
        return route.fulfill({ json: { clients: listed } })
      expect(request.method()).toBe('POST')
      expect(request.postDataJSON()).toEqual({
        client_name: registration.client_name,
        redirect_uris: registration.redirect_uris,
        allowed_scopes: registration.allowed_scopes,
      })
      listed = [registration]
      return route.fulfill({ status: 201, json: registration })
    })
    await page.route(metadataPath, (route) =>
      route.fulfill({ json: { enabled: false, revision: 1, clients: [] } }),
    )
    const updatePath = `${clientsPath}/${registration.client_id}`
    await page.route(updatePath, (route) => {
      const request = route.request()
      expect(request.method()).toBe('PUT')
      expect(request.headers()['x-c0-csrf']).toBe('fixture-csrf')
      expect(request.postDataJSON()).toEqual({
        enabled: updated.enabled,
        expected_revision: registration.revision,
      })
      listed = [updated]
      return route.fulfill({ json: updated })
    })

    await page.goto('/admin/advanced')
    const main = page.getByRole('main')
    const register = { name: state.register, exact: true }
    await main.getByRole('button', register).click()
    const dialog = page.getByRole('dialog')
    await dialog
      .getByRole('textbox', { name: state.name, exact: true })
      .fill(registration.client_name)
    await dialog
      .getByRole('textbox', { name: 'Callback', exact: true })
      .fill(registration.redirect_uris[0])
    const saved = page.waitForResponse(
      (response) =>
        new URL(response.url()).pathname === '/api/v1/oauth/clients' &&
        response.request().method() === 'POST',
    )
    await dialog.getByRole('button', register).click()
    expect((await saved).status()).toBe(201)
    await expect(dialog).not.toBeVisible()
    await expect(
      main.getByRole('textbox', { name: state.publicId, exact: true }),
    ).toHaveValue(registration.client_id)
    const staleGuidance = main.getByText(state.guidance, { exact: true })
    await expect(staleGuidance).toBeVisible()
    const row = main.getByRole('listitem').filter({
      has: page.getByRole('heading', {
        name: registration.client_name,
        exact: true,
      }),
    })
    const toggled = page.waitForResponse(updatePath)
    await row.getByRole('button', { name: state.toggle, exact: true }).click()
    expect((await toggled).status()).toBe(200)
    await expect(
      row.getByRole('button', { name: state.updated, exact: true }),
    ).toBeEnabled()
    await expect(staleGuidance).toHaveCount(0)
    await expect(
      row.getByText(registration.client_id, { exact: true }),
    ).toBeVisible()
  })
}
