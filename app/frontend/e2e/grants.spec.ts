import { expect, test } from '@playwright/test'
import { api, privateSpace } from './fixtures'

const alice = 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
const bob = 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb'

test('unchanged grants cannot be saved', async ({ page }) => {
  await api(page, 'admin')
  let saves = 0
  await page.route('**/access/accounts?**', (route) =>
    route.fulfill({
      json: {
        accounts: [
          { id: alice, username: 'Alice', role: 'editor', is_owner: false },
        ],
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants?**`, (route) =>
    route.fulfill({ json: { grants: [] } }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/${alice}`, (route) => {
    saves++
    return route.fulfill({ json: { role: null, revision: 1 } })
  })
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  const row = page.getByRole('listitem').filter({ hasText: 'Alice' })
  const save = row.getByRole('button', { name: 'Save access' })
  await expect(save).toBeDisabled()
  await save.press('Enter')
  expect(saves).toBe(0)
})

test('a dirty grant keeps its original revision across another save', async ({
  page,
}) => {
  await api(page, 'admin')
  let aliceRevision = 0
  const writes: { account: string; expected_revision: number }[] = []
  await page.route('**/access/accounts?**', (route) =>
    route.fulfill({
      json: {
        accounts: [
          { id: alice, username: 'Alice', role: 'editor', is_owner: false },
          { id: bob, username: 'Bob', role: 'editor', is_owner: false },
        ],
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants?**`, (route) =>
    route.fulfill({
      json: {
        grants: aliceRevision
          ? [{ account_id: alice, role: 'editor', revision: aliceRevision }]
          : [],
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/*`, (route) => {
    const body = route.request().postDataJSON()
    const account = route.request().url().split('/').at(-1)!
    writes.push({ account, expected_revision: body.expected_revision })
    if (account === alice) {
      if (body.expected_revision !== aliceRevision)
        return route.fulfill({
          status: 409,
          json: { detail: 'space_conflict' },
        })
      return route.fulfill({
        json: { account_id: alice, role: body.role, revision: 2 },
      })
    }
    aliceRevision = 1 // Another administrator changed Alice while Bob was saved.
    return route.fulfill({
      json: { account_id: bob, role: body.role, revision: 1 },
    })
  })
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  const aliceRow = page.getByRole('listitem').filter({ hasText: 'Alice' })
  const bobRow = page.getByRole('listitem').filter({ hasText: 'Bob' })
  await aliceRow.getByRole('button', { name: /Alice/ }).click()
  await page.getByRole('option', { name: 'Read', exact: true }).click()
  await bobRow.getByRole('button', { name: /Bob/ }).click()
  await page.getByRole('option', { name: 'Read', exact: true }).click()
  await bobRow.getByRole('button', { name: 'Save access' }).click()
  await expect.poll(() => writes.length).toBe(1)
  await aliceRow.getByRole('button', { name: 'Save access' }).click()
  await expect.poll(() => writes.length).toBe(2)
  expect(writes).toEqual([
    { account: bob, expected_revision: 0 },
    { account: alice, expected_revision: 0 },
  ])
  await expect(page.getByRole('alert')).toContainText('This item changed')
})
