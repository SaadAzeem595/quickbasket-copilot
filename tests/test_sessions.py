from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from hashlib import sha256
import secrets
from unittest.mock import patch

import pytest
from argon2 import PasswordHasher
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from copilot.api import create_app, current_customer
from copilot.auth import CustomerAccount
from copilot.sessions import Limits, Sessions


class Clock:
    def __init__(self) -> None:
        self.now = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: int) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def app(clock: Clock) -> FastAPI:
    accounts = [CustomerAccount(customer_id=name, password_hash=PasswordHasher().hash("fixture-" + name))
                for name in ("Test-A", "Test-B")]
    return create_app(accounts=accounts, clock=clock, lifetime=60)


def credentials(name: str = "Test-A") -> dict[str, str]:
    return {"customer_id": name, "password": "fixture-" + name}


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": "Bearer " + token}


def test_A3_storage(clock: Clock) -> None:
    sessions = Sessions(3600, clock)
    with patch("copilot.sessions.secrets.token_urlsafe", wraps=secrets.token_urlsafe) as generate:
        token = sessions.issue("A")
        generate.assert_called_once_with(32)
    assert list(sessions._entries) == [sha256(token.encode()).digest()]
    assert token not in repr(sessions._entries)
    clock.advance(3599)
    assert sessions.resolve(token) == "A"
    clock.advance(1)
    assert sessions.resolve(token) is None
    assert not sessions._entries


def test_A3_concurrency(clock: Clock) -> None:
    sessions = Sessions(60, clock)
    with ThreadPoolExecutor(max_workers=8) as pool:
        tokens = list(pool.map(sessions.issue, ["A"] * 32))
        assert len(set(tokens)) == 32
        assert sum(pool.map(sessions.revoke, [tokens[0]] * 16)) == 1
        assert sessions.resolve(tokens[0]) is None
        assert all(pool.map(sessions.resolve, tokens[1:]))


def test_A1_login(app: FastAPI, caplog: pytest.LogCaptureFixture) -> None:
    with TestClient(app) as client:
        response = client.post("/api/login", json=credentials())
        assert response.status_code == 200
        assert response.headers["cache-control"] == "no-store"
        token = response.json()["access_token"]
        assert response.json() == {"access_token": token, "token_type": "bearer", "expires_in": 60}
        assert token not in caplog.text
        assert "fixture-" not in response.text + caplog.text
        assert "$argon2" not in response.text + caplog.text


def test_A1_failure(app: FastAPI) -> None:
    with TestClient(app) as client:
        bad, unknown = [client.post("/api/login", json={"customer_id": name, "password": "marker"})
                        for name in ("Test-A", "Missing")]
        assert bad.status_code == unknown.status_code == 401
        assert bad.headers == unknown.headers
        assert bad.json() == unknown.json() == {"detail": "Invalid credentials"}
        for data in ({}, {"password": "marker"}, {**credentials(), "password": 1},
                     {**credentials(), "extra": "marker"}):
            response = client.post("/api/login", json=data)
            assert response.status_code == 422 and response.json() == {"detail": "Invalid request"}
        assert client.post("/api/login", content=b"{", headers={"Content-Type": "application/json"}).status_code == 422
        assert not app.state.sessions._entries


def test_A3_identity_logout(app: FastAPI, clock: Clock) -> None:
    @app.get("/test-only")
    def identity(customer: str = Depends(current_customer)) -> str:
        return customer

    with TestClient(app) as client, TestClient(create_app()) as other:
        a, b, another = [client.post("/api/login", json=credentials(name)).json()["access_token"]
                         for name in ("Test-A", "Test-B", "Test-A")]
        assert a != another
        assert client.get("/test-only?customer_id=Test-B", headers=bearer(a)).json() == "Test-A"
        assert client.get("/test-only", headers=bearer(b)).json() == "Test-B"
        assert other.post("/api/logout", headers=bearer(a)).status_code == 401
        for headers in ({}, bearer("bad"), bearer("x" * 43), {"Authorization": "Basic abc"}):
            denied = client.post("/api/logout", headers=headers)
            assert denied.status_code == 401 and denied.headers["www-authenticate"] == "Bearer"
        response = client.post("/api/logout", headers=bearer(a))
        assert response.status_code == 204 and not response.content
        assert client.post("/api/logout", headers=bearer(a)).status_code == 401
        assert client.get("/test-only", headers=bearer(a)).status_code == 401
        assert client.post("/api/logout", headers=bearer(another)).status_code == 204
        clock.advance(60)
        assert client.post("/api/logout", headers=bearer(b)).status_code == 401


def test_G16_lockout(app: FastAPI, clock: Clock) -> None:
    with TestClient(app) as client:
        wrong = {**credentials(), "password": "wrong"}
        for _ in range(4):
            assert client.post("/api/login", json=wrong).status_code == 401
        assert client.post("/api/login", json=credentials()).status_code == 200
        for _ in range(5):
            assert client.post("/api/login", json=wrong).status_code == 401
        clock.advance(599)
        assert client.post("/api/login", json=credentials()).status_code == 429
        assert client.post("/api/login", json=credentials("Test-B")).status_code == 200
        clock.advance(1)
        assert client.post("/api/login", json=credentials()).status_code == 200


def test_G16_unknown_capacity(clock: Clock) -> None:
    limits = Limits(failures=1, window=10, lockout=3, capacity=1)
    with TestClient(create_app(clock=clock, limits=limits)) as client:
        assert client.post("/api/login", json=credentials()).status_code == 401
        assert client.post("/api/login", json=credentials()).status_code == 429
        assert client.post("/api/login", json=credentials("Other")).status_code == 429
        clock.advance(3)
        assert client.post("/api/login", json=credentials("Other")).status_code == 401


def test_G16_peer(clock: Clock) -> None:
    with TestClient(create_app(clock=clock, limits=Limits(client=2, window=5))) as client:
        for name in ("A", "B"):
            assert client.post("/api/login", json=credentials(name)).status_code == 401
        response = client.post("/api/login", json=credentials("C"), headers={"X-Forwarded-For": "192.0.2.1"})
        assert response.status_code == 429
        clock.advance(5)
        assert client.post("/api/login", json=credentials("C")).status_code == 401


def test_A8_schema_and_empty_source() -> None:
    with TestClient(create_app()) as client:
        assert client.post("/api/login", json=credentials()).status_code == 401
        schema = client.get("/openapi.json").json()
        assert set(schema["paths"]) == {"/api/health", "/api/login", "/api/logout", "/api/chat",
                                       "/api/tickets", "/api/tickets/{ticket_id}"}
        assert schema["paths"]["/api/logout"]["post"]["security"] == [{"HTTPBearer": []}]
        assert schema["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"


def test_A1_default_lifetime() -> None:
    account = CustomerAccount(customer_id="Test-A", password_hash=PasswordHasher().hash("fixture-Test-A"))
    with TestClient(create_app(accounts=[account])) as client:
        response = client.post("/api/login", json=credentials())
        assert response.json()["expires_in"] == 3600


def test_G16_rolling_window(clock: Clock) -> None:
    with TestClient(create_app(clock=clock, limits=Limits(failures=2, window=10))) as client:
        assert client.post("/api/login", json=credentials()).status_code == 401
        clock.advance(10)
        assert client.post("/api/login", json=credentials()).status_code == 401
        assert client.post("/api/login", json=credentials()).status_code == 401
        assert client.post("/api/login", json=credentials()).status_code == 429


def test_G16_concurrent_attempts(clock: Clock) -> None:
    with TestClient(create_app(clock=clock, limits=Limits(failures=2))) as client:
        def attempt(_: int) -> int:
            return client.post("/api/login", json=credentials()).status_code

        with ThreadPoolExecutor(max_workers=6) as pool:
            assert sorted(pool.map(attempt, range(6))) == [401, 401, 429, 429, 429, 429]
