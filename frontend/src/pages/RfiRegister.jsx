import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../api/resources';
import { useAuth } from '../context/AuthContext';
import { statuses, active_statuses } from '../utils/status';
import PageHeader from '../components/common/PageHeader';
import PackageFilters from '../components/common/PackageFilters';
import { Select } from '../components/common/Fields';
import QueryState from '../components/common/QueryState';
import RfiTable from '../components/rfi/RfiTable';

export default function RfiRegister({ queue = false }) {
  const { user } = useAuth();
  const location = useLocation();
  const [package_id, set_package] = useState('');
  const [layer_id, set_layer] = useState('');
  const [status, set_status] = useState('');
  const [overdue, set_overdue] = useState(false);
  const params = { package: package_id, layer: layer_id, status };
  const query = useQuery({ queryKey: ['rfis', params], queryFn: () => get_rows('rfis', params) });
  const late = useQuery({ queryKey: ['overdue', params], queryFn: () => get_rows('overdue', params), enabled: queue });
  let rows = query.data || [];
  if (queue) rows = rows.filter((row) => active_statuses.includes(row.status));
  if (overdue) rows = rows.filter((row) => late.data?.some((alert) => alert.id === row.id));
  return <div className="stack"><PageHeader title={queue ? 'Inspection queue' : user.role === 'CONTRACTOR' ? 'My RFIs' : 'RFI register'}
    description="Inspect chainage, current status and revision history."
    actions={user.role === 'CONTRACTOR' && <Link className="button button-primary" to="/rfis/new">Create RFI</Link>} />
    {location.state?.message && <p className="notice" role="status">{location.state.message}</p>}
    <PackageFilters package_id={package_id} layer_id={layer_id} on_package={set_package} on_layer={set_layer}>
      <Select label="Status" value={status} onChange={(event) => set_status(event.target.value)}>
        <option value="">{queue ? 'All pending inspections' : 'All statuses'}</option>
        {Object.entries(statuses).filter(([key]) => key !== 'DELETED' && (!queue || active_statuses.includes(key)))
          .map(([key, value]) => <option key={key} value={key}>{value.label}</option>)}
      </Select>{queue && <label className="flex items-center gap-2 pt-5 text-sm"><input type="checkbox" checked={overdue}
        onChange={(event) => set_overdue(event.target.checked)} />Overdue only</label>}
    </PackageFilters><QueryState queries={queue ? [query, late] : [query]}><RfiTable rows={rows} /></QueryState>
  </div>;
}
