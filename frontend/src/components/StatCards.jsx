export default function StatCards({ summary }) {
  if (!summary) return null;

  const negativeCount = summary.sentiment_distribution
    .filter((s) => s.label === "negative" || s.label === "very_negative")
    .reduce((sum, s) => sum + s.count, 0);

  const criticalCount =
    summary.priority_breakdown.find((p) => p.bucket === "Critical")?.count || 0;

  const cards = [
    { label: "Total Tickets", value: summary.total_tickets },
    { label: "Negative Sentiment", value: negativeCount },
    { label: "Critical Priority", value: criticalCount },
    { label: "Categories Tracked", value: summary.category_breakdown.length },
  ];

  return (
    <div className="stat-cards">
      {cards.map((c) => (
        <div className="stat-card" key={c.label}>
          <div className="stat-value">{c.value}</div>
          <div className="stat-label">{c.label}</div>
        </div>
      ))}
    </div>
  );
}
