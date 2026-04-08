import uuid
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.jwt import validate_access_token
from app.crud.user import get_user_by_id
from app.models import User
from db import get_db

BearerCredentialsDep = Annotated[
    HTTPAuthorizationCredentials,
    Depends(HTTPBearer()),
]
DbDep = Annotated[AsyncSession, Depends(get_db)]


def _get_user_permissions(user: User) -> set[str]:
    return {role_permission.permission.codename for role_permission in user.role.permissions}


async def get_current_user(
    credentials: BearerCredentialsDep,
    db: DbDep,
) -> User:
    payload = await validate_access_token(credentials.credentials, db)
    user_id = uuid.UUID(payload["sub"])
    user = await get_user_by_id(db, user_id, with_permissions=True)
    if user is None:
        raise AuthenticationError("User not found")
    if not user.is_active:
        raise PermissionDeniedError("User is inactive")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_permission(codename: str) -> Callable[[User], Awaitable[User]]:
    async def _check(user: CurrentUserDep) -> User:
        if codename not in _get_user_permissions(user):
            raise PermissionDeniedError(f"Permission denied: '{codename}' required")
        return user

    return _check
