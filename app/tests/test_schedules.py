"""
Tests para schedules
"""

import pytest
from fastapi.testclient import TestClient


def test_get_all_schedules(client):
    """Test GET /schedules"""
    response = client.get("/api/v1/schedules")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_schedule(client):
    """Test POST /schedules"""
    data = {
        "name": "test", "start_date": "test"
    }
    response = client.post("/api/v1/schedules", json=data)
    assert response.status_code == 201


# TODO: Agregar más tests
