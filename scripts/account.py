"""Provision an account with a password entered privately at the terminal."""

import argparse
import getpass

from backend.db import audit, engine, migrate, query
from backend.security import Credentials, hasher

parser = argparse.ArgumentParser()
parser.add_argument("email")
parser.add_argument("role", choices=["admin", "operator", "approver", "viewer"])
args = parser.parse_args()
creds = Credentials(email=args.email, password=getpass.getpass("Password (12+ characters): "))
migrate()
with engine.begin() as db:
    query(db, "INSERT INTO users VALUES(:e,:h,:r)", e=creds.email, h=hasher.hash(creds.password), r=args.role)
    audit(db, "bootstrap", "Provisioned account", creds.email, args.role)
