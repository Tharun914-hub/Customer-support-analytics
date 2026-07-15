const PRIORITY_CLASS = {
  Critical: "badge badge-critical",
  High: "badge badge-high",
  Medium: "badge badge-medium",
  Low: "badge badge-low",
};

export default function TicketTable({ tickets }) {
  return (
    <div className="chart-card table-card">
      <h3>Recent Tickets</h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Category</th>
              <th>Sentiment</th>
              <th>Priority</th>
              <th>Ticket</th>
            </tr>
          </thead>
          <tbody>
            {tickets.map((t) => (
              <tr key={t.ticket_id}>
                <td className="nowrap">{t.created_at.slice(0, 10)}</td>
                <td className="nowrap">{t.predicted_category}</td>
                <td className="nowrap">{t.sentiment.label.replace("_", " ")}</td>
                <td>
                  <span className={PRIORITY_CLASS[t.priority.bucket]}>
                    {t.priority.bucket} ({t.priority.score})
                  </span>
                </td>
                <td className="ticket-text">{t.text}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
