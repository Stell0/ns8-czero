import { expect, test, type Page } from '@playwright/test'
import { api, shared, privateSpace } from './fixtures'
const schema = {
  type: 'object',
  properties: {
    title: { type: 'string' },
    score: { type: 'integer' },
    ratio: { type: 'number' },
    notes: { type: 'string' },
    nested: {
      type: 'array',
      items: { type: 'object', properties: { text: { type: 'string' } } },
    },
  },
}
const definition = { name: 'fixture_records', label: 'Fixture records', schema }

async function mockFilteredRecords(page: Page) {
  await api(page)
  await page.route('**/api/v1/object-types/fixture_records', (route) =>
    route.fulfill({ json: definition }),
  )
  await page.route('**/api/v1/objects?**', (route) => {
    const params = new URL(route.request().url()).searchParams
    expect(params.get('space_id')).toBe(shared)
    return route.fulfill({
      json: {
        objects: [
          {
            id: 'filtered-record',
            revision: 1,
            tags: [],
            data: {
              title: `Results for ${params.get('where')} ${params.get('tag') ?? 'any tag'}`,
            },
          },
        ],
      },
    })
  })
}

test('keeps exact signed integer filters and rejects unsafe input', async ({
  page,
}) => {
  await mockFilteredRecords(page)
  await page.goto(`/tables/fixture_records?space_id=${shared}`)
  await page.getByRole('button', { name: 'Filter field All records' }).click()
  await page.getByRole('option', { name: 'Score', exact: true }).click()
  const value = page.getByRole('textbox', {
    name: 'Exact value (booleans: true or false)',
    exact: true,
  })
  const apply = page.getByRole('button', { name: 'Apply filters', exact: true })
  for (const integer of [
    '9007199254740990',
    '9007199254740991',
    '-9007199254740990',
    '-9007199254740991',
  ]) {
    const where = `{"score":${integer}}`
    await value.fill(integer)
    await apply.click()
    await expect(page).toHaveURL(
      (url) => url.searchParams.get('where') === where,
    )
    await expect(page.getByText(`Results for ${where} any tag`)).toBeVisible()
  }
  const saved = page.url()
  const unsupported = [
    '9007199254740993',
    '9007199254740992',
    '-9007199254740993',
    '-9007199254740992',
    '1.0000000000000001',
  ]
  for (const integer of unsupported) {
    await value.fill(integer)
    await apply.click()
    await expect(
      page.getByText(
        'Enter a whole number from -9007199254740991 to 9007199254740991.',
        { exact: true },
      ),
    ).toBeVisible()
    await expect(value).toBeFocused()
    await expect(page).toHaveURL(saved)
    await expect(
      page.getByText('Results for {"score":-9007199254740991} any tag'),
    ).toBeVisible()
  }
})

test('restores applied scalar and tag controls through filter history', async ({
  page,
}) => {
  await mockFilteredRecords(page)
  const where = '{"score":0}'
  await page.goto(
    `/tables/fixture_records?space_id=${shared}&where=${encodeURIComponent(where)}&tag=old`,
  )
  const value = page.getByRole('textbox', {
    name: 'Exact value (booleans: true or false)',
    exact: true,
  })
  const tag = page.getByRole('textbox', { name: 'Tag', exact: true })
  const check = async (label: string, expectedWhere: string | null) => {
    await expect(page).toHaveURL(
      (url) =>
        url.searchParams.get('where') === expectedWhere &&
        (url.searchParams.get('tag') ?? '') === label,
    )
    await expect(
      page.getByRole('button', {
        name: expectedWhere ? 'Filter field Score' : 'Filter field All records',
      }),
    ).toBeVisible()
    await expect(value).toHaveValue(expectedWhere ? '0' : '')
    await expect(tag).toHaveValue(label)
    await expect(
      page.getByText(
        `Results for ${expectedWhere ?? '{}'} ${label || 'any tag'}`,
      ),
    ).toBeVisible()
  }
  await check('old', where)
  await tag.fill('new')
  await page.getByRole('button', { name: 'Apply filters', exact: true }).click()
  await check('new', where)
  await page.getByRole('button', { name: 'Reset filters', exact: true }).click()
  await check('', null)
  await page.goBack()
  await check('new', where)
  await page.goBack()
  await check('old', where)
  await page.goForward()
  await check('new', where)
  await page.goForward()
  await check('', null)
})

test('preserves finite decimal text and rejects unsafe number filters', async ({
  page,
}) => {
  await mockFilteredRecords(page)
  const where = '{"ratio":1.25}'
  await page.goto(
    `/tables/fixture_records?space_id=${shared}&where=${encodeURIComponent(where)}`,
  )
  const value = page.getByRole('textbox', {
    name: 'Exact value (booleans: true or false)',
    exact: true,
  })
  const apply = page.getByRole('button', { name: 'Apply filters', exact: true })
  await expect(value).toHaveValue('1.25')
  const before = page.url()
  await value.fill('9007199254740993')
  await apply.click()
  await expect(
    page.getByText(
      'Enter a finite decimal number. Whole numbers must be from -9007199254740991 to 9007199254740991.',
      { exact: true },
    ),
  ).toBeVisible()
  await expect(page).toHaveURL(before)
  await expect(page.getByText(`Results for ${where} any tag`)).toBeVisible()

  const decimal = '2.1250000000000001'
  const exact = `{"ratio":${decimal}}`
  await value.fill(decimal)
  await apply.click()
  await expect(page).toHaveURL((url) => url.searchParams.get('where') === exact)
  await expect(value).toHaveValue(decimal)
  await expect(page.getByText(`Results for ${exact} any tag`)).toBeVisible()
})

for (const where of [
  '{"score":9007199254740993}',
  '{"score":0,"title":"Row"}',
  '{"ratio":9007199254740993}',
  '{"title":"a\\nb"}',
  '{"title":"a\\rb"}',
])
  test(`keeps a deep-link predicate that the form cannot edit: ${where}`, async ({
    page,
  }) => {
    await mockFilteredRecords(page)
    await page.goto(
      `/tables/fixture_records?space_id=${shared}&where=${encodeURIComponent(where)}`,
    )
    await expect(page.getByText(`Results for ${where} any tag`)).toBeVisible()
    await expect(
      page.getByRole('button', { name: 'Filter field All records' }),
    ).toBeVisible()
    await expect(
      page.getByRole('textbox', {
        name: 'Exact value (booleans: true or false)',
        exact: true,
      }),
    ).toHaveValue('')
    await page.getByRole('textbox', { name: 'Tag', exact: true }).fill('new')
    await page
      .getByRole('button', { name: 'Apply filters', exact: true })
      .click()
    await expect(page).toHaveURL(
      (url) =>
        url.searchParams.get('where') === where &&
        url.searchParams.get('tag') === 'new',
    )
    await expect(page.getByText(`Results for ${where} new`)).toBeVisible()
  })

for (const theme of ['light', 'dark'])
  test(`discovers records without Wiki pages and browses schema tables: ${theme}`, async ({
    page,
  }, testInfo) => {
    await api(page)
    await page.addInitScript(
      (theme) => localStorage.setItem('c0-theme', theme),
      theme,
    )
    await page.route('**/api/v1/wiki/pages?**', (route) =>
      route.fulfill({ json: { pages: [] } }),
    )
    await page.route('**/api/v1/object-types?**', (route) => {
      expect(new URL(route.request().url()).searchParams.get('space_id')).toBe(
        shared,
      )
      return route.fulfill({ json: { types: [definition] } })
    })
    await page.route('**/api/v1/object-types/fixture_records', (route) =>
      route.fulfill({ json: definition }),
    )
    await page.route('**/api/v1/objects?**', (route) => {
      const params = new URL(route.request().url()).searchParams
      expect(params.get('space_id')).toBe(shared)
      const offset = Number(params.get('offset'))
      const count = offset ? 1 : 50
      return route.fulfill({
        json: {
          objects: Array.from({ length: count }, (_, i) => ({
            id: `record-${offset + i}`,
            type_name: definition.name,
            revision: 1,
            created_at: '2026-01-01',
            updated_at: '2026-01-01',
            tags: [],
            data: {
              title: `Row ${offset + i}`,
              score: i,
              notes: '<img src=x onerror=alert(1)>',
              nested: [{ text: 'Nested content' }],
            },
          })),
        },
      })
    })
    await page.goto(`/?space_id=${shared}`)
    await page
      .getByRole('link', { name: 'Fixture records', exact: true })
      .click()
    await expect(
      page.getByRole('grid', { name: 'Fixture records' }),
    ).toBeVisible()
    await page
      .getByRole('button', { name: 'Filter field All records', exact: true })
      .click()
    await page.getByRole('option', { name: 'Score', exact: true }).click()
    const filterValue = page.getByRole('textbox', {
      name: 'Exact value (booleans: true or false)',
      exact: true,
    })
    await filterValue.fill('3')
    await page
      .getByRole('button', { name: 'Apply filters', exact: true })
      .click()
    await expect(page).toHaveURL(
      (url) => JSON.parse(url.searchParams.get('where') || '{}').score === 3,
    )
    await page
      .getByRole('button', { name: 'Reset filters', exact: true })
      .click()
    await expect(filterValue).toHaveValue('')
    await expect(page).toHaveURL((url) => !url.searchParams.has('where'))
    await page.getByRole('button', { name: 'Score', exact: true }).click()
    await expect(page).toHaveURL(/sort=score/)
    await page.getByRole('button', { name: 'Next', exact: true }).click()
    await expect(
      page.getByText('Row 50', { exact: true }).first(),
    ).toBeVisible()
    await page.goBack()
    await expect(page.getByText('Row 0', { exact: true }).first()).toBeVisible()
    const details = page.getByRole('button', {
      name: 'Details · record-0',
      exact: true,
    })
    await expect(details).toHaveText('Details')
    await details.focus()
    await page.keyboard.press('Enter')
    await expect(
      page.getByText('Nested content', { exact: true }).first(),
    ).toBeVisible()
    await expect(page.locator('img')).toHaveCount(0)
    await page.getByRole('button', { name: 'Close', exact: true }).click()
    await page.setViewportSize({ width: 390, height: 844 })
    await page.screenshot({ path: testInfo.outputPath('mobile.png') })
    await expect(
      page.getByText('Row 0', { exact: true }).first().first(),
    ).toBeVisible()
  })
test('clears a table when switching to an inaccessible space', async ({
  page,
}) => {
  await api(page)
  await page.route('**/api/v1/object-types/fixture_records', (route) =>
    route.fulfill({ json: definition }),
  )
  await page.route('**/api/v1/objects?**', (route) => {
    const allowed =
      new URL(route.request().url()).searchParams.get('space_id') === shared
    return route.fulfill(
      allowed
        ? {
            json: {
              objects: [
                {
                  id: 'private-record',
                  revision: 1,
                  tags: [],
                  data: { title: 'Original space only' },
                },
              ],
            },
          }
        : { status: 403, json: { detail: 'permission_denied' } },
    )
  })
  await page.goto(`/tables/fixture_records?space_id=${shared}`)
  await expect(
    page.getByText('Original space only', { exact: true }).first(),
  ).toBeVisible()
  await page.goto(`/tables/fixture_records?space_id=${privateSpace}`)
  await expect(
    page.getByText('Original space only', { exact: true }),
  ).toHaveCount(0)
})

test('can return from an empty final collection page', async ({ page }) => {
  await api(page)
  await page.route('**/api/v1/object-types?**', (route) => {
    const offset = new URL(route.request().url()).searchParams.get('offset')
    return route.fulfill({
      json: {
        types:
          offset === '0'
            ? Array.from({ length: 50 }, (_, index) => ({
                ...definition,
                name: `fixture_${index}`,
                label: `Collection ${index}`,
              }))
            : [],
      },
    })
  })
  await page.goto(`/tables?space_id=${shared}`)
  await page.getByRole('button', { name: 'Next', exact: true }).click()
  await expect(page.getByText('No items found', { exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Previous', exact: true }).click()
  await expect(
    page.getByRole('link', { name: 'Collection 0', exact: true }),
  ).toBeVisible()
})

test('shows data columns for a schema containing only nested fields', async ({
  page,
}) => {
  await api(page)
  await page.route('**/api/v1/object-types/nested_only', (route) =>
    route.fulfill({
      json: {
        name: 'nested_only',
        label: 'Nested records',
        schema: {
          type: 'object',
          properties: {
            nested: {
              type: 'object',
              properties: { label: { type: 'string' } },
            },
          },
        },
      },
    }),
  )
  await page.route('**/api/v1/objects?**', (route) =>
    route.fulfill({
      json: {
        objects: [
          {
            id: 'nested-1',
            revision: 1,
            tags: [],
            data: { nested: { label: 'Nested only record' } },
          },
        ],
      },
    }),
  )
  await page.goto(`/tables/nested_only?space_id=${shared}`)
  await expect(
    page.getByRole('columnheader', { name: 'Nested', exact: true }),
  ).toBeVisible()
  await page.getByText('Object', { exact: true }).click()
  await expect(
    page.getByText('Nested only record', { exact: true }),
  ).toBeVisible()
})
