import { useReference } from '../../context/ReferenceContext';
import { chainage, date_time, label_for } from '../../utils/format';
import StatusBadge from '../common/StatusBadge';

export default function RfiInfo({ row, approved, package_row }) {
  const { packages, layers } = useReference();
  const values = [['Package', package_row?.code || label_for(packages, row.package)], ['Layer', label_for(layers, row.layer)],
    ['Chainage', `${chainage(row.start)} to ${chainage(row.end)}`], ['Status', <StatusBadge key="status" status={row.status} />],
    ['Version', row.version], ['Submitted', date_time(row.submitted_at)], ['Created', date_time(row.created_at)],
    ...(row.deleted_at ? [['Draft deleted', date_time(row.deleted_at)]] : []),
    ['Decision date', date_time(row.decided_at)], ['Inspection schedule', date_time(row.inspection?.scheduled_at)],
    ['Inspected', date_time(row.inspection?.inspected_at)],
    ['Approved portion', approved ? `${chainage(approved.start)} to ${chainage(approved.end)} · ${((approved.end - approved.start) / 1000).toFixed(3)} km` : '—']];
  return <section className="panel"><dl className="detail-grid">{values.map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>
    <div className="stack border-t border-slate-200 p-5"><div><h3>Work / correction notes</h3><p className="whitespace-pre-wrap">{row.notes || 'No notes recorded.'}</p></div>
      <div><h3>Engineer observations</h3><p className="whitespace-pre-wrap">{row.inspection?.notes || 'No observations recorded.'}</p></div>
      {row.reason && <div><h3>Decision / rejection reason</h3><p className="whitespace-pre-wrap">{row.reason}</p></div>}
    </div>
  </section>;
}
