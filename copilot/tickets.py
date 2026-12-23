"""Customer ticket operations and trusted staff lifecycle edits."""

import json
import re
import sqlite3
from itertools import islice

from pydantic import BaseModel, ConfigDict, Field

from copilot.ownership import CustomerOrders
from copilot.sessions import Sessions
from copilot.store import Store, TICKET_PRIORITIES, normalize_order_id

_CREATE = re.compile(
    r"(?:please\s+)?(?:create|open|raise|submit)\s+(?:a\s+)?(?:support\s+)?ticket"
    r"(?:\s*\[(?P<category>\w+)\])?(?:\s*:\s*|\s+for\s+)(?P<summary>.+)", re.I
)
_PUBLIC = """SELECT ticket_id,summary,category,order_id,status
             FROM tickets t JOIN ticket_state s USING(ticket_id) WHERE s.owner=?"""
_ACTIVE = """SELECT ticket_id FROM ticket_state WHERE owner=? AND issue_key=?
             AND status IN ('OPEN','IN_PROGRESS')"""


class TicketDetails(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    summary: str = Field(min_length=1, max_length=200, pattern=r"\S")
    category: str = "other"
    order_id: str | None = None


def confirmed_details(message: str) -> TicketDetails:
    """Parse only a complete, explicit command from the current customer turn."""
    match = _CREATE.fullmatch(message.strip())
    if not match:
        raise ValueError("Explicit ticket command required")
    summary = match["summary"].strip()
    ids = set()

    def canonical(m: re.Match[str]) -> str:
        key = normalize_order_id(m[0])
        if not key:
            raise ValueError("Invalid order")
        ids.add(key)
        return key

    summary = re.sub(r"(?<!\w)#?qb[- ]?[0-9]{4}(?!\w)", canonical, summary, flags=re.I)
    if len(ids) > 1:
        raise ValueError("Ambiguous order")
    return TicketDetails(summary=summary, category=(match["category"] or "other").lower(),
                         order_id=next(iter(ids), None))


class TicketService:
    def __init__(self, store: Store, sessions: Sessions, *, orders: CustomerOrders | None = None,
                 limit: int = 20) -> None:
        if store._sqlite is None or type(limit) is not int or limit <= 0:
            raise ValueError("SQLite and a positive ticket limit are required")
        self.store = store
        self.sessions = sessions
        self.orders = orders
        self.limit = limit

    def _customer(self, token: str) -> str:
        owner = self.sessions.resolve(token)
        if owner is None:
            raise PermissionError("Invalid session")
        return owner

    def create_ticket(self, token: str, message: str) -> dict:
        owner = self._customer(token)
        details = confirmed_details(message)
        if details.order_id and (not self.orders or not self.orders.get_order(owner, details.order_id)):
            raise ValueError("Order unavailable")
        record = self.store._ticket_record(details.summary, details.category, "normal", details.order_id)
        if "error" in record:
            raise ValueError("Invalid ticket")
        normalized = " ".join(record["summary"].casefold().split())
        issue = json.dumps([normalized, record["category"], record["order_id"]])
        with self.store._database(write=True) as db:
            if self._customer(token) != owner:
                raise PermissionError("Invalid session")
            existing = db.execute(_ACTIVE, (owner, issue)).fetchone()
            key = existing[0] if existing else self.store._insert_ticket(db, record, owner, issue)
            row = db.execute(_PUBLIC + " AND t.ticket_id=?", (owner, key)).fetchone()
            return dict(row)

    def _visible(self, owner: str, row: sqlite3.Row) -> bool:
        return not row["order_id"] or bool(self.orders and self.orders.get_order(owner, row["order_id"]))

    def get_ticket(self, token: str, ticket_id: str) -> dict | None:
        owner = self._customer(token)
        with self.store._database() as db:
            row = db.execute(_PUBLIC + " AND t.ticket_id=?", (owner, ticket_id)).fetchone()
            return dict(row) if row and self._visible(owner, row) else None

    def list_tickets(self, token: str) -> list[dict]:
        owner = self._customer(token)
        with self.store._database() as db:
            rows = db.execute(_PUBLIC + " ORDER BY t.rowid DESC", (owner,))
            visible = (dict(row) for row in rows if self._visible(owner, row))
            return list(islice(visible, self.limit))

    @staticmethod
    def _state(db: sqlite3.Connection, ticket_id: str) -> sqlite3.Row | None:
        return db.execute("""SELECT s.*,t.priority FROM ticket_state s JOIN tickets t USING(ticket_id)
                             WHERE ticket_id=?""", (ticket_id,)).fetchone()

    def staff_ticket(self, ticket_id: str) -> dict | None:
        with self.store._database() as db:
            row = self._state(db, ticket_id)
            return dict(row) if row else None

    def staff_update(self, ticket_id: str, revision: int, *, actor: str,
                     status: str | None = None, priority: str | None = None) -> bool:
        """Trusted application code supplies the staff actor and last observed revision."""
        if not actor.strip() or (status is None) == (priority is None):
            return False
        transitions = {"OPEN": ("IN_PROGRESS",), "IN_PROGRESS": ("RESOLVED",),
                       "RESOLVED": ("CLOSED", "IN_PROGRESS")}
        with self.store._database(write=True) as db:
            row = self._state(db, ticket_id)
            if not row or row["revision"] != revision or row["status"] == "CLOSED":
                return False
            if status is not None:
                if status not in transitions.get(row["status"], ()):
                    return False
                if row["status"] == "RESOLVED" and status == "IN_PROGRESS":
                    if db.execute(_ACTIVE, (row["owner"], row["issue_key"])).fetchone():
                        return False
            else:
                if priority not in TICKET_PRIORITIES:
                    return False
                db.execute("UPDATE tickets SET priority=? WHERE ticket_id=?", (priority, ticket_id))
            db.execute("UPDATE ticket_state SET status=?,revision=revision+1 WHERE ticket_id=?",
                       (status or row["status"], ticket_id))
            self.store._ticket_event(db, ticket_id, actor)
            return True
