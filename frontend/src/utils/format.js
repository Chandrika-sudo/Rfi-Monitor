export function chainage(value) {
  if (!Number.isInteger(value) || value < 0) return '—';
  return `${Math.floor(value / 1000)}+${String(value % 1000).padStart(3, '0')}`;
}

export function metres(value) {
  if (typeof value === 'number' && Number.isInteger(value) && value >= 0) return value;
  if (!/^\d+\+\d{3}$/.test(String(value))) return null;
  const [km, rest] = value.split('+').map(Number);
  return km * 1000 + rest;
}

export function length_km(start, end) {
  const left = metres(start);
  const right = metres(end);
  return left != null && right > left ? ((right - left) / 1000).toFixed(3) : '—';
}

export function date_time(value) {
  return value ? new Intl.DateTimeFormat('en-IN', {
    dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Kolkata',
  }).format(new Date(value)) : '—';
}

export function km(value) {
  return value == null ? '—' : Number(value).toFixed(3);
}

export function label_for(rows, id, key = 'code') {
  return rows.find((row) => row.id === Number(id))?.[key] || '—';
}
