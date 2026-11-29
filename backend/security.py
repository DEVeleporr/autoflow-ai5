import os
from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator

from backend.db import engine, one

Role = Literal["viewer", "operator", "approver", "admin"]
hasher = PasswordHasher()
dummy = hasher.hash(os.urandom(32))
bearer = HTTPBearer(auto_error=False)


class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=160, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.lower()


def secret():
    value = os.environ.get("JWT_SECRET", "")
    if len(value) < 32:
        raise RuntimeError("Generate .env with python scripts/configure.py")
    return value


def token(email):
    return jwt.encode(
        {"sub": email, "iss": "autoflow", "exp": datetime.now(UTC) + timedelta(minutes=45)},
        secret(),
        algorithm="HS256",
    )


def authenticate(creds):
    with engine.connect() as db:
        user = one(db, "SELECT * FROM users WHERE email=:e", e=creds.email)
    try:
        hasher.verify(user["hash"] if user else dummy, creds.password)
    except VerificationError:
        raise HTTPException(401, "Invalid credentials") from None
    if not user:
        raise HTTPException(401, "Invalid credentials")
    return user


def current(header: HTTPAuthorizationCredentials | None = Depends(bearer)):
    try:
        email = jwt.decode(
            header.credentials if header else "",
            secret(),
            algorithms=["HS256"],
            issuer="autoflow",
            options={"require": ["exp", "sub"]},
        )["sub"]
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Sign in to continue") from None
    with engine.connect() as db:
        user = one(db, "SELECT email,role FROM users WHERE email=:e", e=email)
    if not user:
        raise HTTPException(401, "Account unavailable")
    return user


def roles(*allowed):
    def check(user=Depends(current)):
        if user["role"] not in allowed:
            raise HTTPException(403, "Your role lacks permission")
        return user

    return check
