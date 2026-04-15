"""
Content moderation route.
Uses TextBlob and basic keyword filtering for content moderation.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..database import get_db

router = APIRouter()

# Basic list of flagged keywords for moderation
FLAGGED_KEYWORDS = [
    "hate", "violence", "abuse", "spam", "scam", "fraud",
    "harassment", "threat", "illegal", "explicit",
]


class ModerationRequest(BaseModel):
    content: str


def moderate_content(text: str) -> dict:
    """Check content for potentially harmful material."""
    text_lower = text.lower()

    # Keyword-based flagging
    flagged_words = [word for word in FLAGGED_KEYWORDS if word in text_lower]
    if flagged_words:
        return {
            "flagged": True,
            "reason": f"Content contains flagged keywords: {', '.join(flagged_words)}",
            "severity": "high" if len(flagged_words) > 2 else "medium",
        }

    # Sentiment-based flagging (very negative content)
    try:
        from ..services.sentiment_analysis import get_sentiment_score
        score = get_sentiment_score(text)
        if score < -0.7:
            return {
                "flagged": True,
                "reason": "Content has highly negative sentiment",
                "severity": "medium",
                "sentiment_score": score,
            }
    except Exception:
        pass

    return {"flagged": False, "reason": "Content passed moderation", "severity": "none"}


@router.post("/moderate")
def moderate(req: ModerationRequest):
    """Check if content should be flagged for moderation."""
    result = moderate_content(req.content)
    return result


@router.post("/check-post")
def check_post(req: ModerationRequest):
    """Check a post before publishing."""
    result = moderate_content(req.content)
    if result["flagged"]:
        return {
            "approved": False,
            "reason": result["reason"],
            "severity": result["severity"],
        }
    return {"approved": True, "message": "Content is safe to publish"}
