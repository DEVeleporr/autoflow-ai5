import csv
import io
import json
import os
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError

from agents.invoice import recommend
from agents.operations import report as operations_report
from backend.db import ROOT, audit, engine, migrate, one, query, rows
from backend.security import Credentials, Role, authenticate, current, hasher, roles, secret, token
from backend.service import decide, ingest
from integrations.advisor import advise
from integrations.documents import LIMIT


@asynccontextmanager
async def startup(app):
    secret()
    migrate()
    yield


app = FastAPI(title="AutoFlow AI", version="1.0", lifespan=startup)
admin = Depends(roles("admin"))
operator = Depends(roles("operator", "admin"))
reviewer = Depends(roles("approver", "admin"))
buckets = OrderedDict()


@app.middleware("http")
async def limits(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/"):
        auth = path.startswith("/api/auth")
        key = (request.client.host if request.client else "local", auth)
        window = int(time.monotonic() // 60)
        stamp, count = buckets.pop(key, (window, 0))
        count = count + 1 if stamp == window else 1
        buckets[key] = (window, count)
        if len(buckets) > 10000:
            buckets.popitem(last=False)
        if count > (12 if auth else 240):
            return JSONResponse({"detail": "Rate limit reached"}, 429, headers={"Retry-After": "60"})
        if (
            request.headers.get("content-length", "0").isdigit()
            and int(request.headers.get("content-length", "0")) > LIMIT
        ):
            return JSONResponse({"detail": "File exceeds 2 MiB"}, 413)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(IntegrityError)
async def conflict(request, exc):
    return JSONResponse({"detail": "Record conflicts with existing data"}, 409)


@app.get("/api/health")
def health():
    with engine.connect() as db:
        query(db, "SELECT 1")
    return {"status": "ready"}


@app.post("/api/auth/register", status_code=201)
def register(creds: Credentials):
    if os.getenv("ALLOW_REGISTRATION", "false").lower() != "true":
        raise HTTPException(403, "Registration is closed. Contact your administrator.")
    with engine.begin() as db:
        query(db, "INSERT INTO users VALUES (:e,:h,'viewer')", e=creds.email, h=hasher.hash(creds.password))
        audit(db, creds.email, "Registered", creds.email)
    return {"role": "viewer"}


@app.post("/api/auth/login")
def login(creds: Credentials):
    try:
        user = authenticate(creds)
    except HTTPException:
        with engine.begin() as db:
            audit(db, "authentication", "Failed sign-in", creds.email)
        raise
    with engine.begin() as db:
        audit(db, user["email"], "Signed in", user["email"])
    return {"token": token(user["email"])}


@app.get("/api/workspace")
def workspace(user=Depends(current)):
    with engine.connect() as db:
        invoices = rows(
            db,
            "SELECT id,number,vendor,issued,currency,po,cents,tax,flags,state,source,owner,created FROM invoices ORDER BY created DESC,id DESC LIMIT 500",
        )
        for inv in invoices:
            inv["flags"] = json.loads(inv["flags"])
            inv["recommendation"] = recommend(inv["flags"])
        events = rows(db, "SELECT * FROM events ORDER BY at DESC,id DESC LIMIT 300")
        jobs = rows(db, "SELECT * FROM jobs ORDER BY updated DESC LIMIT 500")
        ledger = rows(db, "SELECT * FROM ledger ORDER BY posted DESC LIMIT 500")
        return dict(
            analytics=operations_report(invoices, ledger, jobs),
            user=user,
            invoices=invoices,
            events=events,
            totals=rows(db, "SELECT state,count(*) AS count FROM invoices GROUP BY state"),
            jobs=jobs,
            ledger=ledger,
            vendors=rows(db, "SELECT * FROM vendors ORDER BY name"),
            orders=rows(db, "SELECT * FROM orders ORDER BY po"),
            users=rows(db, "SELECT email,role FROM users ORDER BY email") if user["role"] == "admin" else [],
            settings={r["name"]: r["value"] for r in rows(db, "SELECT * FROM settings")},
            robot=os.getenv("ROBOT_MODE", "simulation"),
            ai=os.getenv("AI_PROVIDER", "rules"),
        )


@app.post("/api/intake", status_code=201)
async def intake(request: Request, filename: str = "invoice.txt", user=operator):
    raw = bytearray()
    async for chunk in request.stream():
        raw.extend(chunk)
        if len(raw) > LIMIT:
            raise HTTPException(413, "File exceeds 2 MiB")

    def process():
        with engine.begin() as db:
            return {"id": ingest(db, user["email"], filename, bytes(raw))}

    try:
        return await run_in_threadpool(process)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc


@app.get("/api/invoices/{inv}/document")
def document(inv: str, user=reviewer):
    with engine.begin() as db:
        doc = one(
            db,
            "SELECT d.content FROM documents d JOIN invoices i ON i.digest=d.digest WHERE i.id=:id",
            id=inv,
        )
        if not doc:
            raise HTTPException(404, "Document missing")
        audit(db, user["email"], "Downloaded source", inv)
        return Response(
            bytes(doc["content"]),
            media_type="application/octet-stream",
            headers={"Content-Disposition": "attachment"},
        )


class Decision(BaseModel):
    approve: bool
    reason: str = Field(min_length=4, max_length=400)


@app.post("/api/invoices/{inv}/decision")
def decision(inv: str, body: Decision, user=reviewer):
    with engine.begin() as db:
        decide(db, user["email"], inv, body.approve, body.reason)
    return {"ok": True}


class Vendor(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class Order(BaseModel):
    po: str = Field(pattern=r"^[A-Za-z0-9-]{2,60}$")
    vendor: str = Field(min_length=2, max_length=120)
    currency: Literal["USD", "EUR", "GBP"]
    cents: int = Field(gt=0, le=999999999999)


@app.post("/api/vendors", status_code=201)
def vendor(body: Vendor, user=admin):
    with engine.begin() as db:
        query(db, "INSERT INTO vendors VALUES(:name)", name=body.name)
        audit(db, user["email"], "Created vendor", body.name)
    return body


@app.post("/api/orders", status_code=201)
def order(body: Order, user=admin):
    with engine.begin() as db:
        if not one(db, "SELECT name FROM vendors WHERE name=:v", v=body.vendor):
            raise HTTPException(422, "Choose an existing vendor")
        query(db, "INSERT INTO orders VALUES(:po,:vendor,:cents,:currency)", **body.model_dump())
        audit(db, user["email"], "Created purchase order", body.po)
    return body


@app.put("/api/users/{email}/role")
def change_role(email: str, role: Role, user=admin):
    if email == user["email"]:
        raise HTTPException(409, "Ask another administrator to change your role")
    with engine.begin() as db:
        if not query(db, "UPDATE users SET role=:r WHERE email=:e", r=role, e=email).rowcount:
            raise HTTPException(404, "Account missing")
        audit(db, user["email"], "Changed role", email, role)
    return {"ok": True}


@app.put("/api/workflow")
def workflow(state: Literal["running", "paused"], user=admin):
    with engine.begin() as db:
        query(db, "UPDATE settings SET value=:v WHERE name='workflow'", v=state)
        audit(db, user["email"], "Workflow " + state, "Invoice processing")
    return {"state": state}


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.post("/api/assistant")
def assistant(body: Question, user=Depends(current)):
    with engine.begin() as db:
        stats = rows(db, "SELECT state,count(*) AS count FROM invoices GROUP BY state")
        audit(db, user["email"], "Requested analysis", "Operations")
    try:
        return {
            "answer": advise(
                body.question, ", ".join(f"{s['count']} {s['state']}" for s in stats) or "0 invoices"
            )
        }
    except Exception as exc:
        raise HTTPException(503, "Assistant provider unavailable") from exc


@app.get("/api/report")
def report(kind: Literal["ledger", "events"] = "ledger", user=Depends(current)):
    with engine.begin() as db:
        audit(db, user["email"], "Exported report", kind)
        result = query(
            db,
            "SELECT * FROM ledger ORDER BY posted"
            if kind == "ledger"
            else "SELECT * FROM events ORDER BY at",
        )
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(result.keys())
        for row in result:
            writer.writerow(
                [
                    "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                    for v in row
                ]
            )
    return Response(output.getvalue(), media_type="text/csv")


assets = Path(os.getenv("FRONTEND_DIST", str(ROOT / "frontend/dist")))
if assets.is_dir():
    app.mount("/", StaticFiles(directory=assets, html=True), name="console")
