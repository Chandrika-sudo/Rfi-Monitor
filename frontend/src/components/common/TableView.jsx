import { useState } from 'react';
import DataTable from './DataTable';
import { Input } from './Fields';
import Pagination from './Pagination';

export default function TableView({ rows, columns, label, search_label = 'Search records' }) {
  const [search, set_search] = useState('');
  const [page, set_page] = useState(1);
  const filtered = rows.filter((row) => JSON.stringify(row).toLowerCase().includes(search.toLowerCase()));
  const current = Math.min(page, Math.max(1, Math.ceil(filtered.length / 15)));
  function search_rows(value) {
    set_search(value);
    set_page(1);
  }
  return <section className="panel"><div className="table-tools"><Input label={search_label} type="search" value={search}
    onChange={(event) => search_rows(event.target.value)} /></div>
    <DataTable rows={filtered.slice((current - 1) * 15, current * 15)} columns={columns} label={label} />
    <Pagination page={current} count={filtered.length} on_change={set_page} />
  </section>;
}
