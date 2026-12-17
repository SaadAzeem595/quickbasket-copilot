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
