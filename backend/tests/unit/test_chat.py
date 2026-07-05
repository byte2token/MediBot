from unittest.mock import patch


# ---------------------------------------------------------------------------
# /collections/{role}
# ---------------------------------------------------------------------------

class TestCollections:
    def test_doctor_sees_clinical_not_billing(self, client, doctor_token):
        resp = client.get(
            "/api/v1/collections/doctor",
            headers={"Authorization": f"Bearer {doctor_token}"},
        )
        assert resp.status_code == 200
        cols = resp.json()["collections"]
        assert "clinical" in cols
        assert "general" in cols
        assert "nursing" in cols
        assert "billing" not in cols
        assert "equipment" not in cols

    def test_nurse_sees_nursing_not_clinical(self, client, nurse_token):
        resp = client.get(
            "/api/v1/collections/nurse",
            headers={"Authorization": f"Bearer {nurse_token}"},
        )
        assert resp.status_code == 200
        cols = resp.json()["collections"]
        assert "nursing" in cols
        assert "general" in cols
        assert "clinical" not in cols
        assert "billing" not in cols

    def test_billing_sees_billing_not_clinical(self, client, billing_token):
        resp = client.get(
            "/api/v1/collections/billing_executive",
            headers={"Authorization": f"Bearer {billing_token}"},
        )
        assert resp.status_code == 200
        cols = resp.json()["collections"]
        assert "billing" in cols
        assert "general" in cols
        assert "clinical" not in cols

    def test_admin_can_query_any_role(self, client, admin_token):
        for role in ("doctor", "nurse", "billing_executive", "technician", "admin"):
            resp = client.get(
                f"/api/v1/collections/{role}",
                headers={"Authorization": f"Bearer {admin_token}"},
            )
            assert resp.status_code == 200, f"admin should see collections for {role}"

    def test_nurse_cannot_query_doctor_collections(self, client, nurse_token):
        resp = client.get(
            "/api/v1/collections/doctor",
            headers={"Authorization": f"Bearer {nurse_token}"},
        )
        assert resp.status_code == 403

    def test_collections_requires_auth(self, client):
        resp = client.get("/api/v1/collections/doctor")
        assert resp.status_code == 401


# ---------------------------------------------------------------------------
# /chat — mocked to avoid real Qdrant / LLM calls in unit tests
# ---------------------------------------------------------------------------

class TestChat:
    def test_chat_requires_auth(self, client):
        resp = client.post("/api/v1/chat", json={"question": "What is the leave policy?"})
        assert resp.status_code == 401

    def test_chat_invalid_token(self, client):
        resp = client.post(
            "/api/v1/chat",
            json={"question": "What is the leave policy?"},
            headers={"Authorization": "Bearer bad.token"},
        )
        assert resp.status_code == 401

    def test_chat_routes_to_rag(self, client, doctor_token):
        with patch(
            "app.mbot.router.chat.answer_using_ranking_retrieval",
            return_value="The treatment protocol requires X.",
        ):
            resp = client.post(
                "/api/v1/chat",
                json={"question": "What is the treatment protocol for hypertension?"},
                headers={"Authorization": f"Bearer {doctor_token}"},
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["route"] == "rag"
        assert body["answer"] == "The treatment protocol requires X."

    def test_chat_routes_to_sql_for_analytical_query(self, client, billing_token):
        with patch(
            "app.mbot.router.chat.answer_using_sql_rag",
            return_value={
                "answer": "Total claims: 1,240",
                "sql_result": "[('1240',)]",
                "sql_query": "SELECT COUNT(*) FROM claims",
            },
        ):
            resp = client.post(
                "/api/v1/chat",
                json={"question": "What is the total billing amount this month?"},
                headers={"Authorization": f"Bearer {billing_token}"},
            )
        assert resp.status_code == 200
        body = resp.json()
        assert body["route"] == "sql"
        assert "1,240" in body["answer"]
        assert body["sql_result"] == "[('1240',)]"

    def test_non_analytical_role_stays_on_rag_even_with_sql_keyword(self, client, nurse_token):
        # nurse is not in SQL_ALLOWED_ROLES — analytical keyword still routes to RAG
        with patch(
            "app.mbot.router.chat.answer_using_ranking_retrieval",
            return_value="ICU procedures total...",
        ):
            resp = client.post(
                "/api/v1/chat",
                json={"question": "What is the total count of ICU steps?"},
                headers={"Authorization": f"Bearer {nurse_token}"},
            )
        assert resp.status_code == 200
        assert resp.json()["route"] == "rag"

    def test_chat_returns_role_in_response(self, client, doctor_token):
        with patch(
            "app.mbot.router.chat.answer_using_ranking_retrieval",
            return_value="Answer here.",
        ):
            resp = client.post(
                "/api/v1/chat",
                json={"question": "Explain drug formulary."},
                headers={"Authorization": f"Bearer {doctor_token}"},
            )
        assert resp.status_code == 200
        assert resp.json()["role"] == "doctor"
