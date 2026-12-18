"""Masked JSON Lines events and summary counters."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from copilot.safety import mask_pii


def sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        return {sanitize(k): sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [sanitize(v) for v in value]
    if isinstance(value, str):
        for name in ("GROQ_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY", "LANGSMITH_API_KEY"):
            secret = os.getenv(name)
            if secret:
                value = value.replace(secret, "[REDACTED]")
        return mask_pii(value)
    return value


def log_event(path: str | Path, event: str, level: str = "INFO", **fields: Any) -> dict:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    row = sanitize(dict(time=datetime.now(timezone.utc).isoformat(), event=event,
                        level=level, **fields))
    if "text" in row:
        row["text"] = row["text"][:200 if event == "guardrail_blocked" else 500]
    with target.open("a", encoding="utf8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def summarize_logs(path: str | Path) -> dict[str, int]:
    counts = dict(messages_in=0, messages_out=0, tool_calls=0, tool_errors=0,
                  blocked=0, refunds_approved=0, refunds_rejected=0, errors=0)
    if not Path(path).exists():
        return counts
    with Path(path).open(encoding="utf8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            event = row["event"]
            counts["messages_in"] += event == "message_in"
            counts["messages_out"] += event == "message_out"
            counts["blocked"] += event in ("guardrail_blocked", "prompt_leak_blocked")
            counts["errors"] += row["level"] == "ERROR"
            if event == "tool_call":
                counts["tool_calls"] += 1
                counts["tool_errors"] += row.get("ok") is False
            if event == "approval" and row.get("tool") == "issue_refund":
                counts["refunds_approved"] += row["decision"] in ("approve", "auto")
                counts["refunds_rejected"] += row["decision"] == "reject"
    return counts
