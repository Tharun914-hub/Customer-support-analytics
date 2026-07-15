import { ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend } from "recharts";

const SENTIMENT_ORDER = ["very_negative", "negative", "neutral", "positive", "very_positive"];
const SENTIMENT_COLORS = {
  very_negative: "#c8385a",
  negative: "#e0507a",
  neutral: "#9aa3b2",
  positive: "#5fbf8f",
  very_positive: "#22a97a",
};
const SENTIMENT_LABELS = {
  very_negative: "Very Negative",
  negative: "Negative",
  neutral: "Neutral",
  positive: "Positive",
  very_positive: "Very Positive",
};

export default function SentimentDistributionChart({ data }) {
  const ordered = SENTIMENT_ORDER
    .map((label) => data.find((d) => d.label === label))
    .filter(Boolean)
    .map((d) => ({ ...d, displayLabel: SENTIMENT_LABELS[d.label] }));

  return (
    <div className="chart-card">
      <h3>Sentiment Distribution</h3>
      <ResponsiveContainer width="100%" height={280}>
        <PieChart>
          <Pie
            data={ordered}
            dataKey="count"
            nameKey="displayLabel"
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={95}
            paddingAngle={2}
          >
            {ordered.map((entry) => (
              <Cell key={entry.label} fill={SENTIMENT_COLORS[entry.label]} />
            ))}
          </Pie>
          <Tooltip />
          <Legend wrapperStyle={{ fontSize: 12 }} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
