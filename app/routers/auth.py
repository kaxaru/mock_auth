from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import AccessTokenDTO, LoginDTO, LogoutDTO, RefreshDTO, RegisterDTO, TokenDTO
from app.services import (
    login_user,
    logout_user,
    refresh_session,
    register_user,
)
from app.services import (
    revoke_all_sessions as revoke_all_user_sessions,
)
from db import get_db

router = APIRouter(prefix="/auth", tags=["auth"])

DbDep = Annotated[AsyncSession, Depends(get_db)]
BearerDep = Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())]


@router.post("/register", response_model=TokenDTO, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterDTO, db: DbDep):
    return await register_user(db, **body.model_dump())


@router.post("/login", response_model=TokenDTO, status_code=status.HTTP_200_OK)
async def login(body: LoginDTO, db: DbDep):
    return await login_user(db, **body.model_dump())


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(body: LogoutDTO, credentials: BearerDep, db: DbDep):
    await logout_user(db, access_token=credentials.credentials, refresh_token=body.refresh_token)


@router.post("/refresh", response_model=AccessTokenDTO, status_code=status.HTTP_200_OK)
async def refresh(body: RefreshDTO, db: DbDep):
    return await refresh_session(db, refresh_token=body.refresh_token)


@router.delete("/sessions", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_all_sessions(credentials: BearerDep, db: DbDep):
    await revoke_all_user_sessions(db, access_token=credentials.credentials)
