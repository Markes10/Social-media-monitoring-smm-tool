"""
Test fixtures for the SMM Tool API tests.
Uses an in-memory SQLite database for isolation.
"""
import os
import sys
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Ensure backend is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.database import Base, get_db
from backend.main import app


# In-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///./test_smm.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# Override the DB dependency
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create all tables before tests and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    # Clean up test database file
    if os.path.exists("./test_smm.db"):
        os.remove("./test_smm.db")


@pytest.fixture()
def client():
    """Create a test client for each test."""
    return TestClient(app)


@pytest.fixture()
def db_session():
    """Provide a database session for direct DB operations in tests."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
