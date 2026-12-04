export default function EmptyState({ children = 'No records match these filters.' }) {
  return <div className="empty-state">{children}</div>;
}
