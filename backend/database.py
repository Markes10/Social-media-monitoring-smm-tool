import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database Configuration
# Fallback to SQLite if DATABASE_URL is not provided
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    DATABASE_URL = "sqlite:///./smm_data.db"
    # For SQLite, we need to allow multithreaded access
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all database tables. Called on application startup."""
    from . import models  # noqa: F401 — ensure models are imported so Base knows about them
    Base.metadata.create_all(bind=engine)


# Redis Configuration (graceful fallback)
redis_client = None
try:
    import redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_client = redis.from_url(REDIS_URL)
    redis_client.ping()  # Test connection
    print("✅ Redis connected successfully.")
except Exception as e:
    print(f"⚠️  Redis not connected ({e}). Redis features will be disabled.")
    redis_client = None

# Celery Configuration (graceful fallback)
celery_app = None
try:
    from celery import Celery
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    celery_app = Celery("tasks", broker=REDIS_URL, backend=REDIS_URL)
    celery_app.conf.beat_schedule = {
        "fetch_twitter_data_every_60s": {
            "task": "backend.twitter_fetcher.fetch_twitter_data_task",
            "schedule": 60.0,
        }
    }
    print("✅ Celery configured successfully.")
except Exception as e:
    print(f"⚠️  Celery not configured ({e}). Background tasks will be disabled.")
    celery_app = None
