import { useState } from 'react';
import { useMutation, useQueries, useQuery, useQueryClient } from '@tanstack/react-query';
import { delete_row, get_rows, save_row } from '../../api/resources';
import { useReference } from '../../context/ReferenceContext';
import { useAuth } from '../../context/AuthContext';
import { roles } from '../../utils/status';
import { chainage } from '../../utils/format';
import PageHeader from '../../components/common/PageHeader';
import QueryState from '../../components/common/QueryState';
import TableView from '../../components/common/TableView';
import Button from '../../components/common/Button';
import Modal from '../../components/common/Modal';
import ConfirmDialog from '../../components/common/ConfirmDialog';
import AdminForm from './AdminForm';
import { admin_config, reference_label } from './config';

export default function AdminPage({ kind }) {
  const config = admin_config[kind];
  const { user, reload_user } = useAuth();
  const reference = useReference();
  const queries = useQueryClient();
  const [selected, set_selected] = useState(null);
  const [removing, set_removing] = useState(null);
  const query = useQuery({ queryKey: [kind], queryFn: () => get_rows(kind) });
  const extra = useQueries({ queries: ['users', 'companies', 'rfis'].map((key) => ({ queryKey: [key], queryFn: () => get_rows(key) })) });
  const refs = { ...reference, users: extra[0].data || [], companies: extra[1].data || [] };
  const rfis = extra[2].data || [];
  const blocked = kind === 'layers' && rfis.length > 0;
  const frozen = kind === 'layers' ? blocked : kind === 'packages' ? rfis.some((rfi) => rfi.package === selected?.id)
    : kind === 'users' && rfis.some((rfi) => rfi.owner === selected?.id);
  const mutation = useMutation({ mutationFn: ({ values, remove }) => remove ? delete_row(kind, removing.id) : save_row(kind, values, selected?.id),
    onSuccess: async (result) => {
      await queries.invalidateQueries();
      if (kind === 'users' && result.id === user.id) await reload_user();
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
  function display(row, key) {
    const resource = { company: 'companies', package: 'packages', user: 'users' }[key];
    if (resource) return refs[resource].find((item) => item.id === row[key]) ? reference_label(resource, refs[resource].find((item) => item.id === row[key])) : '—';
    if (key === 'role') return roles[row[key]];
    if (key === 'is_active') return row[key] ? 'Active' : 'Inactive';
    if (['start', 'end'].includes(key)) return chainage(row[key]);
    return row[key];
  }
  const columns = config.columns.map((key) => ({ key, label: key.replaceAll('_', ' ').replace(/^./, (letter) => letter.toUpperCase()), render: (row) => display(row, key) }));
  columns.push({ key: 'actions', label: 'Actions', render: (row) => <button className="text-link" onClick={() => kind === 'memberships' ? remove(row) : edit(row)}>{kind === 'memberships' ? 'Remove' : 'Edit'}</button> });
  return <div className="stack"><PageHeader title={config.title} description="Manage configuration within the backend's integrity rules."
    actions={<Button disabled={blocked || query.isPending || extra.some((item) => item.isPending || item.isError)} onClick={() => edit({})}>Add {config.singular}</Button>} />
    {blocked && <p className="notice">Layer codes and order are locked because RFIs exist. Layer names can still be edited.</p>}
    <QueryState queries={[query, ...extra]}><TableView rows={query.data || []} columns={columns} label={config.title} /></QueryState>
    {selected && <Modal title={`${selected.id ? 'Edit' : 'Add'} ${config.singular}`} on_close={() => set_selected(null)} busy={mutation.isPending}>
      <AdminForm config={config} kind={kind} row={selected.id ? selected : null} refs={refs} frozen={frozen} on_cancel={() => set_selected(null)}
        busy={mutation.isPending} error={mutation.error} on_save={(values) => mutation.mutate({ values })} /></Modal>}
    {removing && <ConfirmDialog title="Remove assignment" on_close={() => set_removing(null)} on_confirm={() => mutation.mutate({ remove: true })}
      busy={mutation.isPending} error={mutation.error} confirm_label="Remove assignment"><p>Remove this user's access to the package?</p></ConfirmDialog>}
  </div>;
}
