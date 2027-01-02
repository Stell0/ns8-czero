import { expect, test, type Page } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

const mcp = 'https://c0.example.test/mcp'
const advancedLabel = 'Advanced setup and workflows'
const capabilityPath = '**/agents/capabilities.json'
const connectionPath = '**/agents/connection.json'
const policyPath = '**/api/v1/compilation/policy?*'
const compilerOperations = [
  'compilation_policy_get',
  'compilation_status_get',
  'compilation_discovery_get',
]
const readTitle = 'Read and research'
const statusTitle = 'Inspect compilation progress and failures'
const upgrade = 'Knowledge compilation is unavailable on this connection.'
const protectedRoute = `/agents?space_id=${privateSpace}`

function connection(url: string | null) {
  const hostname = url ? new URL(url).hostname : null
  return {
    available: url !== null,
    name: 'Demo C0',
    hostname,
    client_metadata_enabled: false,
    description: hostname ? `C0 Knowledge Storage on ${hostname}` : null,
    mcp_url: url,
    skill_url: url === mcp ? './c0-memory.skill' : null,
  }
}

async function mockConnection(page: Page, url = mcp) {
  await page.route(connectionPath, (route) =>
    route.fulfill({ json: connection(url) }),
  )
}

async function mockCapabilities(
  page: Page,
  {
    url = mcp,
    role = 'reader',
    names = compilerOperations,
  }: { url?: string | null; role?: string; names?: string[] } = {},
) {
  await page.route(capabilityPath, (route) =>
    route.fulfill({
      json: {
        version: 1,
        authenticated: true,
        role,
        interfaces: { rest: true, mcp: url !== null },
        rest_base: '/api/v1',
        mcp_url: url,
        operations: names.map((name) => ({ name })),
        guidance: { rules: ['Fixture capability guidance.'], workflows: [] },
      },
    }),
  )
}

const policy = {
  space_id: privateSpace,
  revision: 1,
  data: { enabled: true, timezone: 'UTC', publication_mode: 'queue_only' },
}

async function mockPolicy(page: Page) {
  await page.route(policyPath, (route) => {
    expect(route.request().method()).toBe('GET')
    expect(new URL(route.request().url()).searchParams.get('space_id')).toBe(
      privateSpace,
    )
    return route.fulfill({ json: policy })
  })
}

test('signed-out users can find the setup route and skill for each assistant', async ({
  page,
}) => {
  await page.route('**/api/v1/me', (route) => route.fulfill({ status: 401 }))
  await mockConnection(page)
  await page.goto('/agents')
  await expect(
    page.getByRole('textbox', { name: 'MCP server URL' }),
  ).toHaveCount(0)
  await expect(page.getByText('Advanced setup and workflows')).toHaveCount(0)
  const routes = [
    [
      'ChatGPT',
      'https://chatgpt.com/plugins?directoryTab=personal',
      'c0-memory.skill',
    ],
    ['Claude', 'https://claude.ai/', 'c0-skill.zip'],
    ['Grok', 'https://grok.com/connectors', 'c0-skill.md'],
    ['Gemini', 'https://gemini.google.com/', 'c0-skill.md'],
  ]
  for (const [assistant, settings, skill] of routes) {
    const option = page.getByRole('radio', { name: assistant, exact: true })
    await option.focus()
    await page.keyboard.press('Space')
    await expect(option).toBeChecked()
    await expect(
      page.getByRole('link', { name: `Open ${assistant}`, exact: true }),
    ).toHaveAttribute('href', settings)
    await expect(
      page.getByRole('link', { name: 'Download skill', exact: true }),
    ).toHaveAttribute('href', `/agents/${skill}`)
    await expect(
      page.getByRole('textbox', { name: 'MCP server URL' }),
    ).toHaveValue(mcp)
    await expect(
      page.getByRole('textbox', { name: 'First question' }),
    ).toHaveValue(/List my knowledge spaces/)
  }
})

test('P120-04 public assistant setup survives a delayed optional session rejection', async ({
  page,
}) => {
  const profilePath = '**/api/v1/me'
  let releaseProfile!: () => void
  const heldProfile = new Promise<void>((resolve) => {
    releaseProfile = resolve
  })
  await page.route(profilePath, async (route) => {
    await heldProfile
    await route.fulfill({ status: 401, json: { detail: 'invalid_session' } })
  })
  await mockConnection(page)
  const main = page.getByRole('main')
  const chatgpt = main.getByRole('radio', { name: 'ChatGPT', exact: true })
  const checkingSession = main.getByRole('status', {
    name: 'Checking your session…',
    exact: true,
  })
  const mcpField = main.getByRole('textbox', {
    name: 'MCP server URL',
    exact: true,
  })
  const profileRequest = page.waitForRequest(profilePath)
  const connectionReply = page.waitForResponse(connectionPath)

  try {
    await page.goto('/agents')
    expect((await profileRequest).method()).toBe('GET')
    const metadata = await connectionReply
    expect(metadata.request().method()).toBe('GET')
    expect(metadata.status()).toBe(200)
    expect(await metadata.json()).toEqual(connection(mcp))
    // This state can render only once the view has usable connection metadata.
    await expect(checkingSession).toBeVisible()
    await expect(main.getByRole('radio')).toHaveCount(0)
    await expect(mcpField).toHaveCount(0)
    await expect(
      main.getByRole('link', { name: 'Sign in', exact: true }),
    ).toHaveAttribute('href', '/auth/sign-in?return_to=agents')

    const profileReply = page.waitForResponse(profilePath)
    releaseProfile()
    const rejected = await profileReply
    expect(rejected.request()).toBe(await profileRequest)
    expect(rejected.status()).toBe(401)
    expect(await rejected.json()).toEqual({ detail: 'invalid_session' })
    await expect(chatgpt).toBeVisible()
    await chatgpt.press('Space')
    await expect(chatgpt).toBeChecked()
    await expect(mcpField).toHaveValue(mcp)
    const question = main.getByRole('textbox', {
      name: 'First question',
      exact: true,
    })
    await expect(question).toHaveValue(/List my knowledge spaces/)
    expect(await question.inputValue()).toContain(mcp)
    await expect(
      main.getByRole('link', { name: 'Open ChatGPT', exact: true }),
    ).toHaveAttribute(
      'href',
      'https://chatgpt.com/plugins?directoryTab=personal',
    )
    await expect(
      main.getByRole('link', { name: 'Open ChatGPT Skills', exact: true }),
    ).toHaveAttribute('href', 'https://chatgpt.com/skills')
    // Canonical HTTPS origins support skill downloads as well as the MCP URL.
    await expect(
      main.getByRole('link', { name: 'Download skill' }),
    ).toHaveAttribute('href', '/agents/c0-memory.skill')
    await expect(main.getByText(advancedLabel, { exact: true })).toHaveCount(0)
  } finally {
    releaseProfile()
  }
})

test('P120-05 the first question binds the space and missing compiler operations are reported', async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.emulateMedia({ colorScheme: 'dark' })
  await api(page)
  await mockConnection(page)
  await mockCapabilities(page, { names: ['compilation_status_get'] })
  const capabilityRequests: string[] = []
  const policyRequests: string[] = []
  page.on('request', (request) => {
    const path = new URL(request.url()).pathname
    if (path === '/agents/capabilities.json') capabilityRequests.push(path)
    if (path === '/api/v1/compilation/policy') policyRequests.push(path)
  })
  await page.goto(`/agents?space_id=${privateSpace}`)
  await page.getByText('ChatGPT', { exact: true }).click()
  const prompt = page.getByRole('textbox', { name: 'First question' })
  await expect(prompt).toHaveValue(new RegExp(privateSpace))
  const packageField = page.getByRole('textbox', {
    name: 'Registered ChatGPT app ID',
  })
  await expect(packageField).toHaveCount(0)
  expect(capabilityRequests).toEqual([])
  const advanced = page.getByText('Advanced setup and workflows', {
    exact: true,
  })
  await advanced.focus()
  await page.keyboard.press('Enter')
  await expect(packageField).toBeVisible()
  await expect(page.getByText(upgrade, { exact: false })).toBeVisible()
  expect(capabilityRequests).toHaveLength(1)
  expect(policyRequests).toEqual([])
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(
    390,
  )
  await page.getByText('Claude', { exact: true }).click()
  await expect(packageField).toHaveCount(0)
})

for (const canAccess of [true, false]) {
  test(`P120-03 Agents keeps the explicit ${canAccess ? 'accessible' : 'denied'} space through simulated sign-in`, async ({
    page,
  }) => {
    await api(page)
    await mockConnection(page)
    await mockCapabilities(page, { names: [] })
    let signedIn = false
    await page.route('**/api/v1/me', (route) =>
      signedIn ? route.fallback() : route.fulfill({ status: 401 }),
    )
    if (!canAccess) {
      await page.route('**/api/v1/spaces?*', (route) =>
        route.fulfill({
          json: {
            spaces: [
              { id: shared, name: 'Shared', shared: true, role: 'reader' },
            ],
          },
        }),
      )
    }
    const target = protectedRoute.slice(1)
    const callbackPath = `/auth/callback?state=${'s'.repeat(43)}&code=fixture-code`
    const isCallback = (url: URL) => url.pathname + url.search === callbackPath
    let submittedTarget: string | null = null
    // The local harness serves Vue assets. Sign-in boot data and redirects are fixtures.
    await page.route(/\/auth\/sign-in(?:\?|$)/, async (route) => {
      const request = route.request()
      if (request.method() === 'GET') {
        const returnTo = new URL(request.url()).searchParams.get('return_to')
        expect(returnTo).toBe(target)
        const response = await route.fetch()
        const html = await response.text()
        const boot = JSON.stringify({
          intent: 'fixture-intent',
          return_to: returnTo,
        })
        await route.fulfill({
          response,
          body: html.replace(
            '</head>',
            `<script type="application/json" id="c0-boot">${boot}</script></head>`,
          ),
        })
        return
      }
      expect(request.method()).toBe('POST')
      const form = new URLSearchParams(request.postData() || '')
      expect(form.get('intent')).toBe('fixture-intent')
      submittedTarget = form.get('return_to')
      expect(submittedTarget).toBe(target)
      // The simulated provider starts a new navigation. Playwright intercepts
      // only the first URL in an HTTP redirect chain.
      await route.fulfill({
        contentType: 'text/html',
        body: `<script>location.replace(${JSON.stringify(callbackPath)})</script>`,
      })
    })
    await page.route(isCallback, (route) => {
      expect(route.request().method()).toBe('GET')
      expect(submittedTarget).toBe(target)
      signedIn = true
      return route.fulfill({
        status: 302,
        headers: { location: `/${submittedTarget}` },
      })
    })

    const signedOut = page.waitForResponse('**/api/v1/me')
    await page.goto(protectedRoute)
    expect((await signedOut).status()).toBe(401)
    const signIn = page
      .getByRole('main')
      .getByRole('link', { name: 'Sign in', exact: true })
    const firstQuestion = page.getByRole('textbox', {
      name: 'First question',
      exact: true,
    })
    await expect(signIn).toHaveAttribute(
      'href',
      `/auth/sign-in?return_to=${encodeURIComponent(target)}`,
    )
    await signIn.click()
    const [submission, callback, landing, signedInProfile] = await Promise.all([
      page.waitForResponse(
        (response) =>
          new URL(response.url()).pathname === '/auth/sign-in' &&
          response.request().method() === 'POST',
      ),
      page.waitForResponse((response) => isCallback(new URL(response.url()))),
      page.waitForResponse((response) => {
        const url = new URL(response.url())
        return (
          response.request().isNavigationRequest() &&
          url.pathname + url.search === protectedRoute
        )
      }),
      page.waitForResponse('**/api/v1/me'),
      page.getByRole('button', { name: 'Continue with NethServer' }).click(),
    ])
    expect(submission.status()).toBe(200)
    expect(callback.status()).toBe(302)
    expect(callback.headers()['location']).toBe(protectedRoute)
    expect(landing.status()).toBe(200)
    expect(landing.request().redirectedFrom()?.url()).toBe(callback.url())
    expect(signedInProfile.status()).toBe(200)
    await expect(page).toHaveURL(
      (url) => url.pathname + url.search === protectedRoute,
    )
    if (!canAccess) {
      await expect(page.getByRole('alert')).toContainText(
        'You do not have access to this space.',
      )
      await expect(
        page.getByRole('button', {
          name: 'Knowledge space Shared',
          exact: true,
        }),
      ).toHaveCount(0)
      await expect(firstQuestion).toHaveCount(0)
      await expect(page.getByText(advancedLabel, { exact: true })).toHaveCount(
        0,
      )
      return
    }
    await expect(
      page.getByRole('button', {
        name: 'Knowledge space Protected',
        exact: true,
      }),
    ).toBeVisible()
    await page
      .getByRole('radio', { name: 'Claude', exact: true })
      .press('Space')
    await expect(firstQuestion).toHaveValue(
      new RegExp(`Protected \\(${privateSpace}\\)`),
    )
    await page.getByText(advancedLabel, { exact: true }).click()
    await page.getByText(readTitle, { exact: true }).click()
    await expect(
      page.getByRole('textbox', {
        name: 'Instructions for your external assistant',
        exact: true,
      }),
    ).toHaveValue(new RegExp(`Protected knowledge space \\(${privateSpace}\\)`))
  })
}

for (const { reason, url, language } of [
  {
    reason: 'a malformed DNS label',
    url: 'https://-bad.example.test/mcp',
    language: 'en',
  },
  {
    reason: 'a nonstandard port',
    url: 'https://c0.example.test:8443/mcp',
    language: 'it',
  },
]) {
  test(`P120-04 MCP-only setup remains usable with ${reason}`, async ({
    page,
  }) => {
    await page.addInitScript(
      (value) => localStorage.setItem('c0-language', value),
      language,
    )
    await page.route('**/api/v1/me', (route) => route.fulfill({ status: 401 }))
    await mockConnection(page, url)
    await page.context().grantPermissions(['clipboard-read', 'clipboard-write'])
    const metadata = page.waitForResponse(connectionPath)
    await page.goto('/agents')
    const response = await metadata
    expect(response.request().method()).toBe('GET')
    expect(response.status()).toBe(200)
    expect(await response.json()).toEqual(connection(url))
    const italian = language === 'it'
    await page
      .getByRole('radio', { name: 'Claude', exact: true })
      .press('Space')
    await expect(
      page.getByRole('textbox', {
        name: italian ? 'URL del server MCP' : 'MCP server URL',
        exact: true,
      }),
    ).toHaveValue(url)
    await expect(
      page.getByRole('link', {
        name: italian ? 'Scarica skill' : 'Download skill',
        exact: true,
      }),
    ).toHaveCount(0)
    await expect(
      page.getByRole('heading', {
        name: italian ? 'Installa la skill di C0' : 'Install the C0 skill',
        exact: true,
      }),
    ).toHaveCount(0)

    const firstStep = page.getByRole('listitem').filter({
      has: page.getByRole('heading', {
        name: italian ? 'Prova una prima domanda' : 'Try a first question',
        exact: true,
      }),
    })
    const directions = firstStep.getByText(
      italian ? /\bincolla\b/i : /\bpaste\b/i,
    )
    const question = firstStep.getByRole('textbox', {
      name: italian ? 'Prima domanda' : 'First question',
      exact: true,
    })
    await expect(question).toHaveValue(
      new RegExp(italian ? 'passaggio esatto' : 'exact passage', 'i'),
    )
    await firstStep
      .getByRole('button', {
        name: italian ? 'Copia domanda' : 'Copy question',
        exact: true,
      })
      .press('Enter')
    await expect(firstStep.getByRole('status')).toHaveText(
      italian ? 'La domanda è stata copiata' : 'Question copied',
    )
    const visibleQuestion = await question.inputValue()
    const copied = await page.evaluate(() => navigator.clipboard.readText())
    expect(copied).toBe(visibleQuestion)
    expect(copied).toContain(url)
    expect(copied).toMatch(
      italian
        ? /Elenca i miei spazi di conoscenza/i
        : /List my knowledge spaces/i,
    )
    await expect(directions).toContainText(
      italian
        ? /\b(?:collegamento|connessione|MCP)\b/i
        : /\b(?:connection|MCP)\b/i,
    )
    expect({ copied, directions: await directions.innerText() }).toEqual({
      copied: expect.not.stringMatching(/\bskill\b/i),
      directions: expect.not.stringMatching(/\bskill\b/i),
    })
  })
}

test('P120-04 local HTTPS transport still exposes the MCP URL', async ({
  page,
}) => {
  const url = 'https://localhost:8443/mcp'
  await page.route('**/api/v1/me', (route) => route.fulfill({ status: 401 }))
  await mockConnection(page, url)
  await page.goto('/agents')
  await page.getByRole('radio', { name: 'Claude', exact: true }).press('Space')
  await expect(
    page.getByRole('textbox', { name: 'MCP server URL', exact: true }),
  ).toHaveValue(url)
})

for (const state of ['REST only', 'invalid', 'pending', 'failed'] as const) {
  test(`P120-04 connection-bound prompts stay hidden with ${state} metadata`, async ({
    page,
  }) => {
    await api(page)
    await mockCapabilities(page, { url: state === 'REST only' ? null : mcp })
    await mockPolicy(page)
    let release!: () => void
    const pending = new Promise<void>((resolve) => {
      release = resolve
    })
    await page.route(connectionPath, async (route) => {
      if (state === 'pending') await pending
      if (state === 'failed') return route.fulfill({ status: 500 })
      return route.fulfill({
        json:
          state === 'invalid'
            ? connection('https://c0.example.test/api/v1')
            : connection(state === 'REST only' ? null : mcp),
      })
    })
    let policyReads = 0
    page.on('request', (request) => {
      if (new URL(request.url()).pathname === '/api/v1/compilation/policy')
        policyReads++
    })
    const metadata = page.waitForRequest(connectionPath)
    const main = page.getByRole('main')
    const account = main.getByRole('link', {
      name: 'Manage connected apps',
      exact: true,
    })
    try {
      await page.goto(protectedRoute)
      await metadata
      await expect(account).toBeVisible()
      await expect(account).toHaveAttribute('href', /^\/account(?:\?|$)/)
      if (state === 'failed')
        await expect(main.getByRole('alert')).toBeVisible()
      if (state === 'REST only' || state === 'invalid')
        await expect(
          main.getByText('MCP is unavailable.', { exact: false }),
        ).toBeVisible()
      if (state === 'pending')
        await expect(main.getByLabel('Loading…')).toBeVisible()

      const capabilities = page.waitForResponse(capabilityPath)
      await main.getByText(advancedLabel, { exact: true }).click()
      expect((await capabilities).status()).toBe(200)
      await expect(
        main.getByText('Fixture capability guidance.', { exact: true }),
      ).toBeVisible()
      await expect(main.getByText(readTitle, { exact: true })).toHaveCount(0)
      await expect(main.getByText(statusTitle, { exact: true })).toHaveCount(0)
      await expect(
        main.getByRole('textbox', {
          name: /^(First question|Instructions for your external assistant|MCP server URL)$/,
          includeHidden: true,
        }),
      ).toHaveCount(0)
      await expect(
        main.getByRole('button', {
          name: /^(Copy instructions|Copy MCP URL|Copy question)$/,
          includeHidden: true,
        }),
      ).toHaveCount(0)
      expect(policyReads).toBe(0)
      if (state === 'pending') {
        const reply = page.waitForResponse(connectionPath)
        const policyReply = page.waitForResponse(policyPath)
        release()
        expect((await reply).status()).toBe(200)
        expect((await policyReply).status()).toBe(200)
        await main
          .getByRole('radio', { name: 'Claude', exact: true })
          .press('Space')
        await expect(
          main.getByRole('textbox', { name: 'MCP server URL', exact: true }),
        ).toHaveValue(mcp)
        await expect(main.getByText(readTitle, { exact: true })).toBeVisible()
        await expect(main.getByText(statusTitle, { exact: true })).toBeVisible()
      }
      if (state === 'failed') {
        await account.click()
        await expect(page).toHaveURL((url) => url.pathname === '/account')
        await expect(
          page.getByRole('heading', { name: 'Account', exact: true }),
        ).toBeVisible()
      }
    } finally {
      release()
    }
  })
}

test('P120-04 valid MCP metadata binds generic and compiler prompts and allows copying', async ({
  page,
}) => {
  await api(page)
  await mockConnection(page)
  await mockCapabilities(page)
  await mockPolicy(page)
  await page.context().grantPermissions(['clipboard-read', 'clipboard-write'])
  await page.goto(protectedRoute)
  await page.getByRole('radio', { name: 'Claude', exact: true }).press('Space')
  await expect(
    page.getByRole('textbox', { name: 'MCP server URL', exact: true }),
  ).toHaveValue(mcp)
  await expect(
    page.getByRole('link', { name: 'Download skill', exact: true }),
  ).toHaveAttribute('href', '/agents/c0-skill.zip')
  await expect(
    page.getByRole('textbox', { name: 'First question', exact: true }),
  ).toHaveValue(/\binstalled C0 skill\b/i)
  await page.getByText(advancedLabel, { exact: true }).click()
  for (const [task, title] of [
    ['read', readTitle],
    ['status', statusTitle],
  ]) {
    await page.getByText(title, { exact: true }).click()
    const prompt = page.locator(`details[data-task="${task}"]`)
    const textbox = prompt.getByRole('textbox', {
      name: 'Instructions for your external assistant',
      exact: true,
    })
    await expect(textbox).toBeVisible()
    const value = await textbox.inputValue()
    expect(value).toContain(mcp)
    expect(value).toContain(`Protected knowledge space (${privateSpace})`)
    if (task === 'status') {
      expect(value).toContain(`"connection": "${mcp}"`)
      expect(value).toContain(`"space_id": "${privateSpace}"`)
      await prompt
        .getByRole('button', { name: 'Copy instructions', exact: true })
        .press('Enter')
      await expect
        .poll(() => page.evaluate(() => navigator.clipboard.readText()))
        .toBe(value)
    }
  }
})

test('refresh-regression P120-04/05 a changed MCP URL waits for fresh compiler context', async ({
  page,
}) => {
  await api(page)
  await mockCapabilities(page)
  const updatedMcp = 'https://updated.example.test/mcp'
  const updatedPolicy = { ...policy, revision: policy.revision + 1 }
  const releaseConnection = Promise.withResolvers<void>()
  const releasePolicy = Promise.withResolvers<void>()
  let refreshing = false
  await page.route(connectionPath, async (route) => {
    expect(route.request().method()).toBe('GET')
    const url = refreshing ? updatedMcp : mcp
    if (refreshing) await releaseConnection.promise
    await route.fulfill({
      json: { ...connection(url), skill_url: './c0-memory.skill' },
    })
  })
  await page.route(policyPath, async (route) => {
    const request = route.request()
    expect(request.method()).toBe('GET')
    expect(new URL(request.url()).searchParams.get('space_id')).toBe(
      privateSpace,
    )
    const snapshot = refreshing ? updatedPolicy : policy
    if (refreshing) await releasePolicy.promise
    await route.fulfill({ json: snapshot })
  })

  const main = page.getByRole('main')
  const manage = main.getByRole('link', {
    name: 'Manage connected apps',
    exact: true,
  })
  const mcpField = main.getByRole('textbox', {
    name: 'MCP server URL',
    exact: true,
  })
  const statusTask = main.getByText(statusTitle, { exact: true })
  const readTask = main.getByText(readTitle, { exact: true })
  const copy = main.getByRole('button', {
    name: /^(Copy MCP URL|Copy question|Copy instructions)$/,
  })
  const instructions = (task: string) =>
    main.locator(`details[data-task="${task}"]`).getByRole('textbox', {
      name: 'Instructions for your external assistant',
      exact: true,
    })
  await page.goto(protectedRoute)
  await main.getByRole('radio', { name: 'Claude', exact: true }).press('Space')
  await expect(mcpField).toHaveValue(mcp)
  await main.getByText(advancedLabel, { exact: true }).click()
  await expect(
    main.getByText('Your current access: reader.', { exact: true }),
  ).toBeVisible()
  await statusTask.click()
  const statusPrompt = instructions('status')
  const initialPrompt = await statusPrompt.inputValue()
  expect(initialPrompt).toContain(`"connection": "${mcp}"`)
  expect(initialPrompt).toContain(`"space_id": "${privateSpace}"`)
  expect(initialPrompt).toContain(`"policy_revision": ${policy.revision},`)
  await statusTask.click()

  try {
    refreshing = true
    await mockCapabilities(page, { url: updatedMcp })
    const connectionStarted = page.waitForRequest(connectionPath)
    const policyStarted = page.waitForRequest(policyPath)
    await page.evaluate(() => window.dispatchEvent(new Event('online')))
    expect((await connectionStarted).method()).toBe('GET')
    // Keep both replies gated, even if the context read starts with the old URL.
    await expect(manage).toBeVisible()
    await expect
      .soft(
        copy
          .or(
            main.getByRole('textbox', { name: 'First question', exact: true }),
          )
          .or(readTask)
          .or(statusTask)
          .filter({ visible: true }),
        'connection-bound prompts and copying stay unavailable while metadata refreshes',
      )
      .toHaveCount(0)

    const connectionRefreshed = page.waitForResponse(connectionPath)
    releaseConnection.resolve()
    const metadata = await connectionRefreshed
    expect(metadata.status()).toBe(200)
    expect((await metadata.json()).mcp_url).toBe(updatedMcp)
    await expect(mcpField).toHaveValue(updatedMcp)
    expect((await policyStarted).method()).toBe('GET')
    await expect
      .soft(
        statusTask,
        'the new connection cannot offer the cached compiler prompt',
      )
      .toBeHidden()
    await expect.soft(main.getByLabel('Loading…')).toBeVisible()
    await expect(main.getByText(upgrade, { exact: false })).toBeHidden()

    const policyRefreshed = page.waitForResponse(policyPath)
    releasePolicy.resolve()
    const context = await policyRefreshed
    expect(context.status()).toBe(200)
    expect(await context.json()).toEqual(updatedPolicy)
    await readTask.click()
    await statusTask.click()
    await expect(statusPrompt).toHaveValue(
      new RegExp(`"policy_revision": ${updatedPolicy.revision},`),
    )
    for (const prompt of [instructions('read'), statusPrompt]) {
      await expect(prompt).toBeVisible()
      const value = await prompt.inputValue()
      expect(value).toContain(updatedMcp)
      expect(value).toContain(`Protected knowledge space (${privateSpace})`)
      expect(value).not.toContain(mcp)
    }
    const currentPrompt = await statusPrompt.inputValue()
    expect(currentPrompt).toContain(`"connection": "${updatedMcp}"`)
    expect(currentPrompt).toContain(`"space_id": "${privateSpace}"`)
  } finally {
    releaseConnection.resolve()
    releasePolicy.resolve()
  }
})

for (const state of ['pending', 'failed'] as const) {
  test(`P120-05 admin guidance reports ${state} compiler policy`, async ({
    page,
  }) => {
    const italian = state === 'failed'
    await page.addInitScript(
      (language) => localStorage.setItem('c0-language', language),
      italian ? 'it' : 'en',
    )
    await api(page, 'admin')
    await mockConnection(page)
    await mockCapabilities(page, { role: 'admin' })
    let release!: () => void
    const held = new Promise<void>((resolve) => {
      release = resolve
    })
    await page.route(policyPath, async (route) => {
      expect(route.request().method()).toBe('GET')
      expect(new URL(route.request().url()).searchParams.get('space_id')).toBe(
        privateSpace,
      )
      if (state === 'pending') await held
      return state === 'pending'
        ? route.fulfill({ json: policy })
        : route.fulfill({
            status: 500,
            json: { detail: 'fixture_policy_failure' },
          })
    })
    await page.goto(protectedRoute)
    await expect(
      page.getByRole('radio', { name: 'ChatGPT', exact: true }),
    ).toBeVisible()
    const policyRequest = page.waitForRequest(policyPath)
    const advanced = page.getByText(
      italian ? 'Configurazione e flussi avanzati' : advancedLabel,
      { exact: true },
    )
    try {
      await advanced.click()
      const sent = await policyRequest
      if (state === 'pending') {
        await expect(page.getByText(readTitle, { exact: true })).toBeVisible()
        await expect(page.getByLabel('Loading…')).toBeVisible()
        await expect(page.getByText(upgrade, { exact: false })).toHaveCount(0)
        await expect(page.getByText(statusTitle, { exact: true })).toHaveCount(
          0,
        )
        release()
        expect((await sent.response())?.status()).toBe(200)
        await expect(page.getByText(statusTitle, { exact: true })).toBeVisible()
        await expect(page.getByLabel('Loading…')).toHaveCount(0)
        await expect(page.getByText(upgrade, { exact: false })).toBeVisible()
      } else {
        expect((await sent.response())?.status()).toBe(500)
        const alert = page.getByRole('main').getByRole('alert')
        await expect(alert).toContainText(
          'Controlla la connessione e ricarica la pagina.',
        )
        await expect(alert).not.toContainText('fixture_policy_failure')
        await expect(
          page.getByText('La compilazione della conoscenza non è disponibile', {
            exact: false,
          }),
        ).toHaveCount(0)
      }
    } finally {
      release()
    }
  })
}
