"""Launch the built site and worker on disposable data, run Playwright, then clean up."""

import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx


def main():
    with tempfile.TemporaryDirectory() as scratch:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        url = f"http://127.0.0.1:{port}"
        os.environ.update(
            DATABASE_URL="sqlite:///" + str(Path(scratch) / "browser.db"),
            JWT_SECRET=secrets.token_hex(32),
            ROBOT_MODE="simulation",
            AI_PROVIDER="rules",
            E2E_PASSWORD=secrets.token_urlsafe(24),
            E2E_URL=url,
        )
        from backend.db import ROOT, engine, migrate, query
        from backend.security import hasher

        migrate()
        with engine.begin() as db:
            query(
                db,
                "INSERT INTO users VALUES ('operator@example.invalid',:h,'operator')",
                h=hasher.hash(os.environ["E2E_PASSWORD"]),
            )
            query(
                db,
                "INSERT INTO users VALUES ('reviewer@example.invalid',:h,'approver')",
                h=hasher.hash(os.environ["E2E_PASSWORD"]),
            )
        engine.dispose()
        processes = []
        try:
            for args in [["uvicorn", "backend.app:app", "--port", str(port)], ["backend.worker"]]:
                processes.append(subprocess.Popen([sys.executable, "-m", *args], cwd=ROOT))
            for _ in range(50):
                try:
                    if httpx.get(url + "/api/health", timeout=1).is_success:
                        break
                except httpx.HTTPError:
                    time.sleep(0.2)
            subprocess.run([shutil.which("npm") or "npm", "run", "e2e"], cwd=ROOT / "frontend", check=True)
        finally:
            for p in processes:
                p.terminate()
            for p in processes:
                p.wait(timeout=15)


if __name__ == "__main__":
    main()
