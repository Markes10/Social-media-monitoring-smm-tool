"""
Celery configuration for background tasks.
Requires Redis to be running.
"""
import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

try:
    from celery import Celery
    from celery.schedules import crontab

    celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)

    celery_app.conf.beat_schedule = {
        "fetch_twitter_data_every_60s": {
            "task": "backend.twitter_fetcher.fetch_twitter_data_task",
            "schedule": 60.0,
        },
    }

    @celery_app.task
    def schedule_post(platform, content, post_time):
        """Schedule a social media post at a specific time."""
        return f"Post scheduled on {platform} at {post_time}: {content}"

    logger.info("✅ Celery app configured.")

except Exception as e:
    logger.warning(f"⚠️  Celery not available ({e}). Background tasks disabled.")
    celery_app = None
