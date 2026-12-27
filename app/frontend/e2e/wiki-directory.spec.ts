import { expect, test, type Page, type Route } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

const directory = `/wiki?space_id=${privateSpace}`
const pageName = (index: number) => `Wiki page ${index}`

function slice(offset: number, size = 100) {
  return {
    pages: Array.from({ length: size }, (_, index) => {
      const number = offset + index
      return {
        id: `page-${number}`,
        slug: `page-${number}`,
        title: pageName(number),
        revision: 1,
        updated_at: '2026-01-01',
      }
    }),
  }
}

async function mockDirectory(
  page: Page,
  respond: (route: Route, offset: number) => Promise<void>,
) {
  await api(page)
  await page.route('**/api/v1/wiki/pages?**', (route) => {
    const params = new URL(route.request().url()).searchParams
    expect(params.get('space_id')).toBe(privateSpace)
    expect(params.get('limit')).toBe('100')
    return respond(route, Number(params.get('offset')))
  })
}

test('wiki directory keeps earlier pages and retries the failed slice', async ({
  page,
}) => {
  let unavailable = true
  const offsets: number[] = []
  let releaseRetry!: () => void
  const heldRetry = new Promise<void>((resolve) => {
    releaseRetry = resolve
  })
  await mockDirectory(page, async (route, offset) => {
    offsets.push(offset)
    if (offset === 100) {
      if (unavailable || offsets.length > 3)
        return route.fulfill({ status: 503, headers: { 'Retry-After': '60' } })
      await heldRetry
    }
    return route.fulfill({ json: slice(offset, offset === 0 ? 100 : 2) })
  })
  await page.goto(directory)
  const retained = page.getByRole('link', { name: pageName(0), exact: true })
  const more = page.getByRole('button', { name: 'Load more', exact: true })
  await expect(retained).toBeVisible()
  await more.click()
  await expect(page.getByRole('alert')).toBeVisible()
  await expect(retained).toBeVisible()
  await expect(page.getByRole('alert')).toContainText(
    'Could not load more Wiki pages.',
  )
  expect(offsets).toEqual([0, 100])

  unavailable = false
  const retry = page.getByRole('button', {
    name: 'Retry loading pages',
    exact: true,
  })
  try {
    await retry.click()
    await expect.poll(() => offsets).toEqual([0, 100, 100])
    const position = await retry.boundingBox()
    if (!position) throw new Error('Pending retry button is missing')
    await page.mouse.click(
      position.x + position.width / 2,
      position.y + position.height / 2,
    )
    await expect(retry).toBeDisabled()
    await expect(retained).toBeVisible()
  } finally {
    releaseRetry()
  }
  await expect(
    page.getByRole('link', { name: pageName(100), exact: true }),
  ).toBeVisible()
  await expect(retained).toBeVisible()
  await expect(page.getByRole('alert')).toHaveCount(0)
  await expect(more).toHaveCount(0)
  expect(offsets).toEqual([0, 100, 100])
})

test('wiki directory stops after a full slice at the maximum offset', async ({
  page,
}) => {
  const offsets: number[] = []
  await mockDirectory(page, (route, offset) => {
    offsets.push(offset)
    return route.fulfill({ json: slice(offset) })
  })
  await page.goto(directory)
  const more = page.getByRole('button', { name: 'Load more', exact: true })
  // Place the mounted view one slice before the Core limit before using normal paging.
  await more.evaluate((button) => {
    interface View {
      type: { __name?: string }
      parent: View | null
      setupState: { offset?: number }
    }
    let view = (button as Element & { __vueParentComponent?: View })
      .__vueParentComponent
    while (view && view.type.__name !== 'WikiView')
      view = view.parent ?? undefined
    if (!view || typeof view.setupState.offset !== 'number')
      throw new Error('Wiki directory state missing')
    view.setupState.offset = 99900
  })
  await expect(
    page.getByRole('link', { name: pageName(99900), exact: true }),
  ).toBeVisible()
  await more.click()
  await expect(
    page.getByRole('link', { name: pageName(100000), exact: true }),
  ).toBeVisible()
  await expect(
    page.getByRole('link', { name: pageName(99900), exact: true }),
  ).toBeVisible()
  await expect(more).toHaveCount(0)
  expect(offsets).toEqual([0, 99900, 100000])
})

test('wiki directory clears accumulated pages when the next slice loses access', async ({
  page,
}) => {
  let revoked = false
  await mockDirectory(page, (route, offset) => {
    if (offset === 0) return route.fulfill({ json: slice(offset) })
    revoked = true
    return route.fulfill({ status: 403, json: { detail: 'forbidden' } })
  })
  await page.route('**/api/v1/spaces?**', (route) => {
    const sharedSpace = {
      id: shared,
      name: 'Shared',
      shared: true,
      role: 'reader',
    }
    const protectedSpace = {
      id: privateSpace,
      name: 'Protected',
      shared: false,
      role: 'reader',
    }
    return route.fulfill({
      json: { spaces: revoked ? [sharedSpace] : [sharedSpace, protectedSpace] },
    })
  })

  await page.goto(directory)
  const retained = page.getByRole('link', { name: pageName(0), exact: true })
  await expect(retained).toBeVisible()
  await page.getByRole('button', { name: 'Load more', exact: true }).click()
  await expect(page.getByRole('alert')).toContainText(
    'You do not have access to this space.',
  )
  await expect(retained).toHaveCount(0)
  await expect(
    page.getByRole('button', { name: 'Retry loading pages', exact: true }),
  ).toHaveCount(0)
  await expect(page).toHaveURL(
    (url) => url.searchParams.get('space_id') === privateSpace,
  )
})
