"""
Tests para pets
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_pets(client):
    """Test GET /pets"""
    response = client.get("/api/v1/pets")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_pet(client):
    """Test POST /pets"""
    data = {
        
    }
    response = client.post("/api/v1/pets", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
