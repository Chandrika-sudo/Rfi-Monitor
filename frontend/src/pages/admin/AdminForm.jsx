import { useState } from 'react';
import { Input, Select } from '../../components/common/Fields';
import Button from '../../components/common/Button';
import ErrorMessage from '../../components/common/ErrorMessage';
import { reference_label } from './config';

export default function AdminForm({ config, kind, row, refs, frozen, on_save, on_cancel, busy, error }) {
  const [values, set_values] = useState(() => Object.fromEntries(config.fields.map((field) => [field.key,
    field.type === 'password' ? '' : row?.[field.key] ?? (field.type === 'checkbox' ? true : '')])));
  function change(key, value) {
    set_values((previous) => ({ ...previous, [key]: value }));
  }
  function submit(event) {
    event.preventDefault();
    const data = { ...values };
    if (!data.password) delete data.password;
    for (const field of config.fields) {
      if (field.nullable && !data[field.key]) data[field.key] = null;
      if ((field.resource && data[field.key] != null) || field.type === 'number') data[field.key] = Number(data[field.key]);
    }
    on_save(data);
  }
  function locked(field) {
    return Boolean(row && frozen && ((kind === 'layers' && ['code', 'position'].includes(field.key))
      || (kind === 'packages' && field.key === 'code') || (kind === 'users' && ['role', 'company'].includes(field.key))));
  }
  return <form className="stack" onSubmit={submit}><fieldset className="stack" disabled={busy}>
    {frozen && <p className="text-sm text-slate-600">Fields referenced by existing RFIs are locked to preserve inspection history.</p>}
    {kind === 'packages' && <p className="text-sm text-slate-600">Package boundaries are fixed at 0+000 to 20+000.</p>}
    <div className="form-grid">{config.fields.map((field) => {
      const { key, label, type, options, resource, nullable, required, ...limits } = field;
      const needed = required || (key === 'password' && !row) || (key === 'company' && values.role === 'CONTRACTOR');
      if (type === 'checkbox') return <label className="flex items-center gap-2 pt-4 text-sm" key={key}><input type="checkbox" checked={values[key]}
        onChange={(event) => change(key, event.target.checked)} />{label}</label>;
      if (type === 'select') return <Select key={key} label={label} value={values[key]} required={needed} disabled={locked(field)}
        onChange={(event) => change(key, event.target.value)}><option value="">{nullable ? 'No company' : 'Select an option'}</option>
        {(options || refs[resource]?.map((item) => ({ id: item.id, label: reference_label(resource, item) })) || [])
          .map((item) => <option key={item.id} value={item.id}>{item.label}</option>)}</Select>;
      return <Input key={key} label={label} type={type || 'text'} value={values[key]} required={needed} {...limits} disabled={locked(field)}
        autoComplete={type === 'password' ? 'new-password' : 'off'} onChange={(event) => change(key, event.target.value)} />;
    })}</div><ErrorMessage error={error} /><div className="form-actions"><Button variant="secondary" onClick={on_cancel}>Cancel</Button>
      <Button type="submit">{busy ? 'Saving…' : 'Save changes'}</Button></div>
  </fieldset></form>;
}
