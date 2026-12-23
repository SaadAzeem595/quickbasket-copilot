"""SQLite unit tests in memory and file-backed persistence checks."""

import sqlite3
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

import pytest

from copilot.store import Store


def reopen(path: Path) -> Store:
    return Store._open_sqlite(path, today="2026-12-21")


def test_X3_R13_R18_memory_isolation() -> None:
    with closing(sqlite3.connect(":memory:")) as first, closing(sqlite3.connect(":memory:")) as second:
        store = Store._open_sqlite(first, today="2026-12-21")
        other = Store._open_sqlite(second, today="2026-12-21")
        assert store.create_ticket("Review", "other", "low")["ticket_id"] == "T-0001"
        assert store.issue_refund("QB-1001", "F-102", "damaged")["amount"] == 520
        assert not store.issue_refund("qb1001", "f-102", "missing")["ok"]
        assert first.execute("SELECT count(*) FROM refunds").fetchone()[0] == 1
        assert first.execute("SELECT summary FROM tickets").fetchone()[0] == "Review"
        assert store.list_refunds()[0]["refund_id"] == "RF-0001"
        assert other.list_tickets() == other.list_refunds() == []


def test_X3_R17_memory_ticket_rollback() -> None:
    with closing(sqlite3.connect(":memory:")) as db:
        store = Store._open_sqlite(db, today="2026-12-21")
        db.execute("""CREATE TRIGGER fail_ticket AFTER INSERT ON tickets
                      BEGIN SELECT RAISE(FAIL, 'private detail'); END""")
        with pytest.raises(RuntimeError, match="^Store database unavailable[.]$"):
            store.create_ticket("Help", "other", "normal")
        assert not db.in_transaction
        assert store.list_tickets() == []
        db.execute("DROP TRIGGER fail_ticket")
        assert store.create_ticket("Retry", "other", "normal")["ticket_id"] == "T-0001"


def test_SQLite_R15_R18_restart(tmp_path: Path) -> None:
    path = tmp_path / "history.sqlite"
    store = reopen(path)
    assert path.is_file()
    assert reopen(path).list_tickets() == []
    assert not store.create_ticket("", "other", "low")["ok"]
    text = "Don't drop tables'); -- 0300-1234567"
    assert store.create_ticket(text, "other", "low")["ticket_id"] == "T-0001"
    again = reopen(path)
    summary = again.list_tickets()[0]["summary"]
    assert summary.startswith("Don't drop tables'); --")
    assert b"0300-1234567" not in path.read_bytes()
    assert again.create_ticket("Next", "other", "high")["ticket_id"] == "T-0002"
    assert len(store.list_tickets()) == 2
    assert reopen(tmp_path / "other.sqlite").list_tickets() == []


def test_SQLite_init_error(tmp_path: Path) -> None:
    path = tmp_path / "private.sqlite"
    path.write_bytes(b"private content" * 50)
    with pytest.raises(RuntimeError, match="^Store database unavailable[.]$"):
        reopen(path)
    assert path.read_bytes() == b"private content" * 50


def test_SQLite_R7_R14_process_restart(tmp_path: Path) -> None:
    path = tmp_path / "history.sqlite"
    subprocess.run([sys.executable, "-c", """
import sys
from pathlib import Path
from copilot.store import Store
store = Store._open_sqlite(Path(sys.argv[1]), today='2026-12-21')
store.create_ticket('Review', 'other', 'normal')
store.issue_refund('qb1001', ' f-102 ', 'damaged')
""", str(path)], check=True)
    store = reopen(path)
    assert store.list_tickets()[0]["summary"] == "Review"
    assert store.list_refunds() == [dict(refund_id="RF-0001", order_id="QB-1001",
                                         sku="F-102", reason="damaged", amount=520)]
    assert not store.check_refund("QB-1001", "F-102", "missing")["eligible"]
    assert not store.issue_refund("QB-1001", "F-102", "missing")["ok"]
    assert not store.issue_refund("QB-1001", "G-201", "not_working")["ok"]
    assert store.issue_refund("QB-1001", "G-201", "missing")["refund_id"] == "RF-0002"
    assert reopen(tmp_path / "other.sqlite").list_refunds() == []


def test_SQLite_R13_concurrent(tmp_path: Path) -> None:
    path = tmp_path / "race.sqlite"
    ready = Barrier(2, timeout=10)

    def attempt(store: Store) -> bool:
        assert store.check_refund("QB-1001", "F-102", "missing")["eligible"]
        ready.wait()
        return store.issue_refund("QB-1001", "F-102", "missing")["ok"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(attempt, [reopen(path), reopen(path)])) == [False, True]
    assert len(reopen(path).list_refunds()) == 1


def test_SQLite_R14_rollback(tmp_path: Path) -> None:
    path = tmp_path / "rollback.sqlite"
    store = reopen(path)
    with closing(sqlite3.connect(path)) as db:
        db.execute("""CREATE TRIGGER fail_write AFTER INSERT ON refunds
                      BEGIN SELECT RAISE(FAIL, 'private detail'); END""")
    with pytest.raises(RuntimeError, match="^Store database unavailable[.]$"):
        store.issue_refund("QB-1001", "F-102", "missing")
    assert reopen(path).list_refunds() == []
    with closing(sqlite3.connect(path)) as db:
        db.execute("DROP TRIGGER fail_write")
    assert store.issue_refund("QB-1001", "F-102", "missing")["refund_id"] == "RF-0001"
