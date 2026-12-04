export default function StatCard({ label, value, detail }) {
  return <div className="stat-card"><p>{label}</p><strong>{value}</strong>{detail && <span>{detail}</span>}</div>;
}
