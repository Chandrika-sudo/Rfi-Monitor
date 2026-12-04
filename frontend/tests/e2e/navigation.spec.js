import { test, expect } from '@playwright/test';
import { login, watch_console } from './helpers';

test('protected pages require login, navigation retains one layout, and logout clears the session', async ({ page }) => {
  const errors = watch_console(page);
  await page.goto('/rfis');
  await expect(page.getByRole('heading', { name: 'Sign in to your workspace' })).toBeVisible();
  await login(page, 'contractor');
  await expect(page.getByRole('link', { name: 'My RFIs', exact: true })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Users', exact: true })).not.toBeVisible();
  await page.getByTestId('app-layout').evaluate((element) => { element.dataset.retained = 'yes'; });
  await page.getByRole('link', { name: 'My RFIs', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'My RFIs', exact: true })).toBeVisible();
  await expect(page.getByTestId('app-layout')).toHaveAttribute('data-retained', 'yes');
  await expect(page.getByRole('navigation', { name: 'Main navigation' })).toHaveCount(1);
  expect(await page.evaluate(() => [localStorage.length, sessionStorage.length])).toEqual([0, 0]);
  await page.getByRole('button', { name: 'Logout', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Sign in to your workspace' })).toBeVisible();
  expect(errors).toEqual([]);
});

test('manager monitoring and admin management pages load real API records without browser errors', async ({ page }) => {
  const errors = watch_console(page);
  await login(page, 'manager');
  for (const label of ['Progress Monitoring', 'Chainage Strip', 'Monthly Plans', 'Stuck Stretches']) {
    await page.getByRole('link', { name: label, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await expect(page.getByRole('alert')).toHaveCount(0);
  }
  await page.getByRole('button', { name: 'Logout', exact: true }).click();
  await login(page, 'admin');
  for (const label of ['Users', 'Companies', 'Packages', 'Layers', 'Package Assignments', 'Audit Logs']) {
    await page.getByRole('link', { name: label, exact: true }).click();
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(page.getByRole('table')).toBeVisible();
  }
  await expect(page.getByRole('button', { name: /Save|Delete|Add/ })).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('one real refresh recovers simultaneous unauthorized API requests', async ({ page }) => {
  const errors = watch_console(page);
  const seen = new Set();
  const refreshes = [];
  for (const resource of ['packages', 'layers']) {
    await page.route(`**/api/v1/${resource}/**`, async (route) => {
      if (!seen.has(resource)) {
        seen.add(resource);
        await route.continue({ headers: { ...route.request().headers(), authorization: 'Bearer invalid-test-access' } });
      } else await route.continue();
    });
  }
  page.on('response', (response) => {
    if (response.url().endsWith('/auth/refresh/')) refreshes.push(response.status());
  });
  await login(page, 'contractor');
  await expect(page.getByRole('table', { name: 'Recent activity' })).toBeVisible();
  expect([...seen].sort()).toEqual(['layers', 'packages']);
  expect(refreshes).toEqual([200]);
  await expect(page.getByRole('button', { name: 'Logout', exact: true })).toBeVisible();
  expect(errors).toEqual([]);
});

test('mobile navigation and forms remain usable without page overflow', async ({ page }) => {
  const errors = watch_console(page);
  await page.setViewportSize({ width: 390, height: 844 });
  await login(page, 'contractor');
  await page.getByRole('button', { name: 'Open navigation', exact: true }).click();
  await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: 'Create RFI', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Create RFI', exact: true })).toBeVisible();
  await expect(page.getByLabel('Start chainage', { exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  expect(errors).toEqual([]);
});
