"""
ML Engagement Prediction Service.

Trains a RandomForestRegressor on historical post analytics data
to predict engagement scores for new posts.
"""
import logging
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import PostAnalytics

logger = logging.getLogger(__name__)

# Cache the trained model to avoid retraining on every request
_cached_model = None
_cache_size = 0


def train_engagement_model():
    """Train an engagement prediction model using historical data."""
    global _cached_model, _cache_size

    db: Session = SessionLocal()
    try:
        data = db.query(PostAnalytics).all()

        if len(data) < 10:
            logger.warning("Not enough data to train engagement model (need >= 10 records).")
            return None

        # Check if model needs retraining
        if _cached_model and _cache_size == len(data):
            return _cached_model

        df = pd.DataFrame([{
            "likes": p.likes,
            "shares": p.shares,
            "comments": p.comments,
            "impressions": p.impressions,
            "engagement_score": p.engagement_score,
        } for p in data])

        X = df.drop(columns=["engagement_score"])
        y = df["engagement_score"]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X_train, y_train)

        score = model.score(X_test, y_test)
        logger.info(f"✅ Engagement model trained. R² score: {score:.4f}")

        _cached_model = model
        _cache_size = len(data)
        return model
    except Exception as e:
        logger.error(f"Error training engagement model: {e}")
        return None
    finally:
        db.close()


def predict_engagement(likes: int, shares: int, comments: int, impressions: int) -> dict:
    """Predict engagement score for given metrics."""
    model = train_engagement_model()
    if not model:
        return {"error": "Not enough data to predict engagement", "predicted_score": None}

    features = np.array([[likes, shares, comments, impressions]])
    prediction = model.predict(features)
    return {
        "predicted_engagement_score": round(prediction[0], 2),
        "input": {
            "likes": likes,
            "shares": shares,
            "comments": comments,
            "impressions": impressions,
        }
    }