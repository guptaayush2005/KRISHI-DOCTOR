import { test, expect } from '@playwright/test';

/**
 * Isolated E2E critical-journey specifications (mocked API responses — ZERO production mutations).
 * Covers: registration, login, dynamic crop listing, disease/pest/nutrient scanning UI,
 * language switching (UR/AR RTL), and desktop + mobile (390x844) layout sanity.
 */
const MOCK_DISEASES = {
  diseases: [
    { key: 'Tomato_Early_blight', crop_key: 'tomato', crop_name: 'Tomato', is_healthy: false },
    { key: 'Potato___Late_blight', crop_key: 'potato', crop_name: 'Potato', is_healthy: false },
    { key: 'Rice___Blast', crop_key: 'rice', crop_name: 'Rice', is_healthy: false },
    { key: 'Mango___Bacterial_canker', crop_key: 'mango', crop_name: 'Mango', is_healthy: false },
    { key: 'Blueberry___healthy', crop_key: 'blueberry', crop_name: 'Blueberry', is_healthy: true },
  ],
};

test.beforeEach(async ({ page }) => {
  await page.route('**/api/diseases**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(MOCK_DISEASES) }));
  await page.route('**/api/notifications**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ notifications: [], unread_count: 0 }) }));
  await page.route('**/api/auth/me', (r) => r.fulfill({ status: 401, contentType: 'application/json', body: JSON.stringify({ detail: 'Not authenticated' }) }));
});

test('1. Dynamic crop listing renders all backend crops & no horizontal overflow', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByText(/Rice/i).first()).toBeVisible();
  await expect(page.getByText(/Mango/i).first()).toBeVisible();
  await expect(page.getByText(/Healthy Only|केवल स्वस्थ/i).first()).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
  expect(overflow).toBe(false);
});

test('2. Language switch toggles RTL for Urdu and Arabic cleanly', async ({ page }) => {
  await page.goto('/');
  const selector = page.getByLabel(/select language/i);
  await selector.selectOption('ur');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  await selector.selectOption('ar');
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
  await selector.selectOption('en');
  await expect(page.locator('html')).toHaveAttribute('dir', 'ltr');
});

test('3. Registration & login form renders cleanly (mocked auth)', async ({ page }) => {
  await page.route('**/api/auth/login', (r) =>
    r.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ token: 'mock-jwt', user: { id: 1, name: 'Test Farmer', email: 'farmer@example.com', role: 'user', preferred_language: 'hi' } }),
    })
  );
  await page.goto('/auth');
  await expect(page.locator('#auth-email')).toBeVisible();
  await expect(page.locator('input[type="password"]').first()).toBeVisible();
  const toggleBtn = page.getByRole('button', { name: /register|नया खाता|साइन अप|create account/i }).first();
  if (await toggleBtn.isVisible().catch(() => false)) {
    await toggleBtn.click();
    await expect(page.locator('#auth-name')).toBeVisible();
  }
});

test('4. Disease, Pest, and Nutrient scanner routes mount file upload controls', async ({ page }) => {
  for (const route of ['/scan', '/pests', '/nutrients']) {
    await page.route('**/api/pests/catalog**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ pests: [], trained_count: 7 }) }));
    await page.route('**/api/pests/model-status', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ ready: true, classes: ['aphids'] }) }));
    await page.route('**/api/nutrients/catalog**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ nutrients: [], trained_count: 8, coming_soon_count: 3 }) }));
    await page.goto(route);
    await expect(page.locator('input[type="file"]').first()).toBeAttached();
  }
});

test('5. AI Assistant renders voice controls & speed selector', async ({ page }) => {
  await page.route('**/api/chat/history**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ messages: [] }) }));
  await page.goto('/assistant');
  await expect(page.getByLabel(/speech playback speed/i)).toBeVisible();
  await expect(page.getByLabel(/ask a farming question/i)).toBeVisible();
});
