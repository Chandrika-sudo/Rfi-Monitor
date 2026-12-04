import { Link } from 'react-router-dom';
import { useReference } from '../../context/ReferenceContext';
import { chainage, date_time, label_for } from '../../utils/format';
import DataTable from '../common/DataTable';
import TableView from '../common/TableView';
import StatusBadge from '../common/StatusBadge';

export default function RfiTable({ rows, paginated = true, label = 'RFI register', package_row, link_for = (row) => `/rfis/${row.id}` }) {
  const { packages, layers } = useReference();
  const columns = [
    { key: 'number', label: 'RFI number', render: (row) => <Link className="text-link" to={link_for(row)}>{row.number}</Link> },
    { key: 'package', label: 'Package', render: (row) => label_for(package_row ? [...packages, package_row] : packages, row.package) },
    { key: 'layer', label: 'Layer', render: (row) => label_for(layers, row.layer) },
    { key: 'chainage', label: 'Chainage', render: (row) => <span className="whitespace-nowrap">{chainage(row.start)} to {chainage(row.end)}</span> },
    { key: 'status', label: 'Status', render: (row) => <StatusBadge status={row.deleted_at ? 'DELETED' : row.status} /> },
    { key: 'submitted_at', label: 'Submitted', render: (row) => date_time(row.submitted_at) },
    { key: 'view', label: 'Details', render: (row) => <Link className="text-link" aria-label={`View ${row.number}`} to={link_for(row)}>View</Link> },
  ];
  return paginated ? <TableView rows={rows} columns={columns} label={label} search_label="Search RFIs" />
    : <DataTable rows={rows} columns={columns} label={label} />;
}
