import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { km } from '../../utils/format';
import DataTable from '../common/DataTable';
import QueryState from '../common/QueryState';

const columns = [
  { key: 'layer_code', label: 'Layer' },
  { key: 'planned_km', label: 'Planned km', render: (row) => km(row.planned_km) },
  { key: 'actual_km', label: 'Actual approved km', render: (row) => <strong data-testid={`actual-${row.layer_code}`}>{km(row.actual_km)}</strong> },
  { key: 'completion_percent', label: 'Completion', render: (row) => `${row.completion_percent}%` },
  { key: 'shortfall_km', label: 'Shortfall km', render: (row) => km(row.shortfall_km) },
  { key: 'delay_days', label: 'Delay days', render: (row) => row.delay_days ?? 'No plan' },
];

export default function LayerProgress({ package_id, layer_id = '', report_date = '' }) {
  const params = { package: package_id, layer: layer_id, report_date };
  const query = useQuery({ queryKey: ['progress', params], queryFn: () => get_rows('progress', params), enabled: Boolean(package_id) });
  if (!package_id) return null;
  return <section className="panel"><h2 className="section-heading">Layer-wise progress</h2><QueryState queries={[query]}>
    <DataTable rows={query.data || []} columns={columns} label="Layer-wise progress" />
  </QueryState></section>;
}
