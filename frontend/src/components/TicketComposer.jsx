import { useState } from "react";
import { classifyTicket, draftReply } from "../api/client";

export default function TicketComposer() {
  const [text, setText] = useState(
    "Hi, I've been charged twice for my subscription this month and support hasn't replied in three days. This is really frustrating."
  );
  const [result, setResult] = useState(null);
  const [reply, setReply] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleClassify = async () => {
    setLoading(true);
    setError(null);
    setReply(null);
    try {
      const data = await classifyTicket(text);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.error || err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDraftReply = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await draftReply(text);
      setReply(data);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.error || err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chart-card composer-card">
      <h3>Try It: Classify a Ticket &amp; Draft a Reply</h3>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        rows={4}
        placeholder="Paste a customer support message..."
      />
      <div className="composer-actions">
        <button onClick={handleClassify} disabled={loading || !text.trim()}>
          Classify + Score
        </button>
        <button onClick={handleDraftReply} disabled={loading || !text.trim()} className="secondary">
          Draft AI Reply
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      {result && (
        <div className="composer-result">
          <div className="result-row">
            <span className="result-tag">{result.predicted_category}</span>
            <span className="result-tag">{result.sentiment.label.replace("_", " ")}</span>
            <span className="result-tag">
              {result.priority.bucket} priority ({result.priority.score})
            </span>
          </div>
          {reply && (
            <div className="reply-box">
              <strong>{reply.source === "llm" ? "AI-drafted reply (Claude)" : "Template reply (LLM key not configured)"}</strong>
              <p>{reply.reply}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
