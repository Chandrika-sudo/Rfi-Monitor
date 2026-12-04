import { useState } from 'react';
import { chainage, metres } from '../../utils/format';
import { Input } from '../common/Fields';
import Button from '../common/Button';

export default function StripControls({ package_row, on_zoom, initial }) {
  const [start, set_start] = useState(chainage(initial?.[0] ?? package_row.start));
  const [end, set_end] = useState(chainage(initial?.[1] ?? package_row.end));
  const [error, set_error] = useState('');
  function zoom(event) {
    event.preventDefault();
    const left = metres(start);
    const right = metres(end);
    if (left == null || right == null || left < package_row.start || right > package_row.end || right <= left) {
      set_error('Enter a valid chainage window inside this package.');
      return;
    }
    set_error('');
    on_zoom([left, right]);
  }
  function reset() {
    set_start(chainage(package_row.start));
    set_end(chainage(package_row.end));
    set_error('');
    on_zoom([package_row.start, package_row.end]);
  }
  return <form className="strip-controls" onSubmit={zoom}>
    <Input label="Zoom start" value={start} onChange={(event) => set_start(event.target.value)} required />
    <Input label="Zoom end" value={end} onChange={(event) => set_end(event.target.value)} required />
    <Button type="submit">Apply zoom</Button><Button variant="secondary" onClick={reset}>Full package</Button>
    {error && <p className="text-red-800 text-sm" role="alert">{error}</p>}
  </form>;
}
