from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base, DateTimeTZAuto, UUIDPk

if TYPE_CHECKING:
    from app.models.role import Role
    from app.models.token import RefreshToken


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUIDPk]
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    role_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("roles.id", ondelete="RESTRICT"),
    )
    created_at: Mapped[DateTimeTZAuto]
    updated_at: Mapped[DateTimeTZAuto] = mapped_column(onupdate=func.now())

    role: Mapped[Role] = relationship("Role", back_populates="users", lazy="selectin")
    refresh_tokens: Mapped[list[RefreshToken]] = relationship(
        "RefreshToken",
        back_populates="user",
        cascade="all, delete-orphan",
    )
