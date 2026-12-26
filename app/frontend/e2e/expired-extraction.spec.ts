import { expect, test } from '@playwright/test'
import { api, shared, source, version } from './fixtures'

const run = '66666666-6666-4666-8666-666666666666'
const staged = '77777777-7777-4777-8777-777777777777'

for (const scenario of [
  'editor',
  'unavailable',
  'reader',
  'older Core',
  'changed generation',
  'exact publication',
]) {
  test(`expired extraction offers an eligible full retry · ${scenario}`, async ({
    page,
  }) => {
    await api(page, scenario === 'reader' ? 'reader' : 'editor')
    let queued = false
    if (scenario === 'exact publication')
      await page.route(
        `**/api/v1/source-versions/${version}/full-document?**`,
        (route) =>
          route.fulfill({
            json: {
              id: source,
              title: 'Source manual',
              state: 'ready',
              media_type: 'text/markdown',
              body: 'Original published document.',
              metadata: {},
              multipart: false,
              parts: [{ source_id: source, version_id: version }],
              original_version_ids: [],
              revision_id: version,
            },
          }),
      )
    await page.route(`**/api/v1/sources/${source}/versions?**`, (route) =>
      route.fulfill({
        json: {
          versions: [
            {
              id: staged,
              source_id: source,
              state: 'queued',
              generation: queued || scenario === 'changed generation' ? 8 : 7,
              original_present: true,
            },
          ],
        },
      }),
    )
    await page.route(`**/api/v1/sources/${source}/extraction?**`, (route) =>
      route.fulfill({
        json: {
          version_id: staged,
          generation: queued ? 8 : 7,
          state: queued ? 'queued' : 'failed',
          error_code: queued ? null : 'staging_expired',
          ...(scenario === 'older Core'
            ? {}
            : { can_retry_version: !queued && scenario !== 'unavailable' }),
          current_available: true,
          run: queued
            ? null
            : {
                id: run,
                state: 'failed',
                revision: 3,
                failed: 0,
                completed: 1,
                expected_units: 2,
                error_code: 'staging_expired',
              },
        },
      }),
    )
    await page.route(`**/api/v1/extraction-runs/${run}/retry?**`, () => {
      throw new Error('Expired units must never be retried selectively')
    })
    await page.route(
      `**/api/v1/source-versions/${staged}/retry?**`,
      (route) => {
        expect(scenario).toBe('editor')
        expect(
          new URL(route.request().url()).searchParams.get('space_id'),
        ).toBe(shared)
        expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
        expect(route.request().postDataJSON()).toEqual({
          expected_generation: 7,
        })
        queued = true
        return route.fulfill({
          status: 202,
          json: { id: staged, generation: 8, state: 'queued' },
        })
      },
    )
    const retry = page.getByRole('button', {
      name: 'Retry processing',
      exact: true,
    })
    const warning = page.getByText('Saved extraction results expired.', {
      exact: false,
    })
    if (scenario === 'exact publication') {
      const versions = page.waitForResponse(
        (response) =>
          new URL(response.url()).pathname ===
          `/api/v1/sources/${source}/versions`,
      )
      await page.goto(
        `/sources/${source}?space_id=${shared}&version=${version}`,
      )
      await versions
      await expect(page.locator('article')).toContainText(
        'Original published document.',
      )
      await expect(page.getByText('Failed', { exact: true })).toHaveCount(0)
      await expect(warning).toHaveCount(0)
      await expect(retry).toHaveCount(0)
      return
    }
    await page.goto(`/sources/${source}?space_id=${shared}`)
    await expect(warning).toBeVisible()
    await expect(page.getByText('1 of 2 units complete')).toHaveCount(0)
    if (scenario !== 'editor') {
      await expect(retry).toHaveCount(0)
      return
    }
    await expect(retry).toBeEnabled()
    await expect(
      page.getByText('Any new publication gets new evidence IDs.', {
        exact: false,
      }),
    ).toBeVisible()
    await retry.focus()
    await retry.press('Enter')
    await expect.poll(() => queued).toBe(true)
    await expect(retry).toHaveCount(0)
    await expect(page.locator('article')).toContainText(
      'Original published document.',
    )
  })
}

for (const { state, runState, error, action } of [
  {
    state: 'failed',
    runState: 'failed',
    error: 'parser_failed',
    action: 'Retry processing',
  },
  {
    state: 'failed',
    runState: null,
    error: 'parser_failed',
    action: 'Retry processing',
  },
  {
    state: 'failed',
    runState: null,
    error: 'encrypted_pdf',
    action: 'Review PDF and retry',
  },
  {
    state: 'processing',
    runState: 'extracting',
    error: null,
    action: 'Cancel processing',
  },
  { state: 'ready', runState: null, error: null, action: 'Reprocess original' },
]) {
  test(`exact publication does not offer a different version’s ${action} (${runState ?? `upload ${state}`})`, async ({
    page,
  }) => {
    await api(page, 'editor')
    await page.route(
      `**/api/v1/source-versions/${version}/full-document?**`,
      (route) =>
        route.fulfill({
          json: {
            id: source,
            title: 'Source manual',
            state: 'ready',
            media_type: 'text/markdown',
            body: 'Original published document.',
            metadata: {},
            multipart: false,
            parts: [{ source_id: source, version_id: version }],
            original_version_ids: [],
            revision_id: version,
          },
        }),
    )
    await page.route(`**/api/v1/sources/${source}/versions?**`, (route) =>
      route.fulfill({
        json: {
          versions: [
            {
              id: staged,
              source_id: source,
              state: state === 'processing' ? 'queued' : state,
              generation: 7,
              original_present: true,
              error_code: error,
            },
          ],
        },
      }),
    )
    await page.route(`**/api/v1/sources/${source}/extraction?**`, (route) =>
      route.fulfill({
        json: {
          version_id: staged,
          generation: 7,
          state,
          error_code: error,
          current_available: true,
          run: runState && {
            id: run,
            state: runState,
            revision: 3,
            failed: runState === 'failed' ? 1 : 0,
            completed: 1,
            expected_units: 2,
            error_code: error,
          },
        },
      }),
    )
    const button = page.getByRole('button', { name: action, exact: true })
    await page.goto(`/sources/${source}?space_id=${shared}`)
    await expect(button).toBeEnabled()

    const responses = Promise.all(
      ['versions', 'extraction'].map((route) =>
        page.waitForResponse(
          (response) =>
            new URL(response.url()).pathname ===
            `/api/v1/sources/${source}/${route}`,
        ),
      ),
    )
    await page.goto(`/sources/${source}?space_id=${shared}&version=${version}`)
    await responses
    await expect(
      page.getByRole('button', { name: 'Upload replacement', exact: true }),
    ).toBeVisible()
    await expect(page.locator('article')).toContainText(
      'Original published document.',
    )
    await expect(button).toHaveCount(0)
    await expect(page.getByText('1 of 2 units complete')).toHaveCount(0)
    await expect(
      page.getByText('The file could not be processed', { exact: false }),
    ).toHaveCount(0)

    await page.goBack()
    await expect(button).toBeEnabled()
  })
}

test('only the live source offers reprocessing after publication overtakes an exact read', async ({
  page,
}) => {
  await api(page, 'editor')
  let published = version
  let reported = version
  const document = (revision: string, body: string) => ({
    id: source,
    title: 'Source manual',
    state: 'ready',
    media_type: 'text/markdown',
    body,
    metadata: {},
    multipart: false,
    parts: [{ source_id: source, version_id: revision }],
    original_version_ids: [],
    revision_id: revision,
  })
  await page.route(
    `**/api/v1/source-versions/${version}/full-document?**`,
    (route) => {
      // Publication overtakes this authorized response while the version and
      // extraction responses still describe the previously published original.
      published = staged
      return route.fulfill({ json: document(version, 'Previously published.') })
    },
  )
  await page.route(`**/api/v1/source-documents/${source}?**`, (route) =>
    route.fulfill({ json: document(published, 'Now published.') }),
  )
  await page.route(`**/api/v1/sources/${source}?**`, (route) =>
    route.fulfill({
      json: { id: source, title: 'Source manual', revision: 2 },
    }),
  )
  await page.route(`**/api/v1/sources/${source}/versions?**`, (route) =>
    route.fulfill({
      json: {
        versions: [
          {
            id: reported,
            source_id: source,
            state: 'ready',
            generation: 1,
            original_present: true,
            retain_original: true,
          },
        ],
      },
    }),
  )
  await page.route(`**/api/v1/sources/${source}/extraction?**`, (route) =>
    route.fulfill({
      json: {
        version_id: reported,
        generation: 1,
        state: 'ready',
        error_code: null,
        current_available: true,
        run: null,
      },
    }),
  )
  const reindexed: string[] = []
  await page.route(`**/api/v1/sources/${source}/reindex?**`, (route) => {
    expect(new URL(route.request().url()).searchParams.get('space_id')).toBe(
      shared,
    )
    expect(route.request().headers()['x-c0-csrf']).toBe('fixture-csrf')
    expect(route.request().postDataJSON()).toEqual({
      expected_revision: 2,
      idempotency_key: expect.any(String),
    })
    reindexed.push(published)
    return route.fulfill({ status: 202, json: { state: 'queued' } })
  })

  const live = `/sources/${source}?space_id=${shared}`
  const action = page.getByRole('button', {
    name: 'Reprocess original',
    exact: true,
  })
  const versions = page.waitForResponse(
    (response) =>
      new URL(response.url()).pathname === `/api/v1/sources/${source}/versions`,
  )
  await page.goto(`${live}&version=${version}`)
  await versions
  await expect(page.locator('article')).toContainText('Previously published.')
  await expect(page.getByRole('status')).toContainText('Ready')
  await expect(
    page.getByRole('button', { name: 'Upload replacement', exact: true }),
  ).toBeVisible()
  await expect(action).toHaveCount(0)
  expect(reindexed).toEqual([])

  reported = staged
  await page.goto(live)
  await expect(page.locator('article')).toContainText('Now published.')
  await action.click()
  const dialog = page.getByRole('dialog', { name: 'Reprocess original' })
  await dialog
    .getByRole('button', { name: 'Reprocess original', exact: true })
    .click()
  await expect(dialog).toHaveCount(0)
  expect(reindexed).toEqual([staged])
})
