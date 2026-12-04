import { test, expect } from '@playwright/test';
import { backend, login, open_rfi, panels, rows, watch_console } from './helpers';

test('independent engineer sessions get exactly one approval and a clear 409 with fresh details', async ({ browser, baseURL }) => {
  const api = await backend(baseURL);
  const [, panel] = await panels(api);
  const inspected = (await rows(api, 'rfis/', { package: panel.id, status: 'INSPECTED' })).find((row) => row.start === 10000 && row.end === 10500);
  expect(inspected).toBeTruthy();
  const contexts = await Promise.all([browser.newContext(), browser.newContext()]);
  const pages = await Promise.all(contexts.map((context) => context.newPage()));
  const errors = pages.map(watch_console);
  await Promise.all(pages.map((page, index) => login(page, `engineer${index + 1}`)));
  await Promise.all(pages.map((page) => open_rfi(page, inspected)));
  await Promise.all(pages.map((page) => page.getByRole('button', { name: 'Approve RFI', exact: true }).click()));
  const statuses = [];
  const requests = [];
  for (const page of pages) {
    await page.route(`**/api/v1/rfis/${inspected.id}/approve/`, async (route) => {
      requests.push(route);
      if (requests.length === 2) await Promise.all(requests.map((pending) => pending.continue()));
    });
    page.on('response', (response) => {
      if (response.url().endsWith(`/rfis/${inspected.id}/approve/`)) statuses.push(response.status());
    });
  }
  await Promise.all(pages.map((page) => page.getByRole('dialog').getByRole('button', { name: 'Approve RFI', exact: true }).click()));
  await expect.poll(() => statuses.slice().sort()).toEqual([200, 409]);
  const message = 'This RFI has already been updated by another engineer. The latest details have been loaded.';
  await expect.poll(async () => (await Promise.all(pages.map((page) => page.getByText(message, { exact: true }).count()))).reduce((sum, count) => sum + count, 0)).toBe(1);
  for (const page of pages) {
    await expect(page.getByRole('dialog')).not.toBeVisible();
    await expect(page.getByRole('table', { name: 'Revision history' })).toContainText('Approved');
    await expect(page.getByRole('button', { name: 'Approve RFI', exact: true })).not.toBeVisible();
  }
  const approved = (await rows(api, 'progress/strip/', { package: panel.id })).filter((row) => row.rfi_id === inspected.id);
  expect(approved).toHaveLength(1);
  expect(approved[0]).toMatchObject({ start: 10000, end: 10500, status: 'APPROVED' });
  expect(await rows(api, `rfis/${inspected.id}/history/`)).toHaveLength(1);
  expect(errors.flat()).toEqual([]);
  await Promise.all(contexts.map((context) => context.close()));
  await api.dispose();
});
