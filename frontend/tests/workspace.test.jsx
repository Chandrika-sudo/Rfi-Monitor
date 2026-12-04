import { expect, it, vi } from 'vitest';
import { act, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReferenceContext } from '../src/context/ReferenceContext';
import PackageFilters from '../src/components/common/PackageFilters';
import AppLayout from '../src/components/layout/AppLayout';

const data = vi.hoisted(() => ({ packages: [{ id: 1, code: 'PKG-1' }], layers: [],
  auth: { user: { id: 1, username: 'contractor', role: 'CONTRACTOR' }, reload_user: vi.fn().mockResolvedValue({}), logout: vi.fn() } }));
vi.mock('../src/api/resources', () => ({ get_rows: (kind) => Promise.resolve(data[kind] || []) }));
vi.mock('../src/context/AuthContext', () => ({ useAuth: () => data.auth }));

it('removes an archived selection and selects the new active panel', async () => {
  const change = vi.fn();
  const value = { packages: [{ id: 1, code: 'PKG-1' }, { id: 3, code: 'PANEL-NEW', kind: 'PANEL' }], layers: [] };
  render(<ReferenceContext.Provider value={value}><PackageFilters package_id="2" on_package={change} all_packages={false} /></ReferenceContext.Provider>);
  await waitFor(() => expect(change).toHaveBeenCalledWith('3'));
  expect(screen.queryByRole('option', { name: 'PANEL-OLD' })).not.toBeInTheDocument();
});

it('invalidates dashboard/list caches and refreshes assignments when active package IDs change', async () => {
  const queries = new QueryClient({ defaultOptions: { queries: { staleTime: Infinity } } });
  queries.setQueryData(['packages'], data.packages);
  queries.setQueryData(['layers'], []);
  queries.setQueryData(['rfis'], []);
  render(<QueryClientProvider client={queries}><MemoryRouter><Routes><Route element={<AppLayout />}>
    <Route index element={<p>Workspace content</p>} />
  </Route></Routes></MemoryRouter></QueryClientProvider>);
  await screen.findByText('Workspace content');
  act(() => queries.setQueryData(['packages'], [{ id: 3, code: 'PANEL-NEW', kind: 'PANEL' }]));
  await waitFor(() => expect(data.auth.reload_user).toHaveBeenCalled());
  expect(queries.getQueryState(['rfis']).isInvalidated).toBe(true);
  expect(screen.getByTestId('app-layout')).toBeInTheDocument();
});
