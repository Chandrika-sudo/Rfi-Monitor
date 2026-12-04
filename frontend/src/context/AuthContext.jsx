import { createContext, useContext, useEffect, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { current_user, login_user } from '../api/resources';
import { clear_session, on_expired, set_tokens } from '../api/session';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, set_user] = useState(null);
  const queries = useQueryClient();
  useEffect(() => on_expired(() => {
    set_user(null);
    queries.clear();
  }), [queries]);
  async function reload_user() {
    const data = await current_user();
    set_user(data);
    return data;
  }
  async function login(values) {
    try {
      set_tokens(await login_user(values));
      return await reload_user();
    } catch (error) {
      clear_session();
      throw error;
    }
  }
  return <AuthContext.Provider value={{ user, login, reload_user, logout: clear_session }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
