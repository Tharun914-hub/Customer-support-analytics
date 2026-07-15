import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
} from "recharts";

const COLORS = ["#4f7cff", "#22a97a", "#f5a623", "#e0507a", "#8c6bd8"];

export default function CategoryBreakdownChart({ data }) {
  const sorted = [...data].sort((a, b) => b.count - a.count);

  return (
    <div className="chart-card">
      <h3>Category Breakdown</h3>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={sorted} layout="vertical" margin={{ top: 10, right: 20, bottom: 0, left: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="var(--grid-color)" horizontal={false} />
          <XAxis type="number" tick={{ fontSize: 11 }} allowDecimals={false} />
          <YAxis type="category" dataKey="category" tick={{ fontSize: 11 }} width={140} />
          <Tooltip />
          <Bar dataKey="count" radius={[0, 4, 4, 0]}>
            {sorted.map((entry, i) => (
              <Cell key={entry.category} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
