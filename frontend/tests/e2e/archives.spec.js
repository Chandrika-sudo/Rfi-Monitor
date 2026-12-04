import { test, expect } from '@playwright/test';
import { backend, login, rows, watch_console } from './helpers';

test('archived fixtures are absent operationally and available only through read-only admin history', async ({ page, baseURL }) => {
  const errors = watch_console(page);
  const api = await backend(baseURL, 'admin');
  const archived = (await rows(api, 'archives/'))[0];
  expect(archived).toBeTruthy();
  const operational = await rows(api, 'packages/');
  expect(operational.some((row) => row.id === archived.id)).toBe(false);
  expect(await rows(api, 'rfis/', { package: archived.id })).toHaveLength(0);
  expect(await rows(api, 'progress/layers/', { package: archived.id })).toHaveLength(0);
  const history = await rows(api, `archives/${archived.id}/rfis/`);
  const approved = history.find((row) => row.status === 'APPROVED');
  await login(page, 'admin');
  await page.getByRole('link', { name: 'Packages', exact: true }).click();
  await page.getByLabel('Search records', { exact: true }).fill(archived.code);
  await expect(page.getByRole('table', { name: 'Packages' })).toHaveCount(0);
  await page.getByRole('link', { name: 'Archived demos', exact: true }).click();
  await page.getByLabel('Search records', { exact: true }).fill(archived.code);
  await page.getByRole('link', { name: 'View records', exact: true }).click();
  await expect(page.getByRole('heading', { name: archived.code, exact: true })).toBeVisible();
  await page.getByRole('link', { name: approved.number, exact: true }).click();
  await expect(page.getByRole('heading', { name: approved.number, exact: true })).toBeVisible();
  await expect(page.getByText('read-only inspection and revision history.', { exact: false })).toBeVisible();
  await expect(page.getByRole('button', { name: /Approve|Reject|Submit|Delete|Edit/ })).toHaveCount(0);
  expect(errors).toEqual([]);
  await api.dispose();
});
