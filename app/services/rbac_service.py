import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core import (
    BadRequestError,
    ConfigurationError,
    ConflictError,
    NotFoundError,
    Role_config,
)
from app.crud import (
    add_role_permission as crud_add_role_permission,
)
from app.crud import (
    create_permission as crud_create_permission,
)
from app.crud import (
    create_role as crud_create_role,
)
from app.crud import (
    delete_role as crud_delete_role,
)
from app.crud import (
    get_permission_by_codename,
    get_permission_by_id,
    get_role_by_id,
    get_role_by_name,
    get_role_permission,
    get_user_by_id,
)
from app.crud import (
    list_permissions as crud_list_permissions,
)
from app.crud import (
    list_role_permissions as crud_list_role_permissions,
)
from app.crud import (
    list_roles as crud_list_roles,
)
from app.crud import (
    remove_role_permission as crud_remove_role_permission,
)
from app.models import Permission, Role, RolePermission, User
from app.schemas import RoleUpdate


async def list_roles(db: AsyncSession) -> list[Role]:
    return await crud_list_roles(db)

async def create_role(
    db: AsyncSession,
    *,
    name: str,
    description: str | None = None,
) -> Role:
    existing_role = await get_role_by_name(db, name)
    if existing_role is not None:
        raise ConflictError("Role already exists")

    role = await crud_create_role(db, name=name, description=description)
    await db.commit()
    await db.refresh(role)
    return role


async def update_role(
    db: AsyncSession,
    *,
    role_id: uuid.UUID,
    data: RoleUpdate,
) -> Role:
    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")

    if data.name and data.name != role.name:
        existing_role = await get_role_by_name(db, data.name)
        if existing_role is not None:
            raise ConflictError("Role already exists")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(role, field, value)
    await db.commit()
    await db.refresh(role)
    return role


async def delete_role(
    db: AsyncSession,
    *,
    role_id: uuid.UUID,
) -> None:
    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")

    if Role_config.is_system(role.name):
        raise BadRequestError(f"Cannot delete system role '{role.name}'")

    await crud_delete_role(db, role)
    await db.commit()


async def list_role_permissions(db: AsyncSession, role_id: uuid.UUID) -> list[RolePermission]:
    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")
    return await crud_list_role_permissions(db, role_id)


async def add_role_permission(
    db: AsyncSession, *, role_id: uuid.UUID, permission_id: uuid.UUID
) -> RolePermission:
    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")

    permission = await get_permission_by_id(db, permission_id)
    if permission is None:
        raise NotFoundError("Permission not found")

    existing = await get_role_permission(db, role_id, permission_id)
    if existing is not None:
        raise ConflictError("Role already has this permission")

    rp = await crud_add_role_permission(db, role_id=role_id, permission_id=permission_id)
    await db.commit()
    return rp


async def remove_role_permission(
    db: AsyncSession, *, role_id: uuid.UUID, permission_id: uuid.UUID
) -> None:
    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")

    rp = await get_role_permission(db, role_id, permission_id)
    if rp is None:
        raise NotFoundError("Permission not assigned to this role")

    await crud_remove_role_permission(db, rp)
    await db.commit()


async def list_permissions(db: AsyncSession) -> list[Permission]:
    return await crud_list_permissions(db)


async def create_permission(
    db: AsyncSession,
    *,
    name: str,
    resource: str,
    action: str,
    codename: str,
) -> Permission:
    existing_permission = await get_permission_by_codename(db, codename)
    if existing_permission is not None:
        raise ConflictError("Permission already exists")

    permission = await crud_create_permission(
        db,
        name=name,
        resource=resource,
        action=action,
        codename=codename,
    )
    await db.commit()
    await db.refresh(permission)
    return permission


async def assign_role_to_user(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    role_id: uuid.UUID,
) -> None:
    user = await get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundError("User not found")

    role = await get_role_by_id(db, role_id)
    if role is None:
        raise NotFoundError("Role not found")

    user.role_id = role.id
    await db.commit()


async def remove_role_from_user(
    db: AsyncSession,
    *,
    user_id: uuid.UUID,
    role_id: uuid.UUID,
) -> None:
    user = await get_user_by_id(db, user_id)
    if user is None:
        raise NotFoundError("User not found")

    if user.role_id != role_id:
        raise BadRequestError("User does not have this role")

    default_role = await get_role_by_name(db, Role_config.register.name)
    if default_role is None:
        raise ConfigurationError(f"Default role '{Role_config.register.name}' is not configured")

    if user.role_id == default_role.id:
        raise BadRequestError("User already has the default role")

    user.role_id = default_role.id
    await db.commit()
