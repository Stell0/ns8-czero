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
        has_more: false,
        next_cursor: null,
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/selected?**`, (route) =>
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
        has_more: false,
        next_cursor: null,
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/selected?**`, (route) =>
    route.fulfill({
      json: {
        grants: aliceRevision
          ? [{ account_id: alice, role: 'editor', revision: aliceRevision }]
          : [],
      },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/*`, (route) => {
    if (route.request().method() !== 'PUT') return route.fallback()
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

test('a later account keeps its grant and revision across pages', async ({
  page,
}) => {
  await api(page, 'admin')
  const accounts = Array.from({ length: 1001 }, (_, index) => {
    const id = `00000000-0000-4000-8000-${index.toString(16).padStart(12, '0')}`
    return {
      id,
      account_key: id,
      username: `Person ${index.toString().padStart(4, '0')}`,
      role: 'editor',
      is_owner: false,
    }
  })
  const last = accounts.at(-1)!
  let grantRole: string | null = 'reader'
  let revision = 7
  const fetched: string[][] = []
  const writes: { account: string; role: string | null; revision: number }[] =
    []
  await page.route('**/access/accounts?**', (route) => {
    const params = new URL(route.request().url()).searchParams
    if (!params.has('page_size'))
      return route.fulfill({ json: { accounts: accounts.slice(0, 1000) } })
    const limit = Number(params.get('page_size'))
    const after = params.get('after')
    const start = after
      ? accounts.findIndex((item) => item.account_key === after) + 1
      : 0
    const rows = accounts.slice(start, start + limit)
    const has_more = start + limit < accounts.length
    return route.fulfill({
      json: {
        accounts: rows,
        has_more,
        next_cursor: has_more ? rows.at(-1)!.account_key : null,
      },
    })
  })
  await page.route(`**/spaces/${privateSpace}/grants/selected?**`, (route) => {
    const ids = new URL(route.request().url()).searchParams.getAll(
      'account_ids',
    )
    fetched.push(ids)
    return route.fulfill({
      json: {
        grants: ids.includes(last.id)
          ? [{ account_id: last.id, role: grantRole, revision }]
          : [],
      },
    })
  })
  await page.route(`**/spaces/${privateSpace}/grants?**`, (route) =>
    route.fulfill({
      json: { grants: [{ account_id: last.id, role: grantRole, revision }] },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/${last.id}`, (route) => {
    const body = route.request().postDataJSON()
    writes.push({
      account: last.id,
      role: body.role,
      revision: body.expected_revision,
    })
    if (body.expected_revision !== revision)
      return route.fulfill({ status: 409, json: { detail: 'space_conflict' } })
    grantRole = body.role
    revision++
    return route.fulfill({
      json: { account_id: last.id, role: grantRole, revision },
    })
  })
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  const direct = await page.evaluate(async (path) => {
    const response = await fetch(path)
    return response.json()
  }, `/api/v1/spaces/${privateSpace}/grants?limit=100`)
  expect(direct.grants).toEqual([
    { account_id: last.id, role: 'reader', revision: 7 },
  ])
  await expect(
    page.getByRole('listitem').filter({ hasText: 'Person 0000' }),
  ).toBeVisible()
  for (let pageNumber = 1; pageNumber <= 10; pageNumber++) {
    const next = page.getByRole('button', { name: 'Next', exact: true })
    if (!(await next.isVisible())) break
    if (pageNumber === 1) {
      await next.focus()
      await expect(next).toBeFocused()
      await next.press('Enter')
    } else await next.click()
    await expect(
      page.getByRole('listitem').filter({
        hasText: `Person ${(pageNumber * 100).toString().padStart(4, '0')}`,
      }),
    ).toBeVisible()
  }
  let row = page.getByRole('listitem').filter({ hasText: 'Person 1000' })
  await expect(row).toBeVisible()
  let choice = row.getByRole('button', { name: /Person 1000/ })
  await expect(choice).toContainText('Read')
  await choice.click()
  await page.getByRole('option', { name: 'Read and write' }).click()
  await page.getByRole('button', { name: 'Previous', exact: true }).click()
  await expect(
    page.getByRole('listitem').filter({ hasText: 'Person 0900' }),
  ).toBeVisible()
  last.username = 'Person 0999' // A duplicate display name must not change the grant target.
  await page.getByRole('button', { name: 'Next', exact: true }).click()
  row = page.getByRole('listitem').filter({ hasText: 'Person 0999' })
  await expect(row).toBeVisible()
  await expect(row).toContainText('Person 0999')
  choice = row.getByRole('button', { name: /Person 0999/ })
  await expect(choice).toContainText('Read and write')
  const save = row.getByRole('button', { name: 'Save access' })
  await save.click()
  await expect.poll(() => writes.length).toBe(1)
  expect(writes[0]).toEqual({ account: last.id, role: 'editor', revision: 7 })
  await expect(save).toBeDisabled()
  await choice.click()
  await page.getByRole('option', { name: 'No additional grant' }).click()
  await save.click()
  await expect.poll(() => writes.length).toBe(2)
  expect(writes[1]).toEqual({ account: last.id, role: null, revision: 8 })
  await expect(save).toBeDisabled()
  expect(fetched.every((ids) => ids.length <= 100)).toBe(true)
  expect(fetched.at(-1)).toEqual([last.id])
})

test('personal-space access policy is read-only', async ({ page }) => {
  await api(page, 'admin')
  const personal = '66666666-6666-4666-8666-666666666666'
  await page.route('**/api/v1/spaces?**', (route) =>
    route.fulfill({
      json: {
        spaces: [
          { id: privateSpace, name: 'Protected', shared: false, role: 'admin' },
          {
            id: personal,
            name: 'Personal space',
            shared: false,
            personal: true,
            role: 'admin',
          },
        ],
      },
    }),
  )
  const accounts = {
    accounts: [
      { id: alice, username: 'Alice', role: 'editor', is_owner: false },
    ],
    has_more: false,
    next_cursor: null,
  }
  await page.route('**/access/accounts?**', (route) =>
    route.fulfill({ json: accounts }),
  )
  await page.route(/\/grants(?:\/selected)?\?/, (route) =>
    route.fulfill({ json: { grants: [] } }),
  )
  await page.goto(`/admin/spaces?space_id=${personal}`)
  await expect(page.getByRole('button', { name: 'Create space' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Save audience' })).toHaveCount(
    0,
  )
  await expect(page.getByRole('button', { name: 'Save access' })).toHaveCount(0)
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  await expect(
    page.getByRole('button', { name: 'Save audience' }),
  ).toBeEnabled()
  await expect(page.getByRole('button', { name: 'Save access' })).toBeVisible()
})

test('space grant choices respect workspace membership and allow revocation', async ({
  page,
}) => {
  await api(page, 'admin')
  const unadmitted = 'dddddddd-dddd-4ddd-8ddd-dddddddddddd'
  const withoutGrant = 'eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee'
  await page.route('**/access/accounts?**', (route) =>
    route.fulfill({
      json: {
        accounts: [
          { id: alice, username: 'Alice', role: 'reader', is_owner: false },
          { id: bob, username: 'Bob', role: 'editor', is_owner: false },
          { id: unadmitted, username: 'Carol', role: null, is_owner: false },
          {
            id: withoutGrant,
            username: 'Dora',
            role: null,
            is_owner: false,
          },
        ],
        has_more: false,
        next_cursor: null,
      },
    }),
  )
  let grants: { account_id: string; role: string | null; revision: number }[] =
    [{ account_id: unadmitted, role: 'editor', revision: 3 }]
  await page.route(/\/grants(?:\/selected)?\?/, (route) =>
    route.fulfill({ json: { grants } }),
  )
  await page.route(
    `**/spaces/${privateSpace}/grants/${unadmitted}`,
    (route) => {
      expect(route.request().postDataJSON()).toMatchObject({
        role: null,
        expected_revision: 3,
      })
      grants = [{ account_id: unadmitted, role: null, revision: 4 }]
      return route.fulfill({ json: grants[0] })
    },
  )
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  const aliceChoice = page
    .getByRole('listitem')
    .filter({ hasText: 'Alice' })
    .getByRole('button', { name: /Alice/ })
  await aliceChoice.click()
  await expect(page.getByRole('option')).toHaveText([
    'No additional grant',
    'Read',
  ])
  await page.getByRole('listbox').press('Escape')
  await expect(aliceChoice).toHaveAttribute('aria-expanded', 'false')
  const bobRow = page.getByRole('listitem').filter({ hasText: 'Bob' })
  const bobChoice = bobRow.getByRole('button', { name: /Bob/ })
  await bobChoice.click()
  await expect(page.getByRole('option')).toHaveText([
    'No additional grant',
    'Read',
    'Read and write',
  ])
  await page.getByRole('listbox').press('Escape')
  await expect(bobChoice).toHaveAttribute('aria-expanded', 'false')
  const carolRow = page.getByRole('listitem').filter({ hasText: 'Carol' })
  await carolRow.getByRole('button', { name: /Carol/ }).click()
  await expect(
    page.getByRole('option', { name: 'Read', exact: true }),
  ).toHaveCount(0)
  await expect(
    page.getByRole('option', { name: 'Read and write' }),
  ).toBeDisabled()
  await page.getByRole('option', { name: 'No additional grant' }).click()
  const revoke = carolRow.getByRole('button', { name: 'Save access' })
  await revoke.click()
  await expect(
    page.getByRole('listitem').filter({ hasText: 'Dora' }).getByRole('button', {
      name: /Dora/,
    }),
  ).toBeDisabled()
  await expect(revoke).toHaveCount(0)
})

test('a create retry recovers its result after an intervening grant save', async ({
  page,
}) => {
  await api(page, 'admin')
  const created = '66666666-6666-4666-8666-666666666666'
  let creationKey: string | undefined
  let readable = false
  let revision = 1
  let grant: { account_id: string; role: string; revision: number } | undefined
  await page.route('**/api/v1/spaces', (route) => {
    const body = route.request().postDataJSON()
    if (!creationKey) {
      creationKey = body.idempotency_key
      return route.abort()
    }
    if (creationKey !== body.idempotency_key)
      return route.fulfill({
        status: 409,
        json: { detail: 'space_conflict' },
      })
    return route.fulfill({ status: 201, json: { id: created } })
  })
  await page.route('**/api/v1/spaces?**', (route) =>
    route.fulfill({
      json: {
        spaces: [
          {
            id: privateSpace,
            name: 'Protected',
            shared: false,
            role: 'admin',
            readable_by_all: readable,
            revision,
          },
          ...(creationKey
            ? [{ id: created, name: 'Recovered', shared: false, role: 'admin' }]
            : []),
        ],
      },
    }),
  )
  await page.route('**/access/accounts?**', (route) =>
    route.fulfill({
      json: {
        accounts: [
          { id: alice, username: 'Alice', role: 'editor', is_owner: false },
        ],
        has_more: false,
        next_cursor: null,
      },
    }),
  )
  await page.route(/\/grants(?:\/selected)?\?/, (route) =>
    route.fulfill({ json: { grants: grant ? [grant] : [] } }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/${alice}`, (route) => {
    grant = { account_id: alice, role: 'reader', revision: 1 }
    return route.fulfill({ json: grant })
  })
  await page.route(`**/spaces/${privateSpace}/access`, (route) => {
    expect(route.request().postDataJSON()).toMatchObject({
      readable_by_all: true,
      expected_revision: 1,
    })
    readable = true
    revision++
    return route.fulfill({
      json: { id: privateSpace, readable_by_all: readable, revision },
    })
  })
  await page.route(`**/spaces/${privateSpace}`, (route) =>
    route.fulfill({
      json: {
        id: privateSpace,
        name: 'Protected',
        shared: false,
        role: 'admin',
        readable_by_all: readable,
        revision,
      },
    }),
  )
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  await page.getByRole('textbox', { name: 'Name' }).fill('Recovered')
  const create = page.getByRole('button', { name: 'Create space' })
  await create.click()
  await expect.poll(() => creationKey).toBeTruthy()
  await expect(create).toBeEnabled()
  const row = page.getByRole('listitem').filter({ hasText: 'Alice' })
  await row.getByRole('button', { name: /Alice/ }).click()
  await page.getByRole('option', { name: 'Read', exact: true }).click()
  const save = row.getByRole('button', { name: 'Save access' })
  await save.click()
  await expect(save).toBeDisabled()
  await page
    .getByRole('button', { name: /^Who can read/ })
    .last()
    .click()
  await page.getByRole('option', { name: 'All signed-in users' }).click()
  await page.getByRole('button', { name: 'Save audience' }).click()
  await expect(
    page.getByText(
      'You can read this space because it is available to all signed-in users.',
    ),
  ).toBeVisible()
  await create.click()
  await expect(page).toHaveURL(new RegExp(`space_id=${created}$`))
})

test('older Core retains grant editing and labels a potentially incomplete directory', async ({
  page,
}) => {
  await api(page, 'admin')
  const accounts = Array.from({ length: 1000 }, (_, index) => ({
    id: `00000000-0000-4000-8000-${index.toString(16).padStart(12, '0')}`,
    username: `Person ${index}`,
    role: 'editor',
    is_owner: false,
  }))
  const target = accounts[0].id
  let role = 'reader'
  let revision = 3
  await page.route('**/access/accounts?**', (route) => {
    const params = new URL(route.request().url()).searchParams
    if (params.has('page_size'))
      return route.fulfill({
        status: 501,
        json: { detail: 'space_directory_core_upgrade_required' },
      })
    expect(params.get('limit')).toBe('1000')
    return route.fulfill({ json: { accounts } })
  })
  await page.route(`**/spaces/${privateSpace}/grants?**`, (route) =>
    route.fulfill({
      json: { grants: [{ account_id: target, role, revision }] },
    }),
  )
  await page.route(`**/spaces/${privateSpace}/grants/${target}`, (route) => {
    expect(route.request().postDataJSON()).toMatchObject({
      role: 'editor',
      expected_revision: 3,
    })
    role = 'editor'
    revision++
    return route.fulfill({ json: { account_id: target, role, revision } })
  })
  await page.goto(`/admin/spaces?space_id=${privateSpace}`)
  await expect(page.getByRole('status')).toContainText(
    'Showing the first 1,000 people.',
    { timeout: 10000 },
  )
  const row = page.getByRole('listitem').filter({ hasText: 'Person 0' })
  await row.getByRole('button', { name: /Person 0/ }).click()
  await page.getByRole('option', { name: 'Read and write' }).click()
  const save = row.getByRole('button', { name: 'Save access' })
  await save.click()
  await expect(save).toBeDisabled()
  await expect.poll(() => revision).toBe(4)
})
