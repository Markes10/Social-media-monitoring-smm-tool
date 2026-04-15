import os
import asyncio
import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .database import init_db
from .state import active_connections

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI App
app = FastAPI(
    title="Social Media Monitoring API",
    description="AI-powered social media monitoring, sentiment analysis, and analytics platform",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# CORS Middleware — allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health Check ────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for Docker and monitoring."""
    return {"status": "healthy", "service": "SMM API", "version": "1.0.0"}


# ─── WebSocket for Real-time Alerts ──────────────────────────────────────────
@app.websocket("/ws/alerts")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)


# ─── Import Core Routes ──────────────────────────────────────────────────────

# List of all available route modules
ROUTE_MODULES = [
    ("auth", "Authentication"),
    ("sentiment", "Sentiment Analysis"),
    ("analytics", "Analytics"),
    ("scheduling", "Scheduling"),
    ("moderation_clean", "Content Moderation"),
    ("engagement", "Engagement"),
    ("competitor_analysis", "Competitor Analysis"),
    ("influencer_tracking", "Influencer Tracking"),
    ("crisis", "Crisis Management"),
    ("content_scheduler", "Content Scheduler"),
    ("hashtag_analysis", "Hashtag Analysis"),
    ("mentions", "Mentions"),
    ("social_media", "Social Media"),
    ("report", "Reports"),
    ("realtime", "Real-time Updates"),
]


# Dynamically load routes
for route_module_name, route_tag in ROUTE_MODULES:
    try:
        route_module = __import__(f".routes.{route_module_name}", fromlist=["router"], level=1)
        if hasattr(route_module, "router"):
            prefix = f"/api/{route_module_name}" if route_module_name != "auth" else "/api/auth"
            app.include_router(route_module.router, prefix=prefix, tags=[route_tag])
            logger.info(f"✅ {route_tag} routes ({route_module_name}) loaded.")
        else:
            logger.warning(f"⚠️  No router in {route_module_name}.py")
    except ImportError as e:
        logger.warning(f"⚠️  {route_module_name} route not found: {e}")
    except Exception as e:
        logger.warning(f"⚠️  Error loading {route_module_name}: {e}")


# ─── Twitter Fetcher (optional — requires API keys) ─────────────────────────
twitter_api = None
try:
    import tweepy
    TWITTER_API_KEY = os.getenv("TWITTER_API_KEY")
    TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET")
    TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN")
    TWITTER_ACCESS_SECRET = os.getenv("TWITTER_ACCESS_SECRET")

    if all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET]):
        auth = tweepy.OAuthHandler(TWITTER_API_KEY, TWITTER_API_SECRET)
        auth.set_access_token(TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_SECRET)
        twitter_api = tweepy.API(auth, wait_on_rate_limit=True)
        logger.info("✅ Twitter API authenticated.")
    else:
        logger.warning("⚠️  Twitter API keys not set. Twitter features disabled.")
except Exception as e:
    logger.warning(f"⚠️  Twitter API setup failed: {e}")


# ─── Startup Event ───────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    """Initialize database tables and start optional background fetchers."""
    try:
        # Create all database tables
        init_db()
        logger.info("✅ Database tables created/verified.")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")

    # Start Twitter fetcher only if API is configured
    if twitter_api:
        try:
            from .twitter_fetcher import fetch_twitter_data_async
            asyncio.create_task(fetch_twitter_data_async())
            logger.info("✅ Twitter background fetcher started.")
        except Exception as e:
            logger.warning(f"⚠️  Twitter fetcher not started: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("🛑 API shutting down...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
