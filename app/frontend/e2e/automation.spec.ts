import { expect, test } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

for (const role of ['admin', 'reader']) {
  test(`space automation settings retain exact selection for ${role}`, async ({
    page,
  }) => {
    await api(page, role)
    let writes = 0
    let finishSave!: () => void
    const saved = new Promise<void>((resolve) => {
      finishSave = resolve
    })
    async function refocus() {
      const refresh = page.waitForResponse((response) =>
        response.url().includes('/space/automation/status'),
      )
      await page.evaluate(() =>
        document.dispatchEvent(new Event('visibilitychange')),
      )
      await refresh
    }
    const base = {
      enabled: false,
      prompt: 'Cite original sources',
      time: '03:00',
      weekday: 'sunday',
    }
    const config = {
      space_id: privateSpace,
      revision: 0,
      legacy: false,
      legacy_schedule: false,
      project_revision: 0,
      policy_revision: 0,
      settings: {
        purpose: '',
        scope: '',
        language: 'it',
        timezone: 'UTC',
        wiki: { ...base, weekly_time: '05:00', publication_mode: 'queue_only' },
        research: { ...base, frequency: 'daily' },
        report: { ...base, frequency: 'weekly' },
      },
    }
    await page.route('**/api/v1/space/automation**', async (route) => {
      const req = route.request()
      const url = new URL(req.url())
      expect(url.searchParams.get('space_id')).toBe(privateSpace)
      if (url.pathname.endsWith('/status'))
        return route.fulfill({ json: { ...config, cycles: [], wiki_runs: [] } })
      if (req.method() === 'PUT') {
        const data = req.postDataJSON()
        expect(req.headers()['x-c0-csrf']).toBe('fixture-csrf')
        expect(data.expected_revision).toBe(0)
        expect(data.settings.research.enabled).toBe(false)
        expect(data.settings.wiki.enabled).toBe(true)
        expect(data.settings.purpose).toBe('Monitor reference documentation')
        expect(data.settings.wiki.prompt).toBe('Review references')
        expect(data.idempotency_key).toBeTruthy()
        writes++
        await saved
        config.settings = data.settings
        config.revision++
        config.policy_revision++
      }
      return route.fulfill({ json: config })
    })
    await page.goto('/automation?space_id=' + privateSpace)
    await expect(page).toHaveURL(/automation\?space_id=/)
    const purpose = page.getByRole('textbox', { name: 'Space objective' })
    await expect(purpose).toBeVisible()
    if (role === 'admin') {
      await purpose.fill('Monitor reference documentation')
      await page.getByRole('checkbox', { name: 'Enabled' }).first().check()
      await page
        .getByRole('textbox', { name: 'Assistant instructions' })
        .fill('Review references')
      await refocus()
      await expect(purpose).toHaveValue('Monitor reference documentation')
      const save = page.getByRole('button', { name: 'Save', exact: true })
      await save.click()
      await expect.poll(() => writes).toBe(1)
      await refocus()
      await expect(save).toBeDisabled()
      await expect(purpose).toBeDisabled()
      finishSave()
      await expect(
        page.getByText('Settings saved.', { exact: false }),
      ).toBeVisible()
      await expect(page.getByText(/Use the C0 connection/)).toContainText(
        privateSpace,
      )
      expect(writes).toBe(1)
      await purpose.fill('My local draft')
      config.revision++
      config.settings.purpose = 'Another administrator saved this'
      await refocus()
      await expect(purpose).toHaveValue('My local draft')
      await page.getByRole('button', { name: 'Cancel', exact: true }).click()
      await expect(purpose).toHaveValue('Another administrator saved this')
      expect(writes).toBe(1)
    } else {
      await expect(purpose).toBeDisabled()
      await expect(
        page.getByRole('button', { name: 'Save', exact: true }),
      ).toHaveCount(0)
    }
    await page.goto('/automation?space_id=' + shared)
    await expect(
      page.getByText(/Select a space other than Shared/),
    ).toBeVisible()
    await expect(purpose).toHaveCount(0)
  })
}

for (const [language, theme, width, label, progress] of [
  ['it', 'dark', 390, 'Budget', 'Avanzamento salvato'],
  ['en', 'light', 1280, 'Budget', 'Progress saved'],
] as const) {
  test(`Wiki status labels and keyboard editing in ${language}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 844 })
    await page.addInitScript(
      ({ language, theme }) => {
        localStorage.setItem('c0-language', language)
        localStorage.setItem('c0-theme', theme)
      },
      { language, theme },
    )
    await api(page, 'admin')
    let state = 'budget'
    const feature = {
      enabled: false,
      prompt: 'Test',
      time: '02:00',
      weekday: 'monday',
    }
    await page.route('**/api/v1/space/automation**', (route) =>
      route.fulfill({
        json: {
          space_id: privateSpace,
          revision: 1,
          policy_revision: 1,
          project_revision: 0,
          legacy: false,
          legacy_schedule: false,
          settings: {
            purpose: 'Test',
            scope: 'Test',
            language,
            timezone: 'UTC',
            wiki: {
              ...feature,
              weekly_time: '03:00',
              publication_mode: 'queue_only',
            },
            report: { ...feature, frequency: 'weekly' },
            research: { ...feature, frequency: 'daily' },
          },
          cycles: [],
          wiki_runs: [{ state, updated_at: '2026-01-05T00:00:00Z' }],
        },
      }),
    )
    await page.goto('/automation?space_id=' + privateSpace)
    await expect(page.locator('main')).toContainText('· ' + label)
    state = 'cursor'
    await page.evaluate(() =>
      document.dispatchEvent(new Event('visibilitychange')),
    )
    await expect(page.locator('main')).toContainText('· ' + progress)
    const purpose = page.locator('main textarea').first()
    await purpose.focus()
    await page.keyboard.press('Tab')
    await expect(page.locator('main textarea').nth(1)).toBeFocused()
    expect(
      await page.evaluate(() => document.body.scrollWidth <= window.innerWidth),
    ).toBe(true)
  })
}
