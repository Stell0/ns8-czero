import { expect, test, type Page, type Request } from '@playwright/test'
import { api, article, privateSpace, shared } from './fixtures'
const person = {
  id: 'person',
  username: '<img> Person',
  role: 'reader',
  blocked: false,
  is_owner: false,
  access_revision: 3,
}
const application = {
  id: '11111111-1111-4111-8111-111111111117',
  kind: 'request',
  client_name: '<script> Application',
  scopes: ['c0:read'],
  status: 'needs_approval',
}
const requestPath = `/api/v1/access/requests/${application.id}`
const descriptor = {
  client_name: '<img> Reviewed application',
  client_id: 'https://client.example.test/client.json',
  redirect_uris: ['https://client.example.test/callback'],
  token_endpoint_auth_method: 'none',
  grant_types: ['authorization_code', 'refresh_token'],
  response_types: ['code'],
  scope_ceiling: ['c0:read'],
}
const digest = 'a'.repeat(64)
const reviewRequest = {
  callback: 'http://localhost:53123/callback',
  scopes: ['c0:read'],
}
const existingApproval = {
  client_id: '11111111-1111-4111-8111-111111111115',
  enabled: true,
  revision: 2,
  allowed_scopes: ['c0:read'],
  client_name: descriptor.client_name,
  metadata_url: descriptor.client_id,
  approved_descriptor: descriptor,
  metadata_digest: digest,
  review_required: false,
  verified_at: '2026-01-01T12:00:00Z',
  fresh_until: '2026-01-01T12:00:00Z',
}
const approvalRequest = {
  ...reviewRequest,
  callback: descriptor.redirect_uris[0],
}
const reconnectWarning = /\b(?:reconnect\w*|connect\b[^.!?]*\bagain)\b/i
async function access(
  page: Page,
  account: typeof person & { display_name?: string } = person,
  scopes = application.scopes,
) {
  await api(page, 'admin')
  await page.route('**/access/workspace?**', (route) =>
    route.fulfill({ json: { accounts: [account], has_more: false } }),
  )
  await page.route(
    `**/access/accounts/${account.id}/applications?**`,
    (route) =>
      route.fulfill({
        json: { applications: [{ ...application, scopes }], has_more: false },
      }),
  )
}

test('long client names and details stay within the phone layout', async ({
  page,
}) => {
  await api(page, 'admin')
  const name = 'client' + 'abcdef0123456789'.repeat(10)
  await page.route('**/oauth/clients', (route) =>
    route.fulfill({
      json: {
        clients: [
          {
            client_id: 'fixture-client',
            client_name: name,
            allowed_scopes: ['c0:read'],
            redirect_uris: ['https://client.example.test/callback'],
            enabled: true,
            revision: 1,
          },
        ],
      },
    }),
  )
  await page.route('**/oauth/cimd', (route) =>
    route.fulfill({ json: { clients: [], enabled: false } }),
  )
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/admin/advanced')
  await expect(page.getByRole('heading', { name, exact: true })).toBeVisible()
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true)
  await expect(
    page.getByText('https://client.example.test/callback'),
  ).toBeVisible()
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true)
})

test('manual registration returns the public ID and exact callback', async ({
  page,
}) => {
  await api(page, 'admin')
  await page.route('**/oauth/cimd', (route) =>
    route.fulfill({ json: { clients: [], enabled: false } }),
  )
  const client = {
    client_id: '11111111-1111-4111-8111-111111111115',
    client_name: 'Support console',
    redirect_uris: ['https://client.example.test/callback'],
    allowed_scopes: ['c0:read'],
    enabled: true,
    revision: 1,
  }
  let saved = false
  await page.route('**/oauth/clients', async (route) => {
    if (route.request().method() === 'POST') {
      expect(route.request().postDataJSON()).toEqual({
        client_name: client.client_name,
        redirect_uris: client.redirect_uris,
        allowed_scopes: client.allowed_scopes,
      })
      saved = true
      return route.fulfill({ status: 201, json: client })
    }
    return route.fulfill({ json: { clients: saved ? [client] : [] } })
  })
  await page.goto('/admin/advanced')
  await page
    .getByRole('button', { name: 'Register client', exact: true })
    .click()
  const dialog = page.getByRole('dialog')
  await dialog
    .getByRole('textbox', { name: 'Name', exact: true })
    .fill(client.client_name)
  await dialog
    .getByRole('textbox', { name: 'Callback', exact: true })
    .fill(client.redirect_uris[0])
  await dialog
    .getByRole('button', { name: 'Register client', exact: true })
    .click()
  await expect(
    page.getByRole('textbox', { name: 'Public client ID' }),
  ).toHaveValue(client.client_id)
  await expect(
    page.getByText(client.redirect_uris[0], { exact: true }),
  ).toBeVisible()
})

test('Reader and Editor never request administrator lists or expose controls', async ({
  page,
}) => {
  for (const role of ['reader', 'editor']) {
    await page.unrouteAll()
    await api(page, role)
    const reads: string[] = []
    const observe = (request: import('@playwright/test').Request) => {
      if (
        /\/api\/v1\/(access|oauth\/clients|oauth\/cimd|jobs|schedules)/.test(
          request.url(),
        )
      )
        reads.push(request.url())
    }
    page.on('request', observe)
    for (const path of [
      '/admin',
      '/admin/advanced',
      '/admin/work',
      '/admin/spaces',
    ]) {
      await page.goto(path)
      await expect(
        page.getByText('This page is available to C0 administrators.'),
      ).toBeVisible()
      await expect(
        page.getByRole('button', { name: /Approve|Create|Save access/ }),
      ).toHaveCount(0)
    }
    expect(reads).toEqual([])
    page.off('request', observe)
  }
})

test('a denied Wiki request during revalidation clears the article and confirms revocation', async ({
  page,
}) => {
  await api(page)
  let revoked = false
  let denyClaims!: () => void
  const claimsPending = new Promise<void>((resolve) => {
    denyClaims = resolve
  })
  let finishVerification!: () => void
  const verificationPending = new Promise<void>((resolve) => {
    finishVerification = resolve
  })
  await page.route('**/api/v1/spaces?**', (route) => {
    const available = [
      { id: shared, name: 'Shared', shared: true, role: 'reader' },
    ]
    if (!revoked)
      available.push({
        id: privateSpace,
        name: 'Protected',
        shared: false,
        role: 'reader',
      })
    return route.fulfill({ json: { spaces: available } })
  })
  await page.route(`**/api/v1/spaces/${privateSpace}`, async (route) => {
    await verificationPending
    await route.fulfill({ status: 403 })
  })
  await page.route('**/api/v1/claims?**', async (route) => {
    await claimsPending
    await route.fulfill({ status: 403, json: { detail: 'permission_denied' } })
  })

  const claimsRequest = page.waitForRequest('**/api/v1/claims?**')
  const path = `/wiki/${article}?space_id=${privateSpace}`
  await page.goto(path)
  await expect(page.locator('article')).toContainText('Retained knowledge.')
  await claimsRequest
  const verifyRequest = page.waitForRequest(`**/api/v1/spaces/${privateSpace}`)
  await page.evaluate(() =>
    document.dispatchEvent(new Event('visibilitychange')),
  )
  await verifyRequest
  revoked = true
  denyClaims()

  try {
    await expect(page.locator('article')).toHaveCount(0)
    await expect(page.getByRole('alert')).toHaveText(
      'You do not have access to this space. Ask a C0 administrator for access.',
    )
    await expect(page).toHaveURL((url) => url.pathname + url.search === path)
  } finally {
    finishVerification()
  }
})

test('a denied request permits reload or navigation to another page in the same space', async ({
  page,
}) => {
  await api(page)
  let requests = 0
  await page.route(`**/api/v1/wiki/pages/${article}?**`, (route) => {
    requests++
    return route.fulfill({ status: 403, json: { detail: 'permission_denied' } })
  })
  await page.goto(`/wiki/${article}?space_id=${privateSpace}`)
  await expect(
    page.getByRole('button', { name: 'Reload', exact: true }),
  ).toBeVisible()
  await expect(page.locator('article')).toHaveCount(0)
  await page
    .getByRole('navigation')
    .getByRole('link', { name: 'Wiki', exact: true })
    .click()
  await expect(page).toHaveURL(
    (url) =>
      url.pathname === '/wiki' &&
      url.searchParams.get('space_id') === privateSpace,
  )
  const main = page.getByRole('main')
  await main.getByText('manual', { exact: true }).click()
  await expect(main.getByRole('link', { name: 'Fixture manual' })).toBeVisible()
  expect(requests).toBe(1)
})

test('role changes preserve expected revision and CSRF, suppress duplicate writes and show a safe conflict', async ({
  page,
}) => {
  await access(page)
  let finish!: () => void
  const held = new Promise<void>((resolve) => {
    finish = resolve
  })
  let writes = 0
  await page.route('**/access/accounts/person', async (route) => {
    writes++
    expect(route.request().postDataJSON()).toEqual({
      role: 'editor',
      expected_revision: 3,
    })
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    await held
    await route.fulfill({
      status: 409,
      json: { detail: 'private conflict details' },
    })
  })
  await page.goto('/admin')
  await expect(
    page.getByRole('gridcell', { name: person.username, exact: true }),
  ).toBeVisible()
  await expect(page.locator('main img,main script')).toHaveCount(0)
  await page
    .getByRole('button', { name: 'Change permissions', exact: true })
    .click()
  const modal = page.getByRole('dialog')
  await modal.getByRole('button', { name: 'Permission' }).click()
  await page
    .getByRole('option', { name: 'Read and write', exact: true })
    .click()
  const save = modal.getByRole('button', { name: 'Save', exact: true })
  await save.press('Enter')
  await expect(save).toBeDisabled()
  finish()
  await expect(
    modal.getByText(
      'This item changed. Reload its current state before trying again.',
    ),
  ).toBeVisible()
  expect(writes).toBe(1)
  expect(await page.locator('body').innerText()).not.toContain(
    'private conflict details',
  )
})

test('P119-09 unchanged approval respects the metadata ceiling and preserves connections', async ({
  page,
}) => {
  await access(page)
  await page.route(`**${requestPath}/preview`, (route) =>
    route.fulfill({
      json: {
        descriptor,
        request: approvalRequest,
        metadata_digest: digest,
        client: existingApproval,
      },
    }),
  )
  const writes: string[] = []
  page.on('request', (req) => {
    if (req.method() !== 'GET') writes.push(req.url())
  })
  await page.goto('/admin')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const modal = page.getByRole('dialog')
  await expect(
    modal.getByRole('checkbox', { name: 'Read', exact: true }),
  ).toBeChecked()
  for (const name of ['Write', 'Manage']) {
    await expect(
      modal.getByRole('checkbox', { name, exact: true }),
    ).not.toBeChecked()
    await expect(
      modal.getByRole('checkbox', { name, exact: true }),
    ).toBeDisabled()
  }
  await expect(modal.getByText(reconnectWarning)).toHaveCount(0)
  await modal
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  await expect(
    page.getByText(
      'No application permissions changed. Existing connections remain active.',
    ),
  ).toBeVisible()
  expect(writes.length).toBe(1)
  expect(writes[0]).toContain('/preview')
})

test('P119-09 new application approval remains open until the save completes', async ({
  page,
}) => {
  await access(page)
  await page.route(`**${requestPath}/preview`, (route) =>
    route.fulfill({
      json: {
        descriptor,
        request: approvalRequest,
        metadata_digest: digest,
        client: null,
      },
    }),
  )
  let finish!: () => void
  const held = new Promise<void>((resolve) => {
    finish = resolve
  })
  let started = false
  await page.route(`**${requestPath}/approve`, async (route) => {
    started = true
    expect(route.request().postDataJSON()).toEqual({
      metadata_digest: digest,
      allowed_scopes: ['c0:read'],
      client_id: null,
      expected_revision: null,
    })
    await held
    await route.fulfill({ json: { ...existingApproval, revision: 1 } })
  })
  await page.goto('/admin')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const modal = page.getByRole('dialog')
  const save = modal.getByRole('button', {
    name: 'Approve application',
    exact: true,
  })
  await expect(save).toBeEnabled()
  await expect(modal.getByText(reconnectWarning)).toHaveCount(0)
  await save.click()
  await expect.poll(() => started).toBe(true)
  await expect(modal).toHaveCount(1)
  await expect(save).toBeVisible()
  await expect(save).toBeDisabled()
  finish()
  await expect(modal).toHaveCount(0)
})

for (const theme of ['light', 'dark']) {
  for (const width of [390, 1280]) {
    test(`native approval shows the requested callback and bounds permissions: ${theme} ${width}`, async ({
      page,
    }) => {
      await access(page)
      await page.setViewportSize({ width, height: 900 })
      await page.addInitScript(
        (theme) => localStorage.setItem('c0-theme', theme),
        theme,
      )
      await page.route(`**${requestPath}/preview`, (route) =>
        route.fulfill({
          json: {
            descriptor: {
              ...descriptor,
              redirect_uris: ['http://localhost/callback'],
              scope_ceiling: null,
            },
            request: reviewRequest,
            metadata_digest: digest,
            client: null,
          },
        }),
      )
      let approved = false
      await page.route(`**${requestPath}/approve`, async (route) => {
        expect(route.request().postDataJSON()).toEqual({
          metadata_digest: digest,
          allowed_scopes: ['c0:read'],
          client_id: null,
          expected_revision: null,
        })
        approved = true
        await route.fulfill({ json: {} })
      })
      await page.goto('/admin')
      await page
        .getByRole('button', { name: 'Approve application', exact: true })
        .click()
      const modal = page.getByRole('dialog')
      await expect(
        modal.getByText('Callback: ' + reviewRequest.callback, { exact: true }),
      ).toBeVisible()
      await expect(
        modal.getByRole('checkbox', { name: 'Read', exact: true }),
      ).toBeChecked()
      for (const name of ['Write', 'Manage']) {
        await expect(
          modal.getByRole('checkbox', { name, exact: true }),
        ).not.toBeChecked()
        await expect(
          modal.getByRole('checkbox', { name, exact: true }),
        ).toBeDisabled()
      }
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true)
      await expect(page.locator('html')).toHaveClass(
        theme === 'dark' ? /dark/ : /^(?!.*dark)/,
      )
      await page.screenshot({
        path: test.info().outputPath('approval.png'),
        animations: 'disabled',
      })
      const read = modal.getByRole('checkbox', { name: 'Read', exact: true })
      await page.keyboard.press('Tab')
      for (let step = 0; step < 4; step++) {
        if (
          await read.evaluate((element) => element === document.activeElement)
        )
          break
        await page.keyboard.press('Tab')
      }
      await expect(read).toBeFocused()
      await page.keyboard.press('Tab')
      await expect(
        modal.getByRole('button', { name: 'Approve application', exact: true }),
      ).toBeFocused()
      await page.keyboard.press('Tab')
      await expect(
        modal.getByRole('button', { name: 'Cancel', exact: true }),
      ).toBeFocused()
      await page.keyboard.press('Shift+Tab')
      await page.keyboard.press('Enter')
      await expect.poll(() => approved).toBe(true)
      await expect(modal).not.toBeVisible()
    })
  }
}

test('P119-05 approval locks earlier permissions for a narrower request', async ({
  page,
}) => {
  await access(page)
  await page.route(`**${requestPath}/preview`, (route) =>
    route.fulfill({
      json: {
        descriptor: { ...descriptor, scope_ceiling: null },
        request: approvalRequest,
        metadata_digest: digest,
        client: {
          ...existingApproval,
          approved_descriptor: { ...descriptor, scope_ceiling: null },
          allowed_scopes: ['c0:read', 'c0:write'],
        },
      },
    }),
  )
  await page.goto('/admin')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const modal = page.getByRole('dialog')
  for (const name of ['Read', 'Write']) {
    await expect(
      modal.getByRole('checkbox', { name, exact: true }),
    ).toBeChecked()
    await expect(
      modal.getByRole('checkbox', { name, exact: true }),
    ).toBeDisabled()
  }
  await expect(
    modal.getByRole('checkbox', { name: 'Manage', exact: true }),
  ).not.toBeChecked()
  await expect(
    modal.getByRole('checkbox', { name: 'Manage', exact: true }),
  ).toBeDisabled()
})

for (const state of [
  'empty selection',
  'no compatible requested permission',
  'changed ceiling',
  'disabled client',
] as const) {
  test(`P119-05 request approval blocks ${state}`, async ({ page }) => {
    const scopes =
      state === 'no compatible requested permission'
        ? ['c0:write']
        : ['c0:read']
    await access(page, person, scopes)
    await page.route(`**${requestPath}/preview`, (route) =>
      route.fulfill({
        json: {
          descriptor,
          request: { ...approvalRequest, scopes },
          metadata_digest: digest,
          client:
            state === 'changed ceiling'
              ? {
                  ...existingApproval,
                  allowed_scopes: ['c0:read', 'c0:write'],
                  approved_descriptor: {
                    ...descriptor,
                    scope_ceiling: ['c0:read', 'c0:write'],
                  },
                  metadata_digest: 'b'.repeat(64),
                  review_required: true,
                }
              : state === 'disabled client'
                ? { ...existingApproval, enabled: false }
                : null,
        },
      }),
    )
    const approvals: string[] = []
    page.on('request', (request) => {
      if (
        request.method() === 'POST' &&
        request.url().endsWith(`${requestPath}/approve`)
      )
        approvals.push(request.url())
    })
    await page.goto('/admin')
    await page
      .getByRole('button', { name: 'Approve application', exact: true })
      .click()
    const modal = page.getByRole('dialog')
    const save = modal.getByRole('button', {
      name: 'Approve application',
      exact: true,
    })
    const read = modal.getByRole('checkbox', { name: 'Read', exact: true })
    if (state === 'empty selection') {
      await expect(read).toBeChecked()
      await expect(save).toBeEnabled()
      await read.press('Space')
      await expect(read).not.toBeChecked()
    }
    await expect(save).toBeDisabled()
    if (state === 'changed ceiling' || state === 'disabled client') {
      await expect(modal.getByText(/\bTechnical clients\b/i)).toBeVisible()
    }
    await page.keyboard.press('Escape')
    await expect(modal).not.toBeVisible()
    expect(approvals).toEqual([])
  })
}

test('P119-05 compatible review-required approval can be submitted', async ({
  page,
}) => {
  await access(page)
  await page.route(`**${requestPath}/preview`, (route) =>
    route.fulfill({
      json: {
        descriptor,
        request: approvalRequest,
        metadata_digest: digest,
        client: { ...existingApproval, review_required: true },
      },
    }),
  )
  const approvalPath = `**${requestPath}/approve`
  await page.route(approvalPath, (route) =>
    route.fulfill({ json: { ...existingApproval, revision: 3 } }),
  )
  await page.goto('/admin')
  await page
    .getByRole('button', { name: 'Approve application', exact: true })
    .click()
  const modal = page.getByRole('dialog')
  await expect(
    modal.getByRole('checkbox', { name: 'Read', exact: true }),
  ).toBeChecked()
  const save = modal.getByRole('button', {
    name: 'Approve application',
    exact: true,
  })
  await expect(save).toBeEnabled()
  const approved = page.waitForResponse(approvalPath)
  await save.click()
  const reply = await approved
  expect(reply.status()).toBe(200)
  expect(reply.request().method()).toBe('POST')
  expect(reply.request().postDataJSON()).toEqual({
    metadata_digest: digest,
    allowed_scopes: ['c0:read'],
    client_id: existingApproval.client_id,
    expected_revision: existingApproval.revision,
  })
  await expect(modal).not.toBeVisible()
})

const previewAccount = {
  ...person,
  id: '11111111-1111-4111-8111-111111111118',
  display_name: 'Fixture requester',
  last_seen: '2026-01-01T12:00:00Z',
  permissions: { read: true, write: false, manage: false },
}
const pendingRequest = {
  ...application,
  client_name: null,
  account_id: previewAccount.id,
  metadata_url: descriptor.client_id,
  expires_at: '2028-01-01T12:00:00Z',
  self_service_allowed: true,
  approved: false,
  allowed_scopes: [],
  permissions: { read: false, write: false, manage: false },
  callback: reviewRequest.callback,
}

test('refresh-regression P119-05/09 a no-op approval stops claiming a disconnected app is active', async ({
  page,
}) => {
  await api(page, 'admin')
  const pending = {
    ...pendingRequest,
    callback: approvalRequest.callback,
    client_name: existingApproval.client_name,
    scopes: ['c0:read', 'c0:write'],
    status: 'needs_permissions',
    approved: true,
    self_service_allowed: false,
    allowed_scopes: existingApproval.allowed_scopes,
  }
  const connected = {
    id: '11111111-1111-4111-8111-111111111119',
    account_id: previewAccount.id,
    kind: 'connection',
    client_id: existingApproval.client_id,
    client_name: existingApproval.client_name,
    scopes: existingApproval.allowed_scopes,
    status: 'connected',
    permissions: previewAccount.permissions,
    persistent: false,
    expires_at: '2028-01-01T12:00:00Z',
    idle_until: null,
    last_used_at: '2026-01-01T12:00:00Z',
  }
  const applicationsPath = `**/api/v1/access/accounts/${previewAccount.id}/applications?*`
  const disconnectPath = `/api/v1/access/connections/${connected.id}`
  const releaseList = Promise.withResolvers<void>()
  let disconnected = false
  await page.route('**/api/v1/access/workspace?*', (route) =>
    route.fulfill({
      json: {
        accounts: [previewAccount],
        has_more: false,
        offset: 0,
        pending_count: 1,
        connections_available: true,
        discovery_enabled: true,
      },
    }),
  )
  await page.route(applicationsPath, async (route) => {
    expect(route.request().method()).toBe('GET')
    if (disconnected) await releaseList.promise
    await route.fulfill({
      json: {
        applications: disconnected ? [pending] : [pending, connected],
        has_more: false,
        offset: 0,
      },
    })
  })
  await page.route(`**${requestPath}/preview`, (route) => {
    expect(route.request().method()).toBe('POST')
    return route.fulfill({
      json: {
        descriptor,
        request: { ...pending, account: previewAccount },
        metadata_digest: digest,
        client: existingApproval,
      },
    })
  })
  await page.route(`**${disconnectPath}`, (route) => {
    expect(route.request().method()).toBe('DELETE')
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    disconnected = true
    return route.fulfill({ status: 204 })
  })
  const writes: string[] = []
  page.on('request', (request) => {
    const path = new URL(request.url()).pathname
    if (path.startsWith('/api/v1/access/') && request.method() !== 'GET')
      writes.push(path)
  })

  const approve = { name: 'Approve application', exact: true }
  const disconnect = { name: 'Disconnect', exact: true }
  const dialog = page.getByRole('dialog')
  const requestRow = page.getByRole('row').filter({
    hasText: 'Additional approval required',
  })
  const connectionRow = page.getByRole('row').filter({
    has: page.getByRole('button', disconnect),
  })
  await page.goto('/admin')
  await expect(
    connectionRow.getByText('Connected', { exact: true }),
  ).toBeVisible()
  const previewed = page.waitForResponse(`**${requestPath}/preview`)
  await requestRow.getByRole('button', approve).click()
  expect((await previewed).status()).toBe(200)
  await dialog.getByRole('button', approve).click()
  await expect(dialog).toHaveCount(0)
  const notices = page.getByRole('status')
  await expect(
    notices.filter({ hasText: 'No application permissions changed.' }),
  ).toBeVisible()
  expect(writes).toEqual([`${requestPath}/preview`])

  try {
    await connectionRow.getByRole('button', disconnect).click()
    const deleted = page.waitForResponse(`**${disconnectPath}`)
    const listStarted = page.waitForRequest(applicationsPath)
    await dialog.getByRole('button', disconnect).click()
    expect((await deleted).status()).toBe(204)
    await listStarted
    await expect(dialog).toHaveCount(0)
    await expect(connectionRow).toBeVisible()

    const listed = page.waitForResponse(applicationsPath)
    releaseList.resolve()
    const response = await listed
    expect(response.status()).toBe(200)
    expect((await response.json()).applications).toEqual([pending])
    await expect(connectionRow).toHaveCount(0)
    await expect(requestRow.getByRole('button', approve)).toBeEnabled()
    expect(writes).toEqual([`${requestPath}/preview`, disconnectPath])
    await expect(
      notices.filter({ hasText: /existing connections remain active/i }),
    ).toHaveCount(0)
  } finally {
    releaseList.resolve()
  }
})

test('P119-05 request approval blocks an incompatible callback', async ({
  page,
}) => {
  await access(page, previewAccount)
  const previewPath = `**${requestPath}/preview`
  await page.route(previewPath, (route) =>
    route.fulfill({
      json: {
        request: { ...pendingRequest, account: previewAccount },
        descriptor: {
          ...descriptor,
          redirect_uris: ['http://localhost/changed-callback'],
        },
        metadata_digest: digest,
        client: null,
      },
    }),
  )
  const approvals: string[] = []
  page.on('request', (request) => {
    if (new URL(request.url()).pathname === `${requestPath}/approve`)
      approvals.push(request.method())
  })
  await page.goto('/admin')
  const preview = page.waitForResponse(previewPath)
  const approve = { name: 'Approve application', exact: true }
  await page.getByRole('button', approve).click()
  const reply = await preview
  expect(reply.request().method()).toBe('POST')
  expect(reply.status()).toBe(200)
  const modal = page.getByRole('dialog')
  await expect(
    modal.getByText(`Callback: ${pendingRequest.callback}`, { exact: true }),
  ).toBeVisible()
  await expect(
    modal.getByRole('checkbox', { name: 'Read', exact: true }),
  ).toBeChecked()
  await expect(modal.getByRole('button', approve)).toBeDisabled()
  await page.keyboard.press('Escape')
  await expect(modal).not.toBeVisible()
  expect(approvals).toEqual([])
})

for (const replaceBy of ['Next', 'Reload'] as const) {
  test(`P119-05 delayed approval preview stays closed after ${replaceBy}`, async ({
    page,
  }) => {
    await api(page, 'admin')
    const replacementAccount = {
      ...previewAccount,
      id: '11111111-1111-4111-8111-111111111119',
      username: 'replacement-user',
      display_name: 'Replacement requester',
    }
    const replacementDescriptor = {
      ...descriptor,
      client_id: 'https://replacement.example.test/client.json',
      client_name: 'Replacement application',
      redirect_uris: ['http://localhost/replacement'],
    }
    const replacementRequest = {
      ...pendingRequest,
      id: '11111111-1111-4111-8111-111111111120',
      account_id: replacementAccount.id,
      metadata_url: replacementDescriptor.client_id,
      callback: 'http://localhost:53123/replacement',
    }
    let replaced = false
    await page.route('**/api/v1/access/workspace?*', (route) => {
      const request = route.request()
      const offset = replaced && replaceBy === 'Next' ? 25 : 0
      expect(request.method()).toBe('GET')
      expect(new URL(request.url()).searchParams.get('offset')).toBe(
        `${offset}`,
      )
      return route.fulfill({
        json: {
          accounts: [replaced ? replacementAccount : previewAccount],
          has_more: !replaced && replaceBy === 'Next',
          offset,
          pending_count: 1,
          connections_available: true,
          discovery_enabled: true,
        },
      })
    })
    for (const [account, request] of [
      [previewAccount, pendingRequest],
      [replacementAccount, replacementRequest],
    ] as const) {
      await page.route(
        `**/access/accounts/${account.id}/applications?*`,
        (route) =>
          route.fulfill({
            json: { applications: [request], has_more: false, offset: 0 },
          }),
      )
    }
    const newPath = `**/access/requests/${replacementRequest.id}/preview`
    let release!: () => void
    const held = new Promise<void>((resolve) => {
      release = resolve
    })
    const oldPath = `**${requestPath}/preview`
    for (const { path, json } of [
      {
        path: oldPath,
        json: {
          request: { ...pendingRequest, account: previewAccount },
          descriptor: {
            ...descriptor,
            redirect_uris: ['http://localhost/callback'],
          },
          metadata_digest: digest,
          client: null,
        },
      },
      {
        path: newPath,
        json: {
          request: { ...replacementRequest, account: replacementAccount },
          descriptor: replacementDescriptor,
          metadata_digest: 'b'.repeat(64),
          client: null,
        },
      },
    ]) {
      await page.route(path, async (route) => {
        if (path === oldPath) await held
        await route.fulfill({ json })
      })
    }

    await page.goto('/admin')
    const approve = { name: 'Approve application', exact: true }
    const modal = page.getByRole('dialog', { includeHidden: true })
    try {
      const started = page.waitForRequest(oldPath)
      await page.getByRole('button', approve).click()
      expect((await started).method()).toBe('POST')
      await expect(modal).toHaveCount(0)
      const directory = page.waitForResponse('**/api/v1/access/workspace?*')
      replaced = true
      await page.getByRole('button', { name: replaceBy, exact: true }).click()
      expect((await directory).status()).toBe(200)
      const row = page.getByRole('row', { includeHidden: true }).filter({
        hasText: replacementRequest.metadata_url,
      })
      await expect(row).toBeVisible()
      await expect(
        page.getByText(pendingRequest.metadata_url, { exact: true }),
      ).toHaveCount(0)

      const delayed = page.waitForResponse(oldPath)
      release()
      const reply = await delayed
      expect(reply.status()).toBe(200)
      expect(await reply.finished()).toBeNull()
      const fresh = row.getByRole('button', { ...approve, includeHidden: true })
      await expect(fresh).toBeEnabled()
      await expect(modal).toHaveCount(0)

      const current = page.waitForResponse(newPath)
      await fresh.click()
      const currentReply = await current
      expect(currentReply.request().method()).toBe('POST')
      expect(currentReply.status()).toBe(200)
      await expect(
        modal.getByText(replacementDescriptor.client_name, { exact: true }),
      ).toBeVisible()
      await expect(modal.getByRole('button', approve)).toBeEnabled()
    } finally {
      release()
    }
  })
}

test('setup-regression directory reload invalidates an already open approval', async ({
  page,
}) => {
  await api(page, 'admin')
  const original = { ...pendingRequest, callback: approvalRequest.callback }
  const replacementDescriptor = {
    ...descriptor,
    client_id: 'https://replacement.example.test/client.json',
    client_name: 'Replacement application',
    redirect_uris: ['https://replacement.example.test/callback'],
  }
  const replacement = {
    ...original,
    id: '11111111-1111-4111-8111-111111111120',
    metadata_url: replacementDescriptor.client_id,
    callback: replacementDescriptor.redirect_uris[0],
  }
  const replacementDigest = 'b'.repeat(64)
  const consentPending = {
    status: 'waiting_for_consent',
    approved: true,
    self_service_allowed: false,
    allowed_scopes: existingApproval.allowed_scopes,
  }
  const directoryPath = '**/api/v1/access/workspace?*'
  const applicationsPath = `**/api/v1/access/accounts/${previewAccount.id}/applications?*`
  let current = original
  let approved = false
  await page.route(directoryPath, (route) => {
    expect(route.request().method()).toBe('GET')
    return route.fulfill({
      json: {
        accounts: [previewAccount],
        has_more: false,
        offset: 0,
        pending_count: 1,
        connections_available: true,
        discovery_enabled: true,
      },
    })
  })
  await page.route(applicationsPath, (route) => {
    expect(route.request().method()).toBe('GET')
    return route.fulfill({
      json: {
        applications: [
          approved
            ? {
                ...current,
                ...consentPending,
                client_name: replacementDescriptor.client_name,
              }
            : current,
        ],
        has_more: false,
        offset: 0,
      },
    })
  })
  const oldPreview = `**${requestPath}/preview`
  const replacementPath = `**/api/v1/access/requests/${replacement.id}`
  await page.route(oldPreview, (route) => {
    expect(route.request().method()).toBe('POST')
    if (current.id !== original.id)
      return route.fulfill({
        status: 410,
        json: { detail: 'connection_request_unavailable' },
      })
    return route.fulfill({
      json: {
        request: {
          ...original,
          ...consentPending,
          account: previewAccount,
          client_name: descriptor.client_name,
        },
        descriptor,
        metadata_digest: digest,
        client: existingApproval,
      },
    })
  })
  await page.route(`${replacementPath}/preview`, (route) => {
    expect(route.request().method()).toBe('POST')
    return route.fulfill({
      json: {
        request: { ...replacement, account: previewAccount },
        descriptor: replacementDescriptor,
        metadata_digest: replacementDigest,
        client: null,
      },
    })
  })
  await page.route(`${replacementPath}/approve`, (route) => {
    expect(route.request().method()).toBe('POST')
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(route.request().postDataJSON()).toEqual({
      client_id: null,
      expected_revision: null,
      metadata_digest: replacementDigest,
      allowed_scopes: ['c0:read'],
    })
    approved = true
    return route.fulfill({
      json: {
        ...existingApproval,
        client_id: '11111111-1111-4111-8111-111111111121',
        client_name: replacementDescriptor.client_name,
        metadata_url: replacement.metadata_url,
        approved_descriptor: replacementDescriptor,
        metadata_digest: replacementDigest,
        revision: 1,
      },
    })
  })
  const approvals: string[] = []
  page.on('request', (request) => {
    const path = new URL(request.url()).pathname
    if (
      path.startsWith('/api/v1/access/requests/') &&
      path.endsWith('/approve')
    )
      approvals.push(path)
  })

  await page.goto('/admin')
  const approve = { name: 'Approve application', exact: true }
  const dialog = page.getByRole('dialog')
  const confirm = dialog.getByRole('button', approve)
  const previewed = page.waitForResponse(oldPreview)
  await page.getByRole('button', approve).click()
  expect((await previewed).status()).toBe(200)
  await expect(
    dialog.getByText(descriptor.client_name, { exact: true }),
  ).toBeVisible()
  await expect(confirm).toBeEnabled()
  const staleConfirm = await confirm.elementHandle()

  current = replacement
  const directory = page.waitForResponse(directoryPath)
  const applications = page.waitForResponse(applicationsPath)
  // Dispatch the real reload action while the modal keeps the background inert.
  await page
    .getByRole('button', { name: 'Reload', exact: true, includeHidden: true })
    .dispatchEvent('click')
  expect((await directory).status()).toBe(200)
  const refreshed = await applications
  expect(refreshed.status()).toBe(200)
  expect((await refreshed.json()).applications).toEqual([replacement])
  const replacementRow = page.getByRole('row', { includeHidden: true }).filter({
    hasText: replacement.metadata_url,
  })
  await expect(replacementRow).toBeVisible()
  await expect(
    page
      .getByRole('row', { includeHidden: true })
      .filter({ hasText: original.metadata_url }),
  ).toHaveCount(0)
  await staleConfirm.dispatchEvent('click')
  await staleConfirm.dispose()
  const unchanged = page.getByText(
    'No application permissions changed. Existing connections remain active.',
    { exact: true },
  )
  await expect(unchanged).toHaveCount(0)
  await expect(
    dialog.getByRole('button', { ...approve, disabled: false }),
  ).toHaveCount(0)
  expect(approvals).toEqual([])

  await page.keyboard.press('Escape')
  const fresh = page.waitForResponse(`${replacementPath}/preview`)
  await replacementRow.getByRole('button', approve).click()
  expect((await fresh).status()).toBe(200)
  await expect(
    dialog.getByText(replacementDescriptor.client_name, { exact: true }),
  ).toBeVisible()
  const saved = page.waitForResponse(`${replacementPath}/approve`)
  await confirm.click()
  expect((await saved).status()).toBe(200)
  await expect(dialog).toHaveCount(0)
  await expect(
    page
      .getByRole('row')
      .filter({ hasText: replacementDescriptor.client_name }),
  ).toContainText('Waiting for consent')
  await expect(unchanged).toHaveCount(0)
  expect(approvals).toEqual([
    `/api/v1/access/requests/${replacement.id}/approve`,
  ])
})

test('P119-08 directory shows the account name and username', async ({
  page,
}) => {
  const account = { ...person, display_name: 'Fixture Directory Name' }
  await access(page, account)
  await page.goto('/admin')
  const identity = page
    .getByRole('gridcell')
    .filter({ hasText: account.username })
  await expect(identity).toBeVisible()
  await expect(identity).toContainText(account.display_name)
})

for (const language of ['en', 'it'] as const) {
  test(`P119-05 P119-09 approved extension discloses client-wide reconnect in ${language}`, async ({
    page,
  }) => {
    const en = language === 'en'
    const approve = en ? 'Approve application' : 'Approva applicazione'
    const warning = en
      ? reconnectWarning
      : /\b(?:riconnett\w*|connett\w*\b[^.!?]*\b(?:di nuovo|nuovamente))\b/i
    const affectedUsers = en
      ? /\b(?:everyone|anyone|every (?:user|person|connection)|all (?:\w+ ){0,2}(?:users|people|connections))\b/i
      : /\b(?:chiunque|tutt[ei]\b[^.!?]*\b(?:utenti|persone|connessioni)|ogn[ui]\b[^.!?]*\b(?:utente|persona|connessione))\b/i
    const scopes = ['c0:read', 'c0:write']
    await page.addInitScript(
      (value) => localStorage.setItem('c0-language', value),
      language,
    )
    if (!en) await page.setViewportSize({ width: 390, height: 844 })
    await access(page, person, scopes)
    const updatedDescriptor = { ...descriptor, scope_ceiling: scopes }
    await page.route(`**${requestPath}/preview`, (route) =>
      route.fulfill({
        json: {
          descriptor: updatedDescriptor,
          request: { ...approvalRequest, scopes },
          metadata_digest: digest,
          client: {
            ...existingApproval,
            approved_descriptor: updatedDescriptor,
          },
        },
      }),
    )
    const approvalPath = `**${requestPath}/approve`
    let approvalPosts = 0
    await page.route(approvalPath, (route) => {
      approvalPosts++
      return route.fulfill({
        json: {
          ...existingApproval,
          revision: 3,
          allowed_scopes: scopes,
          approved_descriptor: updatedDescriptor,
        },
      })
    })
    await page.goto('/admin')
    await page.getByRole('button', { name: approve, exact: true }).click()
    const modal = page.getByRole('dialog')
    const read = modal.getByRole('checkbox', {
      name: en ? 'Read' : 'Lettura',
      exact: true,
    })
    await expect(read).toBeChecked()
    await expect(modal).not.toContainText(warning)
    const write = modal.getByRole('checkbox', {
      name: en ? 'Write' : 'Scrittura',
      exact: true,
    })
    await write.press('Space')
    await expect(write).toBeFocused()
    await expect(write).toBeChecked()
    await expect(modal.getByText(warning)).toBeVisible()
    await expect(modal.getByText(affectedUsers)).toBeVisible()
    await expect(read).toBeDisabled()
    expect(approvalPosts).toBe(0)
    if (!en) {
      expect(
        await modal.evaluate(
          (dialog) => dialog.scrollWidth <= dialog.clientWidth,
        ),
      ).toBe(true)
    }
    const save = modal.getByRole('button', { name: approve, exact: true })
    await expect(save).toBeEnabled()
    await save.focus()
    await expect(save).toBeFocused()
    const approved = page.waitForResponse(approvalPath)
    await page.keyboard.press('Enter')
    const response = await approved
    expect(response.status()).toBe(200)
    expect(response.request().method()).toBe('POST')
    expect(response.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(response.request().postDataJSON()).toEqual({
      metadata_digest: digest,
      allowed_scopes: scopes,
      client_id: existingApproval.client_id,
      expected_revision: existingApproval.revision,
    })
    await expect(modal).not.toBeVisible()
    expect(approvalPosts).toBe(1)
  })
}

test('closing a metadata preview cannot populate a newly opened client form', async ({
  page,
}) => {
  await api(page, 'admin')
  await page.route('**/oauth/clients', (route) =>
    route.fulfill({ json: { clients: [] } }),
  )
  await page.route('**/oauth/cimd', (route) =>
    route.fulfill({ json: { enabled: true, clients: [] } }),
  )
  const releasePreview = Promise.withResolvers<void>()
  let previewRequest: Request | undefined
  await page.route('**/oauth/cimd/preview', async (route) => {
    const request = route.request()
    expect(request.method()).toBe('POST')
    expect(request.postDataJSON()).toEqual({
      metadata_url: descriptor.client_id,
    })
    previewRequest ??= request
    await releasePreview.promise
    await route.fulfill({ json: { descriptor, metadata_digest: digest } })
  })

  const register = page.getByRole('button', {
    name: 'Register client',
    exact: true,
  })
  const dialog = page.getByRole('dialog')
  const method = dialog.getByRole('button', { name: 'Registration method' })
  const name = dialog.getByRole('textbox', { name: 'Name', exact: true })
  try {
    await page.goto('/admin/advanced')
    await register.click()
    await method.click()
    await page
      .getByRole('option', { name: 'HTTPS client metadata', exact: true })
      .click()
    await dialog
      .getByRole('textbox', { name: 'Client metadata URL', exact: true })
      .fill(descriptor.client_id)
    await dialog
      .getByRole('button', { name: 'Load application', exact: true })
      .click()
    await expect.poll(() => previewRequest).toBeDefined()
    await dialog.getByRole('button', { name: 'Close', exact: true }).click()
    await expect(dialog).toHaveCount(0)
    await register.click()
    await expect(name).toBeVisible()
    await expect(method).toBeDisabled()

    const reply = page.waitForResponse(
      (response) => response.request() === previewRequest,
    )
    releasePreview.resolve()
    const response = await reply
    expect(response.status()).toBe(200)
    expect(await response.finished()).toBeNull()
    await expect(method).toBeEnabled()
    await expect(name).toBeVisible()
    await expect(
      dialog.getByRole('checkbox', { name: 'Write', exact: true }),
    ).toBeEnabled()
    await expect(
      dialog.getByRole('checkbox', { name: 'Read', exact: true }),
    ).toBeChecked()
    await expect(
      dialog.getByRole('checkbox', { name: 'Manage', exact: true }),
    ).not.toBeChecked()
    await expect(
      dialog.getByText(descriptor.client_name, { exact: false }),
    ).toHaveCount(0)
  } finally {
    releasePreview.resolve()
  }
})
