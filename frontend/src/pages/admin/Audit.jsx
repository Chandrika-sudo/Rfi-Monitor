import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { date_time, label_for } from '../../utils/format';
import PageHeader from '../../components/common/PageHeader';
import { Input } from '../../components/common/Fields';
import QueryState from '../../components/common/QueryState';
import TableView from '../../components/common/TableView';

export default function Audit() {
  const [params] = useSearchParams();
  const [filters, set_filters] = useState({ entity_type: '', entity_id: '', action: '', package: params.get('package') || '' });
  const query = useQuery({ queryKey: ['audit', filters], queryFn: () => get_rows('audit', filters) });
  const users = useQuery({ queryKey: ['users'], queryFn: () => get_rows('users') });
  const values = (row, key) => <details><summary className="text-link cursor-pointer">View values</summary><pre className="json-values">{JSON.stringify(row[key], null, 2)}</pre></details>;
  const columns = [{ key: 'timestamp', label: 'Timestamp', render: (row) => date_time(row.timestamp) },
    { key: 'user', label: 'User', render: (row) => row.user ? label_for(users.data || [], row.user, 'username') : 'System' },
    { key: 'action', label: 'Action' }, { key: 'entity', label: 'Entity', render: (row) => `${row.entity_type} #${row.entity_id}` },
    { key: 'previous', label: 'Previous values', render: (row) => values(row, 'previous') },
    { key: 'current', label: 'New values', render: (row) => values(row, 'current') }];
  return <div className="stack"><PageHeader title="Audit logs" description="Read-only server history of business-data changes." />
    <div className="filter-bar">{Object.entries(filters).map(([key, value]) => <Input key={key} label={key.replaceAll('_', ' ')} value={value}
      onChange={(event) => set_filters((previous) => ({ ...previous, [key]: event.target.value }))} />)}</div>
    <QueryState queries={[query, users]}><TableView rows={query.data || []} columns={columns} label="Audit history" /></QueryState>
  </div>;
}
