import { test, expect } from '@playwright/test';
import { backend, login, open_rfi, panels, rows, watch_console } from './helpers';

test('Variant D rejects short and partial-gap requests and accepts exact 100m and complete 50m gaps', async ({ page, baseURL }) => {
  const errors = watch_console(page);
  const api = await backend(baseURL, 'contractor');
  const [panel] = await panels(api);
  const layer = (await rows(api, 'layers/')).find((row) => row.code === 'EMB');
  const before = (await rows(api, 'progress/layers/', { package: panel.id, layer: layer.id }))[0].actual_metres;
  let gap;
  await login(page, 'contractor');
  for (const [start, end, accepted] of [
    ['13+000', '13+075', false], ['13+000', '13+100', true],
    ['12+210', '12+240', false], ['12+200', '12+250', true],
  ]) {
    await page.getByRole('link', { name: 'Create RFI', exact: true }).first().click();
    await page.getByLabel('Package', { exact: true }).selectOption(String(panel.id));
    await page.getByLabel('Layer', { exact: true }).selectOption(String(layer.id));
    await page.getByLabel('Start chainage', { exact: true }).fill(start);
    await page.getByLabel('End chainage', { exact: true }).fill(end);
    await expect(page.getByText('Minimum RFI length: 100 m. Shorter requests are allowed when they fill a gap between approved stretches.')).toBeVisible();
    await page.getByRole('button', { name: 'Create draft', exact: true }).click();
    await expect(page.getByRole('status')).toContainText('Draft created');
    const id = page.url().split('/').pop();
    await expect(page.getByRole('button', { name: 'Submit RFI', exact: true })).toBeEnabled();
    await page.getByRole('button', { name: 'Submit RFI', exact: true }).click();
    const result = page.waitForResponse((response) => response.url().endsWith(`/rfis/${id}/submit/`));
    await page.getByRole('dialog').getByRole('button', { name: 'Submit RFI', exact: true }).click();
    const response = await result;
    expect(response.status()).toBe(accepted ? 200 : 400);
    if (accepted) {
      await expect(page.getByRole('dialog')).not.toBeVisible();
      expect((await (await api.get(`rfis/${id}/`)).json()).status).toBe('SUBMITTED');
      if (start === '12+200') gap = await (await api.get(`rfis/${id}/`)).json();
    } else {
      const data = await response.json();
      expect(data.error.code).toBe('minimum_length');
      await expect(page.getByRole('dialog').getByRole('alert')).toContainText(data.error.details.message);
      expect((await (await api.get(`rfis/${id}/`)).json()).status).toBe('DRAFT');
      await page.getByRole('button', { name: 'Cancel', exact: true }).click();
    }
  }
  await page.getByRole('button', { name: 'Logout', exact: true }).click();
  await login(page, 'engineer1');
  await open_rfi(page, gap);
  await page.getByRole('button', { name: 'Schedule inspection', exact: true }).click();
  await page.getByLabel('Inspection date and time').fill(new Date(Date.now() + 172800000).toISOString().slice(0, 16));
  await page.getByRole('dialog').getByRole('button', { name: 'Schedule inspection', exact: true }).click();
  await page.getByRole('button', { name: 'Record inspection', exact: true }).click();
  await page.getByLabel('Inspection observations').fill('Complete 50 metre gap inspected');
  await page.getByRole('button', { name: 'Mark as inspected', exact: true }).click();
  await page.getByRole('button', { name: 'Approve RFI', exact: true }).click();
  const approval = page.waitForResponse((response) => response.url().endsWith(`/rfis/${gap.id}/approve/`));
  await page.getByRole('dialog').getByRole('button', { name: 'Approve RFI', exact: true }).click();
  expect((await approval).status()).toBe(200);
  await expect(page.getByRole('dialog')).not.toBeVisible();
  const approved = await (await api.get(`rfis/${gap.id}/`)).json();
  expect(approved).toMatchObject({ status: 'APPROVED', start: 12200, end: 12250 });
  const progress = (await rows(api, 'progress/layers/', { package: panel.id, layer: layer.id }))[0];
  expect(progress.actual_metres - before).toBe(50);
  expect(errors).toEqual([]);
  await api.dispose();
});
