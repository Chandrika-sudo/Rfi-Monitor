import { Link, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_archive_rfi } from '../../api/resources';
import PageHeader from '../../components/common/PageHeader';
import QueryState from '../../components/common/QueryState';
import RfiInfo from '../../components/rfi/RfiInfo';
import RfiTable from '../../components/rfi/RfiTable';

export default function ArchiveRfi() {
  const { id, revision_id } = useParams();
  const query = useQuery({ queryKey: ['archive_rfi', id, revision_id], queryFn: () => get_archive_rfi(id, revision_id) });
  const data = query.data;
  return <QueryState queries={[query]}><div className="stack"><PageHeader title={data?.revision.number || 'Archived RFI'}
    description="Archived demonstration · read-only inspection and revision history."
    actions={<Link className="button button-secondary" to={`/admin/archives/${id}`}>Package records</Link>} />
    {data && <><RfiInfo row={data.revision} package_row={data.package} approved={data.approved} />
      <section className="panel"><h2 className="section-heading">Revision history</h2><RfiTable rows={data.history} package_row={data.package}
        label="Archived revision history" paginated={false} link_for={(row) => `/admin/archives/${id}/rfis/${row.id}`} /></section></>}
  </div></QueryState>;
}
