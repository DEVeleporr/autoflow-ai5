"""Run periodically against a dedicated IMAPS inbox. Mark read only after commit."""

import imaplib
import os
import ssl

from backend.db import audit, engine, migrate
from backend.service import ingest
from integrations.documents import LIMIT


def poll():
    migrate()
    with imaplib.IMAP4_SSL(
        os.environ["IMAP_HOST"], ssl_context=ssl.create_default_context(), timeout=30
    ) as mail:
        mail.login(os.environ["IMAP_USER"], os.environ["IMAP_PASSWORD"])
        status, _ = mail.select("INBOX")
        if status != "OK":
            raise RuntimeError("Inbox unavailable")
        status, found = mail.uid("search", None, "UNSEEN")
        if status != "OK":
            raise RuntimeError("Mailbox search failed")
        for msg in found[0].split()[:50]:
            status, data = mail.uid("fetch", msg, f"(BODY.PEEK[]<0.{LIMIT + 1}>)")
            if status != "OK":
                continue
            raw = next((p[1] for p in data if isinstance(p, tuple)), b"")
            if not raw:
                continue
            try:
                if len(raw) > LIMIT:
                    raise ValueError("Email exceeds the upload limit")
                with engine.begin() as db:
                    ingest(db, "mailbox", "intake.eml", raw)
            except ValueError as exc:
                with engine.begin() as db:
                    audit(db, "mailbox", "Email rejected", msg.decode(), str(exc)[:200])
            mail.uid("store", msg, "+FLAGS", r"(\Seen)")


if __name__ == "__main__":
    poll()
