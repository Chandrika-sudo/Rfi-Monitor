import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import { auth_client, client } from '../src/api/client';
import { clear_session, get_tokens, on_expired, set_tokens } from '../src/api/session';

const original = { client: client.defaults.adapter, auth: auth_client.defaults.adapter };
const response = (config, data = {}) => ({ config, data, status: 200, statusText: 'OK', headers: {} });
const unauthorized = (config) => new AxiosError('Expired', 'ERR_BAD_REQUEST', config, null, { status: 401, data: {} });

beforeEach(() => set_tokens({ access: 'expired', refresh: 'refresh-token' }));
afterEach(() => {
  clear_session();
  client.defaults.adapter = original.client;
  auth_client.defaults.adapter = original.auth;
});

describe('JWT refresh', () => {
  it('shares one refresh and retries simultaneous expired requests', async () => {
    auth_client.defaults.adapter = vi.fn(async (config) => response(config, { access: 'renewed' }));
    client.defaults.adapter = vi.fn(async (config) => {
      if (config.headers.Authorization === 'Bearer expired') throw unauthorized(config);
      return response(config, { ok: true });
    });
    const rows = await Promise.all([client.get('rfis/'), client.get('packages/')]);
    expect(rows.every((row) => row.data.ok)).toBe(true);
    expect(auth_client.defaults.adapter).toHaveBeenCalledTimes(1);
    expect(client.defaults.adapter).toHaveBeenCalledTimes(4);
    expect(get_tokens().access).toBe('renewed');
  });
  it('clears authentication when refresh fails', async () => {
    const expired = vi.fn();
    const unsubscribe = on_expired(expired);
    auth_client.defaults.adapter = vi.fn(async (config) => { throw unauthorized(config); });
    client.defaults.adapter = async (config) => { throw unauthorized(config); };
    await expect(client.get('rfis/')).rejects.toThrow('Expired');
    expect(get_tokens()).toBeNull();
    expect(expired).toHaveBeenCalledTimes(1);
    unsubscribe();
  });
  it('never enters an infinite retry loop', async () => {
    auth_client.defaults.adapter = vi.fn(async (config) => response(config, { access: 'renewed' }));
    client.defaults.adapter = vi.fn(async (config) => { throw unauthorized(config); });
    await expect(client.get('rfis/')).rejects.toThrow('Expired');
    expect(auth_client.defaults.adapter).toHaveBeenCalledTimes(1);
    expect(client.defaults.adapter).toHaveBeenCalledTimes(2);
    expect(get_tokens()).toBeNull();
  });
  it('does not restore a session logged out during refresh', async () => {
    let release;
    auth_client.defaults.adapter = vi.fn((config) => new Promise((resolve) => {
      release = () => resolve(response(config, { access: 'renewed' }));
    }));
    client.defaults.adapter = async (config) => { throw unauthorized(config); };
    const pending = client.get('rfis/');
    const settled = expect(pending).rejects.toThrow('Session ended');
    await vi.waitFor(() => expect(release).toBeTypeOf('function'));
    clear_session();
    release();
    await settled;
    expect(get_tokens()).toBeNull();
  });
});
