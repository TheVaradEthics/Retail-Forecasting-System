export default function KpiCard({ title, value, hint }) {
  return (
    <div className="card kpi-card">
      <p className="kpi-title">{title}</p>
      <h3 className="kpi-value">{value}</h3>
      <p className="kpi-hint">{hint}</p>
    </div>
  );
}
