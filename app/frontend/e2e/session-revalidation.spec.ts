import { expect, test } from '@playwright/test'
import { api, privateSpace } from './fixtures'

const selected = {
  id: privateSpace,
  name: 'Protected',
  shared: false,
  role: 'reader',
  revision: 1,
}
const otherSession = { ...selected, name: 'Other session only', revision: 2 }
const cookie = (value: string) => ({
  name: 'c0_session',
  value,
  url: 'http://127.0.0.1:4173',
})

test('ready-state verification rejects a selected-space reply from another session', async ({
  page,
}) => {
  await api(page)
  await page.context().addCookies([cookie('a')])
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
  let switched = false
  const markers: string[] = []
  await page.route(`**/api/v1/spaces/${privateSpace}`, async (route) => {
    if (!switched) return route.fulfill({ json: selected })
    const headers = route.request().headers()
    expect(headers.cookie).toContain('c0_session=b')
    const marker = headers['x-c0-session-match'] || ''
    markers.push(marker)
    // Mirror the signed REST boundary when the detail request sees session B.
    if (marker && marker !== 'session-b') {
      await page.context().addCookies([cookie('a')])
      return route.fulfill({
        status: 409,
        json: { detail: 'session_changed' },
      })
    }
    return route.fulfill({ json: otherSession })
  })
  await page.goto(`/?space_id=${privateSpace}`)
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
  switched = true
  await page.context().addCookies([cookie('b')])
  const detail = page.waitForRequest(`**/api/v1/spaces/${privateSpace}`)
  await page.evaluate(() =>
    document.dispatchEvent(new Event('visibilitychange')),
  )
  await detail
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
  await expect(
    page.getByRole('button', { name: 'Knowledge space Other session only' }),
  ).toHaveCount(0)
  expect(markers).toEqual(['session-a'])
})

test('stable session refreshes selected-space metadata', async ({ page }) => {
  await api(page)
  const markers: string[] = []
  await page.route(`**/api/v1/spaces/${privateSpace}`, (route) => {
    markers.push(route.request().headers()['x-c0-session-match'] || '')
    return route.fulfill({
      json: { ...selected, name: 'Updated Protected', revision: 2 },
    })
  })
  await page.goto(`/?space_id=${privateSpace}`)
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
  await page.evaluate(() =>
    document.dispatchEvent(new Event('visibilitychange')),
  )
  await expect(
    page.getByRole('button', { name: 'Knowledge space Updated Protected' }),
  ).toBeVisible()
  expect(markers).toEqual(['fixture-csrf'])
})

test('a coherent new session rebinds the selected space', async ({ page }) => {
  await api(page)
  let current = 'a'
  const markers: string[] = []
  await page.route('**/api/v1/me', (route) =>
    route.fulfill({
      json: {
        id: `account-${current}`,
        username: current === 'a' ? 'Alice' : 'Bob',
        role: 'reader',
        csrf_token: `session-${current}`,
      },
    }),
  )
  await page.route('**/api/v1/spaces?**', (route) => {
    markers.push(route.request().headers()['x-c0-session-match'] || '')
    return route.fulfill({
      json: {
        spaces: [
          {
            ...selected,
            name: current === 'a' ? 'Protected' : 'Bob space',
          },
        ],
      },
    })
  })
  await page.route(`**/api/v1/spaces/${privateSpace}`, (route) => {
    const marker = route.request().headers()['x-c0-session-match'] || ''
    if (marker && marker !== `session-${current}`)
      return route.fulfill({ status: 409, json: { detail: 'session_changed' } })
    return route.fulfill({
      json: { ...selected, name: current === 'a' ? 'Protected' : 'Bob space' },
    })
  })
  await page.goto(`/?space_id=${privateSpace}`)
  await expect(
    page.getByRole('button', { name: 'Knowledge space Protected' }),
  ).toBeVisible()
  current = 'b'
  await page.evaluate(() =>
    document.dispatchEvent(new Event('visibilitychange')),
  )
  await expect(
    page.getByRole('button', { name: 'Knowledge space Bob space' }),
  ).toBeVisible()
  expect(markers).toEqual(['session-a', 'session-b'])
})
