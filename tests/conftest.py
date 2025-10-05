"""Pytest configuration and fixtures"""

import os
import pytest
from fastapi.testclient import TestClient

# Set test environment variables
os.environ["GOOGLE_API_KEY"] = "test_api_key"
os.environ["CHROMA_PERSIST_DIRECTORY"] = "./test_chroma_db"


@pytest.fixture
def test_client():
    """Create a test client for the FastAPI app"""
    from src.api.main import app
    return TestClient(app)


@pytest.fixture
def sample_texts():
    """Sample text documents for testing"""
    return [
        "Python is a high-level programming language.",
        "Machine learning is a subset of artificial intelligence.",
        "Vector databases store embeddings efficiently.",
    ]


@pytest.fixture
def sample_metadata():
    """Sample metadata for testing"""
    return [
        {"source": "docs", "topic": "programming"},
        {"source": "docs", "topic": "ai"},
        {"source": "docs", "topic": "databases"},
    ]


@pytest.fixture(autouse=True)
def cleanup_test_data():
    """Cleanup test data after each test"""
    yield
    # Cleanup test ChromaDB directory if it exists
    import shutil
    test_db_dir = "./test_chroma_db"
    if os.path.exists(test_db_dir):
        shutil.rmtree(test_db_dir, ignore_errors=True)
