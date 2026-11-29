import os
import time
from datetime import datetime, timezone, timedelta
from sqlalchemy.exc import SQLAlchemyError
from backend.db import engine, query, one, rows, now, audit, migrate
from integrations.robot import execute

def fail(db,job,message, retryable):
    state = "Queued" if retryable and job["attempts"] < 3 else "Escalated"
    if query(db,"UPDATE jobs SET state=:s, detail=:d,updated=:at WHERE id=:id AND state='Running' AND attempts=:a",
             s=state,d=message,at=now(),id=job["id"],a=job["attempts"]).rowcount:
        query(db,"UPDATE invoices SET state=:s WHERE id=:i",s=state,i=job["invoice"])
        audit(db,"worker",state,job["invoice"],message)

def step():
    local = os.getenv("ROBOT_MODE","simulation") == "simulation"
    cutoff = (datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat()
    with engine.begin() as db:
        query(db,"INSERT INTO settings VALUES ('heartbeat',:at) ON CONFLICT(name) DO UPDATE SET value=:at",at=now())
        for old in rows(db,"SELECT * FROM jobs WHERE state='Running' AND updated<:at",at=cutoff):
            fail(db,old,"Worker lease expired",local)
        if one(db,"SELECT value FROM settings WHERE name='workflow'")["value"] != "running":
            return False
        job = one(db,"SELECT * FROM jobs WHERE state='Queued' ORDER BY updated,id LIMIT 1")
        if not job or not query(db,"UPDATE jobs SET state='Running',attempts=attempts+1,updated=:at WHERE id=:id AND state='Queued'",
                                id=job["id"],at=now()).rowcount:
            return False
        job["attempts"] += 1
        query(db,"UPDATE invoices SET state='Running' WHERE id=:i",i=job["invoice"])
        audit(db,"worker","Started",job["invoice"],job["id"])
    try:
        robot = execute(job)
        with engine.begin() as db:
            if not query(db,"UPDATE jobs SET state='Completed',detail=:d,updated=:at WHERE id=:id AND state='Running' AND attempts=:a",
                         d=robot,at=now(),id=job["id"],a=job["attempts"]).rowcount:
                return False
            posted = query(db,"""INSERT INTO ledger SELECT id,po,cents,currency,:at FROM invoices WHERE id=:id
                            ON CONFLICT DO NOTHING""",at=now(),id=job["invoice"])
            if not posted.rowcount:
                raise ValueError("Purchase order already posted")
            query(db,"UPDATE invoices SET state='Posted' WHERE id=:id",id=job["invoice"])
            audit(db,"worker","Posted",job["invoice"],"Simulated ERP payment")
    except Exception as exc:
        with engine.begin() as db:
            fail(db,job,"Purchase order already posted" if isinstance(exc,ValueError) and str(exc)=="Purchase order already posted"
                 else "Robot execution requires inspection",local and not isinstance(exc,ValueError))
    return True

if __name__ == "__main__":
    migrate()
    while True:
        try:
            busy = step()
        except SQLAlchemyError:
            busy = False
        time.sleep(0.5 if busy else 3)
