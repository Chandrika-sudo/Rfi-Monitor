import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import ProtectedRoute from '../src/routes/ProtectedRoute';
import AppLayout from '../src/components/layout/AppLayout';
import { navigation, permissions } from '../src/routes/config';
import { pages } from '../src/routes/pages';

const auth = vi.hoisted(() => ({ user: null, logout: vi.fn(), reload_user: vi.fn().mockResolvedValue({}) }));
vi.mock('../src/context/AuthContext', () => ({ useAuth: () => auth }));
vi.mock('../src/api/resources', () => ({ get_rows: vi.fn().mockResolvedValue([]) }));
beforeEach(() => { auth.user = { role: 'CONTRACTOR', username: 'contractor' }; });

function mount(path = '/dashboard') {
  const queries = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } });
  queries.setQueryData(['packages'], []);
  queries.setQueryData(['layers'], []);
  return render(<QueryClientProvider client={queries}><MemoryRouter initialEntries={[path]}><Routes>
    <Route path="/login" element={<p>Login required</p>} /><Route element={<ProtectedRoute />}><Route element={<AppLayout />}>
      <Route path="/dashboard" element={<Link to="/rfis">Open register</Link>} />
      <Route path="/rfis" element={<p>Register content</p>} />
      <Route path="/plans" element={<ProtectedRoute roles={['MANAGER']}><p>Plans content</p></ProtectedRoute>} />
    </Route></Route>
  </Routes></MemoryRouter></QueryClientProvider>);
}

describe('one authenticated layout', () => {
  it('keeps the same layout and navbar mounted while navigating', async () => {
    mount();
    const layout = screen.getByTestId('app-layout');
    const navbar = screen.getByText('Inspection & progress workspace');
    await userEvent.click(screen.getByRole('link', { name: 'Open register' }));
    expect(screen.getByText('Register content')).toBeInTheDocument();
    expect(screen.getByTestId('app-layout')).toBe(layout);
    expect(screen.getByText('Inspection & progress workspace')).toBe(navbar);
    expect(screen.getAllByRole('navigation', { name: 'Main navigation' })).toHaveLength(1);
  });
  it('redirects unauthenticated users before mounting the application', () => {
    auth.user = null;
    mount();
    expect(screen.getByText('Login required')).toBeInTheDocument();
    expect(screen.queryByTestId('app-layout')).not.toBeInTheDocument();
  });
  it('blocks a role-specific deep link', () => {
    mount('/plans');
    expect(screen.getByRole('alert')).toHaveTextContent('Access restricted');
    expect(screen.queryByText('Plans content')).not.toBeInTheDocument();
  });
  it.each(Object.keys(navigation))('shows only %s navigation', (role) => {
    auth.user.role = role;
    mount();
    const nav = screen.getByRole('navigation', { name: 'Main navigation' });
    expect(nav.querySelectorAll('a')).toHaveLength(navigation[role].length);
    for (const [label] of navigation[role]) expect(screen.getByRole('link', { name: label })).toBeInTheDocument();
  });
  it('defines a permitted route for every navigation entry', () => {
    const paths = pages.map(([path]) => path);
    for (const [role, links] of Object.entries(navigation)) {
      for (const [, path] of links) {
        expect(paths).toContain(path);
        expect(permissions[path]).toContain(role);
      }
    }
  });
});
