import uuid
from datetime import timedelta

import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    AuthenticationError,
    ConfigurationError,
    ConflictError,
    PermissionDeniedError,
    Role_config,
    create_access_token,
    create_hash,
    create_refresh_token,
    decode_token,
    validate_access_token,
    verify_hash,
)
from app.crud import (
    add_token_to_blacklist,
    create_refresh_token_record,
    create_user,
    delete_refresh_token_by_hash,
    delete_refresh_token_record,
    delete_user_refresh_tokens,
    get_refresh_token_by_hash,
    get_role_by_name,
    get_user_by_email,
    get_user_by_id,
)
from app.helpers import _as_utc, _hash_token, _payload_expiration, _utcnow
from app.schemas import AccessTokenDTO, TokenDTO
from config import settings

DEFAULT_ROLE_NAME = Role_config.register.name

async def _open_user_session(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
) -> tuple[str, str]:
    access_token, _ = create_access_token(str(user_id))
    refresh_token, _ = create_refresh_token(str(user_id))
    await create_refresh_token_record(
        db,
        user_id=user_id,
        token_hash=_hash_token(refresh_token),
        expires_at=_utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        created_at=_utcnow(),
    )
    return access_token, refresh_token

async def _close_user_session(
    db: AsyncSession,
    *,
    access_token: str,
    refresh_token: str,
) -> None:
    await revoke_access_token(db, access_token=access_token)
    await delete_refresh_token_by_hash(db, _hash_token(refresh_token))

async def _close_all_user_sessions(
    db: AsyncSession,
    *,
    access_token: str,
) -> None:
    payload = await revoke_access_token(db, access_token=access_token)
    user_id = uuid.UUID(payload["sub"])
    await delete_user_refresh_tokens(db, user_id)

async def _get_default_role_id(db: AsyncSession) -> uuid.UUID:
    role = await get_role_by_name(db, DEFAULT_ROLE_NAME)
    if role is None:
        raise ConfigurationError(
            f"Default role '{DEFAULT_ROLE_NAME}' is not configured"
        )
    return role.id

async def register_user(
    db: AsyncSession,
    *,
    first_name: str,
    last_name: str,
    middle_name: str | None,
    email: str,
    password: str,
) -> TokenDTO:
    if await get_user_by_email(db, email) is not None:
        raise ConflictError("Email already registered")

    user = await create_user(
        db,
        first_name=first_name,
        last_name=last_name,
        middle_name=middle_name,
        email=email,
        password_hash=create_hash(password),
        role_id=await _get_default_role_id(db),
    )
    access_token, refresh_token = await _open_user_session(db, user_id=user.id)
    await db.commit()
    return TokenDTO(access_token=access_token, refresh_token=refresh_token)

async def login_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
) -> TokenDTO:
    user = await get_user_by_email(db, email)
    if user is None or not verify_hash(password, user.password_hash):
        raise AuthenticationError("Invalid credentials")

    if not user.is_active:
        raise PermissionDeniedError("User is inactive")

    access_token, refresh_token = await _open_user_session(db, user_id=user.id)
    await db.commit()
    return TokenDTO(access_token=access_token, refresh_token=refresh_token)

async def revoke_access_token(
    db: AsyncSession,
    *,
    access_token: str,
) -> dict:
    payload = await validate_access_token(access_token, db)
    await add_token_to_blacklist(
        db,
        token_jti=payload["jti"],
        expired_at=_payload_expiration(payload),
    )
    return payload

async def logout_user(
    db: AsyncSession,
    *,
    access_token: str,
    refresh_token: str,
) -> None:
    await _close_user_session(db, access_token=access_token, refresh_token=refresh_token)
    await db.commit()

async def refresh_session(
    db: AsyncSession,
    *,
    refresh_token: str,
) -> AccessTokenDTO:
    credentials_exception = AuthenticationError("Invalid refresh token")

    try:
        payload = decode_token(refresh_token)
    except jwt.PyJWTError as exc:
        raise credentials_exception from exc

    if payload.get("type") != "refresh":
        raise AuthenticationError("Type not refresh token")

    stored_token = await get_refresh_token_by_hash(db, _hash_token(refresh_token))
    if stored_token is None:
        raise credentials_exception

    if _as_utc(stored_token.expires_at) < _utcnow():
        await delete_refresh_token_record(db, stored_token)
        await db.commit()
        raise AuthenticationError("Refresh token expired")

    try:
        user_id = uuid.UUID(payload["sub"])
    except Exception as exc:
        raise credentials_exception from exc

    user = await get_user_by_id(db, user_id)
    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise PermissionDeniedError("User is inactive")

    await delete_refresh_token_record(db, stored_token)
    new_access_token, _ = await _open_user_session(db, user_id=user_id)
    await db.commit()

    return AccessTokenDTO(access_token=new_access_token)

async def revoke_all_sessions(
    db: AsyncSession,
    *,
    access_token: str,
) -> None:
    await _close_all_user_sessions(db, access_token=access_token)
    await db.commit()
