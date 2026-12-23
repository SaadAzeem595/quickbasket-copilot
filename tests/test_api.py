from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient


@pytest.fixture
def app(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> FastAPI:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "PINECONE_API_KEY"):
        monkeypatch.delenv(key, raising=False)

    from copilot.api import create_app

    return create_app()


def test_A8_factory_without_credentials(app: FastAPI) -> None:
    assert isinstance(app, FastAPI)


def test_A8_docs(app: FastAPI) -> None:
    with TestClient(app) as client:
        response = client.get("/docs")
    assert response.status_code == 200
    assert "SwaggerUIBundle" in response.text


def test_A8_health_without_credentials(app: FastAPI) -> None:
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_A8_health_openapi(app: FastAPI) -> None:
    assert "get" in app.openapi()["paths"]["/api/health"]
