import { expect, test, type Page } from '@playwright/test'
import { api } from './fixtures'
const identity = 'https://client.example.test/client.json'
const callback = 'https://client.example.test/callback'
const descriptor = {
  client_id: identity,
  client_name: 'Grok fixture',
  redirect_uris: [callback],
  scope_ceiling: ['c0:read', 'c0:write'],
}
const digest = 'a'.repeat(64)
const reviewId = 'b'.repeat(64)
const draftId = 'c'.repeat(64)
const client = {
  client_id: 'fixture-client',
  metadata_url: identity,
  client_name: descriptor.client_name,
  redirect_uris: [callback],
  allowed_scopes: ['c0:read'],
  enabled: true,
  revision: 5,
  metadata_digest: digest,
  review_required: false,
}
async function metadata(page: Page, existing = true) {
  await page.route('**/oauth/clients', (route) =>
    route.fulfill({ json: { clients: existing ? [client] : [] } }),
  )
  await page.route('**/oauth/cimd', (route) =>
    route.fulfill({
      json: { enabled: true, clients: existing ? [client] : [] },
    }),
  )
  await page.route('**/oauth/cimd/preview', (route) =>
    route.fulfill({ json: { descriptor, metadata_digest: digest } }),
  )
}
test('existing application loads its review automatically and unchanged approval preserves grants', async ({
  page,
}) => {
  await api(page, 'admin')
  await metadata(page)
  const writes: string[] = []
  page.on('request', (request) => {
    if (/oauth\/cimd\/clients/.test(request.url())) writes.push(request.url())
  })
  await page.goto('/admin/advanced')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const dialog = page.getByRole('dialog')
  await expect(
    dialog.getByText(descriptor.client_name, { exact: true }),
  ).toBeVisible()
  await dialog
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  await expect(dialog).toHaveCount(0)
  await expect(page.getByRole('status')).toContainText(
    'No application permissions changed',
  )
  expect(writes).toEqual([])
})
test('changed approval saves the reviewed digest and revision and explains reconnecting', async ({
  page,
}) => {
  await api(page, 'admin')
  await metadata(page)
  let writes = 0
  await page.route('**/oauth/cimd/clients/fixture-client', async (route) => {
    writes++
    expect(route.request().method()).toBe('PUT')
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(route.request().postDataJSON()).toEqual({
      metadata_digest: digest,
      allowed_scopes: ['c0:read', 'c0:write'],
      expected_revision: 5,
    })
    await route.fulfill({
      json: { ...client, revision: 6, allowed_scopes: ['c0:read', 'c0:write'] },
    })
  })
  await page.goto('/admin/advanced')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const dialog = page.getByRole('dialog')
  await expect(
    dialog.getByText(descriptor.client_name, { exact: true }),
  ).toBeVisible()
  await dialog.getByRole('checkbox', { name: 'Write', exact: true }).check()
  await dialog
    .getByRole('button', { name: 'Approve application', exact: true })
    .press('Enter')
  await expect(dialog).toHaveCount(0)
  await expect(page.getByRole('status')).toContainText(
    'Return to your assistant',
  )
  expect(writes).toBe(1)
})
async function connect(page: Page, role = 'admin') {
  await api(page, role)
  await metadata(page, false)
  await page.route('**/oauth/connect/preview', (route) =>
    route.fulfill({
      json: {
        descriptor,
        metadata_digest: digest,
        callback,
        review_id: reviewId,
      },
    }),
  )
  await page.route('**/oauth/connect/request', (route) =>
    route.fulfill({
      json: {
        metadata_url: identity,
        callback,
        scopes: ['c0:read', 'c0:write', 'c0:admin'],
        eligible_scopes:
          role === 'admin' ? ['c0:read', 'c0:write', 'c0:admin'] : ['c0:read'],
        approved: false,
        allowed_scopes: [],
        review_id: reviewId,
        csrf_token: 'fixture-csrf',
      },
    }),
  )
}
test('administrator can approve and continue without opening Details', async ({
  page,
}) => {
  await connect(page)
  const writes: string[] = []
  await page.route('**/oauth/connect/approve', async (route) => {
    writes.push('approve')
    expect(route.request().postDataJSON()).toEqual({
      metadata_digest: digest,
      review_id: reviewId,
      scopes: ['c0:read', 'c0:write'],
    })
    await route.fulfill({ json: client })
  })
  await page.route('**/oauth/connect/continue', async (route) => {
    writes.push('continue')
    expect(route.request().postDataJSON()).toEqual({
      scopes: ['c0:read', 'c0:write'],
    })
    await route.fulfill({ json: { next: '/oauth/consent' } })
  })
  await page.route('**/oauth/consent/request', (route) =>
    route.fulfill({
      json: {
        client_name: descriptor.client_name,
        client_id: identity,
        callback,
        scopes: ['c0:read', 'c0:write'],
        eligible_scopes: ['c0:read', 'c0:write'],
        csrf_token: 'fixture-csrf',
        draft_id: draftId,
      },
    }),
  )
  await page.goto('/oauth/connect')
  await expect(
    page.getByRole('heading', { name: descriptor.client_name }),
  ).toBeVisible()
  await expect(
    page.getByRole('checkbox', { name: 'Manage', exact: true }),
  ).toBeDisabled()
  await expect(
    page.getByRole('checkbox', { name: 'Write', exact: true }),
  ).toBeChecked()
  expect(writes).toEqual([])
  await page
    .getByRole('button', { name: 'Approve and continue', exact: true })
    .press('Enter')
  await expect(page).toHaveURL(/\/oauth\/consent$/)
  await expect(
    page.getByRole('button', { name: 'Authorize', exact: true }),
  ).toBeEnabled()
  expect(writes).toEqual(['approve', 'continue'])
})
test('ordinary user waits for approval and never fetches administrator metadata', async ({
  page,
}) => {
  await connect(page, 'reader')
  const adminRequests: string[] = []
  page.on('request', (req) => {
    if (/oauth\/(cimd|connect\/preview)/.test(req.url()))
      adminRequests.push(req.url())
  })
  await page.goto('/oauth/connect')
  await expect(
    page.getByText(
      'An administrator needs to approve additional app permissions.',
      {
        exact: false,
      },
    ),
  ).toBeVisible()
  await expect(
    page.getByRole('button', {
      name: 'Continue with selected permissions',
      exact: true,
    }),
  ).toBeDisabled()
  expect(adminRequests).toEqual([])
})
for (const theme of ['light', 'dark']) {
  for (const width of [390, 1280]) {
    test(`consent layout and keyboard in ${theme} at ${width}`, async ({
      page,
    }) => {
      await page.emulateMedia({ colorScheme: theme as 'light' | 'dark' })
      await page.setViewportSize({ width, height: 844 })
      await api(page, 'admin')
      await page.route('**/oauth/consent/request', (route) =>
        route.fulfill({
          json: {
            client_name: 'Grok fixture',
            callback,
            scopes: ['c0:read', 'c0:write', 'c0:admin'],
            eligible_scopes: ['c0:read', 'c0:write', 'c0:admin'],
            csrf_token: 'fixture-csrf',
            draft_id: draftId,
            background_supported: true,
            connection_idle_seconds: 2592000,
          },
        }),
      )
      await page.goto('/oauth/consent')
      const authorize = page.getByRole('button', {
        name: 'Continue to background sign-in',
        exact: true,
      })
      await expect(authorize).toBeEnabled()
      await expect(
        page.getByRole('checkbox', { name: 'Allow background access' }),
      ).toBeChecked()
      await expect(page.getByRole('search')).toHaveCount(0)
      await expect(page.locator('[data-c0-navigation]')).toHaveCount(0)
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true)
      const boxes = await page
        .getByRole('checkbox')
        .evaluateAll((inputs) =>
          inputs.map((input) => input.getBoundingClientRect().toJSON()),
        )
      expect(boxes).toHaveLength(4)
      for (let i = 1; i < boxes.length; i++)
        expect(boxes[i].top).toBeGreaterThan(boxes[i - 1].bottom)
      await page.getByRole('checkbox', { name: 'Manage', exact: true }).focus()
      await page.keyboard.press('Tab')
      await expect(
        page.getByRole('checkbox', {
          name: 'Allow background access',
          exact: true,
        }),
      ).toBeFocused()
      await page.keyboard.press('Tab')
      await expect(page.getByText(callback, { exact: true })).toBeVisible()
      await expect(authorize).toBeFocused()
    })
  }
}

for (const ready of [false, true]) {
  test(`personal consent sends the displayed draft when background access is ${ready ? 'ready' : 'requested'}`, async ({
    page,
  }) => {
    await api(page, 'admin')
    await page.route('**/oauth/consent/request', (route) =>
      route.fulfill({
        json: {
          client_name: descriptor.client_name,
          callback,
          scopes: ['c0:read'],
          eligible_scopes: ['c0:read'],
          draft_id: draftId,
          csrf_token: 'fixture-csrf',
          background_supported: true,
          background_ready: ready,
          connection_idle_seconds: 2592000,
        },
      }),
    )
    const path = ready ? '/oauth/consent' : '/oauth/consent/background'
    await page.route(`**${path}`, (route) =>
      route.request().method() === 'POST'
        ? route.fulfill({ status: 400, json: { detail: 'invalid_consent' } })
        : route.fallback(),
    )
    await page.goto('/oauth/consent')
    const posted = page.waitForRequest(
      (request) =>
        request.method() === 'POST' && new URL(request.url()).pathname === path,
    )
    await page
      .getByRole('button', {
        name: ready ? 'Authorize' : 'Continue to background sign-in',
        exact: true,
      })
      .click()
    expect((await posted).postDataJSON()).toEqual({
      draft_id: draftId,
      scopes: ['c0:read'],
      ...(ready ? { approve: true, persistent: true } : {}),
    })
  })
}

test('invalid callback metadata never enables approval or advances the connection', async ({
  page,
}) => {
  await connect(page)
  await page.route('**/oauth/connect/preview', (route) =>
    route.fulfill({ status: 409, json: { detail: 'oauth_client_conflict' } }),
  )
  const writes: string[] = []
  page.on('request', (request) => {
    if (/oauth\/connect\/(approve|continue)/.test(request.url()))
      writes.push(request.url())
  })
  await page.goto('/oauth/connect')
  await expect(page.getByRole('alert')).toBeVisible()
  await expect(
    page.getByRole('button', { name: 'Approve and continue', exact: true }),
  ).toBeDisabled()
  expect(writes).toEqual([])
})

test('failed application save shows an error and never continues OAuth', async ({
  page,
}) => {
  await connect(page)
  await page.route('**/oauth/connect/approve', (route) =>
    route.fulfill({ status: 409, json: { detail: 'private backend detail' } }),
  )
  let continued = false
  await page.route('**/oauth/connect/continue', (route) => {
    continued = true
    return route.fulfill({ json: {} })
  })
  await page.goto('/oauth/connect')
  await page
    .getByRole('button', { name: 'Approve and continue', exact: true })
    .click()
  await expect(page.getByRole('alert')).toContainText('This item changed')
  expect(continued).toBe(false)
  await expect(page.locator('body')).not.toContainText('private backend detail')
})

for (const theme of ['light', 'dark']) {
  test(`new Read client reaches consent without admin approval: ${theme}`, async ({
    page,
  }) => {
    await api(page, 'reader')
    await page.addInitScript(
      (value) => localStorage.setItem('c0-theme', value),
      theme,
    )
    await page.route('**/oauth/connect/request', (route) =>
      route.fulfill({ json: { next: '/oauth/consent' } }),
    )
    await page.route('**/oauth/consent/request', (route) =>
      route.fulfill({
        json: {
          client_name: 'New application',
          client_id: identity,
          callback,
          scopes: ['c0:read'],
          eligible_scopes: ['c0:read'],
          csrf_token: 'fixture-csrf',
          draft_id: draftId,
        },
      }),
    )
    await page.goto('/oauth/connect')
    await expect(page).toHaveURL(/\/oauth\/consent$/)
    await expect(
      page.getByText('Read content in all spaces you can access.'),
    ).toBeVisible()
    await expect(
      page.getByRole('checkbox', { name: 'Read', exact: true }),
    ).toBeChecked()
    await expect(
      page.getByRole('checkbox', { name: 'Write', exact: true }),
    ).toHaveCount(0)
    await expect(page.getByText(/waiting.*admin/i)).toHaveCount(0)
  })
}

for (const [language, message] of [
  [
    'en',
    'The application registry is full. Contact your administrator before retrying.',
  ],
  [
    'it',
    'Il registro delle applicazioni è pieno. Contatta il tuo amministratore prima di riprovare.',
  ],
])
  test(`onboarding explains the application registry limit in ${language}`, async ({
    page,
  }) => {
    await api(page, 'reader')
    await page.addInitScript(
      (value) => localStorage.setItem('c0-language', value),
      language,
    )
    const flow = 'a'.repeat(43)
    await page.route('**/oauth/connect/request?*', (route) => {
      expect(new URL(route.request().url()).searchParams.get('flow')).toBe(flow)
      return route.fulfill({
        status: 409,
        json: { detail: 'oauth_client_limit' },
      })
    })
    await page.goto(`/oauth/connect?flow=${flow}`)
    await expect(page.getByRole('alert')).toContainText(message)
    await expect(page).toHaveURL(
      (url) =>
        url.pathname === '/oauth/connect' &&
        url.searchParams.get('flow') === flow,
    )
  })

test('a Write-only request never selects an unrequested Read scope', async ({
  page,
}) => {
  await api(page, 'reader')
  await page.route('**/oauth/connect/request', (route) =>
    route.fulfill({
      json: {
        metadata_url: identity,
        callback,
        scopes: ['c0:write'],
        eligible_scopes: ['c0:write'],
        approved: true,
        allowed_scopes: ['c0:read'],
        csrf_token: 'fixture-csrf',
      },
    }),
  )
  await page.goto('/oauth/connect')
  await expect(
    page.getByRole('checkbox', { name: 'Read', exact: true }),
  ).toHaveCount(0)
  await expect(
    page.getByRole('checkbox', { name: 'Write', exact: true }),
  ).not.toBeChecked()
  await expect(
    page.getByRole('checkbox', { name: 'Write', exact: true }),
  ).toBeDisabled()
  await expect(
    page.getByRole('button', {
      name: 'Continue with selected permissions',
      exact: true,
    }),
  ).toBeDisabled()
})

test('overlapping consent pages keep their selected draft and recover a lost completion', async ({
  context,
}) => {
  const first = await context.newPage()
  const second = await context.newPage()
  const flows = ['a'.repeat(43), 'b'.repeat(43)]
  const completed = new Set<string>()
  for (const [index, tab] of [first, second].entries()) {
    await api(tab, 'reader')
    const flow = flows[index]!
    await tab.route('**/oauth/consent/request?*', (route) => {
      expect(new URL(route.request().url()).searchParams.get('flow')).toBe(flow)
      return route.fulfill({
        json: completed.has(flow)
          ? { decision: 'approved' }
          : {
              client_name: 'Client ' + index,
              callback,
              scopes: ['c0:read'],
              eligible_scopes: ['c0:read'],
              draft_id: String(index).repeat(64),
              csrf_token: 'reviewed-' + flow,
              background_supported: false,
            },
      })
    })
    await tab.route('**/oauth/consent?*', (route) => {
      if (route.request().method() === 'GET') return route.continue()
      expect(new URL(route.request().url()).searchParams.get('flow')).toBe(flow)
      expect(route.request().headers()['x-c0-csrf']).toBe('reviewed-' + flow)
      expect(route.request().postDataJSON().draft_id).toBe(
        String(index).repeat(64),
      )
      completed.add(flow)
      return route.abort('failed')
    })
    await tab.goto('/oauth/consent?flow=' + flow)
  }
  const authorized = first.waitForRequest(
    (request) =>
      request.method() === 'POST' &&
      new URL(request.url()).pathname === '/oauth/consent',
  )
  await first.getByRole('button', { name: 'Authorize', exact: true }).click()
  await authorized
  await first.reload()
  await expect(first.getByRole('status')).toContainText('Consent recorded')
  await expect(second.getByRole('heading', { name: 'Client 1' })).toBeVisible()
  await expect(
    second.getByRole('button', { name: 'Authorize', exact: true }),
  ).toBeEnabled()
  expect(completed.size).toBe(1)
})
