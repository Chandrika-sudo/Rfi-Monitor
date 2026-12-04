import EmptyState from './EmptyState';

export default function DataTable({ rows, columns, label = 'Records' }) {
  if (!rows.length) return <EmptyState />;
  return <div className="table-scroll"><table aria-label={label}>
    <thead><tr>{columns.map((column) => <th scope="col" key={column.key}>{column.label}</th>)}</tr></thead>
    <tbody>{rows.map((row, index) => <tr key={row.id ?? `${row.package}-${row.layer}-${index}`}>
      {columns.map((column) => <td key={column.key}>{column.render ? column.render(row) : row[column.key] ?? '—'}</td>)}
    </tr>)}</tbody>
  </table></div>;
}
