"""
Consolidated analytics route.
Provides sentiment analytics, post performance, and engagement metrics.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from ..database import get_db
from ..models import SocialMediaPost, Analytics, PostAnalytics
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/analytics/summary")
def get_analytics_summary(db: Session = Depends(get_db)):
    """Get an overview of social media analytics."""
    total_posts = db.query(SocialMediaPost).count()
    avg_sentiment = db.query(func.avg(SocialMediaPost.sentiment_score)).scalar() or 0.0

    sentiment_distribution = {}
    for sentiment, count in db.query(SocialMediaPost.sentiment, func.count(SocialMediaPost.id)).group_by(SocialMediaPost.sentiment).all():
        sentiment_distribution[sentiment] = count

    platform_distribution = {}
    for platform, count in db.query(SocialMediaPost.platform, func.count(SocialMediaPost.id)).group_by(SocialMediaPost.platform).all():
        platform_distribution[platform] = count

    return {
        "total_posts": total_posts,
        "avg_sentiment_score": round(avg_sentiment, 4),
        "sentiment_distribution": sentiment_distribution,
        "platform_distribution": platform_distribution,
    }


@router.get("/analytics/sentiment-trends")
def get_sentiment_trends(days: int = 7, db: Session = Depends(get_db)):
    """Get sentiment trends over time."""
    from datetime import datetime, timedelta
    cutoff = datetime.utcnow() - timedelta(days=days)

    posts = db.query(SocialMediaPost).filter(
        SocialMediaPost.timestamp >= cutoff
    ).order_by(SocialMediaPost.timestamp).all()

    # Group by date
    daily_trends = {}
    for post in posts:
        date_key = post.timestamp.strftime("%Y-%m-%d") if post.timestamp else "unknown"
        if date_key not in daily_trends:
            daily_trends[date_key] = {"positive": 0, "negative": 0, "neutral": 0, "total": 0}
        sentiment_key = (post.sentiment or "neutral").lower()
        if sentiment_key in daily_trends[date_key]:
            daily_trends[date_key][sentiment_key] += 1
        daily_trends[date_key]["total"] += 1

    return {"days": days, "trends": daily_trends}


@router.get("/analytics/post-performance/{post_id}")
def get_post_performance(post_id: int, db: Session = Depends(get_db)):
    """Fetch analytics for a specific post."""
    analytics = db.query(PostAnalytics).filter(PostAnalytics.post_id == post_id).first()
    if not analytics:
        return {"message": "No analytics found for this post"}
    return {
        "post_id": post_id,
        "likes": analytics.likes,
        "shares": analytics.shares,
        "comments": analytics.comments,
        "impressions": analytics.impressions,
        "engagement_score": analytics.engagement_score,
    }


@router.get("/analytics/best-performing-posts")
def best_performing_posts(limit: int = 5, db: Session = Depends(get_db)):
    """Find the best-performing posts based on engagement score."""
    posts = db.query(PostAnalytics).order_by(PostAnalytics.engagement_score.desc()).limit(limit).all()
    return [
        {
            "post_id": p.post_id,
            "platform": p.platform,
            "engagement_score": p.engagement_score,
            "likes": p.likes,
            "shares": p.shares,
            "comments": p.comments,
        }
        for p in posts
    ]


@router.get("/analytics/predict-engagement")
def predict_engagement_endpoint(
    likes: int = 0, shares: int = 0, comments: int = 0, impressions: int = 0
):
    """Predict engagement score using ML model."""
    try:
        from ..services.ml_engagement import predict_engagement
        result = predict_engagement(likes, shares, comments, impressions)
        return result
    except Exception as e:
        logger.warning(f"Engagement prediction failed: {e}")
        return {"error": "Engagement prediction not available", "detail": str(e)}
