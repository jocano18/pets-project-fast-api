"""
Tests para vaccines
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_vaccines(client):
    """Test GET /vaccines"""
    response = client.get("/api/v1/vaccines")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_vaccine(client):
    """Test POST /vaccines"""
    data = {
        
    }
    response = client.post("/api/v1/vaccines", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
