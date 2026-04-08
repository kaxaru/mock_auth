import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Role, RolePermission


async def list_roles(db: AsyncSession) -> list[Role]:
    stmt = select(Role).order_by(Role.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_role_by_id(db: AsyncSession, role_id: uuid.UUID) -> Role | None:
    stmt = select(Role).where(Role.id == role_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_role_by_name(db: AsyncSession, name: str) -> Role | None:
    stmt = select(Role).where(Role.name == name)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_role(
    db: AsyncSession,
    *,
    name: str,
    description: str | None = None,
) -> Role:
    role = Role(name=name, description=description)
    db.add(role)
    await db.flush()
    return role


async def delete_role(db: AsyncSession, role: Role) -> None:
    await db.delete(role)


async def get_role_permission(
    db: AsyncSession, role_id: uuid.UUID, permission_id: uuid.UUID
) -> RolePermission | None:
    stmt = select(RolePermission).where(
        RolePermission.role_id == role_id,
        RolePermission.permission_id == permission_id,
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def list_role_permissions(db: AsyncSession, role_id: uuid.UUID) -> list[RolePermission]:
    stmt = select(RolePermission).where(RolePermission.role_id == role_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def add_role_permission(
    db: AsyncSession, role_id: uuid.UUID, permission_id: uuid.UUID
) -> RolePermission:
    rp = RolePermission(role_id=role_id, permission_id=permission_id)
    db.add(rp)
    await db.flush()
    return rp


async def remove_role_permission(db: AsyncSession, rp: RolePermission) -> None:
    await db.delete(rp)
