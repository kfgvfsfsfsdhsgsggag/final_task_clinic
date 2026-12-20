import asyncio
import hashlib
from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.config import settings
from app.exceptions.errors import Unauthorized


async def hash_password(password: str) -> str:
    return (
        await asyncio.to_thread(bcrypt.hashpw, password.encode(), bcrypt.gensalt())
    ).decode()


async def verify_password(password: str, hashed: str) -> bool:
    return await asyncio.to_thread(bcrypt.checkpw, password.encode(), hashed.encode())


def create_access_token(user_id: int) -> str:
    payload = {"sub": str(user_id), "exp": datetime.now(UTC) + timedelta(minutes=30)}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_access_token(token: str) -> int:
    try:
        data = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
        return int(data["sub"])
    except (jwt.InvalidTokenError, ValueError) as exc:
        raise Unauthorized() from exc


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
