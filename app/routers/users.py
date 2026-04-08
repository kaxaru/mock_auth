from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_current_user
from app.models import User
from app.schemas import UserRead, UserUpdate
from app.services import deactivate_current_user, update_current_user
from db import get_db

router = APIRouter(prefix="/users", tags=["users"])

DbDep = Annotated[AsyncSession, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]
BearerDep = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


@router.get("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
async def get_me(user: CurrentUserDep):
    return user


@router.patch("/me", response_model=UserRead, status_code=status.HTTP_200_OK)
async def update_me(body: UserUpdate, user: CurrentUserDep, db: DbDep):
    return await update_current_user(db, user=user, data=body)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(credentials: BearerDep, user: CurrentUserDep, db: DbDep):
    await deactivate_current_user(db, user=user, access_token=credentials.credentials)
