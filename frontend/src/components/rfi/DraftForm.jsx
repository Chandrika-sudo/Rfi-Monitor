import { useState } from 'react';
import { useReference } from '../../context/ReferenceContext';
import { useAuth } from '../../context/AuthContext';
import { chainage } from '../../utils/format';
import { Select, Textarea } from '../common/Fields';
import Button from '../common/Button';
import ErrorMessage from '../common/ErrorMessage';
import ChainageFields from './ChainageFields';

export default function DraftForm({ row, on_save, on_cancel, busy, error }) {
  const { packages, layers } = useReference();
  const { user } = useAuth();
  const [package_id, set_package] = useState(row?.package || packages[0]?.id || '');
  const [layer_id, set_layer] = useState(row?.layer || layers[0]?.id || '');
  const [start, set_start] = useState(row ? chainage(row.start) : '');
  const [end, set_end] = useState(row ? chainage(row.end) : '');
  const [notes, set_notes] = useState(row?.notes || '');
  function submit(event) {
    event.preventDefault();
    const values = { start, end, notes };
    if (row) values.version = row.version;
    else Object.assign(values, { package: Number(package_id), layer: Number(layer_id) });
    on_save(values);
  }
  return <form className="stack" onSubmit={submit}><fieldset disabled={busy} className="stack">
    <div className="form-grid"><Select label="Package" value={package_id} disabled={Boolean(row)} required onChange={(event) => set_package(event.target.value)}>
      {packages.map((item) => <option key={item.id} value={item.id}>{item.code}</option>)}</Select>
      <Select label="Layer" value={layer_id} disabled={Boolean(row)} required onChange={(event) => set_layer(event.target.value)}>
        {layers.map((item) => <option key={item.id} value={item.id}>{item.code} · {item.name}</option>)}</Select></div>
    {row?.parent && <p className="text-sm text-slate-600">This correction retains its rejected chainage. Update the correction notes before submission.</p>}
    <ChainageFields start={start} end={end} on_start={set_start} on_end={set_end} disabled={Boolean(row?.parent)}
      minimum_length={user.minimum_rfi_length} correction={Boolean(row?.parent)} />
    <Textarea label="Work / correction notes" value={notes} maxLength={5000} onChange={(event) => set_notes(event.target.value)} />
    <ErrorMessage error={error} /><div className="form-actions"><Button variant="secondary" onClick={on_cancel}>Cancel</Button>
      <Button type="submit" disabled={!package_id || !layer_id}>{busy ? 'Saving…' : row ? 'Save draft' : 'Create draft'}</Button></div>
  </fieldset></form>;
}
