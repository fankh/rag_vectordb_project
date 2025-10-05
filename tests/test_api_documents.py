"""Tests for document management endpoints"""

import pytest
import json


@pytest.mark.integration
def test_add_text_documents(test_client, sample_texts):
    """Test adding text documents to a collection"""
    response = test_client.post(
        "/documents",
        data={
            "collection": "test_docs",
            "texts": json.dumps(sample_texts),
            "chunk_size": 500,
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["collection"] == "test_docs"
    assert data["documents_added"] > 0


@pytest.mark.integration
def test_add_documents_with_metadata(test_client, sample_texts, sample_metadata):
    """Test adding documents with metadata"""
    response = test_client.post(
        "/documents",
        data={
            "collection": "test_docs_meta",
            "texts": json.dumps(sample_texts),
            "metadatas": json.dumps(sample_metadata),
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["collection"] == "test_docs_meta"
    assert data["documents_added"] == len(sample_texts)


@pytest.mark.integration
def test_add_documents_validation_error(test_client):
    """Test adding documents with invalid input"""
    response = test_client.post(
        "/documents",
        data={
            "collection": "test_invalid",
            # No texts, files, or urls provided
        }
    )
    assert response.status_code == 400
    assert "Must provide at least one" in response.json()["detail"]


@pytest.mark.integration
def test_add_documents_invalid_json(test_client):
    """Test adding documents with invalid JSON"""
    response = test_client.post(
        "/documents",
        data={
            "collection": "test_invalid_json",
            "texts": "not a json array",
        }
    )
    assert response.status_code == 400
    assert "Invalid JSON" in response.json()["detail"]
