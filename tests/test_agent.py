import json
from pathlib import Path
from typing import Any

import pytest

from copilot import agent, cli
from copilot.store import Store
from tests.fakes import FakeChatModel


def call(name: str = "get_order", **args: str) -> dict:
    return {"tool_call": {"name": name, "args": args or {"order_id": "QB-1001"}}}


def config(thread: str = "A") -> dict:
    return {"configurable": {"thread_id": thread}}


def turn(bot: Any, text: str = "Hello", thread: str = "A") -> dict:
    return bot.invoke({"messages": [("user", text)]}, config(thread))


def setup_bot(path: Path, *replies: Any) -> tuple:
    fake = FakeChatModel(responses=list(replies))
    store = Store(today="2026-12-21")
    return agent.build_agent(fake, store, log_path=path), fake, store


def refund() -> dict:
    return call("issue_refund", order_id="QB-1001", sku="F-102", reason="damaged")


def test_R24a_tools(tmp_path: Path) -> None:
    assert agent.TOOL_NAMES == ["get_order","find_products","check_refund","issue_refund","create_ticket"]
    bot, _, store = setup_bot(tmp_path/"log", call(), call("find_products", query="milk"),
        call("check_refund", **refund()["tool_call"]["args"]),
        call("create_ticket", summary="Help", category="other", priority="high"), refund())
    result = turn(bot)
    data = [json.loads(m.content) for m in result["messages"] if m.type == "tool"]
    assert data[0]["total"] == 3020 and data[1][0]["sku"] == "F-102"
    assert data[2]["amount"] == 520 and data[3]["ticket_id"] == "T-0001"
    assert result["__interrupt__"] and not store.list_refunds()


def test_R25a_prompt(tmp_path: Path) -> None:
    bot, fake, _ = setup_bot(tmp_path/"log", "Hi")
    turn(bot)
    prompt = fake.received_messages[0][0].content
    assert Path("data/policies.md").read_text(encoding="utf8").strip() in prompt
    assert "2026-12-21" in prompt


def test_R26a_memory(tmp_path: Path) -> None:
    bot, fake, _ = setup_bot(tmp_path/"log", "Hi", "Hi", "Hi")
    turn(bot, "first order")
    turn(bot)
    turn(bot, thread="B")
    assert "first order" in str(fake.received_messages[1])
    assert "first order" not in str(fake.received_messages[2])


def test_R27a_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture) -> None:
    fake = FakeChatModel(responses=[call(), "Delivered", "Hello"])
    monkeypatch.setattr(cli, "get_model", lambda: fake)
    answers = iter(["order", "new", "hello", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    cli.run_chat(tmp_path/"log")
    output = capsys.readouterr().out
    assert output.index("get_order") < output.index("Delivered")
    assert len(fake.received_messages[-1]) == 2


def test_R28a_failure(tmp_path: Path) -> None:
    bot, fake, store = setup_bot(tmp_path/"log", call(), "Sorry, can I offer a ticket?", "Hi")
    store.get_order = lambda _: 1/0
    assert "ticket" in turn(bot)["messages"][-1].content
    assert "ticket" in fake.received_messages[-1][-1].content
    assert turn(bot)["messages"][-1].content == "Hi"


def test_R29a_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    invoked = []
    monkeypatch.setattr(cli, "get_model", lambda: invoked.append(True) or FakeChatModel())
    monkeypatch.setattr("builtins.input", lambda _: "exit")
    cli.run_chat(tmp_path/"log")
    assert invoked == [True]
