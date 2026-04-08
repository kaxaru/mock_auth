import hashlib
from datetime import UTC, datetime


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def _utcnow() -> datetime:
    return datetime.now(UTC)

def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value

def _payload_expiration(payload: dict) -> datetime:
    exp = payload["exp"]
    if isinstance(exp, datetime):
        return _as_utc(exp)
    return datetime.fromtimestamp(exp, tz=UTC)