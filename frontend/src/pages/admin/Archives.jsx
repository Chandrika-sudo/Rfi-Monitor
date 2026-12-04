import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { date_time } from '../../utils/format';
import PageHeader from '../../components/common/PageHeader';
import QueryState from '../../components/common/QueryState';
import TableView from '../../components/common/TableView';

export default function Archives() {
  const query = useQuery({ queryKey: ['archives'], queryFn: () => get_rows('archives') });
  const columns = [{ key: 'code', label: 'Package' }, { key: 'name', label: 'Name' },
    { key: 'kind', label: 'Origin' }, { key: 'archived_at', label: 'Archived', render: (row) => date_time(row.archived_at) },
    { key: 'view', label: 'History', render: (row) => <Link className="text-link" to={`/admin/archives/${row.id}`}>View records</Link> }];
  return <div className="stack"><PageHeader title="Archived demonstrations" description="Read-only inspection history excluded from operational workspaces." />
    <QueryState queries={[query]}><TableView rows={query.data || []} columns={columns} label="Archived demonstrations" /></QueryState>
  </div>;
}
