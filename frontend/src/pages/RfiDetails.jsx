import { useLocation, useNavigate, useParams } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { delete_draft, get_history, get_rfi, get_rows, rfi_action, save_row } from '../api/resources';
import { useAuth } from '../context/AuthContext';
import PageHeader from '../components/common/PageHeader';
import QueryState from '../components/common/QueryState';
import ErrorMessage from '../components/common/ErrorMessage';
import RfiInfo from '../components/rfi/RfiInfo';
import RfiTable from '../components/rfi/RfiTable';
import ActionPanel from '../components/rfi/ActionPanel';

export default function RfiDetails() {
  const { id } = useParams();
  const { user } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const queries = useQueryClient();
  const query = useQuery({ queryKey: ['rfi', id], queryFn: () => get_rfi(id) });
  const history = useQuery({ queryKey: ['history', id], queryFn: () => get_history(id) });
  const row = query.data;
  const strip = useQuery({ queryKey: ['strip', row?.package, row?.layer], enabled: Boolean(row),
    queryFn: () => get_rows('strip', { package: row.package, layer: row.layer }) });
  const mutation = useMutation({ mutationFn: ({ action, values }) => action === 'delete' ? delete_draft(id, values) : action === 'edit' ? save_row('rfis', values, id)
    : rfi_action(id, action, values),
    onSuccess: async (result) => {
      if (result.deleted_at) {
        navigate('/rfis', { replace: true, state: { message: 'Draft deleted.' } });
        await queries.invalidateQueries({ predicate: (query) => !['rfi', 'history'].includes(query.queryKey[0]) });
        queries.removeQueries({ queryKey: ['rfi', id] });
        queries.removeQueries({ queryKey: ['history', id] });
        return;
      }
      await queries.invalidateQueries();
      if (result.id !== Number(id)) navigate(`/rfis/${result.id}`, { state: { message: 'Correction draft created. Update notes and submit when ready.' } });
    },
    onError: async (error) => {
      if (error.response?.status === 409) await queries.invalidateQueries();
    },
  });
  async function execute(action, values) {
    try {
      await mutation.mutateAsync({ action, values });
      return true;
    } catch (error) {
      return error.response?.status === 409;
    }
  }
  return <QueryState queries={[query, history]}><div className="stack">
    <PageHeader title={row?.number || 'RFI details'} description="Inspection record and complete revision history." />
    {location.state?.message && row?.status === 'DRAFT' && <p className="notice" role="status">{location.state.message}</p>}
    <ErrorMessage error={mutation.error} conflict={user.role === 'ENGINEER' && mutation.error?.response?.status === 409} />
    {row && <><ActionPanel key={id} row={row} history={history.data || []} execute={execute} busy={mutation.isPending} error={mutation.error} reset_error={mutation.reset} />
      <RfiInfo row={row} approved={strip.data?.find((item) => item.rfi_id === row.id && item.status === 'APPROVED')} />
      <ErrorMessage error={strip.error} />
      <section className="panel"><h2 className="section-heading">Revision history</h2><RfiTable rows={history.data || []} label="Revision history" paginated={false} /></section></>}
  </div></QueryState>;
}
