"""VADER-based sentiment scoring for support ticket text."""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


def score_sentiment(text: str) -> dict:
    """Returns VADER polarity scores plus a simple label bucket."""
    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound <= -0.5:
        label = "very_negative"
    elif compound <= -0.05:
        label = "negative"
    elif compound < 0.05:
        label = "neutral"
    elif compound < 0.5:
        label = "positive"
    else:
        label = "very_positive"

    return {
        "compound": compound,
        "positive": scores["pos"],
        "neutral": scores["neu"],
        "negative": scores["neg"],
        "label": label,
    }
