import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import require_permission
from app.models import User
from app.schemas import (
    AssignPermissionDTO,
    AssignRoleDTO,
    PermissionCreate,
    PermissionRead,
    RoleCreate,
    RoleRead,
    RoleUpdate,
    UserRead,
)
from app.services import activate_user as svc_activate_user
from app.services import add_role_permission as svc_add_role_permission
from app.services import assign_role_to_user, remove_role_from_user
from app.services import create_permission as svc_create_permission
from app.services import create_role as svc_create_role
from app.services import delete_role as svc_delete_role
from app.services import list_permissions as svc_list_permissions
from app.services import list_role_permissions as svc_list_role_permissions
from app.services import list_roles as svc_list_roles
from app.services import remove_role_permission as svc_remove_role_permission
from app.services import update_role as svc_update_role
from db import get_db

router = APIRouter(prefix="/admin", tags=["admin"])

AdminDep = Annotated[User, Depends(require_permission("admin:access"))]
DbDep = Annotated[AsyncSession, Depends(get_db)]


@router.get("/roles", response_model=list[RoleRead], status_code=status.HTTP_200_OK)
async def list_roles(db: DbDep, _: AdminDep):
    return await svc_list_roles(db)


@router.post("/roles", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role(body: RoleCreate, db: DbDep, _: AdminDep):
    return await svc_create_role(db, **body.model_dump())


@router.patch("/roles/{role_id}", response_model=RoleRead, status_code=status.HTTP_200_OK)
async def update_role(role_id: uuid.UUID, body: RoleUpdate, db: DbDep, _: AdminDep):
    return await svc_update_role(db, role_id=role_id, data=body)


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(role_id: uuid.UUID, db: DbDep, _: AdminDep):
    await svc_delete_role(db, role_id=role_id)


@router.get("/permissions", response_model=list[PermissionRead], status_code=status.HTTP_200_OK)
async def list_permissions(db: DbDep, _: AdminDep):
    return await svc_list_permissions(db)


@router.post(
    "/permissions",
    response_model=PermissionRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_permission(body: PermissionCreate, db: DbDep, _: AdminDep):
    return await svc_create_permission(db, **body.model_dump())


@router.patch(
    "/users/{user_id}/activate",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
)
async def activate_user(user_id: uuid.UUID, db: DbDep, _: AdminDep):
    return await svc_activate_user(db, user_id=user_id)


@router.post("/users/{user_id}/roles", status_code=status.HTTP_204_NO_CONTENT)
async def assign_role(user_id: uuid.UUID, body: AssignRoleDTO, db: DbDep, _: AdminDep):
    await assign_role_to_user(db, user_id=user_id, role_id=body.role_id)


@router.delete("/users/{user_id}/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_role(user_id: uuid.UUID, role_id: uuid.UUID, db: DbDep, _: AdminDep):
    await remove_role_from_user(db, user_id=user_id, role_id=role_id)


@router.get(
    "/roles/{role_id}/permissions",
    response_model=list[PermissionRead],
    status_code=status.HTTP_200_OK,
)
async def list_role_permissions(role_id: uuid.UUID, db: DbDep, _: AdminDep):
    return await svc_list_role_permissions(db, role_id)


@router.post("/roles/{role_id}/permissions", status_code=status.HTTP_204_NO_CONTENT)
async def add_role_permission(
    role_id: uuid.UUID,
    body: AssignPermissionDTO,
    db: DbDep,
    _: AdminDep,
):
    await svc_add_role_permission(
        db,
        role_id=role_id,
        permission_id=body.permission_id,
    )


@router.delete(
    "/roles/{role_id}/permissions/{permission_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def remove_role_permission(
    role_id: uuid.UUID,
    permission_id: uuid.UUID,
    db: DbDep,
    _: AdminDep,
):
    await svc_remove_role_permission(
        db,
        role_id=role_id,
        permission_id=permission_id,
    )
