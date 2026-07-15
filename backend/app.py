import os
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from langchain_agent.reply_agent import draft_reply
from ml.classifier import TicketClassifier
from ml.priority import score_priority
from ml.sentiment import score_sentiment

load_dotenv()

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "tickets.csv"
MODEL_PATH = BASE_DIR / "models" / "ticket_classifier"

app = Flask(__name__)
CORS(app)

_classifier = None
_processed_cache = None


def get_classifier() -> TicketClassifier:
    global _classifier
    if _classifier is None:
        if not MODEL_PATH.exists():
            raise RuntimeError(
                f"No trained model found at {MODEL_PATH}. Run train_classifier.py first."
            )
        _classifier = TicketClassifier().load(str(MODEL_PATH))
    return _classifier


def process_ticket_row(row) -> dict:
    classifier = get_classifier()
    prediction = classifier.predict(row["text"])
    sentiment = score_sentiment(row["text"])
    priority = score_priority(prediction["category"], sentiment)

    return {
        "ticket_id": int(row["ticket_id"]),
        "created_at": row["created_at"],
        "text": row["text"],
        "true_category": row.get("category"),
        "predicted_category": prediction["category"],
        "confidence": prediction["confidence"],
        "sentiment": sentiment,
        "priority": priority,
    }


def get_processed_tickets() -> list:
    """Classifies + scores every ticket in the dataset, cached in memory."""
    global _processed_cache
    if _processed_cache is not None:
        return _processed_cache

    df = pd.read_csv(DATA_PATH)
    _processed_cache = [process_ticket_row(row) for _, row in df.iterrows()]
    return _processed_cache


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "model_loaded": MODEL_PATH.exists(),
            "llm_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        }
    )


@app.route("/api/tickets", methods=["GET"])
def list_tickets():
    tickets = get_processed_tickets()
    limit = request.args.get("limit", type=int)
    category = request.args.get("category")
    bucket = request.args.get("priority")

    filtered = tickets
    if category:
        filtered = [t for t in filtered if t["predicted_category"] == category]
    if bucket:
        filtered = [t for t in filtered if t["priority"]["bucket"] == bucket]

    filtered = sorted(filtered, key=lambda t: t["created_at"], reverse=True)
    if limit:
        filtered = filtered[:limit]

    return jsonify(filtered)


@app.route("/api/tickets/classify", methods=["POST"])
def classify_ticket():
    body = request.get_json(force=True)
    text = body.get("text", "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    classifier = get_classifier()
    prediction = classifier.predict(text)
    sentiment = score_sentiment(text)
    priority = score_priority(prediction["category"], sentiment)

    return jsonify(
        {
            "text": text,
            "predicted_category": prediction["category"],
            "confidence": prediction["confidence"],
            "probabilities": prediction["probabilities"],
            "sentiment": sentiment,
            "priority": priority,
        }
    )


@app.route("/api/tickets/draft-reply", methods=["POST"])
def draft_reply_endpoint():
    body = request.get_json(force=True)
    text = body.get("text", "").strip()
    if not text:
        return jsonify({"error": "text is required"}), 400

    classifier = get_classifier()
    prediction = classifier.predict(text)
    sentiment = score_sentiment(text)
    priority = score_priority(prediction["category"], sentiment)

    result = draft_reply(text, prediction["category"], sentiment, priority)

    return jsonify(
        {
            "text": text,
            "predicted_category": prediction["category"],
            "sentiment": sentiment,
            "priority": priority,
            **result,
        }
    )


@app.route("/api/analytics/summary", methods=["GET"])
def analytics_summary():
    tickets = get_processed_tickets()

    category_counts = Counter(t["predicted_category"] for t in tickets)
    sentiment_counts = Counter(t["sentiment"]["label"] for t in tickets)
    priority_counts = Counter(t["priority"]["bucket"] for t in tickets)

    volume_by_day = defaultdict(int)
    for t in tickets:
        day = t["created_at"][:10]
        volume_by_day[day] += 1
    volume_trend = [{"date": d, "count": c} for d, c in sorted(volume_by_day.items())]

    return jsonify(
        {
            "total_tickets": len(tickets),
            "category_breakdown": [{"category": k, "count": v} for k, v in category_counts.items()],
            "sentiment_distribution": [{"label": k, "count": v} for k, v in sentiment_counts.items()],
            "priority_breakdown": [{"bucket": k, "count": v} for k, v in priority_counts.items()],
            "volume_trend": volume_trend,
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5057)))
