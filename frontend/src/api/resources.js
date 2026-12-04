import { auth_client, client } from './client';

const paths = {
  packages: 'packages/', layers: 'layers/', users: 'users/', companies: 'companies/',
  memberships: 'memberships/', rfis: 'rfis/', plans: 'plans/', audit: 'audit/', archives: 'archives/',
  progress: 'progress/layers/', summary: 'progress/summary/', strip: 'progress/strip/',
  timeline: 'progress/timeline/', stuck: 'progress/stuck-stretches/', overdue: 'progress/overdue-inspections/',
};

export async function get_rows(kind, params = {}) {
  const values = Object.fromEntries(Object.entries(params).filter(([, value]) => value !== '' && value != null));
  const rows = [];
  let page = 1;
  let next = true;
  while (next) {
    const { data } = await client.get(paths[kind] || kind, { params: { ...values, page } });
    rows.push(...data.results);
    next = Boolean(data.next);
    page += 1;
  }
  return rows;
}

export async function get_rfi(id) {
  return (await client.get(`${paths.rfis}${id}/`)).data;
}

export function get_history(id) {
  return get_rows(`${paths.rfis}${id}/history/`);
}

export async function rfi_action(id, action, values) {
  return (await client.post(`${paths.rfis}${id}/${action}/`, values)).data;
}

export async function save_row(kind, values, id) {
  const path = paths[kind] + (id ? `${id}/` : '');
  return (await client.request({ url: path, method: id ? 'patch' : 'post', data: values })).data;
}

export function delete_row(kind, id, values) {
  return client.delete(`${paths[kind]}${id}/`, { data: values });
}

export async function delete_draft(id, values) {
  return (await delete_row('rfis', id, values)).data;
}

export async function upload_plan(file) {
  const form = new FormData();
  form.append('file', file);
  return (await client.post(`${paths.plans}import/`, form)).data;
}

export async function login_user(values) {
  return (await auth_client.post('auth/login/', values)).data;
}

export async function current_user() {
  return (await client.get('auth/me/')).data;
}

export async function get_archive(id) {
  return (await client.get(`${paths.archives}${id}/`)).data;
}

export async function get_archive_rfi(id, revision_id) {
  return (await client.get(`${paths.archives}${id}/rfis/${revision_id}/`)).data;
}
