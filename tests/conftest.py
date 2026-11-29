import os
import secrets
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

scratch = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "sqlite:///" + str(Path(scratch.name) / "test.db")
)
os.environ["JWT_SECRET"] = secrets.token_hex(32)
os.environ["ROBOT_MODE"] = "simulation"
os.environ["AI_PROVIDER"] = "rules"
from backend.app import app, buckets
from backend.db import engine, migrate, query
from backend.security import token


@pytest.fixture
def client():
    migrate()
    with engine.begin() as db:
        for table in [
            "reservations",
            "ledger",
            "jobs",
            "identities",
            "invoices",
            "documents",
            "events",
            "users",
        ]:
            query(db, "DELETE FROM " + table)
        query(db, "UPDATE settings SET value='running' WHERE name='workflow'")
        for role in ["operator", "approver", "admin", "viewer"]:
            query(db, "INSERT INTO users VALUES(:e,'unused',:r)", e=email(role), r=role)
    buckets.clear()
    with TestClient(app) as c:
        yield c


def email(role):
    return role + "@example.invalid"


def headers(role):
    return {"Authorization": "Bearer " + token(email(role))}
