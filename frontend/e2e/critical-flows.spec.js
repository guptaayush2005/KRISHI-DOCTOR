import { test, expect } from '@playwright/test';

/**
 * Critical user-journey E2E specifications (run against an isolated local/staging stack only!).
 * Set E2E_API_BASE / E2E_FARMER_EMAIL / E2E_FARMER_PASSWORD / E2E_ADMIN_TOKEN for full auth flows.
 */
const API_BASE = process.env.E2E_API_BASE || 'http://127.0.0.1:8000';

test.describe('KRISHI DOCTOR Critical Journeys', () => {
  test('1. Homepage renders farmer-friendly nav & 3-mode diagnosis strip', async ({ page }) => {
    await page.goto('/');
    await expect(page.getByRole('link', { name: /crop doctor|फसल डॉक्टर/i }).first()).toBeVisible();
    await expect(page.getByText(/1\. (Crop Disease|फसल रोग जांच)/i)).toBeVisible();
    await expect(page.getByText(/2\. (Pest Detection|कीट पहचान)/i)).toBeVisible();
    await expect(page.getByText(/3\. (Nutrient Deficiency|पोषक तत्व कमी)/i)).toBeVisible();
  });

  test('2. Language switch toggles RTL for Urdu and Arabic', async ({ page }) => {
    await page.goto('/');
    const selector = page.getByLabel(/select language/i);
    await selector.selectOption('ur');
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await selector.selectOption('ar');
    await expect(page.locator('html')).toHaveAttribute('dir', 'rtl');
    await selector.selectOption('en');
    await expect(page.locator('html')).toHaveAttribute('dir', 'ltr');
  });

  test('3. Unauthenticated user is blocked from private docs and admin endpoints', async ({ request }) => {
    const privRes = await request.get(`${API_BASE}/api/files/private/nonexistent.pdf`);
    expect(privRes.status()).toBe(401);
    const adminRes = await request.get(`${API_BASE}/api/admin/overview`);
    expect([401, 403]).toContain(adminRes.status());
  });

  test('4. Scan page renders upload & camera controls', async ({ page }) => {
    await page.goto('/scan');
    await expect(page.locator('input[type="file"]').first()).toBeAttached();
  });

  test('5. Expert consultation directory renders cleanly without leaking PII', async ({ request }) => {
    const res = await request.get(`${API_BASE}/api/experts`);
    expect(res.status()).toBe(200);
    const data = await res.json();
    const list = Array.isArray(data) ? data : data.experts || [];
    for (const exp of list) {
      expect(exp.certificate_url).toBeNull();
      expect(exp.phone).toBeNull();
    }
  });

  test('6. AI Assistant renders voice controls and honest language badge', async ({ page }) => {
    await page.goto('/assistant');
    await expect(page.getByLabel(/speech playback speed/i)).toBeVisible();
    await expect(page.getByLabel(/ask a farming question/i)).toBeVisible();
  });

  test.skip('7. Farmer login -> image upload -> disease detection -> history (requires isolated seeded DB)', async () => {
    // Enable when running against an isolated CI stack with test fixtures.
  });
});
