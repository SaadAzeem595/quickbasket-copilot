"""Session-bound quotes and internal review of local simulated refunds."""

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock

from copilot.ownership import CustomerOrders
from copilot.sessions import Clock, Sessions, utc_now
from copilot.store import Store, normalize_order_id


@dataclass(frozen=True, eq=False)
class Staff:
    """An identity capability injected by trusted code, never parsed from a request."""
    actor: str


@dataclass(frozen=True)
class Quote:
    item: tuple[str, str, str]
    amount: int
    expires: datetime
    command: str


class RefundService:
    def __init__(self, store: Store, sessions: Sessions, orders: CustomerOrders, *,
                 staff: Staff | None = None, clock: Clock = utc_now) -> None:
        if store._sqlite is None or orders._store is not store:
            raise ValueError("Refunds require the same SQLite order source")
        self.store, self.sessions, self.orders = store, sessions, orders
        self._staff = staff
        self.clock = clock
        self._quotes: dict[str, Quote] = {}
        self._lock = Lock()

    def _owner(self, token: str) -> str:
        owner = self.sessions.resolve(token)
        if not owner:
            raise PermissionError("Invalid session")
        return owner

    def check(self, token: str, order_id: str, sku: str, reason: str) -> dict:
        owner = self._owner(token)
        key = normalize_order_id(order_id)
        with self._lock:
            self._quotes.pop(owner, None)
            if not key or not self.orders.get_order(owner, key):
                return {"eligible": False, "message": "Order unavailable."}
            item = (key, sku.strip().upper(), self.store._reason(reason))
            check = self.store.check_refund(*item)
            if not check["eligible"]:
                return check
            now = self.clock()
            self._quotes = {k: q for k, q in self._quotes.items() if q.expires > now}
            if len(self._quotes) >= 1024:
                return {"eligible": False, "message": "Refund check unavailable."}
            amount = check["amount"]
            command = f"Confirm refund request {' '.join(item)} Rs {amount} {secrets.token_hex(16)}"
            self._quotes[owner] = Quote(item, amount, now + timedelta(minutes=5), command)
            return dict(check, confirmation=command)

    def submit(self, token: str, message: str) -> str | None:
        owner = self._owner(token)
        with self._lock:
            quote = self._quotes.get(owner)
            if not quote or not message.endswith(" " + quote.command.rsplit(" ", 1)[1]):
                return None
            # An attempt using this reference consumes it even if the terms were edited.
            del self._quotes[owner]
            if quote.command != message or quote.expires <= self.clock():
                return None
        with self.store._database(write=True) as db:
            if self._owner(token) != owner or self.clock() >= quote.expires:
                return None
            if not self.orders.get_order(owner, quote.item[0]):
                return None
            check = self.store._check_refund(*quote.item, db)
            if not check["eligible"] or check["amount"] != quote.amount:
                return None
            key = "RR-" + secrets.token_hex(12)
            inserted = db.execute("""INSERT INTO refund_requests
                (request_id,owner,order_id,sku,reason,amount,created_at)
                VALUES (?,?,?,?,?,?,?) ON CONFLICT DO NOTHING""",
                (key, owner, *quote.item, quote.amount, self.clock().isoformat()))
            return key if inserted.rowcount else None

    def request(self, key: str) -> dict | None:
        """Internal review only."""
        with self.store._database() as db:
            row = db.execute("SELECT * FROM refund_requests WHERE request_id=?", (key,)).fetchone()
            return dict(row) if row else None

    def _authorized(self, staff: Staff) -> bool:
        return isinstance(staff, Staff) and staff is self._staff and bool(staff.actor.strip())

    def decide(self, staff: Staff, key: str, *, approve: bool) -> bool:
        if not self._authorized(staff) or type(approve) is not bool:
            return False
        with self.store._database(write=True) as db:
            return db.execute("""UPDATE refund_requests SET status=?, decision_by=?, decided_at=?
                WHERE request_id=? AND status='PENDING_APPROVAL'""",
                ("APPROVED" if approve else "REJECTED", staff.actor, self.clock().isoformat(), key)
            ).rowcount == 1

    def execute(self, staff: Staff, key: str) -> bool:
        if not self._authorized(staff):
            return False
        # A crash after this commit leaves a durable hold for manual reconciliation.
        with self.store._database(write=True) as db:
            if not db.execute("""UPDATE refund_requests SET status='EXECUTING', executed_by=?, started_at=?
                    WHERE request_id=? AND status='APPROVED' AND decision_by IS NOT NULL""",
                    (staff.actor, self.clock().isoformat(), key)).rowcount:
                return False
        try:
            with self.store._database(write=True) as db:
                row = db.execute("SELECT * FROM refund_requests WHERE request_id=? AND status='EXECUTING'",
                                 (key,)).fetchone()
                if not row:
                    return False
                item = (row["order_id"], row["sku"], row["reason"])
                if self.orders.get_order(row["owner"], item[0]):
                    result = self.store._issue_refund(*item, db, expected=row["amount"])
                    if result["ok"]:
                        receipt = db.execute("""SELECT 1 FROM refunds WHERE refund_id=?
                            AND order_id=? AND sku=? AND reason=? AND amount=?""",
                            (result["refund_id"], *item, row["amount"])).fetchone()
                        if not receipt or result["amount"] != row["amount"]:
                            raise RuntimeError("Unverified local receipt")
                        updated = db.execute("""UPDATE refund_requests SET status='COMPLETED',
                            finished_at=?, refund_id=? WHERE request_id=? AND status='EXECUTING'""",
                            (self.clock().isoformat(), result["refund_id"], key))
                        if updated.rowcount != 1:
                            raise RuntimeError("Missing execution outcome")
                        return True
        except RuntimeError:
            # Store rolled back the local transaction. Never retry issuance.
            pass
        with self.store._database(write=True) as db:
            db.execute("""UPDATE refund_requests SET status='FAILED', finished_at=?
                WHERE request_id=? AND status='EXECUTING'""", (self.clock().isoformat(), key))
        return False
