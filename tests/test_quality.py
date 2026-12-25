from pathlib import Path
from unittest.mock import Mock

from fastapi.testclient import TestClient

from copilot.api import create_app
from copilot.customer_agent import CustomerReply
from copilot.help_search import _public
from copilot.store import Store
from tests.test_sessions import Clock, bearer


def test_G15_shared_window() -> None:
    clock = Clock()
    agent = Mock(return_value=CustomerReply("OK"))
    app = create_app(clock=clock, chat_agent=agent)
    with TestClient(app) as client:
        def send(name: str) -> int:
            return client.post("/api/chat", headers=bearer(app.state.sessions.issue(name)),
                               json={"message": "Hello"}).status_code
        for _ in range(2):
            for _ in range(10):
                assert send("A") == 200
            clock.advance(60)
        assert send("A") == 429 and agent.call_count == 20
        assert send("B") == 200
        clock.advance(480)
        assert send("A") == 200


def test_G18_redaction_and_literal_storage(tmp_path: Path) -> None:
    store = Store._open_sqlite(tmp_path / "quality.db")
    app = create_app(ticket_store=store)
    with TestClient(app) as client:
        token = app.state.sessions.issue("A")
        text = "O'Brien; SELECT 1. Bearer " + token
        r = client.post("/api/tickets", headers=bearer(token), json={"summary": text})
        assert r.status_code == 201 and "O'Brien; SELECT 1" in r.text
        assert token not in r.text and token not in store.list_tickets()[0]["summary"]
        assert client.get("/api/tickets", headers=bearer(token)).status_code == 200
        preflight = client.options("/api/chat", headers={"Origin": "https://invalid.example",
                                                       "Access-Control-Request-Method": "POST"})
        assert "access-control-allow-origin" not in preflight.headers


def test_G13_document_receipts() -> None:
    assert _public("Contact support to check your refund status.", 800)
    for claim in ("Your refund was approved.", "A human has been notified.",
                  "We issued your refund.", "Your ticket was created."):
        assert not _public(claim, 800)



def test_E_metrics_distinguish_wrong_page_and_abstention() -> None:
    from evals.runner import metrics
    rows = [
        dict(kind="supported", expected=["x"], hits=[["y", .9], ["x", .6]]),
        dict(kind="unsupported", expected=[], hits=[["x", .2]]),
        dict(kind="partial", expected=["y"], hits=[["y", .8]]),
    ]
    assert metrics(rows, .5)["mrr"] == .5
    assert metrics(rows, .5)["precision_at_3"] == .3333
    assert metrics(rows, .7)["hit_at_3"] == 0
    assert metrics(rows, .7)["unsupported_rejected"] == 1
    assert metrics(rows, .7)["partial_accepted"] == 1


def test_G13_provider_failures_and_session_redaction() -> None:
    from copilot.customer_agent import customer_reply
    from copilot.sessions import Sessions, utc_now

    sessions = Sessions(60, utc_now)
    token = sessions.issue("A")
    for failure in [TimeoutError("private marker"), RuntimeError("429 private marker")]:
        factory = Mock(side_effect=failure)
        retrieve = Mock(side_effect=ConnectionError("private marker"))
        reply = customer_reply(sessions, token, "Find bananas Bearer " + token,
                               model_for=factory, help_search=retrieve)
        assert "support" in reply.answer and "private" not in reply.answer
        assert not reply.citations and token not in reply.answer
        for target in (factory, retrieve):
            target.assert_called_once()
            assert token not in target.call_args.args[0]


def test_G18_malformed_body_and_unsupported_fields() -> None:
    agent = Mock()
    app = create_app(chat_agent=agent)
    with TestClient(app) as client:
        headers = dict(bearer(app.state.sessions.issue("A")), **{"Content-Type": "application/json"})
        for payload in ('{"message":', '{"message":"hello","amount":1}', '{"message":null}'):
            r = client.post("/api/chat", headers=headers, content=payload)
            assert r.status_code == 422 and r.json() == {"detail": "Invalid request"}
        agent.assert_not_called()
