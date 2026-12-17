"""Setup tests for QuickBasket Support Copilot (S7)."""

import json
from pathlib import Path
from langchain.agents import create_agent
from langchain_core.tools import tool
import pytest

from copilot.config import get_model, store_today
from tests.fakes import FakeChatModel


def test_S7a_data_files_load() -> None:
    """Data files exist and contain 25 orders, 20 products, and policies."""
    data_dir = Path("data")
    orders = json.loads((data_dir / "orders.json").read_text(encoding="utf-8"))
    products = json.loads((data_dir / "products.json").read_text(encoding="utf-8"))
    policies = (data_dir / "policies.md").read_text(encoding="utf-8")

    assert len(orders) == 25
    assert len(products) == 20
    assert len(policies.strip()) > 0


def test_S7b_fake_model_works_in_create_agent_with_tool() -> None:
    """FakeChatModel works inside LangChain 1.x create_agent and executes a tool."""

    @tool
    def ping_order(order_id: str) -> str:
        """Look up a test order."""
        return f"Order {order_id} is delivered."

    fake = FakeChatModel(
        responses=[
            {"tool_call": {"name": "ping_order", "args": {"order_id": "QB-1001"}}},
            "Your order QB-1001 is delivered.",
        ]
    )
    agent = create_agent(model=fake, tools=[ping_order])
    result = agent.invoke({"messages": [{"role": "user", "content": "Where is QB-1001?"}]})

    assert fake.call_count == 2
    final_msg = result["messages"][-1]
    assert "QB-1001" in final_msg.content
    assert any("Order QB-1001 is delivered." in str(m.content) for m in result["messages"])


def test_S7c_settings_read_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings are read from environment variables and missing key raises clear error."""
    monkeypatch.setenv("STORE_TODAY", "2026-12-22")
    assert store_today() == "2026-12-22"

    monkeypatch.setenv("GOOGLE_API_KEY", "")
    with pytest.raises(ValueError, match="GOOGLE_API_KEY is missing"):
        get_model()


def test_S8a_offline_workflow() -> None:
    from yaml import BaseLoader, load

    job_file = Path(".github/workflows/tests.yml").read_text(encoding="utf8")
    workflow = load(job_file, Loader=BaseLoader)
    assert set(workflow["on"]) == {"push", "pull_request"}
    steps = workflow["jobs"]["tests"]["steps"]
    commands = [s["run"] for s in steps if "run" in s]
    assert commands == ["uv sync --locked", "uv run --no-sync pytest tests"]
    assert "secrets." not in job_file and "GOOGLE_API_KEY" not in job_file
