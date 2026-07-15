import { useEffect, useState } from "react";
import "./App.css";
import { getAnalyticsSummary, getHealth, getTickets } from "./api/client";
import StatCards from "./components/StatCards";
import VolumeTrendChart from "./components/VolumeTrendChart";
import CategoryBreakdownChart from "./components/CategoryBreakdownChart";
import SentimentDistributionChart from "./components/SentimentDistributionChart";
import TicketTable from "./components/TicketTable";
import TicketComposer from "./components/TicketComposer";

export default function App() {
  const [summary, setSummary] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(null));
    Promise.all([getAnalyticsSummary(), getTickets({ limit: 50 })])
      .then(([summaryData, ticketData]) => {
        setSummary(summaryData);
        setTickets(ticketData);
      })
      .catch((err) => setError(err.response?.data?.error || err.message));
  }, []);

  return (
    <div className="app">
      <header className="app-header">
        <div>
          <h1>Customer Support Analytics</h1>
          <p className="subtitle">
            NLP ticket triage: BERT category classification, VADER sentiment, priority scoring &amp; LLM-drafted replies
          </p>
        </div>
        {health && (
          <div className={`status-pill ${health.llm_configured ? "status-ok" : "status-warn"}`}>
            {health.model_loaded ? "Model loaded" : "Model missing"} ·{" "}
            {health.llm_configured ? "LLM configured" : "LLM key not set"}
          </div>
        )}
      </header>

      {error && <div className="error-banner">Failed to reach backend: {error}</div>}

      {summary && (
        <>
          <StatCards summary={summary} />
          <div className="chart-grid">
            <VolumeTrendChart data={summary.volume_trend} />
            <SentimentDistributionChart data={summary.sentiment_distribution} />
            <CategoryBreakdownChart data={summary.category_breakdown} />
          </div>
        </>
      )}

      <TicketComposer />

      {tickets.length > 0 && <TicketTable tickets={tickets} />}
    </div>
  );
}
