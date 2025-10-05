"""Tests for query endpoints"""

import pytest
import json


@pytest.mark.integration
def test_query_collection(test_client, sample_texts):
    """Test querying a collection"""
    # First, add some documents
    test_client.post(
        "/documents",
        data={
            "collection": "test_query",
            "texts": json.dumps(sample_texts),
        }
    )

    # Now query the collection
    response = test_client.post(
        "/query",
        json={
            "collection": "test_query",
            "question": "What is Python?",
            "k": 2,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "question" in data
    assert "answer" in data
    assert data["collection"] == "test_query"


@pytest.mark.integration
def test_query_with_sources(test_client, sample_texts):
    """Test querying with source documents"""
    # Add documents
    test_client.post(
        "/documents",
        data={
            "collection": "test_sources",
            "texts": json.dumps(sample_texts),
        }
    )

    # Query with sources
    response = test_client.post(
        "/query",
        json={
            "collection": "test_sources",
            "question": "What is machine learning?",
            "return_sources": True,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "sources" in data
    assert isinstance(data["sources"], list)


@pytest.mark.integration
def test_query_nonexistent_collection(test_client):
    """Test querying a collection that doesn't exist"""
    response = test_client.post(
        "/query",
        json={
            "collection": "nonexistent",
            "question": "Test question?",
        }
    )
    assert response.status_code == 404


def test_query_validation(test_client):
    """Test query validation"""
    # Missing required fields
    response = test_client.post(
        "/query",
        json={
            "collection": "test",
            # Missing question
        }
    )
    assert response.status_code == 422  # Validation error
