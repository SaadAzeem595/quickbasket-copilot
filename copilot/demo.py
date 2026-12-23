"""Opt-in, loopback-only demonstration using fictional data and a disposable DB."""
import os
import re
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn
from argon2 import PasswordHasher
from fastapi import FastAPI

from copilot.api import create_app
from copilot.auth import CustomerAccount
from copilot.help_search import Citation, Evidence
from copilot.store import Store, normalize_order_id
from tests.fakes import FakeChatModel


def demo_search(question: str) -> Evidence:
    if re.fullmatch(r"(?:what is the )?(?:demo )?pickup policy[?.]?", question.strip(), re.I):
        example = Citation("Demo guide", "Pickup",
                           "Fictional demo only. Collect your sample basket at the blue counter.", 1.0)
        return Evidence("ok", (example,))
    return Evidence("insufficient")


def demo_model(question: str) -> FakeChatModel:
    order = re.search(r"\bqb[- ]?\d{4}\b", question, re.I)
    if order:
        call = dict(name="get_order", args={"order_id": normalize_order_id(order[0])})
    else:
        query = re.sub(r"^(?:find|search for|show me|do you have)\s+", "", question, flags=re.I)
        call = dict(name="find_products", args={"query": query.strip(" ?.").removesuffix("s")})
    return FakeChatModel(responses=[{"tool_call": call}, ""])


def demo_app(path: Path, passwords: dict[str, str], *, live_model: bool = False) -> FastAPI:
    store = Store._open_sqlite(path, today="2026-12-21")
    accounts = [CustomerAccount(customer_id=name, password_hash=PasswordHasher().hash(password))
                for name, password in passwords.items()]
    return create_app(demo=True, accounts=accounts, order_store=store, ticket_store=store,
                      ownership=[("QB-1001", "demo-a"), ("QB-1002", "demo-b")],
                      model_for=None if live_model else demo_model, help_search=demo_search)


if __name__ == "__main__":
    credentials = {name: os.environ.pop(var, "") or getpass(f"Choose temporary password for {name}: ")
                   for name, var in (("demo-a", "QB_DEMO_A"), ("demo-b", "QB_DEMO_B"))}
    if not all(credentials.values()) or len(set(credentials.values())) != 2:
        raise SystemExit("Choose distinct nonempty passwords.")
    with TemporaryDirectory() as temp:
        app = demo_app(Path(temp) / "demo.db", credentials, live_model=os.getenv("QB_LIVE_MODEL") == "1")
        credentials.clear()
        uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)
