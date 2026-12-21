import pytest
from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)

def test_api_dasha():
    payload = {
        "name": "Test",
        "year": 2000,
        "month": 1,
        "day": 1,
        "hour": 12,
        "minute": 0,
        "lat": 13.0827,
        "lon": 80.2707
    }
    response = client.post("/api/dasha", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "periods" in data
    assert len(data["periods"]) == 9
