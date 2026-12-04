import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { save_row } from '../../api/resources';
import PageHeader from '../../components/common/PageHeader';
import DraftForm from '../../components/rfi/DraftForm';

export default function CreateRfi() {
  const navigate = useNavigate();
  const queries = useQueryClient();
  const mutation = useMutation({ mutationFn: (values) => save_row('rfis', values), onSuccess: async (row) => {
    await queries.invalidateQueries({ queryKey: ['rfis'] });
    navigate(`/rfis/${row.id}`, { state: { message: 'Draft created. Review the range and submit when ready.' } });
  } });
  return <div className="stack"><PageHeader title="Create RFI" description="Create a draft for work in an assigned package. Submission validates layer coverage." />
    <section className="panel p-5 max-w-3xl"><DraftForm on_save={mutation.mutate} busy={mutation.isPending}
      error={mutation.error} on_cancel={() => navigate('/rfis')} /></section>
  </div>;
}
