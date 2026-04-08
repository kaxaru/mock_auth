import uuid
from collections.abc import AsyncIterator
from datetime import datetime
from typing import Annotated

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, mapped_column

from config import settings

UUIDPk = Annotated[
    uuid.UUID,
    mapped_column(Uuid, primary_key=True, default=uuid.uuid4),
]
DateTimeTZ = Annotated[datetime, mapped_column(DateTime(timezone=True))]
DateTimeTZAuto = Annotated[
    datetime,
    mapped_column(DateTime(timezone=True), server_default=func.now()),
]

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_size=5,
    max_overflow=10,
)

Session = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    repr_cols_num: int = 3
    repr_cols: frozenset[str] = frozenset()

    def __repr__(self) -> str:
        cols = []
        for idx, col in enumerate(self.__table__.columns.keys()):
            if col in self.repr_cols or idx < self.repr_cols_num:
                cols.append(f"{col}={getattr(self, col)}")

        return f"<{self.__class__.__name__}> --> {', '.join(cols)}"


async def get_db() -> AsyncIterator[AsyncSession]:
    async with Session() as db:
        yield db


# async def init_db() -> None:
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
