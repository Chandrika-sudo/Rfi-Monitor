import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  workers: 1,
  timeout: 180000,
  expect: { timeout: 12000 },
  reporter: [['list'], ['html', { open: 'never' }]],
  use: { baseURL: process.env.APP_URL || 'http://localhost:5173',
    channel: process.env.PW_CHANNEL || undefined, headless: true, trace: 'retain-on-failure', screenshot: 'only-on-failure' },
});
