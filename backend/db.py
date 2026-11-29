import os
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from sqlalchemy import create_engine, event, text

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///autoflow.db"), pool_pre_ping=True)


if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def sqlite_constraints(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA busy_timeout=10000")


def uid():
    return str(uuid4())


def now():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def query(db, sql, **params):
    return db.execute(text(sql), params)


def rows(db, sql, **params):
    return [dict(r) for r in query(db, sql, **params).mappings()]


def one(db, sql, **params):
    return next(iter(rows(db, sql, **params)), None)


def audit(db, actor, action, subject, note=""):
    query(
        db,
        "INSERT INTO events VALUES(:id,:at,:actor,:action,:subject,:note)",
        id=uid(),
        at=now(),
        actor=actor,
        action=action,
        subject=subject,
        note=note,
    )


def migrate():
    with engine.begin() as db:
        if engine.dialect.name == "sqlite":
            query(db, "BEGIN IMMEDIATE")
        if engine.dialect.name == "postgresql":
            query(db, "SELECT pg_advisory_xact_lock(9074531)")
        query(db, "CREATE TABLE IF NOT EXISTS migrations (version TEXT PRIMARY KEY)")
        for path in sorted((ROOT / "database/migrations").glob("*.sql")):
            if one(db, "SELECT version FROM migrations WHERE version=:v", v=path.name):
                continue
            for statement in path.read_text().split(";"):
                if statement.strip():
                    query(db, statement)
            query(db, "INSERT INTO migrations VALUES (:v)", v=path.name)
