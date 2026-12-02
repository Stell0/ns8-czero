import { expect, test } from '@playwright/test'
import { api, shared } from './fixtures'

const foreign = '33333333-3333-4333-8333-333333333333'
const local = Array.from({ length: 100 }, (_, index) => ({
  id: `00000000-0000-4000-8000-${index.toString(16).padStart(12, '0')}`,
  name: `Local ${index}`,
  shared: index === 0,
  role: 'reader',
  revision: 1,
}))
local[0] = { ...local[0]!, id: shared, name: 'Shared' }
const foreignRow = {
  id: foreign,
  name: 'Other account only',
  shared: false,
  role: 'reader',
  revision: 1,
}

for (const changedPage of [0, 100]) {
  test(`catalogue rejects another browser session at offset ${changedPage}`, async ({
    page,
  }) => {
    await api(page)
    await page.route('**/api/v1/me', (route) =>
      route.fulfill({
        json: {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'session-a',
        },
      }),
    )
    let round = 0
    const markers: string[] = []
    await page.route('**/api/v1/spaces?**', (route) => {
      const offset = Number(
        new URL(route.request().url()).searchParams.get('offset'),
      )
      if (offset === 0) round++
      const marker = route.request().headers()['x-c0-session-match']
      markers.push(marker || '')
      const changed = round === 1 && offset === changedPage
      // Mirror the real REST boundary: older clients without a marker can
      // receive the other session's rows; bound requests are rejected.
      if (changed && marker && marker !== 'session-b')
        return route.fulfill({
          status: 409,
          json: { detail: 'session_changed' },
        })
      let spaces = [local[0]]
      if (changed) {
        spaces =
          offset === 0
            ? [local[0], foreignRow]
            : [foreignRow, ...local.slice(1)]
      } else if (changedPage === 100) {
        spaces = offset === 0 ? local : [{ ...local[1]!, name: 'Last local' }]
      }
      return route.fulfill({ json: { spaces } })
    })
    await page.goto(`/?space_id=${foreign}`)
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(
      page.getByRole('button', { name: 'Knowledge space Other account only' }),
    ).toHaveCount(0)
    await expect(
      page.getByRole('main').getByRole('link', { name: 'Browse sources' }),
    ).toHaveCount(0)
    await page
      .locator('header')
      .getByRole('button', { name: /Knowledge space/ })
      .click()
    await expect(
      page.getByRole('option', { name: 'Other account only' }),
    ).toHaveCount(0)
    expect(round).toBe(2)
    expect(markers.every((marker) => marker === 'session-a')).toBe(true)
  })
}

test('stable browser session publishes a complete 100 plus 1 catalogue', async ({
  page,
}) => {
  await api(page)
  const marker = 'session-a'
  const last = {
    ...foreignRow,
    id: '44444444-4444-4444-8444-444444444444',
    name: 'Last local',
  }
  await page.route('**/api/v1/me', (route) =>
    route.fulfill({
      json: {
        id: 'account-a',
        username: 'Alice',
        role: 'reader',
        csrf_token: marker,
      },
    }),
  )
  const seen: number[] = []
  await page.route('**/api/v1/spaces?**', (route) => {
    expect(route.request().headers()['x-c0-session-match']).toBe(marker)
    const offset = Number(
      new URL(route.request().url()).searchParams.get('offset'),
    )
    seen.push(offset)
    return route.fulfill({
      json: {
        spaces: offset === 0 ? local : [last],
      },
    })
  })
  await page.goto(`/?space_id=${last.id}`)
  await expect(
    page.getByRole('button', { name: 'Knowledge space Last local' }),
  ).toBeVisible()
  expect(seen).toEqual([0, 100])
})
