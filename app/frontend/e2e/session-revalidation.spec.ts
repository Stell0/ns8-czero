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

for (const superseded of [false, true]) {
  test(
    superseded
      ? 'an old sign-out failure leaves the new session ready'
      : 'the current sign-out failure remains visible',
    async ({ page }) => {
      await api(page)
      let replaced = false
      await page.route('**/api/v1/me', (route) =>
        route.fulfill({
          json: {
            id: replaced ? 'account-b' : 'account-a',
            username: replaced ? 'Bob' : 'Alice',
            role: 'reader',
            csrf_token: replaced ? 'session-b' : 'session-a',
          },
        }),
      )
      await page.route('**/api/v1/spaces?**', (route) =>
        route.fulfill({
          json: {
            spaces: [
              { ...selected, name: replaced ? 'Bob space' : 'Protected' },
            ],
          },
        }),
      )
      const release = Promise.withResolvers<void>()
      await page.route('**/auth/logout', async (route) => {
        await release.promise
        await route.fulfill({ status: 403, json: { detail: 'forbidden' } })
      })

      try {
        await page.goto(`/account?space_id=${privateSpace}`)
        const signOut = page.getByRole('button', {
          name: 'Sign out',
          exact: true,
        })
        await expect(page.getByText('Alice', { exact: true })).toBeVisible()
        const logout = page.waitForRequest('**/auth/logout')
        await signOut.click()
        const request = await logout
        expect(request.method()).toBe('POST')
        expect(request.headers()['x-c0-csrf']).toBe('session-a')
        await expect(page.getByText('Alice', { exact: true })).toHaveCount(0)
        if (superseded) {
          replaced = true
          await page
            .getByRole('button', { name: 'Reload', exact: true })
            .click()
          await expect(page.getByText('Bob', { exact: true })).toBeVisible()
        }

        const response = page.waitForResponse('**/auth/logout')
        release.resolve()
        expect((await response).status()).toBe(403)
        await page.waitForLoadState('networkidle')

        if (superseded) {
          await expect(page.getByText('Bob', { exact: true })).toBeVisible()
          await expect(
            page.getByRole('button', { name: 'Knowledge space Bob space' }),
          ).toBeVisible()
          await expect(signOut).toBeVisible()
          await expect(page.getByRole('alert')).toHaveCount(0)
        } else {
          await expect(page.getByRole('alert')).toContainText(
            'Check your connection and reload the page.',
          )
          await expect(signOut).toHaveCount(0)
        }
      } finally {
        release.resolve()
      }
    },
  )
}
