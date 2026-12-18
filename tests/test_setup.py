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
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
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


def test_S4_groq_priority(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from copilot import config
    from tests.test_agent import call, turn
    from tests.fakes import FakeChatModel
    from copilot.agent import build_agent
    from copilot.store import Store

    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("GROQ_API_KEY", "offline-primary")
    monkeypatch.setenv("GOOGLE_API_KEY", "offline-backup")
    monkeypatch.setenv("MODEL", "google_genai:backup")
    monkeypatch.delenv("GROQ_MODEL", raising=False)

    class SlowModel(FakeChatModel):
        def _generate(self, *args: object, **kwargs: object) -> object:
            if self.call_count:
                raise TimeoutError("offline timeout")
            return super()._generate(*args, **kwargs)

    primary = SlowModel(responses=[call()])
    backup = FakeChatModel(responses=["Delivered"])
    factory = Mock(side_effect=[primary, backup])
    monkeypatch.setattr(config, "init_chat_model", factory)
    model = config.get_model()
    assert [c.args[0] for c in factory.call_args_list] == [
        "groq:openai/gpt-oss-20b", "google_genai:backup"]
    bot = build_agent(model, Store(), log_path=tmp_path / "log")
    assert turn(bot, "jailbreak")["messages"][-1].text.startswith("Sorry")
    assert not primary.call_count and not backup.call_count
    result = turn(bot, "Check my order")
    assert result["messages"][-1].text == "Delivered"
    assert backup.received_messages[0][-1].name == "get_order"
    assert len([m for m in result["messages"] if m.type == "tool"]) == 1
    monkeypatch.delenv("GOOGLE_API_KEY")
    monkeypatch.setattr(config, "init_chat_model", Mock(return_value=primary))
    assert config.get_model() is primary
