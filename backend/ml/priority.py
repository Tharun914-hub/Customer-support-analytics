"""Combines ticket category and VADER sentiment into a per-ticket priority score."""

# How urgent each category tends to be, independent of tone (0-1).
CATEGORY_URGENCY = {
    "Billing & Payments": 0.65,
    "Technical Issue": 0.75,
    "Account Access": 0.80,
    "Product Inquiry": 0.25,
    "Complaint & Refund": 0.90,
}

DEFAULT_URGENCY = 0.5
CATEGORY_WEIGHT = 0.55
SENTIMENT_WEIGHT = 0.45


def _negativity(compound: float) -> float:
    """Maps VADER compound score [-1, 1] to a 0-1 negativity component."""
    return max(0.0, -compound)


def score_priority(category: str, sentiment: dict) -> dict:
    """Returns a 0-100 priority score plus a bucket label for triage."""
    category_urgency = CATEGORY_URGENCY.get(category, DEFAULT_URGENCY)
    negativity = _negativity(sentiment["compound"])

    raw = CATEGORY_WEIGHT * category_urgency + SENTIMENT_WEIGHT * negativity
    score = round(raw * 100, 1)

    if score >= 75:
        bucket = "Critical"
    elif score >= 55:
        bucket = "High"
    elif score >= 35:
        bucket = "Medium"
    else:
        bucket = "Low"

    return {"score": score, "bucket": bucket}
