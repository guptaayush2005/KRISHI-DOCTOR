import { defineConfig } from '@playwright/test';

/**
 * Isolated local E2E config — NEVER point PLAYWRIGHT_BASE_URL at production for destructive tests.
 * Run after installing @playwright/test & Chromium:
 *   npx playwright test
 */
export default defineConfig({
  testDir: './e2e',
  timeout: 45_000,
  retries: 0,
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL || 'http://127.0.0.1:4173',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
});
