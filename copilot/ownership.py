"""Read-only ownership snapshot built from trusted application inputs."""

from collections.abc import Iterable
from types import MappingProxyType

from copilot.auth import CustomerAccount, CustomerId
from copilot.store import Store, normalize_order_id


class CustomerOrders:
    def __init__(self, store: Store, accounts: Iterable[CustomerAccount],
                 ownership: Iterable[tuple[str, str]]) -> None:
        known = {account.customer_id for account in accounts}
        owners: dict[str, str] = {}
        for order_id, customer in ownership:
            key = normalize_order_id(order_id)
            if key is None or key in owners or customer not in known or not store.has_order(key):
                raise ValueError("Invalid or duplicate order association")
            owners[key] = customer
        self._owners = MappingProxyType(owners)
        self._store = store

    def get_order(self, customer: CustomerId, order_id: str) -> dict[str, str] | None:
        """Trusted callers pass only an identity resolved from an active session."""
        key = normalize_order_id(order_id)
        if key is None or key not in self._owners or self._owners[key] != customer:
            return None
        order = self._store.get_order(key)
        if not order or order.get("order_id") != key:
            return None
        status = order.get("status")
        if status not in ("placed", "packed", "out_for_delivery", "delivered", "cancelled"):
            return None
        return {"order_id": key, "status": status}
