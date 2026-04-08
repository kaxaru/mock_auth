import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import NotFoundError
from app.crud import delete_user_refresh_tokens, get_user_by_id
from app.models import User
from app.schemas import UserUpdate
from app.services.auth_service import revoke_access_token


async def update_current_user(
    db: AsyncSession,
    *,
    user: User,
    data: UserUpdate,
) -> User:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return user


async def activate_user(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
) -> User:
    user = await get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundError("User not found")
    user.is_active = True
    await db.commit()
    await db.refresh(user)
    return user


async def deactivate_current_user(
    db: AsyncSession,
    *,
    user: User,
    access_token: str,
) -> None:
    user.is_active = False
    await delete_user_refresh_tokens(db, user.id)
    await revoke_access_token(db, access_token=access_token)
    await db.commit()
