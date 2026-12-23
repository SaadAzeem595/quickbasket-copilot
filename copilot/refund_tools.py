"""Customer-only refund previews and explicit request submission."""

import re

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, ConfigDict, Field

from copilot.refunds import RefundService
from copilot.store import normalize_order_id

DENIED = "Refund unavailable. Please contact support."
NOT_SENT = "Request not submitted. Check eligibility again or contact support."


class Item(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    order_id: str = Field(min_length=1, max_length=12)
    sku: str = Field(min_length=1, max_length=32)
    reason: str = Field(min_length=1, max_length=64)


def refund_tools(service: RefundService | None, token: str, message: str) -> list[StructuredTool]:
    def check_refund(order_id: str, sku: str, reason: str) -> str:
        """Check the customer's own refund eligibility. Use only stated order, SKU and reason."""
        orders = {normalize_order_id(value) for value in re.findall(
            r"(?<!\w)#?qb[- ]?[0-9]{4}(?!\w)", message, re.I)}
        if (not service or orders != {normalize_order_id(order_id)}
                or not re.search(r"\b" + re.escape(sku) + r"\b", message, re.I)
                or not re.search(r"\b" + re.escape(reason).replace("_", "[-_ ]") + r"\b", message, re.I)):
            return DENIED
        try:
            result = service.check(token, order_id, sku, reason)
        except RuntimeError:
            return DENIED
        if not result["eligible"]:
            return result["message"]
        return (f"Eligible for Rs {result['amount']}. To request human approval, "
                f"send this exact line within five minutes:\n{result['confirmation']}")

    def issue_refund(order_id: str, sku: str, reason: str) -> str:
        """Submit an explicitly confirmed request for human approval only. Never approve or pay."""
        match = _CONFIRM.fullmatch(message)
        if not service or not match or match.groups() != (order_id, sku, reason):
            return NOT_SENT
        try:
            key = service.submit(token, message)
        except RuntimeError:
            return NOT_SENT
        return f"Request {key} PENDING_APPROVAL. No refund has been issued." if key else NOT_SENT

    return [StructuredTool.from_function(fn, args_schema=Item, return_direct=True,
                                         handle_validation_error=error)
            for fn, error in ((check_refund, DENIED), (issue_refund, NOT_SENT))]


_CONFIRM = re.compile(r"Confirm refund request (QB-\d{4}) (\S+) (\w+) Rs \d+ [a-f0-9]{32}")


def refund_command(message: str, tools: list[StructuredTool]) -> str | None:
    match = _CONFIRM.fullmatch(message)
    tool = tools[1]
    if not match:
        if "confirm refund request" in message.lower():
            return NOT_SENT
        match = re.fullmatch(r"check refund (\S+) (\S+) ([\w -]+)", message, re.I)
        if not match:
            return None
        tool = tools[0]
    order_id, sku, reason = match.groups()
    return tool.invoke(dict(order_id=order_id, sku=sku, reason=reason))
