from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db import Base, UUIDPk

if TYPE_CHECKING:
    from app.models.associations import RolePermission


class Permission(Base):
    __tablename__ = "permissions"

    id: Mapped[UUIDPk]
    name: Mapped[str] = mapped_column(String(100))
    resource: Mapped[str] = mapped_column(String(100), index=True)
    action: Mapped[str] = mapped_column(String(50))
    codename: Mapped[str] = mapped_column(String(100), unique=True)

    roles: Mapped[list[RolePermission]] = relationship(
        "RolePermission",
        back_populates="permission",
    )
