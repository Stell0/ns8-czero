import { expect, test, type Page } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

const types = [
  { name: 'inventory', label: 'Inventory' },
  { name: 'supplies', label: 'Supplies' },
]
const record = {
  id: 'fixture-record',
  type_name: 'inventory',
  revision: 1,
  data: { name: 'Fixture record' },
}

for (const state of ['empty', 'error'] as const) {
  test(`default Records handles a type catalog that returns ${state} and recovers`, async ({
    page,
  }) => {
    const language = state === 'empty' ? 'en' : 'it'
    const theme = state === 'empty' ? 'light' : 'dark'
    await page.addInitScript(
      ({ language, theme }) => {
        localStorage.setItem('c0-language', language)
        localStorage.setItem('c0-theme', theme)
      },
      { language, theme },
    )
    await page.setViewportSize({
      width: state === 'empty' ? 1440 : 390,
      height: 900,
    })
    await api(page)

    let recover = false
    let release!: () => void
    const held = new Promise<void>((resolve) => {
      release = resolve
    })
    await page.route('**/api/v1/object-types', async (route) => {
      if (recover) return route.fulfill({ json: { types } })
      await held
      if (state === 'empty') return route.fulfill({ json: { types: [] } })
      return route.fulfill({
        status: 503,
        headers: { 'Retry-After': '60' },
        json: { detail: 'fixture_catalog_failure' },
      })
    })
    const requests: (string | null)[] = []
    await page.route('**/api/v1/objects?**', (route) => {
      requests.push(
        new URL(route.request().url()).searchParams.get('type_name'),
      )
      return route.fulfill({ json: { objects: [record] } })
    })

    const main = page.getByRole('main')
    const loading = main.getByLabel(
      language === 'en' ? 'Loading…' : 'Caricamento…',
    )
    try {
      await page.goto(`/explore/records?space_id=${shared}`)
      await expect(loading).toBeVisible()
      expect(requests).toEqual([])
    } finally {
      release()
    }

    if (state === 'empty') {
      await expect(main.getByText('No record types configured')).toBeVisible()
      await expect(main.getByRole('alert')).toHaveCount(0)
    } else {
      await expect(main.getByRole('alert')).toContainText(
        'Impossibile recuperare i tipi di record',
      )
      await expect(
        main.getByText('Nessun tipo di record configurato'),
      ).toHaveCount(0)
    }
    await expect(loading).toHaveCount(0)
    expect(requests).toEqual([])

    recover = true
    const navigation = main.getByRole('navigation')
    await navigation
      .getByRole('link', {
        name: language === 'en' ? 'Entities' : 'Entità',
      })
      .click()
    await navigation
      .getByRole('link', {
        name: language === 'en' ? 'Structured records' : 'Record strutturati',
      })
      .click()
    await expect(
      main.getByRole('link', { name: 'Fixture record' }),
    ).toBeVisible()
    await expect(main.getByRole('alert')).toHaveCount(0)
    await expect(page).toHaveURL((url) => !url.searchParams.has('type'))
    expect(requests).toEqual(['inventory'])
  })
}

test('an explicit record type loads independently of type discovery', async ({
  page,
}) => {
  await api(page)
  let release!: () => void
  const held = new Promise<void>((resolve) => {
    release = resolve
  })
  await page.route('**/api/v1/object-types', async (route) => {
    await held
    return route.fulfill({
      status: 503,
      headers: { 'Retry-After': '60' },
      json: { detail: 'fixture_catalog_failure' },
    })
  })
  const requests: (string | null)[][] = []
  await page.route('**/api/v1/objects?**', (route) => {
    const { searchParams } = new URL(route.request().url())
    requests.push([searchParams.get('type_name'), searchParams.get('offset')])
    return route.fulfill({
      json: { objects: [{ ...record, type_name: 'supplies' }] },
    })
  })

  const main = page.getByRole('main')
  try {
    await page.goto(
      `/explore/records?space_id=${shared}&type=supplies&offset=50`,
    )
    await expect(
      main.getByRole('link', { name: 'Fixture record' }),
    ).toBeVisible()
  } finally {
    release()
  }
  await expect(main.getByRole('link', { name: 'Fixture record' })).toBeVisible()
  await expect(main.getByRole('alert')).toHaveCount(0)
  expect(requests).toEqual([['supplies', '50']])
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('type') === 'supplies' &&
      url.searchParams.get('offset') === '50',
  )
})

const fullPage = Array.from({ length: 50 }, (_, index) => ({
  ...record,
  id: `record-${index + 1}`,
  data: { name: `Record ${index + 1}` },
}))

async function withTypeCatalog(page: Page) {
  await api(page)
  await page.route('**/api/v1/object-types', (route) =>
    route.fulfill({ json: { types } }),
  )
}

test('Previous recovers an empty last Records page and preserves history', async ({
  page,
}) => {
  await withTypeCatalog(page)
  const requests: URLSearchParams[] = []
  let release!: () => void
  const held = new Promise<void>((resolve) => {
    release = resolve
  })
  await page.route('**/api/v1/objects?**', async (route) => {
    const { searchParams } = new URL(route.request().url())
    requests.push(searchParams)
    const isLastPage = searchParams.get('offset') === '50'
    if (isLastPage) await held
    return route.fulfill({ json: { objects: isLastPage ? [] : fullPage } })
  })

  const main = page.getByRole('main')
  const rows = main.getByRole('link', { name: /^Record \d+$/ })
  const previous = main.getByRole('button', { name: 'Previous', exact: true })
  const next = main.getByRole('button', { name: 'Next', exact: true })
  const empty = main.getByText('No items found')
  try {
    await page.goto(`/explore/entities?space_id=${privateSpace}`)
    await main
      .getByRole('navigation')
      .getByRole('link', { name: 'Structured records' })
      .click()
    await expect(rows).toHaveCount(50)
    await next.click()
    await expect(main.getByLabel('Loading…')).toBeVisible()
    await expect(previous).toHaveCount(0)
    await expect(next).toHaveCount(0)
  } finally {
    release()
  }

  await expect(empty).toBeVisible()
  await expect(previous).toBeEnabled()
  await expect(next).toBeDisabled()
  await previous.click()
  await expect(rows).toHaveCount(50)
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('space_id') === privateSpace &&
      url.searchParams.get('offset') === '0',
  )
  await page.goBack()
  await expect(empty).toBeVisible()
  await expect(previous).toBeEnabled()
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('space_id') === privateSpace &&
      url.searchParams.get('offset') === '50',
  )
  await page.goForward()
  await expect(rows).toHaveCount(50)
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('space_id') === privateSpace &&
      url.searchParams.get('offset') === '0',
  )
  expect(requests.map((params) => params.get('offset'))).toEqual(
    expect.arrayContaining(['0', '50']),
  )
  for (const params of requests) {
    expect(params.get('space_id')).toBe(privateSpace)
    expect(params.get('type_name')).toBe('inventory')
  }
})

test('Italian Records deep link retains type and space when Previous reaches the first page', async ({
  page,
}) => {
  await page.addInitScript(() => localStorage.setItem('c0-language', 'it'))
  await page.setViewportSize({ width: 390, height: 900 })
  await withTypeCatalog(page)
  const requests: (string | null)[][] = []
  await page.route('**/api/v1/objects?**', (route) => {
    const { searchParams } = new URL(route.request().url())
    const offset = searchParams.get('offset')
    requests.push([
      searchParams.get('space_id'),
      searchParams.get('type_name'),
      offset,
    ])
    return route.fulfill({
      json: {
        objects: offset === '0' ? [{ ...record, type_name: 'supplies' }] : [],
      },
    })
  })

  const main = page.getByRole('main')
  const previous = main.getByRole('button', { name: 'Precedente', exact: true })
  await page.goto(
    `/explore/records?space_id=${privateSpace}&type=supplies&offset=17#main`,
  )
  await expect(main.getByText('Nessun elemento trovato')).toBeVisible()
  await expect(previous).toBeEnabled()
  await expect(
    main.getByRole('button', { name: 'Successivo', exact: true }),
  ).toBeDisabled()
  await previous.press('Enter')
  await expect(main.getByRole('link', { name: 'Fixture record' })).toBeVisible()
  await expect(previous).toBeDisabled()
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('space_id') === privateSpace &&
      url.searchParams.get('type') === 'supplies' &&
      url.searchParams.get('offset') === '0' &&
      url.hash === '#main',
  )
  expect(requests).toEqual([
    [privateSpace, 'supplies', '17'],
    [privateSpace, 'supplies', '0'],
  ])
})

test('an empty first Records page has no pagination', async ({ page }) => {
  await withTypeCatalog(page)
  await page.route('**/api/v1/objects?**', (route) =>
    route.fulfill({ json: { objects: [] } }),
  )
  await page.goto(`/explore/records?space_id=${privateSpace}`)
  const main = page.getByRole('main')
  await expect(main.getByText('No items found')).toBeVisible()
  await expect(
    main.getByRole('button', { name: /^(Previous|Next)$/ }),
  ).toHaveCount(0)
})

test('Records pagination clears when access to the selected space is lost', async ({
  page,
}) => {
  await withTypeCatalog(page)
  const requests: (string | null)[][] = []
  let revoked = false
  await page.route('**/api/v1/spaces?**', (route) =>
    route.fulfill({
      json: {
        spaces: [
          { id: shared, name: 'Shared', shared: true, role: 'reader' },
          ...(revoked
            ? []
            : [
                {
                  id: privateSpace,
                  name: 'Protected',
                  shared: false,
                  role: 'reader',
                },
              ]),
        ],
      },
    }),
  )
  await page.route('**/api/v1/objects?**', (route) => {
    const { searchParams } = new URL(route.request().url())
    const offset = searchParams.get('offset')
    requests.push([searchParams.get('space_id'), offset])
    if (offset === '0') return route.fulfill({ json: { objects: fullPage } })
    revoked = true
    return route.fulfill({ status: 403, json: { detail: 'permission_denied' } })
  })

  await page.goto(`/explore/records?space_id=${privateSpace}`)
  const main = page.getByRole('main')
  const rows = main.getByRole('link', { name: /^Record \d+$/ })
  await expect(rows).toHaveCount(50)
  await main.getByRole('button', { name: 'Next', exact: true }).click()
  await expect(
    page.getByText('You do not have access to this space.', { exact: false }),
  ).toBeVisible()
  await expect(rows).toHaveCount(0)
  await expect(
    main.getByRole('button', { name: /^(Previous|Next)$/ }),
  ).toHaveCount(0)
  await expect(page).toHaveURL(
    (url) =>
      url.searchParams.get('space_id') === privateSpace &&
      url.searchParams.get('offset') === '50',
  )
  expect(requests).toEqual([
    [privateSpace, '0'],
    [privateSpace, '50'],
  ])
})

for (const lastOffset of [100_000, 99_975]) {
  test(`Records stops at the last reachable full page from offset ${lastOffset - 50}`, async ({
    page,
  }) => {
    await withTypeCatalog(page)
    const requests: (string | null)[][] = []
    const previousOffset = lastOffset - 50
    await page.route('**/api/v1/objects?**', (route) => {
      const { searchParams } = new URL(route.request().url())
      const offset = searchParams.get('offset')
      requests.push([
        searchParams.get('space_id'),
        searchParams.get('type_name'),
        offset,
      ])
      if (Number(offset) > 100_000)
        return route.fulfill({
          status: 422,
          json: { detail: 'invalid_paging' },
        })
      return route.fulfill({ json: { objects: fullPage } })
    })

    const main = page.getByRole('main')
    const rows = main.getByRole('link', { name: /^Record \d+$/ })
    const previous = main.getByRole('button', { name: 'Previous', exact: true })
    const next = main.getByRole('button', { name: 'Next', exact: true })

    await page.goto(
      `/explore/records?space_id=${privateSpace}&type=inventory&offset=${previousOffset}`,
    )
    await expect(rows).toHaveCount(50)
    await next.click()
    await expect(page).toHaveURL(
      (url) =>
        url.searchParams.get('space_id') === privateSpace &&
        url.searchParams.get('type') === 'inventory' &&
        url.searchParams.get('offset') === String(lastOffset),
    )
    await expect(rows).toHaveCount(50)
    await expect(next).toBeDisabled()
    await expect(previous).toBeEnabled()
    await previous.click()
    await expect(page).toHaveURL(
      (url) =>
        url.searchParams.get('space_id') === privateSpace &&
        url.searchParams.get('type') === 'inventory' &&
        url.searchParams.get('offset') === String(previousOffset),
    )
    await expect(rows).toHaveCount(50)
    await expect(next).toBeEnabled()
    expect(requests.slice(0, 2)).toEqual([
      [privateSpace, 'inventory', String(previousOffset)],
      [privateSpace, 'inventory', String(lastOffset)],
    ])
    for (const [space, type, offset] of requests) {
      expect(space).toBe(privateSpace)
      expect(type).toBe('inventory')
      expect([String(previousOffset), String(lastOffset)]).toContain(offset)
    }
  })
}
