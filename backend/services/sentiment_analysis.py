import os
import logging
from dotenv import load_dotenv
from collections import Counter

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# ─── Lazy-loaded ML models ──────────────────────────────────────────────────
_sentiment_analyzer = None
_trend_analyzer = None
_vader_analyzer = None


def _get_vader_analyzer():
    """Lazy-load VADER sentiment analyzer."""
    global _vader_analyzer
    if _vader_analyzer is None:
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            _vader_analyzer = SentimentIntensityAnalyzer()
            logger.info("✅ VADER analyzer loaded.")
        except Exception as e:
            logger.warning(f"⚠️  VADER not available: {e}")
    return _vader_analyzer


def _get_bert_analyzer():
    """Lazy-load HuggingFace BERT sentiment analysis pipeline."""
    global _sentiment_analyzer
    if _sentiment_analyzer is None:
        try:
            from transformers import pipeline
            _sentiment_analyzer = pipeline("sentiment-analysis")
            logger.info("✅ BERT sentiment analyzer loaded.")
        except Exception as e:
            logger.warning(f"⚠️  BERT not available: {e}")
    return _sentiment_analyzer


def analyze_sentiment(text: str) -> dict:
    """
    Analyze sentiment using multiple models (VADER + BERT).
    Falls back gracefully if any model is unavailable.
    """
    result = {
        "text": text,
        "vader_sentiment": "Unknown",
        "bert_sentiment": "Unknown",
        "bert_confidence": 0.0,
    }

    # VADER analysis
    vader = _get_vader_analyzer()
    if vader:
        vader_score = vader.polarity_scores(text)["compound"]
        if vader_score >= 0.05:
            result["vader_sentiment"] = "Positive"
        elif vader_score <= -0.05:
            result["vader_sentiment"] = "Negative"
        else:
            result["vader_sentiment"] = "Neutral"

    # BERT analysis
    bert = _get_bert_analyzer()
    if bert:
        try:
            bert_result = bert(text[:512])[0]  # Truncate to BERT's max length
            result["bert_sentiment"] = bert_result["label"]
            result["bert_confidence"] = round(bert_result["score"], 2)
        except Exception as e:
            logger.warning(f"BERT analysis failed: {e}")

    return result


def get_simple_sentiment(text: str) -> str:
    """Return a simple sentiment label (Positive, Negative, Neutral)."""
    vader = _get_vader_analyzer()
    if vader:
        score = vader.polarity_scores(text)["compound"]
        if score >= 0.05:
            return "Positive"
        elif score <= -0.05:
            return "Negative"
    return "Neutral"


def get_sentiment_score(text: str) -> float:
    """Return a numeric sentiment score (-1 to 1)."""
    vader = _get_vader_analyzer()
    if vader:
        return vader.polarity_scores(text)["compound"]
    return 0.0


def sentiment_summary(posts: list) -> dict:
    """Analyze sentiment for a batch of posts."""
    sentiments = [analyze_sentiment(post) for post in posts]

    # Use VADER sentiment for counting (more reliable for counting)
    sentiment_counts = Counter(sent["vader_sentiment"] for sent in sentiments)

    crisis_level = "Low"
    if sentiment_counts.get("Negative", 0) > 5:
        crisis_level = "Medium"
    if sentiment_counts.get("Negative", 0) > 10:
        crisis_level = "High"

    return {
        "sentiment_summary": dict(sentiment_counts),
        "crisis_level": crisis_level,
        "total_analyzed": len(sentiments),
        "detailed_analysis": sentiments,
    }
