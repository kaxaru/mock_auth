import uuid
from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RefreshToken, TokenBlacklist


async def create_refresh_token_record(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    token_hash: str,
    expires_at: datetime,
    created_at: datetime,
) -> RefreshToken:
    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=expires_at,
        created_at=created_at,
    )
    db.add(refresh_token)
    await db.flush()
    return refresh_token


async def get_refresh_token_by_hash(
    db: AsyncSession,
    token_hash: str,
) -> RefreshToken | None:
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def delete_refresh_token_by_hash(
    db: AsyncSession,
    token_hash: str,
) -> None:
    stmt = delete(RefreshToken).where(RefreshToken.token_hash == token_hash)
    await db.execute(stmt)


async def delete_refresh_token_record(
    db: AsyncSession,
    refresh_token: RefreshToken,
) -> None:
    await db.delete(refresh_token)


async def delete_user_refresh_tokens(
    db: AsyncSession,
    user_id: uuid.UUID,
) -> None:
    stmt = delete(RefreshToken).where(RefreshToken.user_id == user_id)
    await db.execute(stmt)


async def add_token_to_blacklist(
    db: AsyncSession,
    *,
    token_jti: str,
    expired_at: datetime,
) -> TokenBlacklist:
    token = TokenBlacklist(token_jti=token_jti, expired_at=expired_at)
    db.add(token)
    await db.flush()
    return token


async def is_token_blacklisted(
    db: AsyncSession,
    token_jti: str,
) -> bool:
    stmt = select(TokenBlacklist).where(TokenBlacklist.token_jti == token_jti)
    result = await db.execute(stmt)
    return result.scalar_one_or_none() is not None
