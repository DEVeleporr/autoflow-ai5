import hashlib
import json
from fastapi import HTTPException
from agents import invoice as rules
from backend.db import one, query, now, uid, audit
from integrations.documents import unpack

def enqueue(db, invoice):
    query(db, "INSERT INTO jobs VALUES (:id,:inv,'Queued',0,:at,'')", id=uid(), inv=invoice, at=now())

def ingest(db, actor, filename, raw):
    name, data, content, source = unpack(filename, raw)
    digest = hashlib.sha256(data).hexdigest()
    doc = query(db, "INSERT INTO documents VALUES(:d,:b,:n) ON CONFLICT(digest) DO NOTHING",
                d=digest,b=data,n=name)
    if not doc.rowcount:
        existing = one(db,"SELECT id FROM invoices WHERE digest=:d",d=digest)
        audit(db,actor,"Duplicate upload",existing["id"],source)
        return existing["id"]
    fields = rules.extract(content)
    order = one(db,"SELECT * FROM orders WHERE po=:po",po=fields["po"])
    flags = rules.validate(fields) + rules.anomalies(fields,order)
    if not one(db,"SELECT name FROM vendors WHERE name=:v",v=fields["vendor"]):
        flags.append("Unknown vendor")
    inv = uid()
    query(db,"""INSERT INTO invoices VALUES (:id,:digest,:number,:vendor,:issued,:currency,:po,
        :cents,:tax,:flags,'Review',:source,:owner,:created)""",id=inv,digest=digest,
        number=fields["number"], vendor=fields["vendor"],issued=fields["issued"],currency=fields["currency"],
        po=fields["po"],cents=rules.money(fields["total"]),tax=rules.money(fields["tax"]),
        flags="[]",source=source,owner=actor,created=now())
    if fields["number"] and fields["vendor"]:
        identity = query(db,"INSERT INTO identities VALUES(:v,:n,:id) ON CONFLICT DO NOTHING",
                         v=fields["vendor"].casefold(), n=fields["number"].casefold(),id=inv)
        if not identity.rowcount:
            flags.append("Duplicate invoice number")
    state = "Review" if flags else "Queued"
    query(db,"UPDATE invoices SET flags=:f,state=:s WHERE id=:id",id=inv,f=json.dumps(flags),s=state)
    audit(db,actor,"Received",inv,source)
    audit(db,"rules","Validated",inv,", ".join(flags) or "Purchase order matched")
    if not flags:
        enqueue(db,inv)
    else:
        audit(db,"rules","Review requested",inv,rules.recommend(flags))
    return inv

def decide(db, actor, inv, approve, reason):
    row = one(db,"SELECT * FROM invoices WHERE id=:id",id=inv)
    if not row:
        raise HTTPException(404,"Invoice missing")
    if approve and row["owner"] == actor:
        raise HTTPException(403,"A second person must approve their colleague's invoice")
    if approve and any(f != "High value" for f in json.loads(row["flags"])):
        raise HTTPException(409,"Resolve discrepancies with a corrected invoice before posting")
    state = "Queued" if approve else "Rejected"
    if not query(db,"UPDATE invoices SET state=:s WHERE id=:id AND state='Review'",s=state,id=inv).rowcount:
        raise HTTPException(409,"Decision already recorded")
    if not approve:
        query(db,"DELETE FROM identities WHERE invoice=:id", id=inv)
    if approve:
        enqueue(db,inv)
    audit(db,actor,"Approved" if approve else "Rejected",inv,reason)
