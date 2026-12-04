import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../api/resources';
import { useAuth } from '../context/AuthContext';
import { active_statuses } from '../utils/status';
import PageHeader from '../components/common/PageHeader';
import PackageFilters from '../components/common/PackageFilters';
import QueryState from '../components/common/QueryState';
import StatCard from '../components/common/StatCard';
import RfiTable from '../components/rfi/RfiTable';

export default function WorkDashboard() {
  const { user } = useAuth();
  const [package_id, set_package] = useState('');
  const query = useQuery({ queryKey: ['rfis', { package: package_id }], queryFn: () => get_rows('rfis', { package: package_id }) });
  const rows = query.data || [];
  const stats = [['Total RFIs', rows.length], ['Pending RFIs', rows.filter((row) => active_statuses.includes(row.status)).length],
    ['Approved RFIs', rows.filter((row) => row.status === 'APPROVED').length],
    ['Rejected / partly approved', rows.filter((row) => ['REJECTED', 'PARTLY_APPROVED'].includes(row.status)).length]];
  const recent = [...rows].sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at)).slice(0, 6);
  return <div className="stack"><PageHeader title="Dashboard" description={user.role === 'CONTRACTOR'
    ? 'Your inspection requests and recent activity.' : 'Assigned inspection requests and current decisions.'}
    actions={<Link className="button button-primary" to={user.role === 'CONTRACTOR' ? '/rfis/new' : '/inspections'}>
      {user.role === 'CONTRACTOR' ? 'Create RFI' : 'Open inspection queue'}</Link>} />
    <PackageFilters package_id={package_id} on_package={set_package} />
    <QueryState queries={[query]}><div className="stat-grid">{stats.map(([label, value]) => <StatCard key={label} label={label} value={value} />)}</div>
      <section className="panel"><h2 className="section-heading">Recent activity</h2><RfiTable rows={recent} paginated={false} label="Recent activity" /></section>
    </QueryState>
  </div>;
}
