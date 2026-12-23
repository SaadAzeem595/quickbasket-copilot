"""Store operations over the fictional QuickBasket dataset."""

import json
import re
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager, nullcontext
from datetime import UTC, date, datetime
from pathlib import Path

from copilot.config import store_today
from copilot.safety import mask_pii


TICKET_CATEGORIES = ("order_status", "refund", "delivery_problem", "product_question", "complaint", "other")
TICKET_PRIORITIES = ("low", "normal", "high", "urgent")


def normalize_order_id(text: str) -> str | None:
    match = re.fullmatch(r"#?qb[- ]?([0-9]{4})", text.strip(), re.I)
    return f"QB-{match[1]}" if match else None


class Store:
    def __init__(self, data_dir: str | Path = "data", today: str | None = None) -> None:
        self.data_dir = Path(data_dir)
        self.today = date.fromisoformat(today if today is not None else store_today())
        orders = json.loads((self.data_dir / "orders.json").read_text(encoding="utf8"))
        products = json.loads((self.data_dir / "products.json").read_text(encoding="utf8"))
        self._orders = {row["order_id"]: row for row in orders}
        self._products = {row["sku"]: row for row in products}
        self._tickets: list[dict] = []
        self._refunds: list[dict] = []
        self._sqlite: Path | sqlite3.Connection | None = None

    @classmethod
    def _open_sqlite(cls, path: Path | sqlite3.Connection, *, today: str | None = None) -> "Store":
        """Use a file or a dedicated in-memory connection owned and closed by the test."""
        store = cls(today=today)
        store._sqlite = path.resolve() if isinstance(path, Path) else path
        with store._database(write=True) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY, summary TEXT, category TEXT,
                priority TEXT, order_id TEXT)""")
            db.execute("""CREATE TABLE IF NOT EXISTS refunds (
                refund_id TEXT PRIMARY KEY, order_id TEXT NOT NULL, sku TEXT NOT NULL,
                reason TEXT, amount INTEGER, UNIQUE(order_id, sku))""")
            db.execute("""CREATE TABLE IF NOT EXISTS ticket_state (
                ticket_id TEXT PRIMARY KEY REFERENCES tickets(ticket_id),
                owner TEXT, issue_key TEXT, status TEXT NOT NULL, revision INTEGER NOT NULL)""")
            db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS active_customer_issue
                ON ticket_state(owner, issue_key) WHERE status IN ('OPEN', 'IN_PROGRESS')""")
            db.execute("""CREATE TABLE IF NOT EXISTS ticket_events (
                ticket_id TEXT REFERENCES tickets(ticket_id), revision INTEGER,
                status TEXT NOT NULL, priority TEXT NOT NULL, actor TEXT NOT NULL,
                occurred_at TEXT NOT NULL, PRIMARY KEY(ticket_id, revision))""")
            db.execute("""CREATE TABLE IF NOT EXISTS refund_requests (
                request_id TEXT PRIMARY KEY, owner TEXT NOT NULL, order_id TEXT NOT NULL,
                sku TEXT NOT NULL, reason TEXT NOT NULL, amount INTEGER NOT NULL,
                created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL',
                decision_by TEXT, decided_at TEXT, executed_by TEXT, started_at TEXT,
                finished_at TEXT, refund_id TEXT UNIQUE REFERENCES refunds(refund_id))""")
            db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS reserved_item
                ON refund_requests(order_id,sku) WHERE status NOT IN ('REJECTED','FAILED')""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS immutable_refund BEFORE UPDATE OF
                request_id,owner,order_id,sku,reason,amount,created_at ON refund_requests
                BEGIN SELECT RAISE(ABORT,'Immutable refund terms'); END""")
            db.execute("""CREATE TRIGGER IF NOT EXISTS refund_transition BEFORE UPDATE OF status
                ON refund_requests WHEN NOT (
                    (OLD.status='PENDING_APPROVAL' AND NEW.status IN ('APPROVED','REJECTED')) OR
                    (OLD.status='APPROVED' AND NEW.status='EXECUTING') OR
                    (OLD.status='EXECUTING' AND NEW.status IN ('COMPLETED','FAILED')))
                BEGIN SELECT RAISE(ABORT,'Invalid refund transition'); END""")
        return store

    @contextmanager
    def _database(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        source = self._sqlite
        assert source is not None
        try:
            connection = closing(sqlite3.connect(source)) if isinstance(source, Path) else nullcontext(source)
            with connection as db, db:
                db.row_factory = sqlite3.Row
                db.execute("PRAGMA foreign_keys = ON")
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db
        except sqlite3.Error:
            raise RuntimeError("Store database unavailable.") from None

    def list_tickets(self) -> list[dict]:
        if self._sqlite is not None:
            with self._database() as db:
                return [dict(row) for row in db.execute("SELECT * FROM tickets ORDER BY rowid")]
        return [row.copy() for row in self._tickets]

    def list_refunds(self) -> list[dict]:
        if self._sqlite is not None:
            with self._database() as db:
                return [dict(row) for row in db.execute("SELECT * FROM refunds ORDER BY rowid")]
        return [row.copy() for row in self._refunds]

    def has_order(self, order_id: str) -> bool:
        """Check a trusted association without loading any order details."""
        return normalize_order_id(order_id) in self._orders

    def get_order(self, order_id: str) -> dict | None:
        order = self._orders.get(normalize_order_id(order_id))
        if not order:
            return None
        items = []
        for line in order["items"]:
            product = self._products[line["sku"]]
            items.append(dict(line, name=product["name"], category=product["category"],
                              line_total=line["qty"] * line["price"]))
        digits = "".join(c for c in order["phone"] if c.isdigit())
        total = order["delivery_fee"] + sum(i["line_total"] for i in items)
        return dict(order, items=items, total=total, phone=f"{digits[:4]}-*****{digits[-2:]}",
                    note=mask_pii(order["note"] or ""))

    def find_products(self, query: str) -> list[dict]:
        term = query.strip().casefold()
        if not term:
            return []
        return [p.copy() for p in self._products.values()
                if term in p["sku"].casefold() or term in p["name"].casefold()][:5]

    @staticmethod
    def _reason(reason: str) -> str:
        return "_".join(reason.lower().replace("-", " ").split())

    def check_refund(self, order_id: str, sku: str, reason: str) -> dict:
        with self._database() if self._sqlite is not None else nullcontext() as db:
            return self._check_refund(order_id, sku, reason, db)

    def _check_refund(self, order_id: str, sku: str, reason: str,
                      db: sqlite3.Connection | None) -> dict:
        def refuse(message: str) -> dict:
            return dict(eligible=False, amount=0, message=message)

        order = self.get_order(order_id)
        if not order or order["status"] != "delivered":
            return refuse("A delivered order is required.")
        item = next((i for i in order["items"] if i["sku"] == sku.strip().upper()), None)
        if not item:
            return refuse("Item is not in this order.")
        category = item["category"]
        allowed = {"damaged", "wrong_item", "missing"}
        if category in ("fresh", "grocery"):
            allowed.add("expired")
        if category == "electronics":
            allowed.add("not_working")
        if category in ("grocery", "household"):
            allowed.add("changed_mind")
        if self._reason(reason) not in allowed:
            return refuse("Reason is not allowed for this item.")
        age = (self.today - date.fromisoformat(order["delivered_on"])).days
        if not 0 <= age <= (1 if category == "fresh" else 7):
            return refuse("Outside the refund period.")
        key = (order["order_id"], item["sku"])
        if db is None:
            duplicate = any((r["order_id"], r["sku"]) == key for r in self._refunds)
        else:
            duplicate = db.execute("SELECT 1 FROM refunds WHERE order_id=? AND sku=?",
                                   key).fetchone() is not None
        if duplicate:
            return refuse("Already refunded.")
        return dict(eligible=True, amount=item["line_total"], message="Eligible for refund.")

    def issue_refund(self, order_id: str, sku: str, reason: str) -> dict:
        # Acquire the writer lock before rechecking eligibility and allocating an ID.
        with self._database(write=True) if self._sqlite is not None else nullcontext() as db:
            return self._issue_refund(order_id, sku, reason, db)

    def _issue_refund(self, order_id: str, sku: str, reason: str,
                      db: sqlite3.Connection | None, *, expected: int | None = None) -> dict:
        check = self._check_refund(order_id, sku, reason, db)
        if not check["eligible"]:
            return dict(ok=False, error=check["message"])
        if expected is not None and check["amount"] != expected:
            return dict(ok=False, error="Refund amount changed.")
        count = (len(self._refunds) if db is None else
                 db.execute("SELECT COUNT(*) FROM refunds").fetchone()[0])
        number = f"RF-{count+1:04d}"
        record = dict(refund_id=number, order_id=normalize_order_id(order_id),
                      sku=sku.strip().upper(), reason=self._reason(reason),
                      amount=check["amount"])
        if db is None:
            self._refunds.append(record)
        else:
            db.execute("""INSERT INTO refunds (refund_id, order_id, sku, reason, amount)
                          VALUES (:refund_id, :order_id, :sku, :reason, :amount)""", record)
        return dict(ok=True, refund_id=number, amount=check["amount"])

    def _ticket_record(self, summary: str, category: str, priority: str,
                       order_id: str | None) -> dict:
        if not summary.strip() or len(summary) > 200:
            return dict(ok=False, error="Summary must be 1 to 200 characters.")
        if category not in TICKET_CATEGORIES:
            return dict(ok=False, error="Invalid category.")
        if priority not in TICKET_PRIORITIES:
            return dict(ok=False, error="Invalid priority.")
        if order_id is not None:
            order_id = normalize_order_id(order_id)
            if order_id not in self._orders:
                return dict(ok=False, error="Unknown order.")
        return dict(summary=mask_pii(summary), category=category, priority=priority, order_id=order_id)

    @staticmethod
    def _ticket_event(db: sqlite3.Connection, ticket_id: str, actor: str) -> None:
        db.execute("""INSERT INTO ticket_events (ticket_id,revision,status,priority,actor,occurred_at)
                      SELECT ticket_id,revision,status,priority,?,?
                      FROM ticket_state JOIN tickets USING(ticket_id) WHERE ticket_id=?""",
                   (actor, datetime.now(UTC).isoformat(), ticket_id))

    @staticmethod
    def _insert_ticket(db: sqlite3.Connection, record: dict, owner: str | None = None,
                       issue_key: str | None = None) -> str:
        count = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
        number = f"T-{count+1:04d}"
        db.execute("""INSERT INTO tickets (ticket_id, summary, category, priority, order_id)
                      VALUES (:ticket_id, :summary, :category, :priority, :order_id)""",
                   dict(ticket_id=number, **record))
        db.execute("""INSERT INTO ticket_state (ticket_id,owner,issue_key,status,revision)
                      VALUES (?,?,?,'OPEN',0)""", (number, owner, issue_key))
        Store._ticket_event(db, number, "customer" if owner else "staff")
        return number

    def create_ticket(self, summary: str, category: str, priority: str,
                      order_id: str | None = None) -> dict:
        record = self._ticket_record(summary, category, priority, order_id)
        if "error" in record:
            return record
        if self._sqlite is None:
            number = f"T-{len(self._tickets)+1:04d}"
            self._tickets.append(dict(ticket_id=number, **record))
        else:
            with self._database(write=True) as db:
                number = self._insert_ticket(db, record)
        return dict(ok=True, ticket_id=number)
