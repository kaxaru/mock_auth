import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Permission


async def get_permission_by_id(db: AsyncSession, permission_id: uuid.UUID) -> Permission | None:
    stmt = select(Permission).where(Permission.id == permission_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_permissions(db: AsyncSession) -> list[Permission]:
    stmt = select(Permission).order_by(Permission.resource, Permission.action)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_permission_by_codename(
    db: AsyncSession,
    codename: str,
) -> Permission | None:
    stmt = select(Permission).where(Permission.codename == codename)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_permission(
    db: AsyncSession,
    *,
    name: str,
    resource: str,
    action: str,
    codename: str,
) -> Permission:
    permission = Permission(
        name=name,
        resource=resource,
        action=action,
        codename=codename,
    )
    db.add(permission)
    await db.flush()
    return permission
