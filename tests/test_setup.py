"""Setup tests for QuickBasket Support Copilot (S7)."""

import json
from pathlib import Path
from unittest.mock import Mock

import pytest


def test_S7a_data_files_load() -> None:
    """Data files exist and contain 25 orders, 20 products, and policies."""
    data_dir = Path(__file__).resolve().parents[1] / "data"
    orders = json.loads((data_dir / "orders.json").read_text(encoding="utf-8"))
    products = json.loads((data_dir / "products.json").read_text(encoding="utf-8"))
    policies = (data_dir / "policies.md").read_text(encoding="utf-8")

    assert len(orders) == 25
    assert len(products) == 20
    assert len(policies.strip()) > 0


def test_S7b_fake_model_works_in_create_agent_with_tool() -> None:
    """FakeChatModel works inside LangChain 1.x create_agent and executes a tool."""
    from langchain.agents import create_agent
    from langchain_core.messages import ToolMessage
    from langchain_core.tools import tool

    from tests.fakes import FakeChatModel

    calls: list[str] = []

    @tool
    def ping_order(order_id: str) -> str:
        """Look up a test order."""
        calls.append(order_id)
        return f"Order {order_id} is delivered."

    fake = FakeChatModel(
        responses=[
            {"tool_call": {"name": "ping_order", "args": {"order_id": "QB-1001"}}},
            "Your order QB-1001 is delivered.",
        ]
    )
    agent = create_agent(model=fake, tools=[ping_order])
    result = agent.invoke({"messages": [{"role": "user", "content": "Where is QB-1001?"}]})

    assert calls == ["QB-1001"]
    assert fake.call_count == len(fake.received_messages) == 2
    assert fake.received_messages[0][-1].content == "Where is QB-1001?"
    tool_result = fake.received_messages[1][-1]
    assert isinstance(tool_result, ToolMessage)
    assert tool_result.content == "Order QB-1001 is delivered."
    assert result["messages"][-1].content == "Your order QB-1001 is delivered."


def test_S7c_settings_read_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Exercise environment settings without loading a local file or creating Gemini."""
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("GOOGLE_API_KEY", "offline-test-only")
    monkeypatch.setenv("MODEL", "google_genai:offline-test")
    monkeypatch.setenv("REQUESTS_PER_MINUTE", "12")
    monkeypatch.setenv("STORE_TODAY", "2026-12-22")
    from copilot import config

    factory = Mock()
    monkeypatch.setattr(config, "init_chat_model", factory)
    assert config.store_today() == "2026-12-22"
    assert config.get_model() is factory.return_value
    factory.assert_called_once()
    args, options = factory.call_args
    assert (args[0] if args else options["model"]) == "google_genai:offline-test"
    assert options["rate_limiter"].requests_per_second == pytest.approx(12 / 60)

    monkeypatch.setenv("MODEL", "")
    with pytest.raises(ValueError, match="MODEL is missing"):
        config.get_model()
    monkeypatch.setenv("MODEL", "google_genai:offline-test")
    monkeypatch.setenv("GOOGLE_API_KEY", "")
    with pytest.raises(ValueError, match="GOOGLE_API_KEY is missing"):
        config.get_model()
    factory.assert_called_once()


def test_S8a_offline_workflow() -> None:
    from yaml import BaseLoader, load

    job_file = Path(".github/workflows/tests.yml").read_text(encoding="utf8")
    workflow = load(job_file, Loader=BaseLoader)
    assert set(workflow["on"]) == {"push", "pull_request"}
    steps = workflow["jobs"]["tests"]["steps"]
    commands = [s["run"] for s in steps if "run" in s]
    assert commands == ["uv sync --locked", "uv run --no-sync pytest tests"]
    assert "secrets." not in job_file and "GOOGLE_API_KEY" not in job_file
