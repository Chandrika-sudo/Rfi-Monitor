import { useQueries } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { get_rows } from '../../api/resources';
import PageHeader from '../../components/common/PageHeader';
import QueryState from '../../components/common/QueryState';
import StatCard from '../../components/common/StatCard';

const resources = [['users', 'Users'], ['companies', 'Companies'], ['packages', 'Packages'], ['layers', 'Layers'], ['memberships', 'Assignments']];

export default function AdminDashboard() {
  const queries = useQueries({ queries: resources.map(([kind]) => ({ queryKey: [kind], queryFn: () => get_rows(kind) })) });
  return <div className="stack"><PageHeader title="Dashboard" description="Accounts, road configuration and package access." />
    <QueryState queries={queries}><div className="stat-grid">{resources.map(([kind, label], index) =>
      <Link key={kind} to={`/admin/${kind}`} className="block hover:outline outline-slate-300"><StatCard label={label} value={queries[index].data?.length || 0} /></Link>)}</div>
    </QueryState><section className="panel p-5 stack"><h2>Configuration and history</h2><p>Assignments determine package access. Existing inspection records protect layer order, package identity and contractor ownership.</p>
      <Link className="text-link" to="/admin/audit">View audit history</Link></section>
  </div>;
}
