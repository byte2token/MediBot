import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def client():
    from main import app
    return TestClient(app)


@pytest.fixture(scope="session")
def admin_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    return resp.json()["access_token"]


@pytest.fixture(scope="session")
def doctor_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "doctor", "password": "doctor123"})
    return resp.json()["access_token"]


@pytest.fixture(scope="session")
def nurse_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "nurse", "password": "nurse123"})
    return resp.json()["access_token"]


@pytest.fixture(scope="session")
def billing_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "billing", "password": "billing123"})
    return resp.json()["access_token"]
