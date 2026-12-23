"""Run from repository root after building frontend. No production credentials needed."""
import os
import secrets
import shutil
import socket
import subprocess
import threading
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import uvicorn

from copilot.demo import demo_app
from copilot.store import Store


def main() -> None:
    with TemporaryDirectory() as tmp, socket.socket() as sock:
        passwords = {name: secrets.token_urlsafe() for name in ("demo-a", "demo-b")}
        path = Path(tmp) / "demo.db"
        app = demo_app(path, passwords)
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", access_log=False, log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(300):
                if server.started:
                    break
                time.sleep(0.05)
            assert server.started
            env = dict(os.environ, QB_TEST_URL=f"http://127.0.0.1:{sock.getsockname()[1]}",
                       QB_DEMO_A=passwords["demo-a"], QB_DEMO_B=passwords["demo-b"])
            subprocess.run([shutil.which("npm") or "npm", "run", "accept"], cwd="frontend",
                           env=env, check=True)
            store = Store._open_sqlite(path)
            assert len(store.list_tickets()) == 2 and not store.list_refunds()
            with store._database() as db:
                assert db.execute("SELECT status FROM refund_requests").fetchone()[0] == "PENDING_APPROVAL"
        finally:
            server.should_exit = True
            thread.join(10)


if __name__ == "__main__":
    main()
