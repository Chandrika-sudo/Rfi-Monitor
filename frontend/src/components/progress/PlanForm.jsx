import { useState } from 'react';
import { useReference } from '../../context/ReferenceContext';
import { Input, Select } from '../common/Fields';
import Button from '../common/Button';
import ErrorMessage from '../common/ErrorMessage';

export default function PlanForm({ row, package_id, layer_id, on_save, on_cancel, busy, error }) {
  const { packages, layers } = useReference();
  const [values, set_values] = useState({ package: row?.package || package_id || packages[0]?.id || '',
    layer: row?.layer || layer_id || layers[0]?.id || '', month: row?.month?.slice(0, 7) || '', planned_km: row?.planned_km ?? '' });
  function change(key, value) {
    set_values((previous) => ({ ...previous, [key]: value }));
  }
  function submit(event) {
    event.preventDefault();
    const data = { month: values.month, planned_km: values.planned_km };
    if (!row) Object.assign(data, { package: Number(values.package), layer: Number(values.layer) });
    on_save(data);
  }
  return <form className="stack" onSubmit={submit}><fieldset className="stack" disabled={busy}><div className="form-grid">
    <Select label="Package" value={values.package} disabled={Boolean(row)} required onChange={(event) => change('package', event.target.value)}>
      {packages.map((item) => <option value={item.id} key={item.id}>{item.code}</option>)}</Select>
    <Select label="Layer" value={values.layer} disabled={Boolean(row)} required onChange={(event) => change('layer', event.target.value)}>
      {layers.map((item) => <option value={item.id} key={item.id}>{item.code}</option>)}</Select>
    <Input label="Month" type="month" required value={values.month} onChange={(event) => change('month', event.target.value)} />
    <Input label="Incremental planned km" type="number" min="0" max="20" step="0.001" required value={values.planned_km}
      onChange={(event) => change('planned_km', event.target.value)} />
  </div><p className="text-sm text-slate-600">Total incremental distance for this package and layer must stay within its length. Actual progress is calculated from approvals.</p>
    <ErrorMessage error={error} /><div className="form-actions"><Button variant="secondary" onClick={on_cancel}>Cancel</Button>
      <Button type="submit">{busy ? 'Saving…' : 'Save plan'}</Button></div></fieldset>
  </form>;
}
