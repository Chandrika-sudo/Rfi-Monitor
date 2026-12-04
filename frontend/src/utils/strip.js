export const strip_statuses = {
  APPROVED: { label: 'Approved', color: '#36845b' },
  UNDER_INSPECTION: { label: 'Under inspection', color: '#d49d34' },
  REJECTED: { label: 'Rejected', color: '#c64b45' },
  NOT_STARTED: { label: 'Not started', color: '#dfe5ea' },
};

function rejected_ranges(rfis, reservations) {
  const result = [];
  for (const row of rfis) {
    if (row.status === 'REJECTED') result.push(row);
    if (row.status !== 'PARTLY_APPROVED') continue;
    const approved = reservations.find((item) => item.rfi_id === row.id && item.status === 'APPROVED');
    if (!approved) continue;
    if (row.start < approved.start) result.push({ ...row, end: approved.start });
    if (approved.end < row.end) result.push({ ...row, start: approved.end });
  }
  return result;
}

export function effective_segments(package_row, layer, reservations, rfis) {
  const active = reservations.filter((row) => row.layer === layer.id);
  const rejected = rejected_ranges(rfis.filter((row) => row.layer === layer.id), active);
  const edges = new Set([package_row.start, package_row.end]);
  for (const row of [...active, ...rejected]) {
    edges.add(Math.max(package_row.start, Math.min(package_row.end, row.start)));
    edges.add(Math.max(package_row.start, Math.min(package_row.end, row.end)));
  }
  const points = [...edges].sort((a, b) => a - b);
  const result = [];
  for (let index = 0; index < points.length - 1; index += 1) {
    const start = points[index];
    const end = points[index + 1];
    const covers = (row) => row.start <= start && row.end >= end;
    const approved = active.find((row) => row.status === 'APPROVED' && covers(row));
    const pending = active.find(covers);
    const refused = rejected.filter(covers).sort((a, b) => b.id - a.id)[0];
    const status = approved ? 'APPROVED' : pending ? 'UNDER_INSPECTION' : refused ? 'REJECTED' : 'NOT_STARTED';
    const source = approved || pending || refused;
    const rfi_id = source?.rfi_id ?? source?.id ?? null;
    const last = result[result.length - 1];
    if (last && last.status === status && last.rfi_id === rfi_id && last.end === start) last.end = end;
    else result.push({ start, end, status, layer: layer.id, rfi_id });
  }
  return result;
}

export function strip_position(start, end, left, right, width = 900) {
  const clipped_start = Math.max(start, left);
  const clipped_end = Math.min(end, right);
  if (clipped_end <= clipped_start || right <= left) return null;
  return { x: (clipped_start - left) / (right - left) * width, width: (clipped_end - clipped_start) / (right - left) * width };
}
