"""Tests for collection management endpoints"""

import pytest


@pytest.mark.integration
def test_create_collection(test_client):
    """Test creating a new collection"""
    response = test_client.post(
        "/collections",
        json={"name": "test_collection", "embedding_type": "huggingface"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "test_collection"
    assert data["embedding_type"] == "huggingface"


@pytest.mark.integration
def test_list_collections_empty(test_client):
    """Test listing collections when none exist"""
    response = test_client.get("/collections")
    assert response.status_code == 200
    data = response.json()
    assert "collections" in data
    assert isinstance(data["collections"], list)


@pytest.mark.integration
def test_list_collections_after_creation(test_client):
    """Test listing collections after creating one"""
    # Create a collection
    test_client.post(
        "/collections",
        json={"name": "test_collection", "embedding_type": "huggingface"}
    )

    # List collections
    response = test_client.get("/collections")
    assert response.status_code == 200
    data = response.json()
    assert "test_collection" in data["collections"]
    assert data["count"] >= 1


@pytest.mark.integration
def test_delete_collection(test_client):
    """Test deleting a collection"""
    # Create a collection first
    test_client.post(
        "/collections",
        json={"name": "test_delete", "embedding_type": "huggingface"}
    )

    # Delete the collection
    response = test_client.delete("/collections/test_delete")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Collection 'test_delete' deleted successfully"


@pytest.mark.integration
def test_delete_nonexistent_collection(test_client):
    """Test deleting a collection that doesn't exist"""
    response = test_client.delete("/collections/nonexistent")
    assert response.status_code == 404
