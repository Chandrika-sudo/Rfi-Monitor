import { useState } from 'react';
import { useQueries } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { useReference } from '../../context/ReferenceContext';
import { active_statuses } from '../../utils/status';
import PageHeader from '../../components/common/PageHeader';
import PackageFilters from '../../components/common/PackageFilters';
import { Select } from '../../components/common/Fields';
import StatCard from '../../components/common/StatCard';
import QueryState from '../../components/common/QueryState';
import LayerProgress from '../../components/progress/LayerProgress';
import ProgressChart from '../../components/progress/ProgressChart';

export default function ManagerDashboard() {
  const { packages, layers } = useReference();
  const [package_id, set_package] = useState(String(packages[0]?.id || ''));
  const [layer_id, set_layer] = useState(String(layers[0]?.id || ''));
  const queries = useQueries({ queries: ['rfis', 'overdue', 'stuck'].map((kind) => ({
    queryKey: [kind, { package: package_id }], queryFn: () => get_rows(kind, { package: package_id }), enabled: Boolean(package_id),
  })) });
  const rows = queries[0].data || [];
  const stats = [['Total RFIs', rows.length], ['Approved RFIs', rows.filter((row) => row.status === 'APPROVED').length],
    ['Pending inspections', rows.filter((row) => active_statuses.includes(row.status)).length],
    ['Overdue inspections', queries[1].data?.length || 0], ['Stuck stretches', queries[2].data?.length || 0]];
  return <div className="stack"><PageHeader title="Dashboard" description="Package progress, inspection workload and schedule shortfall." />
    <PackageFilters package_id={package_id} on_package={set_package} all_packages={false}>
      <Select label="Chart layer" value={layer_id} onChange={(event) => set_layer(event.target.value)}>
        {layers.map((layer) => <option key={layer.id} value={layer.id}>{layer.code}</option>)}
      </Select></PackageFilters>
    {!package_id ? <p className="empty-state">No packages are assigned to your account.</p> : <>
      <QueryState queries={queries}><div className="stat-grid">{stats.map(([label, value]) => <StatCard key={label} label={label} value={value} />)}</div></QueryState>
      <LayerProgress package_id={package_id} /><ProgressChart package_id={package_id} layer_id={layer_id} />
    </>}
  </div>;
}
