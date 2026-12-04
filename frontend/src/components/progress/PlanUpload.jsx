import { useRef, useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { upload_plan } from '../../api/resources';
import { useReference } from '../../context/ReferenceContext';
import { Input } from '../common/Fields';
import Button from '../common/Button';
import ErrorMessage from '../common/ErrorMessage';

export default function PlanUpload({ package_id, layer_id }) {
  const { packages, layers } = useReference();
  const queries = useQueryClient();
  const form = useRef(null);
  const [message, set_message] = useState('');
  const mutation = useMutation({ mutationFn: upload_plan, onSuccess: async (rows) => {
    await queries.invalidateQueries();
    set_message(`Imported ${rows.length} monthly plan entries.`);
    form.current?.reset();
  } });
  function submit(event) {
    event.preventDefault();
    set_message('');
    mutation.mutate(new FormData(event.currentTarget).get('file'));
  }
  function download() {
    const package_row = packages.find((row) => row.id === Number(package_id)) || packages[0];
    const layer = layers.find((row) => row.id === Number(layer_id)) || layers[0];
    if (!package_row || !layer) return;
    const month = new Date();
    month.setMonth(month.getMonth() + 1, 1);
    const content = `package_code,layer_code,month,planned_km\n${package_row.code},${layer.code},${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, '0')},1.000\n`;
    const url = URL.createObjectURL(new Blob([content], { type: 'text/csv' }));
    const link = Object.assign(document.createElement('a'), { href: url, download: 'monthly-plan.csv' });
    link.click();
    URL.revokeObjectURL(url);
  }
  return <section className="panel p-5 stack"><div className="flex justify-between gap-4 flex-wrap"><h2>Import monthly plan</h2>
    <Button variant="secondary" onClick={download}>Download sample CSV</Button></div>
    <p className="text-sm text-slate-600">Imports append new month entries. Existing keys are rejected. Seeded plans already total 20 km; reduce existing values before adding distance.</p>
    <form ref={form} onSubmit={submit} className="flex flex-wrap gap-3 items-end"><Input label="CSV file" name="file" type="file" accept=".csv,text/csv" required disabled={mutation.isPending} />
      <Button type="submit" disabled={mutation.isPending}>{mutation.isPending ? 'Uploading…' : 'Upload CSV'}</Button></form>
    <ErrorMessage error={mutation.error} />{message && <p className="notice" role="status">{message}</p>}
  </section>;
}
