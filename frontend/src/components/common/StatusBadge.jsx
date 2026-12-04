import { statuses } from '../../utils/status';

export default function StatusBadge({ status }) {
  const value = statuses[status] || { label: status, color: 'bg-slate-100 text-slate-700' };
  return <span className={`status-badge ${value.color}`}>{value.label}</span>;
}
