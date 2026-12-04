import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { useQuery } from '@tanstack/react-query';
import { get_rows } from '../../api/resources';
import QueryState from '../common/QueryState';
import EmptyState from '../common/EmptyState';

export default function ProgressChart({ package_id, layer_id, report_date = '' }) {
  const params = { package: package_id, layer: layer_id, report_date };
  const query = useQuery({ queryKey: ['timeline', params], queryFn: () => get_rows('timeline', params), enabled: Boolean(package_id && layer_id) });
  if (!package_id || !layer_id) return null;
  const rows = query.data || [];
  return <section className="panel"><h2 className="section-heading">Cumulative planned vs actual · kilometres</h2>
    <QueryState queries={[query]}>{!rows.length ? <EmptyState>No monthly plan or approved progress is available for this layer.</EmptyState>
      : <><div className="chart-box" role="img" aria-label="Cumulative planned and actual progress chart">
        <ResponsiveContainer width="100%" height="100%" minWidth={0} initialDimension={{ width: 700, height: 280 }}>
          <LineChart data={rows} margin={{ top: 8, right: 18, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="month" tickFormatter={(value) => value.slice(0, 7)} />
            <YAxis unit=" km" width={65} /><Tooltip labelFormatter={(value) => String(value).slice(0, 7)}
              formatter={(value) => value == null ? '—' : `${Number(value).toFixed(3)} km`} /><Legend />
            <Line type="linear" dataKey="planned_km" name="Planned" stroke="#58728e" dot={false} strokeWidth={2} isAnimationActive={false} />
            <Line type="linear" dataKey="actual_km" name="Actual approved" stroke="#2e8057" dot={{ r: 3 }} connectNulls={false} strokeWidth={2} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </div><p className="px-5 pb-4 text-sm text-slate-600">Monthly cutoffs; the reporting month includes approvals through the reporting date. Future actuals are not projected.</p></>}
    </QueryState>
  </section>;
}
