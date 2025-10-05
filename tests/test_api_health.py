"""Tests for health check endpoint"""

import pytest


def test_health_check(test_client):
    """Test the health check endpoint"""
    response = test_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data


def test_health_check_has_correct_fields(test_client):
    """Test that health check returns all required fields"""
    response = test_client.get("/health")
    data = response.json()
    assert "status" in data
    assert "timestamp" in data
    assert isinstance(data["timestamp"], str)
