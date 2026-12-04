import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import { chainage } from '../../utils/format';
import { strip_statuses } from '../../utils/strip';
import QueryState from '../common/QueryState';
import RfiTable from '../rfi/RfiTable';

export default function StretchDetails({ package_id, selected }) {
  const params = { package: package_id, layer: selected.layer, start: chainage(selected.start), end: chainage(selected.end) };
  const query = useQuery({ queryKey: ['rfis', params], queryFn: () => get_rows('rfis', params) });
  return <section className="panel" aria-label="Selected stretch"><div className="section-heading"><h2>Selected stretch · {chainage(selected.start)} to {chainage(selected.end)}</h2>
    <p className="text-sm text-slate-600">{strip_statuses[selected.status]?.label || 'Inspection history'} · All associated revisions are retained below.</p></div>
    <QueryState queries={[query]}><RfiTable rows={query.data || []} label="Stretch RFI history" /></QueryState>
  </section>;
}
