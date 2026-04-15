"""
API tests for the SMM Tool.
Tests core endpoints: health check, posts, sentiment, hashtags, auth, analytics.
"""
import pytest


class TestHealthCheck:
    """Test the health check endpoint."""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "SMM API"


class TestPostsAPI:
    """Test social media posts endpoints."""

    def test_list_posts_empty(self, client):
        response = client.get("/api/posts")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_posts_with_platform_filter(self, client):
        response = client.get("/api/posts?platform=twitter")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_posts_with_date_filter(self, client):
        response = client.get("/api/posts?start_date=2025-01-01&end_date=2025-12-31")
        assert response.status_code == 200


class TestSentimentAPI:
    """Test sentiment analysis endpoints."""

    def test_analyze_sentiment(self, client):
        response = client.get("/api/analyze?text=I love this product")
        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert "message" in data

    def test_analyze_sentiment_default(self, client):
        response = client.get("/api/analyze")
        assert response.status_code == 200


class TestHashtagsAPI:
    """Test hashtag analysis endpoints."""

    def test_get_trending_hashtags(self, client):
        response = client.get("/api/hashtags")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_keyword_analysis(self, client):
        response = client.get("/api/keyword-analysis?keyword=AI")
        assert response.status_code == 200
        data = response.json()
        assert "Positive" in data
        assert "Negative" in data
        assert "Neutral" in data


class TestAuthAPI:
    """Test authentication endpoints."""

    def test_register_user(self, client):
        response = client.post("/api/auth/register", json={
            "username": "testuser",
            "password": "testpassword123",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "User registered successfully"

    def test_register_duplicate_user(self, client):
        # First register
        client.post("/api/auth/register", json={
            "username": "duplicate_user",
            "password": "testpassword123",
        })
        # Try registering again
        response = client.post("/api/auth/register", json={
            "username": "duplicate_user",
            "password": "testpassword123",
        })
        assert response.status_code == 400

    def test_login_user(self, client):
        # Register first
        client.post("/api/auth/register", json={
            "username": "loginuser",
            "password": "testpassword123",
        })
        # Login
        response = client.post("/api/auth/login", json={
            "username": "loginuser",
            "password": "testpassword123",
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, client):
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "wrongpassword",
        })
        assert response.status_code == 401


class TestAnalyticsAPI:
    """Test analytics endpoints."""

    def test_analytics_summary(self, client):
        response = client.get("/api/analytics/summary")
        assert response.status_code == 200
        data = response.json()
        assert "total_posts" in data
        assert "avg_sentiment_score" in data
        assert "sentiment_distribution" in data
        assert "platform_distribution" in data

    def test_sentiment_trends(self, client):
        response = client.get("/api/analytics/sentiment-trends?days=7")
        assert response.status_code == 200
        data = response.json()
        assert "days" in data
        assert "trends" in data

    def test_best_performing_posts(self, client):
        response = client.get("/api/analytics/best-performing-posts?limit=5")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestSchedulingAPI:
    """Test post scheduling endpoints."""

    def test_schedule_post(self, client):
        response = client.post("/api/schedule-post", json={
            "content": "Test post content",
            "platform": "twitter",
            "scheduled_time": "2027-03-15T14:30:00",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Post scheduled successfully"
        assert "post_id" in data

    def test_list_scheduled_posts(self, client):
        response = client.get("/api/scheduled-posts")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestModerationAPI:
    """Test content moderation endpoints."""

    def test_moderate_safe_content(self, client):
        response = client.post("/api/moderate", json={
            "content": "This is a wonderful product!"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["flagged"] is False

    def test_moderate_flagged_content(self, client):
        response = client.post("/api/moderate", json={
            "content": "This is a hate speech and violence threat"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["flagged"] is True

    def test_check_post(self, client):
        response = client.post("/api/check-post", json={
            "content": "Great new features!"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["approved"] is True


class TestReportAPI:
    """Test report generation endpoint."""

    def test_generate_report(self, client):
        response = client.get("/api/generate-report")
        assert response.status_code == 200
        # Should return a PDF
        assert response.headers.get("content-type") == "application/pdf"
