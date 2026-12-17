"""Support agent with per-conversation memory and audited store access."""

import json
from pathlib import Path
from time import perf_counter
from typing import Any, Callable

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, HumanInTheLoopMiddleware
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.config import get_config

from copilot.logs import log_event
from copilot.store import Store

TOOL_NAMES = ["get_order", "find_products", "check_refund", "issue_refund", "create_ticket"]


def tools_for(store: Store) -> list:
    @tool
    def get_order(order_id: str) -> str:
        """Look up status, delivery and items using the customer's QB order_id."""
        order = store.get_order(order_id)
        return json.dumps(order, ensure_ascii=False) if order else "not found"

    @tool
    def find_products(query: str) -> str:
        """Check stock and prices with query containing a product name or SKU fragment."""
        return json.dumps(store.find_products(query), ensure_ascii=False)

    @tool
    def check_refund(order_id: str, sku: str, reason: str) -> str:
        """Check eligibility before promising money. Give QB order_id, item sku and reason
        (damaged, missing, expired, wrong_item, changed_mind or not_working).
        """
        return json.dumps(store.check_refund(order_id, sku, reason))

    @tool
    def issue_refund(order_id: str, sku: str, reason: str) -> str:
        """Request staff approval to refund an eligible item after check_refund.
        Pass the checked QB order_id, item sku and the same customer reason.
        """
        return json.dumps(store.issue_refund(order_id, sku, reason))

    @tool
    def create_ticket(summary: str, category: str, priority: str, order_id: str | None = None) -> str:
        """Escalate unresolved issues with a 1–200 character summary, optional QB order_id,
        category (order_status, refund, delivery_problem, product_question, complaint, other)
        and priority (low, normal, high, urgent).
        """
        return json.dumps(store.create_ticket(summary, category, priority, order_id))

    return [get_order, find_products, check_refund, issue_refund, create_ticket]


def thread_id() -> str:
    return get_config()["configurable"]["thread_id"]


class Audit(AgentMiddleware):
    def __init__(self, path: str | Path) -> None:
        self.path = path

    def record(self, event: str, level: str = "INFO", **fields: Any) -> None:
        log_event(self.path, event, level, thread_id=thread_id(), **fields)

    def before_agent(self, state: dict, runtime: Any) -> None:
        text = state["messages"][-1].text
        self.record("message_in", text=text, chars=len(text))

    def after_agent(self, state: dict, runtime: Any) -> None:
        self.record("message_out", text=state["messages"][-1].text)

    def wrap_tool_call(self, request: Any, handler: Callable) -> Any:
        call = request.tool_call
        start = perf_counter()
        try:
            response = handler(request)
        except Exception as exc:
            self.record("error", "ERROR", where=call["name"], error=type(exc).__name__)
            response = ToolMessage(content="Sorry, the lookup failed. Offer a support ticket.",
                                   tool_call_id=call["id"], name=call["name"], status="error")
        self.record("tool_call", tool=call["name"], args=call["args"],
                    ok=getattr(response, "status", None) != "error",
                    ms=round((perf_counter() - start) * 1000))
        return response


def build_agent(model: Any, store: Store, checkpointer: Any = None,
                log_path: str | Path = "logs/copilot.jsonl") -> Any:
    policies = (store.data_dir / "policies.md").read_text(encoding="utf8")
    prompt = f"""You support QuickBasket in Karachi. Today is {store.today}.
Use tools for every order or product fact. Never invent facts. Always use check_refund
before promising a refund. Explain a staff rejection politely. Reply in the customer's
language (English, Urdu or Roman Urdu). Discuss only QuickBasket. If a tool fails,
apologise and offer a ticket. Create a ticket for unresolved problems.
{policies}"""
    approval = HumanInTheLoopMiddleware(interrupt_on={
        "issue_refund": {"allowed_decisions": ["approve", "reject"]}
    })
    return create_agent(model, tools_for(store), system_prompt=prompt,
                        middleware=[Audit(log_path), approval],
                        checkpointer=InMemorySaver() if checkpointer is None else checkpointer)
