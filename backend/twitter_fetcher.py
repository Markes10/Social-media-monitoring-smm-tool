"""
Twitter data fetcher.
Fetches recent tweets and stores them in the database with sentiment analysis.
Only runs if Twitter API credentials are configured.
"""
import os
import asyncio
import logging
from dotenv import load_dotenv
from .database import SessionLocal
from .models import SocialMediaPost
from .services.sentiment_analysis import get_simple_sentiment, get_sentiment_score
from .state import active_connections

load_dotenv()
logger = logging.getLogger(__name__)

# Twitter API Credentials
BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")

# Initialize client only if token is available
_client = None


def _get_twitter_client():
    """Lazy-load Twitter client."""
    global _client
    if _client is None and BEARER_TOKEN and BEARER_TOKEN != "your_twitter_bearer_token":
        try:
            import tweepy
            _client = tweepy.Client(bearer_token=BEARER_TOKEN)
            logger.info("✅ Twitter client initialized.")
        except Exception as e:
            logger.warning(f"⚠️  Twitter client init failed: {e}")
    return _client


async def broadcast_message(message: str):
    """Broadcast a message to all connected WebSocket clients."""
    disconnected = []
    for ws in active_connections:
        try:
            await ws.send_text(message)
        except Exception:
            disconnected.append(ws)
    for ws in disconnected:
        active_connections.remove(ws)


def fetch_twitter_data_sync():
    """Fetch Twitter data synchronously (for Celery tasks)."""
    client = _get_twitter_client()
    if not client:
        logger.info("Twitter client not configured. Skipping fetch.")
        return

    db = SessionLocal()
    try:
        tweets = client.search_recent_tweets(
            query="AI OR climate OR politics -is:retweet",
            max_results=10,
            tweet_fields=["text"],
        )

        if tweets.data:
            for tweet in tweets.data:
                sentiment = get_simple_sentiment(tweet.text)
                score = get_sentiment_score(tweet.text)
                post = SocialMediaPost(
                    content=tweet.text,
                    platform="twitter",
                    sentiment=sentiment,
                    sentiment_score=score,
                )
                db.add(post)
                logger.debug(f"🐦 New Tweet: {tweet.text[:50]}...")

        db.commit()
        logger.info(f"✅ Fetched {len(tweets.data or [])} tweets.")
    except Exception as e:
        logger.error(f"Error fetching tweets: {e}")
    finally:
        db.close()


# Celery task wrapper
try:
    from .database import celery_app
    if celery_app:
        @celery_app.task
        def fetch_twitter_data_task():
            fetch_twitter_data_sync()
except Exception:
    pass


async def fetch_twitter_data_async():
    """Fetch Twitter data asynchronously using asyncio loop."""
    query = "AI OR climate OR politics -is:retweet"

    while True:
        client = _get_twitter_client()
        if not client:
            logger.info("Twitter client not configured. Stopping async fetcher.")
            return

        db = SessionLocal()
        try:
            tweets = client.search_recent_tweets(
                query=query, max_results=10, tweet_fields=["text"]
            )
            if tweets.data:
                for tweet in tweets.data:
                    sentiment = get_simple_sentiment(tweet.text)
                    score = get_sentiment_score(tweet.text)
                    post = SocialMediaPost(
                        content=tweet.text,
                        platform="twitter",
                        sentiment=sentiment,
                        sentiment_score=score,
                    )
                    db.add(post)
                    await broadcast_message(f"🐦 New Tweet: {tweet.text[:100]}...")

            db.commit()
        except Exception as e:
            logger.error(f"Error fetching tweets: {e}")
        finally:
            db.close()

        await asyncio.sleep(60)  # Fetch every 60 seconds
