import { chainage, metres } from '../../utils/format';

export default function PartialPreview({ row, start, end }) {
  const left = metres(start);
  const right = metres(end);
  const valid = left != null && right > left && left >= row.start && right <= row.end;
  if (!valid) return <p className="text-sm text-slate-600">Enter an approved range inside the original chainage.</p>;
  const total = row.end - row.start;
  const rejected = [[row.start, left], [right, row.end]].filter(([a, b]) => b > a);
  return <div className="partial-preview"><svg viewBox="0 0 500 32" role="img" aria-label="Partial approval preview">
    <rect x="0" y="4" width="500" height="24" fill="#c64b45" />
    <rect x={(left - row.start) / total * 500} y="4" width={(right - left) / total * 500} height="24" fill="#36845b" />
  </svg><p>Approved: {chainage(left)} to {chainage(right)} · <strong>{((right - left) / 1000).toFixed(3)} km</strong></p>
    <p className="text-sm">Rejected portions: {rejected.length ? rejected.map(([a, b]) => `${chainage(a)} to ${chainage(b)}`).join('; ') : 'None — choose a proper subrange.'}</p>
    <p className="text-sm text-slate-600">Green: approved · Red: rejected. Final validation occurs when you confirm.</p>
  </div>;
}
