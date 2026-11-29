from backend.db import ROOT, engine, migrate
from backend.service import ingest

migrate()
with engine.begin() as db:
    for path in sorted((ROOT / "sample-data").glob("*.txt")):
        ingest(db, "sample intake", path.name, path.read_bytes())
