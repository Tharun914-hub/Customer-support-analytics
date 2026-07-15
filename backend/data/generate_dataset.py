"""Generates a synthetic customer support ticket dataset for demo/training purposes.

Produces backend/data/tickets.csv with columns:
    ticket_id, created_at, category, text

Five categories, timestamps spread over the last 60 days, sentiment naturally
varies via the phrasing templates (scored later by VADER, not hardcoded here).
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

CATEGORIES = [
    "Billing & Payments",
    "Technical Issue",
    "Account Access",
    "Product Inquiry",
    "Complaint & Refund",
]

PRODUCTS = ["the mobile app", "your dashboard", "the API", "the desktop client", "the checkout flow", "my subscription"]

TEMPLATES = {
    "Billing & Payments": [
        "I was charged twice for {product} this month, please help.",
        "My invoice for {product} shows the wrong amount and I need it corrected.",
        "Can you explain the extra fee on my latest bill for {product}?",
        "I updated my card but {product} still says payment failed.",
        "Why did my subscription price for {product} increase without notice? This is unacceptable.",
        "Could you send me a copy of last month's receipt for {product}?",
        "The autopay for {product} didn't go through and now my account is suspended.",
        "I'd like to switch my billing cycle for {product} from monthly to annual.",
    ],
    "Technical Issue": [
        "{product} keeps crashing every time I try to log in, it's extremely frustrating.",
        "I'm getting a 500 error on {product} when I submit the form.",
        "{product} has been down for two hours and I have an urgent deadline.",
        "Uploads are failing on {product}, the progress bar just freezes.",
        "There's a bug in {product} that duplicates every entry I create.",
        "Notifications from {product} stopped working after the last update.",
        "{product} is extremely slow today, pages take forever to load.",
        "I can't sync data between devices on {product} anymore.",
    ],
    "Account Access": [
        "I'm locked out of my account and the password reset email for {product} never arrives.",
        "Two-factor authentication on {product} won't accept my code.",
        "Someone else may have accessed my account on {product}, I'm worried about security.",
        "I need to change the email address linked to my account on {product}.",
        "My account on {product} was deactivated and I don't understand why.",
        "Can you help me merge two accounts I accidentally created on {product}?",
        "I forgot my username for {product} and can't find a way to recover it.",
        "Login on {product} says 'account locked', this is really inconvenient.",
    ],
    "Product Inquiry": [
        "Does {product} support exporting data to Excel?",
        "What's the difference between the free and paid tiers of {product}?",
        "I'm curious if {product} integrates with Slack.",
        "Could you tell me more about the enterprise plan for {product}?",
        "Is there a roadmap for adding dark mode to {product}?",
        "Just wanted to say {product} has been really helpful for our team, thanks!",
        "How many users can I add under one license for {product}?",
        "Are there any upcoming webinars about getting the most out of {product}?",
    ],
    "Complaint & Refund": [
        "This is the third time {product} has failed me, I want a full refund.",
        "I'm extremely disappointed with {product}, it does not work as advertised.",
        "Cancel my subscription to {product} immediately, this has been a terrible experience.",
        "I was promised a callback about {product} three days ago and heard nothing. Unacceptable.",
        "{product} deleted my data with no warning, I'm furious and need this fixed now.",
        "Requesting a refund for {product} since it never worked correctly after purchase.",
        "Your support team never resolved my issue with {product}, I'm considering leaving.",
        "I want to file a formal complaint about how {product} handled my last request.",
    ],
}

OPENERS = ["Hi,", "Hello team,", "To whom it may concern,", "Hey,", ""]
CLOSERS = ["Thanks.", "Please advise.", "Looking forward to your response.", "Appreciate the help.", ""]


def build_row(ticket_id: int, created_at: datetime) -> dict:
    category = random.choice(CATEGORIES)
    template = random.choice(TEMPLATES[category])
    text = template.format(product=random.choice(PRODUCTS))
    opener = random.choice(OPENERS)
    closer = random.choice(CLOSERS)
    full_text = " ".join(p for p in [opener, text, closer] if p)
    return {
        "ticket_id": ticket_id,
        "created_at": created_at.strftime("%Y-%m-%d %H:%M:%S"),
        "category": category,
        "text": full_text,
    }


def main(n_rows: int = 900, days_back: int = 60):
    now = datetime.now()
    rows = []
    for i in range(1, n_rows + 1):
        offset = timedelta(
            days=random.randint(0, days_back),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )
        rows.append(build_row(i, now - offset))

    rows.sort(key=lambda r: r["created_at"])

    out_path = Path(__file__).parent / "tickets.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["ticket_id", "created_at", "category", "text"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} synthetic tickets to {out_path}")


if __name__ == "__main__":
    main()
