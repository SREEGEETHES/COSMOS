import pytest
from fastapi.testclient import TestClient
from backend.api.main import app

client = TestClient(app)

def get_test_payload():
    return {
        "name": "Test",
        "year": 2000,
        "month": 1,
        "day": 1,
        "hour": 12,
        "minute": 0,
        "lat": 13.0827,
        "lon": 80.2707
    }

def test_api_dasha():
    response = client.post("/api/dasha", json=get_test_payload())
    assert response.status_code == 200
    assert "periods" in response.json()

def test_api_roles():
    response = client.post("/api/roles", json=get_test_payload())
    assert response.status_code == 200
    data = response.json()
    assert "yogakarakas" in data
    assert "marakas" in data
    assert "chara_karakas" in data
    
def test_api_aspects():
    response = client.post("/api/aspects", json=get_test_payload())
    assert response.status_code == 200
    data = response.json()
    assert "aspects" in data
    assert isinstance(data["aspects"], list)
