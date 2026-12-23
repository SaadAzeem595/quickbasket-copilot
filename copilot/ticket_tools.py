"""Single-turn ticket commands. Only customer-authored details grant consent."""

import re

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, ConfigDict, Field

from copilot.tickets import TicketDetails, TicketService, confirmed_details

OFFER = "For human support, send 'Create ticket: ' followed by the issue."
UNAVAILABLE = "Ticket unavailable. Please contact customer support."
FAILED = "Ticket not created. Please check the details or contact customer support."


class _List(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _Get(_List):
    ticket_id: str = Field(pattern=r"^T-[0-9]{4,}$", strict=True)


def _display(row: dict) -> str:
    return f"{row['ticket_id']} - {row['category']} - {row['status']}"


def ticket_tools(service: TicketService | None, token: str, message: str) -> list[StructuredTool]:
    def create_ticket(summary: str, category: str = "other", order_id: str | None = None) -> str:
        """Persist only the precise ticket explicitly requested by the customer."""
        if service is None:
            return FAILED
        try:
            if confirmed_details(message) != TicketDetails(summary=summary, category=category, order_id=order_id):
                return FAILED
            row = service.create_ticket(token, message)
            return "Support request: " + _display(row)
        except (ValueError, RuntimeError):
            return FAILED

    def list_tickets() -> str:
        """List the current customer's newest tickets."""
        if service is None or not re.search(r"\btickets\b", message, re.I):
            return UNAVAILABLE
        try:
            rows = service.list_tickets(token)
            return "\n".join(map(_display, rows)) or "No support tickets found."
        except RuntimeError:
            return UNAVAILABLE

    def get_ticket(ticket_id: str) -> str:
        """Look up a specific ticket requested by its owner."""
        if service is None or ticket_id not in re.findall(r"\bT-[0-9]{4,}\b", message.upper()):
            return UNAVAILABLE
        try:
            row = service.get_ticket(token, ticket_id)
            return _display(row) if row else UNAVAILABLE
        except RuntimeError:
            return UNAVAILABLE

    return [StructuredTool.from_function(fn, args_schema=schema, return_direct=True,
                                         handle_validation_error=error)
            for fn, schema, error in ((create_ticket, TicketDetails, FAILED),
                                      (list_tickets, _List, UNAVAILABLE), (get_ticket, _Get, UNAVAILABLE))]


def ticket_command(message: str, tools: list[StructuredTool]) -> str | None:
    create, listing, detail = tools
    if re.match(r"^(?:please\s+)?(?:create|open|raise|submit)\s+(?:a\s+)?(?:support\s+)?ticket\b", message, re.I):
        try:
            details = confirmed_details(message)
        except ValueError:
            return FAILED + " " + OFFER
        return create.invoke(details.model_dump())
    if re.fullmatch(r"(?:please )?(?:show|list|view) (?:my )?(?:support )?tickets[.?!]?", message, re.I):
        return listing.invoke({})
    match = re.fullmatch(r"(?:show|get|view|check) (?:my )?ticket (T-[0-9]{4,})[.?!]?", message, re.I)
    if match:
        return detail.invoke({"ticket_id": match[1].upper()})
    if re.search(r"\b(?:human|real person|support agent|speak to someone|talk to someone)\b", message, re.I):
        return OFFER
    return None
