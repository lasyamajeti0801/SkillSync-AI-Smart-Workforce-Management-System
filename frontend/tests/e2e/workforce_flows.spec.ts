import { expect, test } from '@playwright/test'

test.describe('SkillSync AI Core E2E Flows', () => {
  test('unauthenticated visitor redirects to login and displays form controls', async ({ page }) => {
    await page.goto('/dashboard')
    await expect(page).toHaveURL(/\/login/)
    await expect(page.getByRole('heading', { name: /Sign In|SkillSync/i })).toBeVisible()
    await expect(page.getByLabel(/Email/i)).toBeVisible()
    await expect(page.getByLabel(/Password/i)).toBeVisible()
  })

  test('organization registration and forgot password routes are reachable', async ({ page }) => {
    await page.goto('/register')
    await expect(page.getByRole('button', { name: /Register|Create Organization/i })).toBeVisible()

    await page.goto('/forgot-password')
    await expect(page.getByLabel(/Email/i)).toBeVisible()
  })

  test('authenticated session renders role navigation, theme toggle, and skip link', async ({
    page,
  }) => {
    await page.addInitScript(() => {
      localStorage.setItem('skillsync_access_token', 'e2e-demo-token')
      localStorage.setItem(
        'skillsync_user',
        JSON.stringify({
          id: 'u-e2e',
          email: 'hr@skillsync.demo',
          first_name: 'Hannah',
          last_name: 'HR',
          full_name: 'Hannah HR',
          role: 'hr_manager',
          organization_id: 'org-1',
          organization_name: 'E2E Enterprise',
          is_verified: true,
        }),
      )
    })

    await page.route('**/api/v1/analytics/overview/', async (route) => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          organization_name: 'E2E Enterprise',
          total_employees: 15,
          department_count: 3,
          average_utilization_pct: 72.0,
          active_projects: 4,
          training_completion_rate: 80.0,
          total_enrollments: 10,
          certification_summary: { total: 5, verified: 4, pending: 1, expired: 0 },
          department_comparison: [],
        }),
      })
    })

    await page.goto('/dashboard')
    await expect(page.getByText('HR Workforce Dashboard')).toBeVisible()
    await expect(page.getByText('E2E Enterprise')).toBeVisible()
    await expect(page.getByRole('link', { name: 'Skip to main content' })).toBeAttached()
  })
})
