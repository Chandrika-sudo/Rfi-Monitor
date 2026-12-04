import { Link, useParams } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { get_archive, get_rows } from '../../api/resources';
import { date_time } from '../../utils/format';
import PageHeader from '../../components/common/PageHeader';
import QueryState from '../../components/common/QueryState';
import RfiTable from '../../components/rfi/RfiTable';

export default function ArchivePackage() {
  const { id } = useParams();
  const query = useQuery({ queryKey: ['archive_package', id], queryFn: () => get_archive(id) });
  const rfis = useQuery({ queryKey: ['archive_rfis', id], queryFn: () => get_rows(`archives/${id}/rfis/`) });
  return <QueryState queries={[query, rfis]}><div className="stack">
    <PageHeader title={query.data?.code || 'Archived package'} description={`Archived ${date_time(query.data?.archived_at)} · read-only records`}
      actions={<Link className="button button-secondary" to={`/admin/audit?package=${id}`}>Package audit</Link>} />
    <p className="notice">This demonstration is archived. Inspection records, approved segments, corrections and deleted drafts are retained.</p>
    <RfiTable rows={rfis.data || []} package_row={query.data} label="Archived RFIs" link_for={(row) => `/admin/archives/${id}/rfis/${row.id}`} />
  </div></QueryState>;
}
