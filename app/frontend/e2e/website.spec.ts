import { expect, test, type Request } from '@playwright/test'

test('signed-out administration offers a single sign-in action and an internal return', async ({
  page,
}) => {
  await page.route('**/api/v1/me', (route) =>
    route.fulfill({ status: 401, json: {} }),
  )
  await page.goto('/admin/advanced')
  await expect(
    page.getByRole('main').getByRole('link', { name: 'Sign in' }),
  ).toHaveAttribute('href', /return_to=admin%2Fadvanced$/)
  await expect(
    page.getByRole('main').getByRole('button', { name: 'Reload' }),
  ).toHaveCount(0)
})
import {
  api,
  shared,
  privateSpace,
  article,
  source,
  version,
  fixturePage,
} from './fixtures'

test('only an omitted space selector chooses Shared', async ({ page }) => {
  await api(page)
  for (const selector of [
    '?space_id',
    '?space_id=',
    `?space_id=${shared}&space_id=${privateSpace}`,
    '?space_id=not-a-uuid',
    '?space_id=99999999-9999-4999-8999-999999999999',
  ]) {
    await page.goto(`/wiki/${article}${selector}`)
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(page.locator('article')).toHaveCount(0)
    if (selector === '?space_id') {
      await page.reload()
      await expect(page.getByRole('alert')).toBeVisible()
      await expect(page.locator('article')).toHaveCount(0)
    }
  }
  await page.goto(`/wiki/${article}`)
  await expect(page.locator('article')).toContainText('Final checks.')
  await page.goto(`/wiki/${article}?space_id=${privateSpace}`)
  await expect(page.locator('article')).toContainText('Final checks.')
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
})

test('initial search selections preserve the URL and navigation focus', async ({
  page,
}) => {
  await api(page)
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto(`/search?space_id=${shared}&query=fixture#main`)
  await page.getByText('Advanced search', { exact: true }).click()
  const retrieval = page.getByRole('button', {
    name: 'Retrieval Text',
    exact: true,
  })
  await expect(retrieval).toBeVisible()
  await expect(page).toHaveURL(
    (url) => url.hash === '#main' && url.searchParams.size === 2,
  )
  const trigger = page.getByRole('button', { name: 'Navigation', exact: true })
  await trigger.click()
  await expect(
    page.getByRole('dialog').getByRole('link', { name: 'Home', exact: true }),
  ).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await expect(trigger).toBeFocused()
  await retrieval.click()
  await page.getByRole('option', { name: 'Hybrid', exact: true }).click()
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('mode') === 'hybrid' && url.searchParams.size === 3,
  )
  await page.goBack()
  await expect(page).toHaveURL(
    (url) => url.hash === '#main' && url.searchParams.size === 2,
  )
})

test('initial record type selection preserves the requested page', async ({
  page,
}) => {
  await api(page)
  await page.route('**/api/v1/object-types', (route) =>
    route.fulfill({
      json: {
        types: [
          { name: 'inventory', label: 'Inventory' },
          { name: 'other', label: 'Other records' },
        ],
      },
    }),
  )
  await page.route('**/api/v1/objects?**', (route) =>
    route.fulfill({ json: { objects: [] } }),
  )
  await page.goto(
    `/explore/records?space_id=${shared}&type=inventory&offset=50#main`,
  )
  const type = page.getByRole('button', { name: /Inventory$/ })
  await expect(type).toBeVisible()
  await expect(page).toHaveURL(
    (url) => url.searchParams.get('offset') === '50' && url.hash === '#main',
  )
  await type.click()
  await page.getByRole('option', { name: 'Other records', exact: true }).click()
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('offset') === '0' &&
      url.searchParams.get('type') === 'other',
  )
})

test('direct search links restore the field through reload and history', async ({
  page,
}) => {
  await api(page)
  await page.goto(`/search?space_id=${shared}&query=original%20terms`)
  const field = page.getByRole('textbox', {
    name: 'Search knowledge',
    exact: true,
  })
  await expect(field).toHaveValue('original terms')
  await page.reload()
  await expect(field).toHaveValue('original terms')
  await field.fill('updated terms')
  await page
    .locator('header')
    .getByRole('button', { name: 'Search', exact: true })
    .click()
  await expect(page).toHaveURL(
    (url) =>
      url.pathname === '/search' &&
      url.searchParams.get('space_id') === shared &&
      url.searchParams.get('query') === 'updated terms',
  )
  await page.goBack()
  await expect(field).toHaveValue('original terms')
  await page.goForward()
  await expect(field).toHaveValue('updated terms')
})

function isCrossOriginHttpRequest(resource: string, websiteOrigin: string) {
  const url = new URL(resource)
  return (
    (url.protocol === 'http:' || url.protocol === 'https:') &&
    url.origin !== websiteOrigin
  )
}

test('classifies resource URLs relative to the website origin', () => {
  const http = 'http://website.test:4173'
  const https = 'https://website.test'
  const cases = [
    [`${http}/asset.js`, http, false],
    [`${https}/asset.js`, https, false],
    ['http://other.test:4173/asset.js', http, true],
    ['http://website.test:4174/asset.js', http, true],
    ['https://other.test/asset.js', https, true],
    ['http://website.test/asset.js', https, true],
    [`${https}/asset.js`, http, true],
    [`blob:${https}/fixture`, https, false],
    ['data:text/plain,fixture', https, false],
  ] as const
  for (const [resource, origin, external] of cases)
    expect(isCrossOriginHttpRequest(resource, origin), resource).toBe(external)
})

for (const language of ['en', 'it'] as const)
  for (const theme of ['light', 'dark'] as const)
    for (const width of [1440, 390])
      test(`reader navigation is local, read-only and keyboard accessible (${language}, ${theme}, ${width}px)`, async ({
        page,
        baseURL,
      }) => {
        await api(page)
        const url = new URL(`/wiki/${article}?space_id=${shared}`, baseURL)
        const errors: string[] = [],
          mutations: string[] = [],
          external: string[] = []
        page.on('pageerror', (error) => errors.push(error.message))
        page.on('request', (request) => {
          if (request.method() !== 'GET') mutations.push(request.url())
          if (isCrossOriginHttpRequest(request.url(), url.origin))
            external.push(request.url())
        })
        await page.route(
          (resource) => isCrossOriginHttpRequest(resource.href, url.origin),
          (route) => route.abort(),
        )
        await page.addInitScript(
          ({ language, theme }) => {
            localStorage.setItem('c0-language', language)
            localStorage.setItem('c0-theme', theme)
          },
          { language, theme },
        )
        await page.emulateMedia({
          colorScheme: theme === 'dark' ? 'light' : 'dark',
        })
        await page.setViewportSize({ width, height: 1000 })
        await page.goto(url.href)
        await expect(
          page.getByRole('button', {
            name:
              language === 'en'
                ? 'Knowledge space Shared'
                : 'Spazio di conoscenza Shared',
            exact: true,
          }),
        ).toBeVisible({ timeout: 15000 })
        await expect(page.locator('article')).toContainText('Final checks.')
        await expect(page.locator('article script,article img')).toHaveCount(0)
        const root = page.locator('html')
        await expect(root).toHaveAttribute('lang', language)
        if (theme === 'dark') await expect(root).toContainClass('dark')
        else await expect(root).not.toContainClass('dark')
        await page.evaluate(async () => {
          await document.fonts.ready
        })
        if (process.env.CZERO_VISUAL_OUTPUT)
          await page.screenshot({
            path: `${process.env.CZERO_VISUAL_OUTPUT}/wiki-${language}-${theme}-${width}.png`,
            fullPage: true,
          })
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        ).toBe(true)
        await page.locator('.skip-link').focus()
        await page.keyboard.press('Enter')
        await expect(page.locator('#main')).toBeFocused()
        await expect(
          page.getByRole('button', {
            name: /Edit|Delete|Archive|Modifica|Elimina|Archivia/,
          }),
        ).toHaveCount(0)
        expect(errors).toEqual([])
        expect(mutations).toEqual([])
        expect(external).toEqual([])
      })

for (const transient of [true, false])
  test(`wiki breadcrumbs retain resolved ancestors with ${transient ? 'temporary and missing' : 'missing'} parents`, async ({
    page,
  }) => {
    await api(page)
    const slug = 'guides/parent-section/missing-parent/child'
    const parentPage = {
      ...fixturePage,
      id: source,
      slug: 'guides',
      content: { title: 'Resolved guide' },
    }
    await page.route(`**/api/v1/wiki/pages/${article}?**`, (route) =>
      route.fulfill({
        json: {
          ...fixturePage,
          slug,
          content: {
            number: 1,
            title: 'Child article',
            body: 'The current article remains readable.',
          },
        },
      }),
    )
    await page.route('**/api/v1/wiki/pages/resolve?**', (route) => {
      const params = new URL(route.request().url()).searchParams
      expect(params.get('space_id')).toBe(privateSpace)
      if (params.get('slug') === 'guides')
        return route.fulfill({ json: parentPage })
      if (params.get('slug') === 'guides/parent-section' && transient)
        return route.fulfill({ status: 503, headers: { 'Retry-After': '0' } })
      return route.fulfill({ status: 404 })
    })

    await page.goto(`/wiki/${article}?space_id=${privateSpace}`)
    await expect(page.getByRole('article')).toContainText(
      'The current article remains readable.',
    )
    const breadcrumbs = page.getByRole('navigation', {
      name: 'Wiki',
      exact: true,
    })
    await expect(
      breadcrumbs.getByRole('link', { name: 'Resolved guide', exact: true }),
    ).toHaveAttribute('href', `/wiki/${source}?space_id=${privateSpace}`)
    for (const label of ['parent section', 'missing parent']) {
      await expect(breadcrumbs.getByText(label, { exact: true })).toBeVisible()
      await expect(
        breadcrumbs.getByRole('link', { name: label, exact: true }),
      ).toHaveCount(0)
    }
    const notice = page.getByText('Some parent pages could not be loaded.', {
      exact: true,
    })
    if (transient) await expect(notice).toBeVisible()
    else await expect(notice).toHaveCount(0)
  })

test('source replacement defaults to no original retention and retains revision guard', async ({
  page,
}) => {
  await api(page, 'editor')
  let uploadBody = ''
  await page.route('**/api/v1/sources/upload?**', async (route) => {
    uploadBody = route.request().postData() || ''
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    await route.fulfill({
      status: 202,
      json: { id: version, source_id: source, state: 'queued' },
    })
  })
  await page.goto(`/sources/${source}?space_id=${shared}`)
  await expect(page.locator('article')).toContainText(
    'Original published document.',
  )
  await page
    .getByRole('button', { name: 'Upload replacement', exact: true })
    .click()
  await expect(
    page.getByRole('checkbox', { name: 'Retain the original file' }),
  ).not.toBeChecked()
  await page.locator('input[type=file]').setInputFiles({
    name: 'replacement.md',
    mimeType: 'text/markdown',
    buffer: Buffer.from('# Replacement evidence'),
  })
  await page
    .getByRole('dialog')
    .getByRole('button', { name: 'Upload replacement', exact: true })
    .click()
  await expect(page.getByRole('dialog')).toHaveCount(0)
  expect(uploadBody).toContain('name="retain_original"\r\n\r\nfalse')
  expect(uploadBody).toContain('name="expected_revision"\r\n\r\n3')
  expect(uploadBody).toContain(source)
  await expect(page.locator('article')).toContainText(
    'Original published document.',
  )
})

test('replacement keeps its source when metadata refresh fails', async ({
  page,
}) => {
  await api(page, 'editor')
  let failRefresh = false
  let uploadBody = ''
  await page.route(
    (url) => url.pathname === `/api/v1/sources/${source}`,
    (route) =>
      route.fulfill(
        failRefresh
          ? { status: 503, json: { detail: 'unavailable' } }
          : {
              json: {
                id: source,
                title: 'Source manual',
                revision: 3,
                metadata: {},
                deleted: false,
              },
            },
      ),
  )
  await page.route(
    (url) => url.pathname === `/api/v1/sources/${source}/extraction`,
    (route) =>
      route.fulfill({
        json: { state: 'queued', run: null, current_available: true },
      }),
  )
  await page.route('**/api/v1/sources/upload?**', async (route) => {
    uploadBody = route.request().postData() || ''
    await route.fulfill({
      status: 202,
      json: { id: version, source_id: source, state: 'queued' },
    })
  })
  await page.goto(`/sources/${source}?space_id=${shared}`)
  await page
    .getByRole('button', { name: 'Upload replacement', exact: true })
    .click()
  failRefresh = true
  await page.waitForResponse(
    (response) =>
      new URL(response.url()).pathname === `/api/v1/sources/${source}` &&
      response.status() === 503,
  )
  await page.locator('input[type=file]').setInputFiles({
    name: 'replacement.md',
    mimeType: 'text/markdown',
    buffer: Buffer.from('# Replacement evidence'),
  })
  await page.getByRole('dialog').locator('button[type=submit]').click()
  await expect
    .poll(() => uploadBody)
    .toContain('name="source_id"\r\n\r\n' + source)
  expect(uploadBody).toContain('name="expected_revision"\r\n\r\n3')
})

test('replacement draft closes on close and space change', async ({ page }) => {
  await api(page, 'editor')
  let uploadBody = ''
  let uploadSpace = ''
  await page.route(
    (url) => url.pathname === `/api/v1/sources/${source}`,
    (route) =>
      route.fulfill({
        json: {
          id: source,
          title: 'Source manual',
          revision:
            new URL(route.request().url()).searchParams.get('space_id') ===
            privateSpace
              ? 9
              : 3,
          metadata: {},
          deleted: false,
        },
      }),
  )
  await page.route('**/api/v1/sources/upload?**', async (route) => {
    uploadBody = route.request().postData() || ''
    uploadSpace =
      new URL(route.request().url()).searchParams.get('space_id') || ''
    await route.fulfill({
      status: 202,
      json: { id: version, source_id: source, state: 'queued' },
    })
  })
  await page.goto(`/sources/${source}?space_id=${shared}`)
  const replace = page.getByRole('button', {
    name: 'Upload replacement',
    exact: true,
  })
  await replace.click()
  await page.getByRole('dialog').getByRole('button', { name: 'Close' }).click()
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await replace.click()
  await page.evaluate((space) => {
    const url = new URL(location.href)
    url.searchParams.set('space_id', space)
    history.pushState({}, '', url)
    dispatchEvent(new PopStateEvent('popstate'))
  }, privateSpace)
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
  await replace.click()
  await page.locator('input[type=file]').setInputFiles({
    name: 'replacement.md',
    mimeType: 'text/markdown',
    buffer: Buffer.from('# Protected replacement'),
  })
  await page.getByRole('dialog').locator('button[type=submit]').click()
  await expect.poll(() => uploadSpace).toBe(privateSpace)
  expect(uploadBody).toContain('name="source_id"\r\n\r\n' + source)
  expect(uploadBody).toContain('name="expected_revision"\r\n\r\n9')
})

test('replacement draft closes when exact version selects another source', async ({
  page,
}) => {
  await api(page, 'editor')
  const otherSource = '66666666-6666-4666-8666-666666666666'
  const otherVersion = '77777777-7777-4777-8777-777777777777'
  let uploadBody = ''
  await page.route(
    (url) =>
      url.pathname === `/api/v1/source-versions/${otherVersion}/full-document`,
    (route) =>
      route.fulfill({
        json: {
          id: otherSource,
          title: 'Other source',
          state: 'ready',
          media_type: 'text/markdown',
          body: '# Other published evidence',
          metadata: {},
          multipart: false,
          parts: [{ source_id: otherSource, version_id: otherVersion }],
          original_version_ids: [],
          revision_id: otherVersion,
          number: 1,
          error_code: null,
        },
      }),
  )
  await page.route('**/api/v1/sources/upload?**', async (route) => {
    uploadBody = route.request().postData() || ''
    await route.fulfill({
      status: 202,
      json: { id: version, source_id: source, state: 'queued' },
    })
  })
  await page.goto(`/sources/${source}?space_id=${shared}`)
  await expect(page.locator('article')).toContainText(
    'Original published document.',
  )
  await page
    .getByRole('button', { name: 'Upload replacement', exact: true })
    .click()
  await page.evaluate((selectedVersion) => {
    const url = new URL(location.href)
    url.searchParams.set('version', selectedVersion)
    history.pushState({}, '', url)
    dispatchEvent(new PopStateEvent('popstate'))
  }, otherVersion)
  await expect(page.locator('article')).toContainText(
    'Other published evidence',
  )
  await expect(page.getByRole('dialog')).toHaveCount(0)
  expect(uploadBody).toBe('')
})

for (const [language, theme, width, message] of [
  ['en', 'light', 1440, 'Missing or incomplete document parts'],
  ['it', 'dark', 390, 'Parti del documento mancanti o incomplete'],
] as const) {
  test(`multipart inventory explains incomplete parts in ${language}`, async ({
    page,
  }) => {
    await api(page)
    await page.setViewportSize({ width, height: 844 })
    await page.addInitScript(
      ({ language, theme }) => {
        localStorage.setItem('c0-language', language)
        localStorage.setItem('c0-theme', theme)
      },
      { language, theme },
    )
    const summary = {
      id: source,
      title: 'Multipart fixture',
      state: 'incomplete',
      error_code: 'missing_or_unready_part',
      media_type: 'text/markdown',
      metadata: {},
      multipart: true,
    }
    await page.route('**/api/v1/source-documents?**', (route) =>
      route.fulfill({ json: { documents: [summary] } }),
    )
    await page.route(`**/api/v1/source-documents/${source}?**`, (route) =>
      route.fulfill({
        json: {
          ...summary,
          body: null,
          parts: [],
          original_version_ids: [],
        },
      }),
    )
    await page.goto(`/sources?space_id=${privateSpace}`)
    await expect(page.getByRole('gridcell', { name: message })).toBeVisible()
    const parent = page.getByRole('link', { name: summary.title, exact: true })
    await parent.focus()
    await parent.press('Enter')
    await expect(page).toHaveURL(
      (url) => url.searchParams.get('space_id') === privateSpace,
    )
    await expect(
      page.getByRole('heading', { name: summary.title }),
    ).toBeVisible()
    await expect(page.getByText(message, { exact: true })).toBeVisible()
  })
}

const extractionFailures = [
  ['encrypted_pdf', 'The PDF is encrypted. Upload an unencrypted copy.'],
  [
    'unsupported_scan',
    'The PDF contains scanned pages without searchable text. Upload a copy with a searchable text layer.',
  ],
  [
    'invalid_pdf',
    'The PDF could not be read. Open and export a new copy, then upload it.',
  ],
  [
    'too_large',
    'The file or its extracted text exceeds a processing limit. Split it into smaller files or upload a shorter version.',
  ],
  [
    'unrecognized_failure',
    'The file could not be processed. If you have Write access, retry processing or upload a new copy.',
  ],
] as const

for (const [code, message] of extractionFailures) {
  test(`source file explains ${code} using the document failure`, async ({
    page,
  }) => {
    await api(page)
    await page.route(`**/api/v1/source-documents/${source}?**`, (route) =>
      route.fulfill({
        json: {
          id: source,
          title: 'Example PDF',
          state: 'incomplete',
          error_code: code,
          media_type: 'application/pdf',
          body: null,
          metadata: {},
          multipart: false,
          parts: [],
          original_version_ids: [],
        },
      }),
    )
    await page.route(`**/api/v1/sources/${source}/extraction?**`, (route) =>
      route.fulfill({ status: 404, json: { detail: 'source_not_found' } }),
    )
    await page.goto(`/sources/${source}?space_id=${shared}`)
    const notice = page
      .getByRole('alert')
      .filter({ hasText: 'Cannot process source file' })
    await expect(notice).toContainText(message)
    await expect(notice).not.toContainText(code)
  })
}

test('failed extraction leaves the published source available', async ({
  page,
}) => {
  await api(page)
  await page.setViewportSize({ width: 390, height: 844 })
  await page.addInitScript(() => localStorage.setItem('c0-theme', 'dark'))
  let state = 'failed'
  await page.route(`**/api/v1/sources/${source}/extraction?**`, (route) =>
    route.fulfill({
      json: {
        version_id: 'staged',
        state,
        error_code: 'parser_timeout',
        current_available: true,
        run: null,
      },
    }),
  )
  await page.goto(`/sources/${source}?space_id=${shared}`)
  const notice = page
    .getByRole('alert')
    .filter({ hasText: 'Cannot process source file' })
  await expect(notice).toContainText('Processing took too long.')
  await expect(page.locator('article')).toContainText(
    'Original published document.',
  )

  state = 'retrying'
  await page.getByRole('button', { name: 'Reload', exact: true }).click()
  await expect(notice).toHaveCount(0)
  await expect(page.locator('article')).toContainText(
    'Original published document.',
  )
})

test('superseded evidence stays unavailable without requesting replacement text', async ({
  page,
}) => {
  await api(page)
  const reads: string[] = []
  page.on('request', (request) => {
    if (request.url().includes('/api/')) reads.push(request.url())
  })
  await page.route('**/chunks/expired/citation?**', (route) =>
    route.fulfill({ status: 410, json: { detail: 'content_superseded' } }),
  )
  await page.goto(`/evidence/expired?space_id=${shared}`)
  await expect(
    page.getByText(
      'This exact evidence has been superseded and is unavailable.',
    ),
  ).toBeVisible()
  expect(
    reads.some(
      (url) =>
        url.includes('source-documents') || url.includes('source-versions'),
    ),
  ).toBe(false)
})

test('late document response cannot restore content after switching spaces', async ({
  page,
}) => {
  await api(page)
  const oldBody = 'OLD SHARED BODY'
  const summary = {
    ...fixturePage,
    created_at: fixturePage.updated_at,
    deleted: false,
  }
  const destination = {
    ...summary,
    id: '66666666-6666-4666-8666-666666666666',
    slug: 'protected-home',
    title: 'Protected home fixture',
    space_id: privateSpace,
  }
  const releaseHome = Promise.withResolvers<void>()
  await page.route(
    (url) =>
      url.pathname === '/api/v1/wiki/pages' &&
      url.searchParams.get('space_id') === privateSpace,
    async (route) => {
      expect(route.request().method()).toBe('GET')
      await releaseHome.promise
      await route.fulfill({ json: { pages: [destination] } })
    },
  )

  const releaseArticle = Promise.withResolvers<void>()
  let oldRequest: Request | undefined
  let terminalRequest: Request | undefined
  const recordTerminal = (request: Request) => {
    if (request === oldRequest) terminalRequest = request
  }
  page.on('requestfinished', recordTerminal)
  page.on('requestfailed', recordTerminal)
  await page.route(
    (url) =>
      url.pathname === `/api/v1/wiki/pages/${article}` &&
      url.searchParams.get('space_id') === shared,
    async (route) => {
      const request = route.request()
      expect(request.method()).toBe('GET')
      oldRequest ??= request
      await releaseArticle.promise
      if (request.failure()) return
      await route.fulfill({
        json: {
          ...summary,
          space_id: shared,
          content: {
            id: '77777777-7777-4777-8777-777777777777',
            page_id: article,
            actor_id: '88888888-8888-4888-8888-888888888888',
            content_hash: 'a'.repeat(64),
            created_at: summary.created_at,
            body: oldBody,
            title: summary.title,
            number: summary.revision,
            metadata: {},
          },
        },
      })
    },
  )
  try {
    await page.goto(`/wiki/${article}?space_id=${shared}`)
    await expect
      .poll(() => oldRequest, { message: 'Intercept the Shared article GET' })
      .toBeDefined()
    const originalDocument = await page.evaluateHandle(() => document)
    await page.getByRole('button', { name: 'Knowledge space Shared' }).click()
    expect(
      terminalRequest,
      'The Shared article is still in flight',
    ).toBeUndefined()
    await page.getByRole('option', { name: 'Protected', exact: true }).click()
    await expect(page).toHaveURL(`/?space_id=${privateSpace}`)
    releaseArticle.resolve()
    await expect
      .poll(() => terminalRequest, {
        message: 'The exact Shared article request completed or was cancelled',
      })
      .toBeDefined()
    if (terminalRequest?.failure())
      expect(terminalRequest.failure()?.errorText).toBe('net::ERR_ABORTED')
    else expect((await terminalRequest?.response())?.status()).toBe(200)

    releaseHome.resolve()
    await expect(
      page.getByRole('button', { name: 'Knowledge space Protected' }),
    ).toBeVisible()
    const main = page.getByRole('main')
    await expect(
      main.getByRole('link', { name: destination.title, exact: true }),
    ).toBeVisible()
    expect(
      await originalDocument.evaluate((original) => original === document),
    ).toBe(true)
    await expect(main).not.toContainText(oldBody)
  } finally {
    releaseArticle.resolve()
    releaseHome.resolve()
    page.off('requestfinished', recordTerminal)
    page.off('requestfailed', recordTerminal)
  }
})

test('closing key creation discards a late one-time secret', async ({
  page,
}) => {
  await api(page, 'admin')
  let release!: () => void
  let sent!: () => void
  let reads = 0
  const received = new Promise<void>((resolve) => {
    sent = resolve
  })
  const response = new Promise<void>((resolve) => {
    release = resolve
  })
  await page.route('**/api/v1/api-keys', async (route) => {
    if (route.request().method() === 'GET') {
      reads++
      return route.fulfill({ json: { api_keys: [] } })
    }
    sent()
    await response
    await route.fulfill({
      status: 201,
      json: { key: 'fixture-secret-must-not-be-disclosed' },
    })
  })
  await page.goto('/account')
  await page
    .getByRole('button', { name: 'Create API key', exact: true })
    .click()
  const drawer = page.getByRole('dialog')
  await drawer
    .getByRole('textbox', { name: 'Name', exact: true })
    .fill('Cancelled disclosure')
  await drawer
    .getByRole('checkbox', { name: 'Read and write', exact: true })
    .check()
  await drawer.getByRole('checkbox', { name: 'Shared', exact: true }).check()
  await drawer
    .getByRole('button', { name: 'Create API key', exact: true })
    .click()
  await received
  await drawer.getByRole('button', { name: 'Close', exact: true }).click()
  release()
  await expect.poll(() => reads).toBeGreaterThan(1)
  await expect(page.getByRole('dialog')).toHaveCount(0)
  await expect(page.locator('body')).not.toContainText(
    'fixture-secret-must-not-be-disclosed',
  )
  expect(
    await page.evaluate(() => Object.values(localStorage).join(' ')),
  ).not.toContain('fixture-secret')
  await page
    .getByRole('button', { name: 'Create API key', exact: true })
    .click()
  await expect(
    drawer.getByRole('textbox', { name: 'Name', exact: true }),
  ).toHaveValue('')
  await expect(
    drawer.getByRole('checkbox', { name: 'Read and write', exact: true }),
  ).not.toBeChecked()
  await expect(
    drawer.getByRole('checkbox', {
      name: 'Shared',
      exact: true,
    }),
  ).not.toBeChecked()
})

test('mobile navigation returns keyboard focus to its trigger', async ({
  page,
}) => {
  await api(page)
  await page.setViewportSize({ width: 390, height: 844 })
  const trigger = page.getByRole('button', { name: 'Navigation', exact: true })
  for (const route of ['/wiki', '/search', '/sources']) {
    await page.goto(route)
    await page.locator('.skip-link').focus()
    await page.keyboard.press('Enter')
    await expect(page.locator('main')).toBeFocused()
    for (let repeat = 0; repeat < 3; repeat++) {
      await trigger.click()
      await expect(
        page
          .getByRole('dialog')
          .getByRole('link', { name: 'Home', exact: true }),
      ).toBeVisible()
      await page.keyboard.press('Escape')
      await expect(page.getByRole('dialog')).toHaveCount(0)
      await expect(trigger).toBeFocused()
    }
    await trigger.click()
    await page
      .getByRole('dialog')
      .getByRole('link', { name: 'Home', exact: true })
      .click()
    await expect(page.getByRole('dialog')).toHaveCount(0)
    await expect(page.locator('main')).toBeFocused()
  }
})

test('an expired connection explains how to restart setup', async ({
  page,
}) => {
  await api(page)
  await page.route('**/oauth/connect/request', (route) =>
    route.fulfill({
      status: 410,
      json: { detail: 'connection_request_unavailable' },
    }),
  )
  await page.goto('/oauth/connect')
  await expect(page.getByRole('alert')).toContainText(
    'Start Connect again in your assistant',
  )
  await expect(
    page.getByRole('link', { name: 'Back to setup', exact: true }),
  ).toHaveAttribute('href', '/agents')
  await expect(page.locator('main')).not.toContainText(
    'evidence has been superseded',
  )
})

test('ambiguous exact evidence selectors never fetch current content', async ({
  page,
}) => {
  await api(page)
  const bodies: string[] = []
  page.on('request', (request) => {
    if (
      /\/api\/v1\/(wiki\/pages\/|source-documents\/|source-versions\/)/.test(
        request.url(),
      )
    )
      bodies.push(request.url())
  })
  for (const route of [
    `/wiki/${article}?revision=1&revision=2`,
    `/wiki/${article}?revision=`,
    `/sources/${source}?version=${version}&version=${version}`,
    `/sources/${source}?revision_id=${version}&version=${version}`,
  ]) {
    await page.goto(route)
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(page.getByRole('article')).toHaveCount(0)
  }
  expect(bodies).toEqual([])
  await page.route(`**/api/v1/wiki/pages/${article}?**`, (route) =>
    route.fulfill({
      json: {
        ...fixturePage,
        content: {
          number: 1,
          title: fixturePage.title,
          body: `[Saved evidence](./sources?document=${source}&snapshot=${version}&snapshot=${version})`,
        },
      },
    }),
  )
  await page.goto(`/wiki/${article}`)
  const saved = page.getByRole('link', { name: 'Saved evidence', exact: true })
  await expect(saved).toBeVisible()
  bodies.length = 0
  await saved.click()
  await expect(page.getByRole('alert')).toBeVisible()
  await expect(page.getByRole('article')).toHaveCount(0)
  expect(bodies).toEqual([])
})

for (const [invalid, label] of [
  ['&revision=', 'empty'],
  ['&revision', 'bare'],
])
  for (const startCurrent of [true, false])
    test(`wiki exact selector updates the mounted reader: ${label}, starts ${startCurrent ? 'current' : 'invalid'}`, async ({
      page,
    }) => {
      await api(page)
      const reads: (string | null)[] = []
      let documentRequests = 0
      page.on('request', (request) => {
        if (request.resourceType() === 'document') documentRequests++
      })
      await page.route(`**/api/v1/wiki/pages/${article}?**`, (route) => {
        const revision = new URL(route.request().url()).searchParams.get(
          'revision',
        )
        reads.push(revision)
        return route.fulfill({
          json: {
            ...fixturePage,
            content: {
              number: 1,
              title: fixturePage.title,
              body:
                revision === '1'
                  ? 'Explicit revision body.'
                  : 'Current article body.',
            },
          },
        })
      })

      const root = `/wiki/${article}?space_id=${shared}`
      const select = (query: string) =>
        page.evaluate((path) => {
          history.pushState({}, '', path)
          dispatchEvent(new PopStateEvent('popstate'))
        }, root + query)
      const body = page.getByRole('article')
      const error = page.getByRole('alert')
      const checkCurrent = async () => {
        await expect(body).toContainText('Current article body.')
        await expect(error).toHaveCount(0)
      }
      const checkInvalid = async () => {
        await expect(error).toContainText(
          'Check the entered values and try again.',
        )
        await expect(body).toHaveCount(0)
      }

      await page.goto(root + (startCurrent ? '' : invalid))
      if (startCurrent) {
        await checkCurrent()
        const before = [...reads]
        await select(invalid)
        await checkInvalid()
        expect(reads).toEqual(before)
      } else {
        await checkInvalid()
        expect(reads).toEqual([])
      }
      await select('')
      await checkCurrent()
      await select('&revision=1')
      await expect(body).toContainText('Explicit revision body.')
      await expect(error).toHaveCount(0)
      expect(reads).toContain(null)
      expect(reads).toContain('1')
      expect(
        reads.every((revision) => revision === null || revision === '1'),
      ).toBe(true)
      expect(documentRequests).toBe(1)
    })
