"""Sequential in-process development timings, never load-test providers."""
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from copilot.demo import demo_app
from evals.runner import latency, save
from tests.test_sessions import bearer


def run() -> None:
    timings = {}
    with TemporaryDirectory() as tmp:
        app = demo_app(Path(tmp)/"bench.db", {k: token_urlsafe() for k in ("demo-a", "demo-b")})
        with TestClient(app) as client:
            for i in range(31):
                headers = bearer(app.state.sessions.issue(f"Synthetic{i}"))
                for label, route, body, code in [
                    ("health", "health", None, 200),
                    ("create", "tickets", {"summary": "Synthetic support request"}, 201),
                    ("list", "tickets", None, 200),
                    ("product_chat", "chat", {"message": "Find bananas"}, 200),
                    ("help_chat", "chat", {"message": "What is the pickup policy?"}, 200)
                ]:
                    start = perf_counter()
                    response = client.request("POST" if body else "GET", "/api/"+route,
                                              headers=headers, json=body)
                    elapsed = (perf_counter()-start)*1000
                    assert response.status_code == code
                    if label == "product_chat":
                        assert "Bananas" in response.json()["answer"]
                    if label == "help_chat":
                        assert response.json()["citations"]
                    if i:
                        timings.setdefault(label, []).append(elapsed)
    result = {k: latency(v) for k, v in timings.items()}
    save("performance", result)
    print(result)


if __name__ == "__main__":
    run()
