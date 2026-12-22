import { expect, test } from '@playwright/test'
import { api, privateSpace, shared } from './fixtures'

for (const role of ['admin', 'reader']) {
  test(`space automation settings retain exact selection for ${role}`, async ({
    page,
  }) => {
    await api(page, role)
    let writes = 0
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
        config.settings = data.settings
        config.revision++
        config.policy_revision++
      }
      return route.fulfill({ json: config })
    })
    await page.goto('/projects?space_id=' + privateSpace)
    await expect(page).toHaveURL(/automation\?space_id=/)
    const purpose = page.getByRole('textbox', { name: 'Space objective' })
    await expect(purpose).toBeVisible()
    if (role === 'admin') {
      await purpose.fill('Monitor reference documentation')
      await page.getByRole('checkbox', { name: 'Enabled' }).first().check()
      await page
        .getByRole('textbox', { name: 'Assistant instructions' })
        .fill('Review references')
      await page.getByRole('button', { name: 'Save', exact: true }).click()
      await expect(
        page.getByText('Settings saved.', { exact: false }),
      ).toBeVisible()
      await expect(page.getByText(/Use the C0 connection/)).toContainText(
        privateSpace,
      )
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
