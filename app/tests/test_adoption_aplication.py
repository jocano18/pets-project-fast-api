"""
Tests para adoption_aplication
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_adoption_aplication(client):
    """Test GET /adoption_aplication"""
    response = client.get("/api/v1/adoption_aplication")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_adoption_aplication(client):
    """Test POST /adoption_aplication"""
    data = {
        
    }
    response = client.post("/api/v1/adoption_aplication", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
