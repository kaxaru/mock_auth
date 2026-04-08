from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base, DateTimeTZ, DateTimeTZAuto, UUIDPk

if TYPE_CHECKING:
    from app.models.user import User


class TokenBlacklist(Base):
    __tablename__ = "token_blacklist"

    id: Mapped[UUIDPk]
    token_jti: Mapped[str] = mapped_column(String(255), unique=True)
    expired_at: Mapped[DateTimeTZAuto]


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[UUIDPk]
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="CASCADE"),
    )
    token_hash: Mapped[str] = mapped_column(String(255), unique=True)
    expires_at: Mapped[DateTimeTZ]
    created_at: Mapped[DateTimeTZ]

    user: Mapped[User] = relationship("User", back_populates="refresh_tokens")
