class TestHealth:
    def test_health_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["service"] == "MediBot API"

    def test_health_no_auth_required(self, client):
        # Health endpoint must never require authentication
        resp = client.get("/health")
        assert resp.status_code == 200
