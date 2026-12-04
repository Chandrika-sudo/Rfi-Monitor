import { test, expect } from '@playwright/test';
import { backend, login, open_rfi, panels, rows, watch_console } from './helpers';

test('cancel, resolve a stale deletion, soft-delete an original draft and refresh list/dashboard counts', async ({ page, baseURL }) => {
  const errors = watch_console(page);
  const api = await backend(baseURL, 'contractor');
  const [panel] = await panels(api);
  const layer = (await rows(api, 'layers/'))[0];
  const created = await api.post('rfis/', { data: { package: panel.id, layer: layer.id, start: 3000, end: 3200, notes: 'Draft deletion verification' } });
  expect(created.status()).toBe(201);
  const row = await created.json();
  await login(page, 'contractor');
  const total = page.getByText('Total RFIs', { exact: true }).locator('..').locator('strong');
  await expect(total).toBeVisible();
  const before = Number(await total.textContent());
  await open_rfi(page, row, true);
  await page.getByRole('button', { name: 'Delete Draft', exact: true }).click();
  const dialog = page.getByRole('dialog', { name: 'Delete draft?', exact: true });
  await expect(dialog).toContainText('Are you sure you want to delete this RFI draft? It will be removed from your workspace and cannot be restored through the application.');
  await dialog.getByRole('button', { name: 'Cancel', exact: true }).click();
  expect((await api.get(`rfis/${row.id}/`)).status()).toBe(200);
  await page.getByRole('button', { name: 'Delete Draft', exact: true }).click();
  expect((await api.patch(`rfis/${row.id}/`, { data: { version: row.version, notes: 'Updated by another session' } })).status()).toBe(200);
  const conflict = page.waitForResponse((response) => response.url().endsWith(`/rfis/${row.id}/`) && response.request().method() === 'DELETE');
  await dialog.getByRole('button', { name: 'Delete Draft', exact: true }).click();
  expect((await conflict).status()).toBe(409);
  await expect(dialog).not.toBeVisible();
  await expect(page.getByRole('alert')).toContainText('already been modified');
  await page.getByRole('button', { name: 'Delete Draft', exact: true }).click();
  const removed = page.waitForResponse((response) => response.url().endsWith(`/rfis/${row.id}/`) && response.request().method() === 'DELETE');
  await dialog.getByRole('button', { name: 'Delete Draft', exact: true }).click();
  const response = await removed;
  expect(response.status()).toBe(200);
  expect(await response.json()).toMatchObject({ id: row.id, version: row.version + 2, deleted_by: row.owner });
  await expect(page.getByRole('heading', { name: 'My RFIs', exact: true })).toBeVisible();
  await expect(page.getByRole('status')).toHaveText('Draft deleted.');
  await page.getByLabel('Search RFIs', { exact: true }).fill(row.number);
  await expect(page.getByRole('link', { name: row.number, exact: true })).toHaveCount(0);
  expect((await api.get(`rfis/${row.id}/`)).status()).toBe(404);
  await page.getByRole('link', { name: 'Dashboard', exact: true }).click();
  await expect(total).toHaveText(String(before - 1));
  expect(errors).toEqual([]);
  await api.dispose();
});

test('engineer, manager and admin retain read access but never see draft workflow controls', async ({ page, baseURL }) => {
  const errors = watch_console(page);
  const api = await backend(baseURL, 'contractor');
  const [panel] = await panels(api);
  const layer = (await rows(api, 'layers/'))[0];
  const response = await api.post('rfis/', { data: { package: panel.id, layer: layer.id, start: 3500, end: 3600 } });
  expect(response.status()).toBe(201);
  const row = await response.json();
  for (const username of ['engineer1', 'manager', 'admin']) {
    await login(page, username);
    await page.evaluate((id) => {
      window.history.pushState({}, '', `/rfis/${id}`);
      window.dispatchEvent(new PopStateEvent('popstate'));
    }, row.id);
    await expect(page.getByRole('heading', { name: row.number, exact: true })).toBeVisible();
    for (const name of ['Delete Draft', 'Edit draft', 'Submit RFI']) {
      await expect(page.getByRole('button', { name, exact: true })).toHaveCount(0);
    }
  }
  expect((await api.delete(`rfis/${row.id}/`, { data: { version: row.version } })).status()).toBe(200);
  expect(errors).toEqual([]);
  await api.dispose();
});
