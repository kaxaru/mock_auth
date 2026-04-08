from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base, UUIDPk

if TYPE_CHECKING:
    from app.models.associations import RolePermission
    from app.models.user import User


class Role(Base):
    __tablename__ = "roles"

    id: Mapped[UUIDPk]
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)

    users: Mapped[list[User]] = relationship("User", back_populates="role")
    permissions: Mapped[list[RolePermission]] = relationship(
        "RolePermission",
        back_populates="role",
        lazy="selectin",
    )
