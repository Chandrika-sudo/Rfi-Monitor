import ErrorMessage from './ErrorMessage';

export default function QueryState({ queries, children }) {
  const failed = queries.find((query) => query.isError);
  if (failed) return <ErrorMessage error={failed.error} retry={() => failed.refetch()} />;
  if (queries.some((query) => query.isPending)) return <div role="status" className="loading">Loading…</div>;
  return children;
}
