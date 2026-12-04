import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { delete_row, get_rows, save_row } from '../../api/resources';
import { useReference } from '../../context/ReferenceContext';
import { km, label_for } from '../../utils/format';
import PageHeader from '../../components/common/PageHeader';
import PackageFilters from '../../components/common/PackageFilters';
import QueryState from '../../components/common/QueryState';
import TableView from '../../components/common/TableView';
import Button from '../../components/common/Button';
import Modal from '../../components/common/Modal';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import PlanForm from '../../components/progress/PlanForm';
import PlanUpload from '../../components/progress/PlanUpload';
import ProgressChart from '../../components/progress/ProgressChart';
import LayerProgress from '../../components/progress/LayerProgress';

export default function Plans() {
  const { packages, layers } = useReference();
  const [package_id, set_package] = useState(String(packages[0]?.id || ''));
  const [layer_id, set_layer] = useState(String(layers[0]?.id || ''));
  const [selected, set_selected] = useState(null);
  const [removing, set_removing] = useState(null);
  const queries = useQueryClient();
  const params = { package: package_id, layer: layer_id };
  const query = useQuery({ queryKey: ['plans', params], queryFn: () => get_rows('plans', params) });
  const mutation = useMutation({ mutationFn: ({ values, row, remove }) => remove ? delete_row('plans', row.id) : save_row('plans', values, row?.id), onSuccess: async () => {
    await queries.invalidateQueries();
    set_selected(null);
    set_removing(null);
  } });
  function edit(row) {
    mutation.reset();
    set_selected(row);
  }
  function remove(row) {
    mutation.reset();
    set_removing(row);
  }
  const columns = [{ key: 'package', label: 'Package', render: (row) => label_for(packages, row.package) },
    { key: 'layer', label: 'Layer', render: (row) => label_for(layers, row.layer) },
    { key: 'month', label: 'Month', render: (row) => row.month.slice(0, 7) },
    { key: 'planned_km', label: 'Incremental planned km', render: (row) => km(row.planned_km) },
    { key: 'actions', label: 'Actions', render: (row) => <div className="flex gap-3"><button className="text-link" onClick={() => edit(row)}>Edit</button>
      <button className="text-link" onClick={() => remove(row)}>Delete</button></div> }];
  return <div className="stack"><PageHeader title="Monthly plans" description="Manage incremental plans; approved work supplies all actual progress."
    actions={<Button onClick={() => edit({})}>Add monthly plan</Button>} />
    <PackageFilters package_id={package_id} layer_id={layer_id} on_package={set_package} on_layer={set_layer} all_packages={false} />
    <PlanUpload package_id={package_id} layer_id={layer_id} />
    <QueryState queries={[query]}><TableView rows={query.data || []} columns={columns} label="Monthly plans" /></QueryState>
    <LayerProgress package_id={package_id} layer_id={layer_id} /><ProgressChart package_id={package_id} layer_id={layer_id || layers[0]?.id} />
    {selected && <Modal title={selected.id ? 'Edit monthly plan' : 'Add monthly plan'} on_close={() => set_selected(null)} busy={mutation.isPending}>
      <PlanForm row={selected.id ? selected : null} package_id={package_id} layer_id={layer_id} busy={mutation.isPending} error={mutation.error}
        on_cancel={() => set_selected(null)} on_save={(values) => mutation.mutate({ values, row: selected })} /></Modal>}
    {removing && <ConfirmDialog title="Delete monthly plan" on_close={() => set_removing(null)} busy={mutation.isPending} error={mutation.error}
      on_confirm={() => mutation.mutate({ row: removing, remove: true })} confirm_label="Delete plan"><p>Remove the planned distance for {removing.month.slice(0, 7)}?</p></ConfirmDialog>}
  </div>;
}
