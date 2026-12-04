import { useEffect, useRef, useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { ReferenceContext } from '../../context/ReferenceContext';
import { useAuth } from '../../context/AuthContext';
import ErrorMessage from '../common/ErrorMessage';
import QueryState from '../common/QueryState';
import Sidebar from './Sidebar';
import Navbar from './Navbar';

export default function AppLayout() {
  const [open, set_open] = useState(false);
  const [error, set_error] = useState(null);
  const { reload_user } = useAuth();
  const location = useLocation();
  const queries = useQueryClient();
  const previous = useRef(null);
  const packages = useQuery({ queryKey: ['packages'], queryFn: () => get_rows('packages'),
    refetchInterval: 10000, refetchOnWindowFocus: true });
  const layers = useQuery({ queryKey: ['layers'], queryFn: () => get_rows('layers') });
  const { refetch } = packages;
  const signature = packages.data ? JSON.stringify(packages.data.map((row) => row.id)) : null;
  useEffect(() => { refetch(); }, [location.key, refetch]);
  useEffect(() => {
    const old = previous.current;
    previous.current = signature;
    if (old && signature && old !== signature) {
      queries.invalidateQueries({ predicate: (query) => query.queryKey[0] !== 'packages' });
      reload_user().then(() => set_error(null)).catch(set_error);
    }
  }, [signature, queries, reload_user]);
  return <div className="app-layout" data-testid="app-layout">
    <Sidebar open={open} on_close={() => set_open(false)} />
    <div className="app-workspace"><Navbar on_menu={() => set_open(true)} />
      <main className="page-container"><QueryState queries={[packages, layers]}>
        <ReferenceContext.Provider value={{ packages: packages.data || [], layers: layers.data || [] }}>
          {error ? <ErrorMessage error={error} retry={() => reload_user().then(() => set_error(null)).catch(set_error)} /> : <Outlet />}
        </ReferenceContext.Provider>
      </QueryState></main>
    </div>
  </div>;
}
