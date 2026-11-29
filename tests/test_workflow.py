from conftest import headers

from agents.invoice import extract, money, validate
from backend.db import ROOT
from backend.worker import step


def upload(c, name, content=None):
    return c.post(
        "/api/intake",
        params={"filename": name},
        headers=headers("operator"),
        content=content or (ROOT / "sample-data" / name).read_bytes(),
    )


def workspace(c):
    return c.get("/api/workspace", headers=headers("admin")).json()


def review(c, inv, role, approve=True):
    return c.post(
        f"/api/invoices/{inv}/decision",
        headers=headers(role),
        json={"approve": approve, "reason": "Checked against original order"},
    )


def test_rules():
    assert money("1.234") == -1
    assert money("12.30") == 1230
    assert "Incomplete invoice" in validate(extract("bogus"))


def test_intake_and_replay(client):
    inv = upload(client, "inbound.eml").json()["id"]
    assert upload(client, "northstar.txt").json()["id"] == inv
    assert step() and not step()
    snap = workspace(client)
    assert len(snap["ledger"]) == 1 and snap["ledger"][0]["cents"] == 248000
    assert snap["invoices"][0]["source"] == "Email"
    assert client.get("/api/report", headers=headers("viewer")).text.count(inv) == 1


def test_approval_gate(client):
    inv = upload(client, "forma.txt").json()["id"]
    assert not step()
    assert review(client, inv, "operator").status_code == 403
    assert review(client, inv, "approver").status_code == 200
    assert review(client, inv, "approver").status_code == 409
    assert step()
    assert workspace(client)["invoices"][0]["state"] == "Posted"


def test_discrepancy_and_correction(client):
    inv = upload(client, "atlas.txt").json()["id"]
    assert review(client, inv, "approver").status_code == 409
    assert review(client, inv, "approver", False).status_code == 200
    corrected = (ROOT / "sample-data/atlas.txt").read_bytes().replace(b"990.00", b"850.00")
    upload(client, "atlas.txt", corrected)
    assert step()
    assert workspace(client)["ledger"][0]["cents"] == 85000


def test_po_reuse_and_pause(client):
    data = (ROOT / "sample-data/northstar.txt").read_bytes()
    upload(client, "northstar.txt", data)
    upload(client, "northstar.txt", data.replace(b"NS-1041", b"NS-1042"))
    client.put("/api/workflow?state=paused", headers=headers("admin"))
    assert not step()
    client.put("/api/workflow?state=running", headers=headers("admin"))
    assert step() and step()
    snap = workspace(client)
    assert len(snap["ledger"]) == 1 and any(j["state"] == "Escalated" for j in snap["jobs"])


def test_retries_are_bounded(client, monkeypatch):
    def fail(job):
        raise RuntimeError()

    monkeypatch.setattr("backend.worker.execute", fail)
    upload(client, "northstar.txt")
    for _ in range(3):
        assert step()
    assert not step()
    assert workspace(client)["jobs"][0]["state"] == "Escalated"


def test_identity_and_limits(client, monkeypatch):
    assert client.get("/api/workspace").status_code == 401
    assert client.post("/api/intake", headers=headers("viewer"), content=b"abc").status_code == 403
    assert upload(client, "test.exe", b"abc").status_code == 422
    assert upload(client, "large.txt", b"x" * 2100000).status_code == 413
    import secrets

    creds = {"email": "new@example.invalid", "password": secrets.token_urlsafe(18)}
    monkeypatch.setenv("ALLOW_REGISTRATION", "true")
    assert client.post("/api/auth/register", json={**creds, "role": "admin"}).json()["role"] == "viewer"
    t = client.post("/api/auth/login", json=creds).json()["token"]
    assert (
        client.get("/api/workspace", headers={"Authorization": "Bearer " + t}).json()["user"]["role"]
        == "viewer"
    )


def test_duplicate_and_self_approval(client):
    d = (ROOT / "sample-data/forma.txt").read_bytes()
    inv = client.post("/api/intake?filename=a.txt", headers=headers("admin"), content=d).json()["id"]
    assert review(client, inv, "admin").status_code == 403
    other = upload(client, "copy.txt", d + b"\n").json()["id"]
    assert review(client, other, "approver").status_code == 409


def test_concurrent_intake_and_dispatch(client):
    from concurrent.futures import ThreadPoolExecutor

    from backend.db import engine
    from backend.service import ingest

    data = (ROOT / "sample-data/northstar.txt").read_bytes()

    def submit(_):
        with engine.begin() as db:
            return ingest(db, "operator", "northstar.txt", data)

    with ThreadPoolExecutor(max_workers=4) as pool:
        ids = list(pool.map(submit, range(8)))
        list(pool.map(lambda _: step(), range(4)))
    assert len(set(ids)) == 1
    snap = workspace(client)
    assert len(snap["ledger"]) == 1 and snap["jobs"][0]["attempts"] == 1


def test_expired_remote_claim_is_escalated(client):
    from backend.db import engine, query

    upload(client, "northstar.txt")
    with engine.begin() as db:
        query(db, "UPDATE jobs SET state='Running', attempts=1, dispatch_mode='uipath', updated='2000-01-01'")
    assert not step()
    snap = workspace(client)
    assert not snap["ledger"] and snap["jobs"][0]["state"] == "Escalated"
