import { expect, test } from '@playwright/test'
import { api, shared } from './fixtures'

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
