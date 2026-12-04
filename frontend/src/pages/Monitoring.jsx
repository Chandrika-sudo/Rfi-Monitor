import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../api/resources';
import { useReference } from '../context/ReferenceContext';
import { chainage, date_time, label_for } from '../utils/format';
import PageHeader from '../components/common/PageHeader';
import PackageFilters from '../components/common/PackageFilters';
import QueryState from '../components/common/QueryState';
import TableView from '../components/common/TableView';
import StatusBadge from '../components/common/StatusBadge';

export default function Monitoring({ overdue_only = false }) {
  const { packages, layers } = useReference();
  const [package_id, set_package] = useState('');
  const [layer_id, set_layer] = useState('');
  const params = { package: package_id, layer: layer_id };
  const stuck = useQuery({ queryKey: ['stuck', params], queryFn: () => get_rows('stuck', params), enabled: !overdue_only });
  const overdue = useQuery({ queryKey: ['overdue', params], queryFn: () => get_rows('overdue', params) });
  const shared = [{ key: 'package', label: 'Package', render: (row) => label_for(packages, row.package) },
    { key: 'layer', label: 'Layer', render: (row) => label_for(layers, row.layer) },
    { key: 'chainage', label: 'Chainage', render: (row) => `${chainage(row.start)} to ${chainage(row.end)}` }];
  const stuck_columns = [...shared, { key: 'next_layer', label: 'Next required layer' },
    { key: 'approved_at', label: 'Lower-layer approval', render: (row) => date_time(row.approved_at) },
    { key: 'duration_days', label: 'Stuck days' },
    { key: 'view', label: 'Stretch', render: (row) => <Link className="text-link" to={`/strip?package=${row.package}&layer=${row.layer}&start=${row.start}&end=${row.end}`}>View stretch</Link> }];
  const overdue_columns = [{ key: 'number', label: 'RFI', render: (row) => <Link className="text-link" to={`/rfis/${row.id}`}>{row.number}</Link> },
    ...shared, { key: 'submitted_at', label: 'Submitted', render: (row) => date_time(row.submitted_at) },
    { key: 'duration_hours', label: 'Waiting hours' }, { key: 'status', label: 'Status', render: (row) => <StatusBadge status={row.status} /> }];
  return <div className="stack"><PageHeader title={overdue_only ? 'Overdue inspections' : 'Construction & inspection alerts'}
    description="Construction: more than 30 days without the next layer starting. Inspections: more than 48 hours since submission." />
    <PackageFilters package_id={package_id} layer_id={layer_id} on_package={set_package} on_layer={set_layer} />
    {!overdue_only && <><h2>Stuck stretches</h2><QueryState queries={[stuck]}><TableView rows={stuck.data || []} columns={stuck_columns} label="Stuck stretches" /></QueryState></>}
    <h2>Overdue inspections</h2><QueryState queries={[overdue]}><TableView rows={overdue.data || []} columns={overdue_columns} label="Overdue inspections" /></QueryState>
  </div>;
}
