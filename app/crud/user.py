import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Load, selectinload

from app.models import Role, RolePermission, User


def _role_permissions_option() -> Load:
    return (
        selectinload(User.role)
        .selectinload(Role.permissions)
        .selectinload(RolePermission.permission)
    )


async def get_user_by_id(
    db: AsyncSession,
    user_id: uuid.UUID,
    *,
    with_permissions: bool = False,
) -> User | None:
    stmt = select(User).where(User.id == user_id)
    if with_permissions:
        stmt = stmt.options(_role_permissions_option())

    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_email(
    db: AsyncSession,
    email: str,
    *,
    with_permissions: bool = False,
) -> User | None:
    stmt = select(User).where(User.email == email)
    if with_permissions:
        stmt = stmt.options(_role_permissions_option())

    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    *,
    first_name: str,
    last_name: str,
    middle_name: str | None,
    email: str,
    password_hash: str,
    role_id: uuid.UUID,
) -> User:
    user = User(
        first_name=first_name,
        last_name=last_name,
        middle_name=middle_name,
        email=email,
        password_hash=password_hash,
        role_id=role_id,
    )
    db.add(user)
    await db.flush()
    return user


