import { chainage } from '../../utils/format';
import { effective_segments, strip_position, strip_statuses } from '../../utils/strip';

export default function ChainageStrip({ package_row, layers, reservations, rfis, left, right, on_select }) {
  const ordered = [...layers].sort((a, b) => b.position - a.position);
  const height = ordered.length * 52 + 70;
  const ticks = Array.from({ length: 5 }, (_, index) => Math.round(left + (right - left) * index / 4));
  return <div className="strip-scroll"><svg className="chainage-strip" viewBox={`0 0 1090 ${height}`} role="img" aria-label="Layer-wise chainage strip">
    {ticks.map((value) => <g key={value}><text x={120 + (value - left) / (right - left) * 900} y="24" textAnchor="middle">{chainage(value)}</text>
      <line x1={120 + (value - left) / (right - left) * 900} x2={120 + (value - left) / (right - left) * 900} y1="36" y2={height - 20} stroke="#dce2e7" />
    </g>)}
    {ordered.map((layer, index) => <g key={layer.id}><text x="105" y={65 + index * 52} textAnchor="end">{['EMB', 'SG'].includes(layer.code) ? layer.name : layer.code}</text>
      {effective_segments(package_row, layer, reservations, rfis).map((row) => {
        const position = strip_position(row.start, row.end, left, right);
        if (!position) return null;
        const label = `${layer.code}: ${strip_statuses[row.status].label}, ${chainage(row.start)} to ${chainage(row.end)}`;
        return <rect key={`${row.start}-${row.end}`} x={120 + position.x} y={44 + index * 52} width={position.width} height="32"
          fill={strip_statuses[row.status].color} stroke="white" strokeWidth="1" tabIndex="0" role="button" aria-label={label}
          data-status={row.status} data-layer={layer.code} data-start={row.start} data-end={row.end} onClick={() => on_select(row)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' || event.key === ' ') {
              event.preventDefault();
              on_select(row);
            }
          }}><title>{label}</title></rect>;
      })}
    </g>)}
  </svg></div>;
}
