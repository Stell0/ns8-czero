import { expect, test, type Page } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

for (const theme of ['light', 'dark']) {
  for (const width of [390, 1280]) {
    test(`administrator changes space audience: ${theme} ${width}`, async ({
      page,
    }, testInfo) => {
      await page.setViewportSize({ width, height: 844 })
      await page.addInitScript(
        (value) => localStorage.setItem('c0-theme', value),
        theme,
      )
      await api(page, 'admin')
      let readable = false
      let revision = 3
      let saves = 0
      let conflicts = 0
      let verified = 0
      await page.route('**/api/v1/spaces?**', (route) =>
        route.fulfill({
          json: {
            spaces: [
              {
                id: shared,
                name: 'Shared',
                shared: true,
                readable_by_all: true,
                role: 'admin',
                revision: 1,
              },
              {
                id: privateSpace,
                name: 'Documentation',
                shared: false,
                readable_by_all: readable,
                role: 'admin',
                revision,
              },
            ],
          },
        }),
      )
      await page.route('**/access/accounts?**', (route) =>
        route.fulfill({
          json: { accounts: [], has_more: false, next_cursor: null },
        }),
      )
      await page.route(
        `**/spaces/${privateSpace}/grants/selected?**`,
        (route) => route.fulfill({ json: { grants: [] } }),
      )
      await page.route(`**/spaces/${privateSpace}`, (route) => {
        verified++
        return route.fulfill({
          json: {
            id: privateSpace,
            name: 'Documentation',
            shared: false,
            readable_by_all: readable,
            role: 'admin',
            revision,
          },
        })
      })
      await page.route(`**/spaces/${privateSpace}/access`, (route) => {
        const body = route.request().postDataJSON()
        if (body.expected_revision !== revision) {
          expect(body.expected_revision).toBe(revision - 1)
          conflicts++
          return route.fulfill({
            status: 409,
            json: { detail: 'space_conflict' },
          })
        }
        expect(body.idempotency_key).toBeTruthy()
        expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
        readable = body.readable_by_all
        revision++
        saves++
        return route.fulfill({
          json: { id: privateSpace, readable_by_all: readable, revision },
        })
      })
      await page.goto(`/admin/spaces?space_id=${privateSpace}`)
      await page
        .getByRole('button', { name: /^Who can read/ })
        .last()
        .click()
      await page
        .getByRole('option', { name: 'All signed-in users', exact: true })
        .click()
      const save = page.getByRole('button', {
        name: 'Save audience',
        exact: true,
      })
      await save.focus()
      await save.press('Enter')
      await expect.poll(() => saves).toBe(1)
      await expect(
        page.getByText(
          'You can read this space because it is available to all signed-in users.',
        ),
      ).toBeVisible()
      await page.screenshot({ path: testInfo.outputPath('audience.png') })
      await page
        .getByRole('button', { name: /^Who can read/ })
        .last()
        .click()
      await page
        .getByRole('option', { name: 'Selected people', exact: true })
        .click()
      revision++
      readable = false
      await page.evaluate(() =>
        document.dispatchEvent(new Event('visibilitychange')),
      )
      await expect.poll(() => verified).toBeGreaterThan(0)
      await expect(
        page.getByText(
          'You can read this space because it is available to all signed-in users.',
        ),
      ).toHaveCount(0)
      await expect(
        page.getByRole('button', { name: /^Who can read/ }).last(),
      ).toContainText('Selected people')
      await save.click()
      await expect.poll(() => conflicts).toBe(1)
      expect(saves).toBe(1)

      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true)
    })
  }
}

const firstAccount = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
const secondAccount = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'
const newSpace = 'cccccccc-cccc-4ccc-8ccc-cccccccccccc'
const readByAll =
  'You can read this space because it is available to all signed-in users.'

async function policyFixture(page: Page) {
  await api(page, 'admin')
  const state = { readable: false, revision: 3 }
  const space = () => ({
    id: privateSpace,
    name: 'Documentation',
    shared: false,
    readable_by_all: state.readable,
    revision: state.revision,
    role: 'admin',
  })
  await page.route('**/api/v1/spaces?**', (route) =>
    route.fulfill({
      json: {
        spaces: [space(), { ...space(), id: newSpace, name: 'New space' }],
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}`, (route) =>
    route.fulfill({ json: space() }),
  )
  await page.route('**/access/accounts?**', (route) => {
    const after = new URL(route.request().url()).searchParams.get('after')
    return route.fulfill({
      json: {
        accounts: [
          {
            id: after ? secondAccount : firstAccount,
            username: after ? 'Bob' : 'Alice',
            role: 'editor',
            is_owner: false,
          },
        ],
        has_more: !after,
        next_cursor: after ? null : firstAccount,
      },
    })
  })
  await page.route(`**/spaces/${privateSpace}/grants/selected?**`, (route) =>
    route.fulfill({
      json: {
        grants: new URL(route.request().url()).searchParams.has(
          'account_ids',
          secondAccount,
        )
          ? [{ account_id: secondAccount, role: null, revision: 6 }]
          : [],
      },
    }),
  )
  return state
}

async function selectAudience(page: Page, name: string) {
  await page
    .getByRole('button', { name: /^Who can read/ })
    .last()
    .click()
  await page.getByRole('option', { name, exact: true }).click()
}

test('audience refresh preserves the grant page, draft and original revision', async ({
  page,
}) => {
  const state = await policyFixture(page)
  let grantRevision: number | undefined
  await page.route(`**/spaces/${privateSpace}/access`, (route) => {
    state.readable = true
    state.revision++
    return route.fulfill({
      json: {
        id: privateSpace,
        readable_by_all: true,
        revision: state.revision,
      },
    })
  })
  await page.route(
    `**/spaces/${privateSpace}/grants/${secondAccount}`,
    (route) => {
      const body = route.request().postDataJSON()
      grantRevision = body.expected_revision
      return route.fulfill({
        json: { account_id: secondAccount, role: body.role, revision: 7 },
      })
    },
  )
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  await page.getByRole('button', { name: 'Next', exact: true }).click()
  const row = page.getByRole('listitem').filter({ hasText: 'Bob' })
  const choice = row.getByRole('button', { name: /Bob/ })
  await choice.click()
  await page.getByRole('option', { name: 'Read', exact: true }).click()
  await selectAudience(page, 'All signed-in users')
  await page.getByRole('button', { name: 'Save audience' }).click()
  await expect(page.getByText(readByAll)).toBeVisible()
  await expect(choice).toContainText('Read')
  await row.getByRole('button', { name: 'Save access' }).click()
  await expect.poll(() => grantRevision).toBe(6)
})

for (const lost of [false, true]) {
  test(`audience save advances its revision after ${lost ? 'replaying a lost response' : 'a delayed response'}`, async ({
    page,
  }) => {
    const state = await policyFixture(page)
    const writes: {
      expected_revision: number
      idempotency_key: string
      readable_by_all: boolean
    }[] = []
    let firstResult:
      { id: string; readable_by_all: boolean; revision: number } | undefined
    const firstResponse = Promise.withResolvers<void>()
    await page.route(`**/spaces/${privateSpace}/access`, async (route) => {
      const body = route.request().postDataJSON()
      writes.push(body)
      if (firstResult && body.idempotency_key === writes[0].idempotency_key)
        return route.fulfill({ json: firstResult })
      if (body.expected_revision !== state.revision)
        return route.fulfill({
          status: 409,
          json: { detail: 'space_conflict' },
        })
      state.readable = body.readable_by_all
      state.revision++
      const result = {
        id: privateSpace,
        readable_by_all: state.readable,
        revision: state.revision,
      }
      if (writes.length === 1) {
        firstResult = result
        await firstResponse.promise
        if (lost) return route.abort()
      }
      return route.fulfill({ json: result })
    })
    await page.goto(`/admin/spaces?space_id=${privateSpace}`)
    await selectAudience(page, 'All signed-in users')
    const save = page.getByRole('button', { name: 'Save audience' })
    await save.click()
    try {
      await expect.poll(() => state.revision).toBe(4)
      await page.evaluate(() =>
        document.dispatchEvent(new Event('visibilitychange')),
      )
      await expect(page.getByText(readByAll)).toBeVisible()
    } finally {
      firstResponse.resolve()
    }
    await expect(save).toBeEnabled()
    if (lost) {
      await save.click()
      await expect.poll(() => writes.length).toBe(2)
      await expect(save).toBeEnabled()
      expect(writes[1]).toEqual(writes[0])
    }
    await selectAudience(page, 'Selected people')
    await save.click()
    await expect.poll(() => writes.length).toBe(lost ? 3 : 2)
    expect(writes.at(-1)).toMatchObject({
      readable_by_all: false,
      expected_revision: 4,
    })
    await expect(page.getByText(readByAll)).toHaveCount(0)
  })
}

for (const edit of ['audience', 'grant']) {
  test(`a delayed create preserves a newer ${edit} draft`, async ({ page }) => {
    await policyFixture(page)
    const posted = Promise.withResolvers<void>()
    const response = Promise.withResolvers<void>()
    const creationKeys: string[] = []
    await page.route('**/api/v1/spaces', async (route) => {
      creationKeys.push(route.request().postDataJSON().idempotency_key)
      posted.resolve()
      await response.promise
      return route.fulfill({ status: 201, json: { id: newSpace } })
    })
    await page.goto(`/admin/spaces?space_id=${privateSpace}`)
    const create = page.getByRole('button', { name: 'Create space' })
    await page.getByRole('textbox', { name: 'Name' }).fill('New space')
    await create.click()
    const audience = page.getByRole('button', { name: /^Who can read/ }).last()
    const row = page.getByRole('listitem').filter({ hasText: 'Alice' })
    try {
      await posted.promise
      if (edit === 'audience') {
        await selectAudience(page, 'All signed-in users')
      } else {
        await row.getByRole('button', { name: /Alice/ }).click()
        await page.getByRole('option', { name: 'Read', exact: true }).click()
      }
    } finally {
      response.resolve()
    }
    await expect(create).toBeEnabled()
    await expect(page).toHaveURL(new RegExp(`space_id=${privateSpace}$`))
    if (edit === 'audience')
      await expect(audience).toContainText('All signed-in users')
    else
      await expect(
        row.getByRole('button', { name: 'Save access' }),
      ).toBeEnabled()
    await create.click()
    await expect(page).toHaveURL(new RegExp(`space_id=${newSpace}$`))
    expect(creationKeys).toEqual([creationKeys[0], creationKeys[0]])
  })
}
