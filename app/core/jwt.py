import uuid
from datetime import UTC, datetime, timedelta

import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError
from app.crud import is_token_blacklisted
from config import settings


def _create_token(user_id: str, expires_delta: timedelta, token_type: str) -> tuple[str, str]:
    jti = str(uuid.uuid4())
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "jti": jti,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti

def create_access_token(user_id: str) -> tuple[str, str]:
    return _create_token(
        user_id=user_id,
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        token_type="access",
    )

def create_refresh_token(user_id: str) -> tuple[str, str]:
    return _create_token(
        user_id=user_id,
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        token_type="refresh",
    )

def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])

async def validate_access_token(token: str, db: AsyncSession) -> dict:
    credentials_exception = AuthenticationError("Could not validate credentials")
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError as exc:
        raise AuthenticationError("Token has expired") from exc
    except jwt.PyJWTError as exc:
        raise credentials_exception from exc

    if payload.get("type") != "access":
        raise AuthenticationError("Not access token in type")

    jti = payload.get("jti")
    if not jti:
        raise credentials_exception

    if await is_token_blacklisted(db, jti):
        raise AuthenticationError("Token has been revoked")

    return payload
