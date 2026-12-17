"""Store operations over the fictional QuickBasket dataset."""

import json
import re
from datetime import date
from pathlib import Path

from copilot.config import store_today
from copilot.safety import mask_pii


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

    def list_tickets(self) -> list[dict]:
        return [row.copy() for row in self._tickets]

    def list_refunds(self) -> list[dict]:
        return [row.copy() for row in self._refunds]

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
        if any(r["order_id"] == order["order_id"] and r["sku"] == item["sku"]
               for r in self._refunds):
            return refuse("Already refunded.")
        return dict(eligible=True, amount=item["line_total"], message="Eligible for refund.")

    def issue_refund(self, order_id: str, sku: str, reason: str) -> dict:
        check = self.check_refund(order_id, sku, reason)
        if not check["eligible"]:
            return dict(ok=False, error=check["message"])
        number = f"RF-{len(self._refunds)+1:04d}"
        self._refunds.append(dict(refund_id=number, order_id=normalize_order_id(order_id),
                                  sku=sku.strip().upper(), reason=self._reason(reason),
                                  amount=check["amount"]))
        return dict(ok=True, refund_id=number, amount=check["amount"])

    def create_ticket(self, summary: str, category: str, priority: str,
                      order_id: str | None = None) -> dict:
        if not summary.strip() or len(summary) > 200:
            return dict(ok=False, error="Summary must be 1 to 200 characters.")
        if category not in ("order_status", "refund", "delivery_problem",
                            "product_question", "complaint", "other"):
            return dict(ok=False, error="Invalid category.")
        if priority not in ("low", "normal", "high", "urgent"):
            return dict(ok=False, error="Invalid priority.")
        if order_id is not None:
            order_id = normalize_order_id(order_id)
            if order_id not in self._orders:
                return dict(ok=False, error="Unknown order.")
        number = f"T-{len(self._tickets)+1:04d}"
        self._tickets.append(dict(ticket_id=number, summary=mask_pii(summary),
                                  category=category, priority=priority, order_id=order_id))
        return dict(ok=True, ticket_id=number)
