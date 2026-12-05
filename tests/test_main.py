from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_status_code():
    response = client.get("/")
    assert response.status_code == 200


def test_root_response():
    response = client.get("/")
    data = response.json()

    assert data["name"] == "Prediction Market Intelligence & Forecasting Platform"
    assert data["version"] == "0.1.0"
    assert data["status"] == "running"


def test_health_status_code():
    response = client.get("/health")
    assert response.status_code == 200


def test_health_response():
    response = client.get("/health")
    assert response.json() == {"status": "healthy"}