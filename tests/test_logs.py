import json
from datetime import datetime
from pathlib import Path

import pytest

from copilot import cli, logs
from tests.test_agent import call, refund, setup_bot, turn


def events(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf8").splitlines()]


def test_L1a_jsonl(tmp_path: Path) -> None:
    p = tmp_path/"a/log"
    assert [logs.log_event(p, e) for e in ("message_in","message_out")] == events(p)


def test_L2a_thread(tmp_path: Path) -> None:
    p = tmp_path/"log"
    turn(setup_bot(p, call(), "Hi")[0])
    assert [e["event"] for e in events(p)] == ["message_in","tool_call","message_out"]
    for e in events(p):
        assert datetime.fromisoformat(e["time"]) and e["level"] == "INFO" and e["thread_id"] == "A"


def test_L3a_events(tmp_path: Path) -> None:
    p = tmp_path/"log"
    bot, _, store = setup_bot(p, call(), "Sorry")
    store.get_order = lambda _: 1/0
    turn(bot)
    assert any(e["level"] == "ERROR" for e in events(p))
    assert logs.summarize_logs(p)["tool_errors"] == 1


def test_L4a_privacy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GOOGLE_API_KEY", "dummy-test-secret")
    row = logs.log_event(tmp_path/"log","message_in",text="a"*600,
                         args={"x":["03001234567 dummy-test-secret"]})
    assert len(row["text"]) == 500 and "[PHONE]" in str(row)
    assert "dummy-test-secret" not in str(row)


def test_L5a_details(tmp_path: Path) -> None:
    p = tmp_path/"log"
    turn(setup_bot(p, call(), "Hi")[0])
    e = events(p)[1]
    assert e["tool"] == "get_order" and e["args"]["order_id"] == "QB-1001"
    assert e["ok"] and e["ms"] >= 0


def test_L6a_decision(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    p = tmp_path/"log"
    bot, _, store = setup_bot(p, refund(), "Sorry")
    answers = iter(["reject","review needed"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    cli.run_turn(bot,"refund","A",p)
    assert not store.list_refunds()
    assert any(e.get("decision") == "reject" and e["reason"] == "review needed" for e in events(p))


def test_L7a_summary(tmp_path: Path) -> None:
    p = tmp_path/"log"
    assert not any(logs.summarize_logs(p).values())
    for name in ("message_in","message_out","prompt_leak_blocked","guardrail_blocked"):
        logs.log_event(p, name)
    logs.log_event(p,"approval",tool="issue_refund",decision="auto")
    logs.log_event(p,"error","ERROR")
    assert logs.summarize_logs(p) == dict(messages_in=1,messages_out=1,tool_calls=0,
        tool_errors=0,blocked=2,refunds_approved=1,refunds_rejected=0,errors=1)


def test_L8a_tail(tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
    p = tmp_path/"log"
    logs.log_event(p,"message_in")
    logs.log_event(p,"message_out")
    cli.show_logs(p,1)
    out = capsys.readouterr().out
    assert "message_out" in out and "message_in" not in out
