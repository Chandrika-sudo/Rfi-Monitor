import axios from 'axios';
import { clear_session, get_tokens, set_tokens } from './session';

const baseURL = import.meta.env.VITE_API_BASE || '/api/v1/';
export const auth_client = axios.create({ baseURL, timeout: 20000 });
export const client = axios.create({ baseURL, timeout: 20000 });
let refreshing = null;

async function refresh_token() {
  const previous = get_tokens();
  try {
    const { data } = await auth_client.post('auth/refresh/', { refresh: previous.refresh });
    if (get_tokens()?.refresh !== previous.refresh) throw new Error('Session ended.');
    set_tokens({ ...previous, ...data });
    return data.access;
  } catch (error) {
    if (get_tokens()?.refresh === previous?.refresh) clear_session();
    throw error;
  } finally {
    refreshing = null;
  }
}

client.interceptors.request.use((config) => {
  const access = get_tokens()?.access;
  if (access) config.headers.Authorization = `Bearer ${access}`;
  return config;
});

client.interceptors.response.use((response) => response, async (error) => {
  const config = error.config;
  if (error.response?.status !== 401 || !config || config._retry || !get_tokens()?.refresh) {
    if (error.response?.status === 401) clear_session();
    return Promise.reject(error);
  }
  config._retry = true;
  const current = get_tokens().access;
  if (config.headers.Authorization !== `Bearer ${current}`) return client(config);
  if (!refreshing) refreshing = refresh_token();
  await refreshing;
  return client(config);
});
