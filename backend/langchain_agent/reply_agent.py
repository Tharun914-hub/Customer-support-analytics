"""LangChain agentic workflow that drafts context-aware reply suggestions.

Takes a ticket's text, predicted category, and sentiment as input to an LLM
prompt chain (Claude via langchain-anthropic). Falls back to a templated
stub reply if no ANTHROPIC_API_KEY is configured, so the rest of the app
keeps working without a live LLM key.
"""
import os

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

SYSTEM_PROMPT = """You are a customer support agent drafting a reply to a ticket.
Use the ticket's category and sentiment to set the right tone:
- negative/very_negative sentiment -> empathetic, apologetic, prioritize resolution
- neutral sentiment -> helpful and efficient
- positive/very_positive sentiment -> warm and appreciative

Keep the reply under 120 words, concrete, and specific to the ticket text.
Do not invent account details, refund amounts, or timelines you don't know."""

USER_PROMPT = """Ticket category: {category}
Customer sentiment: {sentiment_label} (compound score: {sentiment_compound})
Priority: {priority_bucket}

Ticket text:
\"\"\"{ticket_text}\"\"\"

Draft a reply to the customer."""


def _build_chain():
    from langchain_anthropic import ChatAnthropic

    llm = ChatAnthropic(model="claude-sonnet-5", temperature=0.4)
    prompt = ChatPromptTemplate.from_messages(
        [("system", SYSTEM_PROMPT), ("user", USER_PROMPT)]
    )
    return prompt | llm | StrOutputParser()


_chain = None
_chain_error = None

if os.getenv("ANTHROPIC_API_KEY"):
    try:
        _chain = _build_chain()
    except Exception as exc:  # pragma: no cover - defensive
        _chain_error = str(exc)
else:
    _chain_error = "ANTHROPIC_API_KEY is not set"


def _stub_reply(category: str, sentiment_label: str, ticket_text: str) -> str:
    if "negative" in sentiment_label:
        opener = "I'm sorry for the trouble this has caused"
    elif sentiment_label == "neutral":
        opener = "Thanks for reaching out"
    else:
        opener = "Thanks so much for the kind note"

    return (
        f"{opener} regarding your {category.lower()} request. "
        "I've logged the details from your message and a member of our team will "
        "follow up shortly with next steps. "
        "[This is a template fallback reply — set ANTHROPIC_API_KEY to enable "
        "live LLM-drafted replies.]"
    )


def draft_reply(ticket_text: str, category: str, sentiment: dict, priority: dict) -> dict:
    """Returns {reply, source} where source is 'llm' or 'stub'."""
    if _chain is not None:
        try:
            reply = _chain.invoke(
                {
                    "category": category,
                    "sentiment_label": sentiment["label"],
                    "sentiment_compound": sentiment["compound"],
                    "priority_bucket": priority["bucket"],
                    "ticket_text": ticket_text,
                }
            )
            return {"reply": reply, "source": "llm"}
        except Exception as exc:  # pragma: no cover - defensive
            return {
                "reply": _stub_reply(category, sentiment["label"], ticket_text),
                "source": "stub",
                "error": str(exc),
            }

    return {
        "reply": _stub_reply(category, sentiment["label"], ticket_text),
        "source": "stub",
        "error": _chain_error,
    }
