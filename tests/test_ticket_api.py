from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from copilot.api import create_app
from copilot.auth import CustomerAccount
from copilot.store import Store
from copilot.tickets import TicketService
from tests.test_sessions import Clock, bearer

URL = "/api/tickets"


@pytest.fixture
def api(tmp_path: Path) -> Iterator[tuple]:
    clock = Clock()
    store = Store._open_sqlite(tmp_path / "tickets.db")
    accounts = [CustomerAccount(customer_id=name, password_hash="unused") for name in ("A", "B")]
    app = create_app(accounts=accounts, clock=clock, order_store=store, ticket_store=store,
                     ownership=[("QB-1001", "A")])
    with TestClient(app) as client, patch("copilot.config.get_model") as model, patch(
            "copilot.help_search.configured_search") as search:
        yield client, store, clock, bearer(app.state.sessions.issue("A")), bearer(app.state.sessions.issue("B"))
        model.assert_not_called()
        search.assert_not_called()


def test_A8_auth(api: tuple) -> None:
    client, store, clock, a, b = api
    assert client.post("/api/logout", headers=b).status_code == 204
    clock.advance(3600)
    with patch.object(store, "_database") as db:
        for headers in ({}, bearer("bad"), a, b):
            for response in (client.get(URL, headers=headers), client.get(URL + "/T-0001", headers=headers),
                             client.post(URL, headers=headers, json={"summary": "missing"})):
                assert response.status_code == 401 and response.headers["www-authenticate"] == "Bearer"
        db.assert_not_called()


def test_A8_create(api: tuple) -> None:
    client, store, _, a, b = api
    data = {"summary": "Missing milk", "category": "complaint", "order_id": "qb1001"}
    first = client.post(URL, json=data, headers=a)
    assert first.status_code == 201
    assert first.json() == dict(data, order_id="QB-1001", ticket_id="T-0001", status="OPEN",
                                created_at=first.json()["created_at"])
    duplicate = client.post(URL, json=dict(data, summary="MISSING   MILK"), headers=a)
    assert duplicate.status_code == 200 and duplicate.json() == first.json()
    for r in (first, duplicate, client.get(URL, headers=a), client.get(URL + "/T-0001", headers=a)):
        assert r.headers["cache-control"] == "no-store"
    denied = client.post(URL, json=data, headers=b)
    assert denied.status_code == 404
    assert denied.json() == client.post(URL, json=dict(data, order_id="QB-9999"), headers=b).json()
    assert client.post(URL, json={"summary": "Missing QB-1001"}, headers=b).status_code == 404
    assert len(store.list_tickets()) == 1


def test_A8_validation(api: tuple) -> None:
    client, store, _, a, _ = api
    for payload in [{}, *({"summary": v} for v in ("", "   ", "X" * 201, 1, None)),
                    *({"summary": "private", k: "bad"} for k in
                      ("category", "order_id", "customer_id", "owner", "status", "priority", "notes", "assignee")),
                    {"summary": "QB-1001", "order_id": "QB-1002"}]:
        r = client.post(URL, headers=a, json=payload)
        assert r.status_code == 422 and "private" not in r.text
    for suffix in ("/bad", "?limit=0", "?limit=101", "?offset=-1", "?offset=abc"):
        assert client.get(URL + suffix, headers=a).status_code == 422
    assert not store.list_tickets()
    for method in ("PUT", "PATCH", "DELETE"):
        assert client.request(method, URL + "/T-0001", headers=a).status_code == 405


def test_A7_visibility(api: tuple) -> None:
    client, store, _, a, b = api
    store.create_ticket("private", "other", "high")
    assert client.get(URL, headers=a).json() == {"tickets": [], "limit": 20, "offset": 0}
    for i, auth in enumerate([a, b, a, b, a]):
        assert client.post(URL, headers=auth, json={"summary": str(i)}).status_code == 201
    page = client.get(URL + "?limit=2&offset=1", headers=a).json()
    assert page["limit"] == 2 and page["offset"] == 1
    assert [r["summary"] for r in page["tickets"]] == ["2", "0"]
    assert client.get(URL + "?offset=9999999999999999999999999", headers=a).json()["tickets"] == []
    hidden = [client.get(URL + "/T-" + suffix, headers=a) for suffix in ("0001", "0003", "9999")]
    assert all(r.status_code == 404 and r.json() == hidden[0].json() for r in hidden)


def test_T7_concurrent_rest(api: tuple) -> None:
    client, store, _, a, _ = api
    with ThreadPoolExecutor(5) as pool:
        responses = list(pool.map(lambda _: client.post(URL, headers=a, json={"summary": "Same"}), range(5)))
    assert sorted(r.status_code for r in responses) == [200] * 4 + [201]
    assert len(store.list_tickets()) == 1


def test_A8_limit(api: tuple) -> None:
    client, _, clock, a, b = api
    for i in range(5):
        assert client.post(URL, headers=a, json={"summary": str(i)}).status_code == 201
    other = bearer(client.app.state.sessions.issue("A"))
    assert client.post(URL, headers=other, json={"summary": "more"}).status_code == 429
    assert client.post(URL, headers=b, json={"summary": "more"}).status_code == 201
    clock.advance(60)
    assert client.post(URL, headers=a, json={"summary": "more"}).status_code == 201


def test_A8_chat_and_lifecycle(api: tuple) -> None:
    client, store, _, a, b = api
    def chat(msg: str, headers: dict = a) -> str:
        return client.post("/api/chat", json={"message": msg}, headers=headers).json()["answer"]

    assert "T-0001" in chat("Create ticket: Example")
    assert client.get(URL, headers=a).json()["tickets"][0]["ticket_id"] == "T-0001"
    assert client.post(URL, headers=a, json={"summary": "example"}).status_code == 200
    key = client.post(URL, headers=a, json={"summary": "New"}).json()["ticket_id"]
    assert key in chat("Create ticket: New")
    assert key not in chat("Show ticket " + key, b)
    staff = TicketService(store, client.app.state.sessions)
    assert staff.staff_update(key, 0, actor="reviewer", status="IN_PROGRESS")
    assert client.get(URL + "/" + key, headers=a).json()["status"] == "IN_PROGRESS"
    assert "IN_PROGRESS" in chat("Show ticket " + key)
    assert len(store.list_tickets()) == 2


def test_A8_failure(api: tuple) -> None:
    client, store, _, a, _ = api
    with patch.object(store, "_database", side_effect=RuntimeError("private marker")):
        for r in (client.post(URL, json={"summary": "private"}, headers=a),
                  client.get(URL, headers=a), client.get(URL + "/T-0001", headers=a)):
            assert r.status_code == 500 and "private" not in r.text and "T-" not in r.text
            assert r.headers["cache-control"] == "no-store"
    assert not store.list_tickets()


def test_A8_swagger(api: tuple) -> None:
    client = api[0]
    paths = client.get("/openapi.json").json()["paths"]
    for path, method in [(URL, "post"), (URL, "get"), (URL + "/{ticket_id}", "get")]:
        op = paths[path][method]
        assert {"HTTPBearer": []} in op["security"]
        assert {"200", "401", "422", "500"} <= op["responses"].keys()
    assert {"201", "404", "429"} <= paths[URL]["post"]["responses"].keys()
    assert {p["name"] for p in paths[URL]["get"]["parameters"]} == {"limit", "offset"}


def test_A8_shared_window(tmp_path: Path) -> None:
    store = Store._open_sqlite(tmp_path / "test.db")
    clock = Clock()
    app = create_app(ticket_store=store, clock=clock, ticket_requests=1, ticket_window=4)
    a = bearer(app.state.sessions.issue("A"))
    with TestClient(app) as client:
        assert client.post("/api/chat", headers=a, json={"message": "Create ticket: milk"}).status_code == 200
        assert client.post(URL, headers=a, json={"summary": "fruit"}).status_code == 429
        clock.advance(4)
        assert client.post(URL, headers=a, json={"summary": "fruit"}).status_code == 201
        assert client.post("/api/chat", headers=a, json={"message": "Create ticket: new"}).status_code == 429
        assert len(store.list_tickets()) == 2


def test_A8_no_storage() -> None:
    app = create_app()
    with TestClient(app) as client:
        assert client.get(URL).status_code == 401
        a = bearer(app.state.sessions.issue("A"))
        assert client.get(URL, headers=a).status_code == 500
        assert client.post(URL, headers=a, json={"summary": "missing"}).status_code == 500
