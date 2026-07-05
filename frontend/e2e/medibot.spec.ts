import { test, expect, Page } from '@playwright/test'

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

async function login(page: Page, username: string, password: string) {
  await page.goto('/login')
  await page.getByLabel('Username').fill(username)
  await page.getByLabel('Password').fill(password)
  await page.getByRole('button', { name: /sign in/i }).click()
  await page.waitForURL('**/chat')
}

async function clearAuth(page: Page) {
  await page.evaluate(() => localStorage.clear())
}

// ---------------------------------------------------------------------------
// Tests
// ---------------------------------------------------------------------------

test.describe('MediBot happy paths', () => {
  test.beforeEach(async ({ page }) => {
    await clearAuth(page)
  })

  test('1. Unauthenticated visit redirects to /login', async ({ page }) => {
    await page.goto('/')
    await page.waitForURL('**/login')
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible()
  })

  test('2. Login with valid doctor credentials lands on /chat', async ({ page }) => {
    await login(page, 'doctor', 'doctor123')
    await expect(page).toHaveURL(/\/chat/)
    await expect(page.getByText('MediBot')).toBeVisible()
  })

  test('3. Profile panel shows username and role badge after login', async ({ page }) => {
    await login(page, 'doctor', 'doctor123')
    await expect(page.getByText('doctor')).toBeVisible()
    // Role badge
    await expect(page.locator('aside').getByText('doctor')).toBeVisible()
  })

  test('4. Invalid credentials show error message', async ({ page }) => {
    await page.goto('/login')
    await page.getByLabel('Username').fill('wronguser')
    await page.getByLabel('Password').fill('wrongpass')
    await page.getByRole('button', { name: /sign in/i }).click()
    await expect(page.getByRole('alert')).toContainText(/invalid username or password/i)
  })

  test('5. Sending a chat message shows an answer', async ({ page }) => {
    await login(page, 'doctor', 'doctor123')
    const input = page.getByRole('textbox', { name: /chat input/i })
    await input.fill('What is the treatment protocol for hypertension?')
    await input.press('Enter')
    // Wait for answer bubble to appear (MediBot response)
    await expect(page.locator('.max-w-\\[85\\%\\]').first()).toBeVisible({ timeout: 60_000 })
  })

  test('6. SQL analytical question renders a data table', async ({ page }) => {
    await login(page, 'billing', 'billing123')
    const input = page.getByRole('textbox', { name: /chat input/i })
    await input.fill('What is the total billing amount this month?')
    await input.press('Enter')
    // Wait for a table to appear in the chat
    await expect(page.locator('table')).toBeVisible({ timeout: 60_000 })
  })

  test('7. Logout redirects to /login and protects /chat', async ({ page }) => {
    await login(page, 'doctor', 'doctor123')
    await page.getByRole('button', { name: /sign out/i }).click()
    await page.waitForURL('**/login')
    await expect(page.getByRole('button', { name: /sign in/i })).toBeVisible()
    // Navigating to /chat without auth should redirect back to /login
    await page.goto('/chat')
    await page.waitForURL('**/login')
  })
})
