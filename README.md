# AI-Powered Customer Support Analytics Platform

An end-to-end system for triaging customer support tickets:

- **NLP classification** — a DistilBERT model fine-tuned to sort tickets into 5 categories
  (Billing & Payments, Technical Issue, Account Access, Product Inquiry, Complaint & Refund).
- **Sentiment analysis** — VADER scores each ticket's tone and feeds a per-ticket priority score
  for triage automation (Low / Medium / High / Critical).
- **LangChain agentic reply drafting** — a prompt chain that takes the ticket's category and
  sentiment and asks Claude to draft a context-aware reply suggestion. Falls back to a templated
  reply if no LLM key is configured, so the rest of the app still works.
- **Flask backend + React dashboard** — visualizes ticket volume trends, sentiment distribution,
  and category breakdown, and lets you paste in a ticket to see live classification + a drafted reply.

## Project layout

```
backend/
  app.py                  Flask API
  train_classifier.py     Fine-tunes DistilBERT on the synthetic dataset
  ml/
    classifier.py         DistilBERT wrapper (train/predict/save/load)
    sentiment.py           VADER sentiment scoring
    priority.py             Category + sentiment -> priority score
  langchain_agent/
    reply_agent.py         LangChain prompt chain -> Claude
  data/
    generate_dataset.py     Generates the synthetic ticket dataset
    tickets.csv              Generated dataset (900 synthetic tickets)
  models/
    ticket_classifier/       Saved fine-tuned model (created by train_classifier.py)
frontend/
  src/
    App.jsx                  Dashboard layout
    components/               Charts, ticket table, ticket composer
    api/client.js             Axios client for the Flask API
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
venv/Scripts/pip install -r requirements.txt      # Windows
# source venv/bin/activate && pip install -r requirements.txt   # macOS/Linux

python data/generate_dataset.py    # writes data/tickets.csv (already generated)
python train_classifier.py         # fine-tunes DistilBERT, saves to models/ticket_classifier

# Optional: enable live LLM-drafted replies
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY=sk-ant-...

venv/Scripts/python app.py         # starts Flask on http://localhost:5057 (set PORT to override)
```

Without `ANTHROPIC_API_KEY` set, `/api/tickets/draft-reply` still works — it returns a templated
stub reply instead of calling Claude, and the dashboard shows an "LLM key not set" badge.

### Frontend

```bash
cd frontend
npm install
npm run dev     # http://localhost:5183 (set PORT to override)
```

The frontend reads the API base URL from `frontend/.env` (`VITE_API_BASE_URL`, defaults to
`http://localhost:5057`).

## API

| Method | Endpoint                     | Description                                      |
|--------|-------------------------------|---------------------------------------------------|
| GET    | `/api/health`                 | Model/LLM configuration status                    |
| GET    | `/api/tickets`                | List classified tickets (filters: `category`, `priority`, `limit`) |
| GET    | `/api/analytics/summary`      | Volume trend, category breakdown, sentiment distribution, priority breakdown |
| POST   | `/api/tickets/classify`       | Classify + score a single ticket `{ text }`       |
| POST   | `/api/tickets/draft-reply`    | Classify, score, and draft an LLM reply `{ text }` |

## Notes on the ML pipeline

- The classifier is **DistilBERT** (`distilbert-base-uncased`), a distilled BERT variant, chosen
  so fine-tuning finishes in a few minutes on CPU. `ml/classifier.py` works unchanged with full
  `bert-base-uncased` — just change `BASE_MODEL_NAME`.
- The dataset (`data/generate_dataset.py`) is synthetic and template-generated for demo purposes.
  Swap in a real labeled ticket export for production use — no code changes needed beyond pointing
  `train_classifier.py` at the new CSV (`ticket_id, created_at, category, text` columns).
- Priority scoring (`ml/priority.py`) combines a per-category urgency weight with VADER's negative
  sentiment component into a 0-100 score bucketed into Low/Medium/High/Critical.
