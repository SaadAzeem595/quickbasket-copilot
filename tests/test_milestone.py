import secrets
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from copilot.demo import demo_app
from copilot.store import Store
from tests.test_sessions import bearer


def test_A8_W_customer_journey(tmp_path: Path) -> None:
    path = tmp_path / "demo.db"
    passwords = {c: secrets.token_urlsafe() for c in ("demo-a", "demo-b")}

    def login(client: TestClient, name: str) -> dict:
        result = client.post("/api/login", json=dict(customer_id=name, password=passwords[name]))
        return bearer(result.json()["access_token"])

    with patch("copilot.config.get_model") as external, TestClient(demo_app(path, passwords)) as client:
        a, b = login(client, "demo-a"), login(client, "demo-b")

        def chat(message: str, auth: dict = a) -> dict:
            return client.post("/api/chat", headers=auth, json={"message": message}).json()

        assert "Bananas" in chat("Find bananas")["answer"]
        assert "delivered" in chat("Track QB-1001")["answer"]
        assert "unavailable" in chat("Track QB-1001", b)["answer"]
        assert "Demo" in chat("What is the demo pickup policy?")["citations"][0]["title"]
        assert not chat("What is the lunar policy?")["citations"]
        assert "T-0001" in chat("Create ticket: Sample")["answer"]
        r = client.post("/api/tickets", headers=a, json={"summary": "Sample"})
        assert r.status_code == 200 and datetime.fromisoformat(r.json()["created_at"]).tzinfo
        assert client.get("/api/tickets/T-0001", headers=b).status_code == 404
        cmd = chat("Check refund QB-1001 F-102 damaged")["answer"].splitlines()[-1]
        assert "PENDING_APPROVAL" in chat(cmd)["answer"]
        assert "not submitted" in chat(cmd)["answer"]
        assert client.post("/api/logout", headers=a).status_code == 204
        assert client.get("/api/tickets", headers=a).status_code == 401
        external.assert_not_called()
    with TestClient(demo_app(path, passwords)) as client:
        assert client.get("/api/tickets", headers=login(client, "demo-a")).json()["tickets"] == [r.json()]
    store = Store._open_sqlite(path)
    assert not store.list_refunds()
    with store._database() as db:
        assert db.execute("SELECT status FROM refund_requests").fetchone()[0] == "PENDING_APPROVAL"
