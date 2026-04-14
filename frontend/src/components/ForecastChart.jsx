import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ForecastChart({ data }) {
  if (!data?.length) {
    return <div className="empty-state">Run a forecast to see the trend chart.</div>;
  }

  const chartData = data.map((row) => ({
    date: row.date,
    forecast_qty: Number(row.forecast_qty?.toFixed ? row.forecast_qty.toFixed(2) : row.forecast_qty),
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height={320}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" tick={{ fontSize: 12 }} />
          <YAxis tick={{ fontSize: 12 }} />
          <Tooltip />
          <Line type="monotone" dataKey="forecast_qty" strokeWidth={3} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
