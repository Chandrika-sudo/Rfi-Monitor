import { expect, request } from '@playwright/test';

async function wait_for_retry(response) {
  const seconds = Number(response.headers()['retry-after'] || 60);
  await new Promise((resolve) => setTimeout(resolve, Math.min(60, seconds + 1) * 1000));
}

export async function login(page, username) {
  await page.goto('/login');
  await page.getByLabel('Username', { exact: true }).fill(username);
  await page.getByLabel('Password', { exact: true }).fill(process.env.DEMO_PASSWORD || 'RoadDemo!2026');
  for (let attempt = 0; attempt < 3; attempt += 1) {
    const pending = page.waitForResponse((response) => response.url().endsWith('/auth/login/') && response.request().method() === 'POST');
    await page.getByRole('button', { name: 'Sign in', exact: true }).click();
    const response = await pending;
    if (response.status() === 429 && attempt < 2) {
      await wait_for_retry(response);
      continue;
    }
    expect(response.status()).toBe(200);
    await expect(page.getByRole('heading', { name: 'Dashboard', exact: true })).toBeVisible();
    return;
  }
}

export async function backend(baseURL, username = 'engineer1') {
  const base = `${baseURL}/api/v1/`;
  const anonymous = await request.newContext({ baseURL: base });
  let response;
  for (let attempt = 0; attempt < 3; attempt += 1) {
    response = await anonymous.post('auth/login/', { data: { username, password: process.env.DEMO_PASSWORD || 'RoadDemo!2026' } });
    if (response.status() !== 429 || attempt === 2) break;
    await wait_for_retry(response);
  }
  expect(response.status()).toBe(200);
  const tokens = await response.json();
  await anonymous.dispose();
  return request.newContext({ baseURL: base, extraHTTPHeaders: { Authorization: `Bearer ${tokens.access}` } });
}

export async function rows(api, path, params = {}) {
  const result = [];
  let page = 1;
  let next = true;
  while (next) {
    const response = await api.get(path, { params: { ...params, page } });
    expect(response.status()).toBe(200);
    const data = await response.json();
    result.push(...data.results);
    next = Boolean(data.next);
    page += 1;
  }
  return result;
}

export async function panels(api) {
  const packages = (await rows(api, 'packages/')).filter((row) => row.kind === 'TEST').sort((a, b) => b.id - a.id);
  expect(packages.length, 'Prepare isolated test fixtures with npm run test:e2e.').toBe(2);
  return packages.slice(0, 2);
}

export async function open_rfi(page, row, contractor = false) {
  await page.getByRole('navigation', { name: 'Main navigation' }).getByRole('link', { name: contractor ? 'My RFIs' : 'RFI Register', exact: true }).click();
  await page.getByLabel('Package', { exact: true }).selectOption(String(row.package));
  await page.getByLabel('Search RFIs', { exact: true }).fill(row.number);
  await page.getByRole('link', { name: row.number, exact: true }).click();
  await expect(page.getByRole('heading', { name: row.number, exact: true })).toBeVisible();
}

export function watch_console(page) {
  const errors = [];
  page.on('pageerror', (error) => errors.push(error.message));
  page.on('console', (message) => {
    if (message.type() === 'error' && !/server responded with a status of (400|401|403|404|409|429)/.test(message.text())) errors.push(message.text());
  });
  return errors;
}
