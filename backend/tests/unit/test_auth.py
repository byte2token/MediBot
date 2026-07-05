import pytest


class TestLogin:
    def test_admin_login_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200
        body = resp.json()
        assert "access_token" in body
        assert body["token_type"] == "bearer"
        assert body["role"] == "admin"

    def test_doctor_login_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "doctor", "password": "doctor123"})
        assert resp.status_code == 200
        assert resp.json()["role"] == "doctor"

    def test_nurse_login_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "nurse", "password": "nurse123"})
        assert resp.status_code == 200
        assert resp.json()["role"] == "nurse"

    def test_billing_login_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "billing", "password": "billing123"})
        assert resp.status_code == 200
        assert resp.json()["role"] == "billing_executive"

    def test_technician_login_success(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "technician", "password": "tech123"})
        assert resp.status_code == 200
        assert resp.json()["role"] == "technician"

    def test_wrong_password(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
        assert resp.status_code == 401

    def test_unknown_user(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "ghost", "password": "ghost"})
        assert resp.status_code == 401

    def test_empty_credentials(self, client):
        resp = client.post("/api/v1/auth/login", json={"username": "", "password": ""})
        assert resp.status_code == 401


class TestMe:
    def test_me_returns_role(self, client, doctor_token):
        resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {doctor_token}"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["username"] == "doctor"
        assert body["role"] == "doctor"

    def test_me_no_token(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401

    def test_me_invalid_token(self, client):
        resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401
