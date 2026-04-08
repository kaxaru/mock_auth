from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core import AppError
from app.routers import admin, auth, business, users

# from collections.abc import AsyncIterator
# from contextlib import asynccontextmanager
# from .db import init_db

# @asynccontextmanager
# async def lifespan(app: FastAPI) -> AsyncIterator[None]:
#     await init_db()
#     yield

app = FastAPI(title="Auth & RBAC API")

@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )

for r_name in [auth, users, admin, business]:
    app.include_router(r_name.router)
