import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { Route } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import Button from '../../components/common/Button';
import { Input } from '../../components/common/Fields';
import ErrorMessage from '../../components/common/ErrorMessage';

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [error, set_error] = useState(null);
  const [busy, set_busy] = useState(false);
  async function submit(event) {
    event.preventDefault();
    set_busy(true);
    set_error(null);
    try {
      await login(Object.fromEntries(new FormData(event.currentTarget)));
      navigate('/dashboard', { replace: true });
    } catch (failure) {
      set_error(failure);
    } finally {
      set_busy(false);
    }
  }
  if (user) return <Navigate to="/dashboard" replace />;
  return <main className="auth-layout"><section className="login-panel">
    <div className="login-brand"><Route size={28} /><strong>InfraTrack</strong></div>
    <h1>Sign in to your workspace</h1><p>Manage road inspections and approved construction progress.</p>
    <form onSubmit={submit} className="stack"><Input label="Username" name="username" autoComplete="username" required autoFocus />
      <Input label="Password" name="password" type="password" autoComplete="current-password" required />
      <ErrorMessage error={error} /><Button type="submit" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</Button>
    </form><p className="login-note">Use your assigned contractor, engineer, manager or admin account.</p>
  </section></main>;
}
