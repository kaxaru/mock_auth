import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError

sys.path.insert(0, str(Path(__file__).parents[2]))

from app.core import Role_config, create_hash
from app.models import Permission, Role, RolePermission, User
from db import Session

LOCK_TIMEOUT = "3s"
STATEMENT_TIMEOUT = "30s"

@dataclass(frozen=True)
class RoleSeedDTO:
    name: str
    description: str | None = None

@dataclass(frozen=True)
class PermissionSeedDTO:
    name: str
    resource: str
    action: str
    codename: str

@dataclass(frozen=True)
class UserSeedDTO:
    first_name: str
    last_name: str
    email: str
    password: str
    role: str

MANAGER_ROLE = "manager"

ROLES: list[RoleSeedDTO] = [
    RoleSeedDTO(name=Role_config.admin.name, description="Full access"),
    RoleSeedDTO(name=Role_config.register.name, description="Default role for registered users"),
    RoleSeedDTO(name=MANAGER_ROLE, description="Access to orders and reports"),
]

PERMISSIONS: list[PermissionSeedDTO] = [
    PermissionSeedDTO(
        name="Admin access",
        resource="admin",
        action="access",
        codename="admin:access",
    ),
    PermissionSeedDTO(
        name="View orders",
        resource="orders",
        action="view",
        codename="orders:view",
    ),
    PermissionSeedDTO(
        name="Create orders",
        resource="orders",
        action="create",
        codename="orders:create",
    ),
    PermissionSeedDTO(
        name="Edit orders",
        resource="orders",
        action="edit",
        codename="orders:edit",
    ),
    PermissionSeedDTO(
        name="Delete orders",
        resource="orders",
        action="delete",
        codename="orders:delete",
    ),
    PermissionSeedDTO(
        name="View reports",
        resource="reports",
        action="view",
        codename="reports:view",
    ),
    PermissionSeedDTO(
        name="View documents",
        resource="documents",
        action="view",
        codename="documents:view",
    ),
    PermissionSeedDTO(
        name="Delete documents",
        resource="documents",
        action="delete",
        codename="documents:delete",
    ),
]

ROLE_PERMISSIONS: dict[str, list[str]] = {
    Role_config.admin.name: [permission.codename for permission in PERMISSIONS],
    MANAGER_ROLE: ["orders:view", "orders:create", "reports:view"],
    Role_config.register.name: ["orders:view", "documents:view"],
}

USERS: list[UserSeedDTO] = [
    UserSeedDTO(
        first_name="Admin",
        last_name="Admin",
        email="admin@test.com",
        password="admin123",
        role=Role_config.admin.name,
    ),
    UserSeedDTO(
        first_name="Manager",
        last_name="Manager",
        email="manager@test.com",
        password="manager123",
        role=MANAGER_ROLE,
    ),
    UserSeedDTO(
        first_name="User",
        last_name="User",
        email="user@test.com",
        password="user123",
        role=Role_config.register.name,
    ),
]

async def _configure_session_timeouts(db) -> None:
    await db.execute(text(f"SET lock_timeout = '{LOCK_TIMEOUT}'"))
    await db.execute(text(f"SET statement_timeout = '{STATEMENT_TIMEOUT}'"))

async def _get_or_create_role(db, role_dto: RoleSeedDTO) -> Role:
    result = await db.execute(select(Role).where(Role.name == role_dto.name))
    role = result.scalar_one_or_none()
    if role is not None:
        print(f"[=] Role exists: {role.name}")
        return role

    print(f"[*] Creating role: {role_dto.name}")
    role = Role(name=role_dto.name, description=role_dto.description)
    db.add(role)
    await db.flush()
    await db.commit()
    print(f"[+] Role: {role.name}")
    return role

async def _get_or_create_permission(
    db,
    permission_dto: PermissionSeedDTO,
) -> Permission:
    result = await db.execute(
        select(Permission).where(Permission.codename == permission_dto.codename)
    )
    permission = result.scalar_one_or_none()
    if permission is not None:
        print(f"[=] Permission exists: {permission.codename}")
        return permission

    print(f"[*] Creating permission: {permission_dto.codename}")
    permission = Permission(
        name=permission_dto.name,
        resource=permission_dto.resource,
        action=permission_dto.action,
        codename=permission_dto.codename,
    )
    db.add(permission)
    await db.flush()
    await db.commit()
    print(f"[+] Permission: {permission.codename}")
    return permission

async def _ensure_role_permissions(
    db,
    *,
    role_map: dict[str, Role],
    permission_map: dict[str, Permission],
) -> None:
    for role_name, codenames in ROLE_PERMISSIONS.items():
        role = role_map[role_name]
        existing_result = await db.execute(
            select(RolePermission).where(RolePermission.role_id == role.id)
        )
        existing_perm_ids = {
            role_permission.permission_id
            for role_permission in existing_result.scalars().all()
        }

        added = False
        for codename in codenames:
            permission = permission_map[codename]
            if permission.id in existing_perm_ids:
                continue

            db.add(
                RolePermission(
                    role_id=role.id,
                    permission_id=permission.id,
                )
            )
            added = True
            print(f"[+] {role_name} <- {codename}")

        if added:
            await db.commit()

async def _ensure_users(db, role_map: dict[str, Role]) -> None:
    for user_dto in USERS:
        result = await db.execute(select(User).where(User.email == user_dto.email))
        if result.scalar_one_or_none() is not None:
            print(f"[=] User exists: {user_dto.email}")
            continue

        role = role_map[user_dto.role]
        user = User(
            first_name=user_dto.first_name,
            last_name=user_dto.last_name,
            middle_name=None,
            email=user_dto.email,
            password_hash=create_hash(user_dto.password),
            role_id=role.id,
        )
        db.add(user)
        await db.flush()
        await db.commit()
        print(f"[+] User: {user.email} ({user_dto.role})")

async def seed() -> None:
    async with Session() as db:
        await _configure_session_timeouts(db)

        try:
            role_map = {
                role.name: await _get_or_create_role(db, role)
                for role in ROLES
            }

            permission_map = {
                permission.codename: await _get_or_create_permission(db, permission)
                for permission in PERMISSIONS
            }

            await _ensure_role_permissions(
                db,
                role_map=role_map,
                permission_map=permission_map,
            )
            await _ensure_users(db, role_map)
        except DBAPIError:
            await db.rollback()
            raise

        print("\nDone.")

if __name__ == "__main__":
    asyncio.run(seed())
