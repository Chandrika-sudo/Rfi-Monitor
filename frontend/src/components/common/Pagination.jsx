import Button from './Button';

export default function Pagination({ page, count, page_size = 15, on_change }) {
  const total = Math.max(1, Math.ceil(count / page_size));
  return <div className="pagination" aria-label="Pagination"><span>{count} records · Page {page} of {total}</span>
    <div className="flex gap-2"><Button variant="secondary" disabled={page <= 1} onClick={() => on_change(page - 1)}>Previous</Button>
      <Button variant="secondary" disabled={page >= total} onClick={() => on_change(page + 1)}>Next</Button></div>
  </div>;
}
