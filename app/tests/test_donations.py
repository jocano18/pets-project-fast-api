"""
Tests para donations
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_donations(client):
    """Test GET /donations"""
    response = client.get("/api/v1/donations")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_donation(client):
    """Test POST /donations"""
    data = {
        
    }
    response = client.post("/api/v1/donations", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
