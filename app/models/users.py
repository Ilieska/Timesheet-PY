from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.shifts import Shift

if TYPE_CHECKING:
    from app.models.attendance import Attendance
    from app.models.subsidiaries import Subsidiary
    from app.models.sectors import Sector


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "(role = 'admin' AND subsidiary_id IS NULL AND sector_id IS NULL) "
            "OR "
            "(role = 'user' AND subsidiary_id IS NOT NULL AND sector_id IS NOT NULL)",
            name="ck_users_role_subsidiary_sector",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    first_name: Mapped[str] = mapped_column(String(30), nullable=False)
    last_name: Mapped[str] = mapped_column(String(30), nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(30), nullable=True)
    username: Mapped[str] = mapped_column(String(30), nullable=False)
    signature_url: Mapped[str] = mapped_column(String(255), nullable=False)

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=UserRole.USER.value,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    auto_attendance: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    subsidiary_id: Mapped[int | None] = mapped_column(
        ForeignKey("subsidiaries.id", ondelete="RESTRICT"),
        nullable=True,
    )
    sector_id: Mapped[int | None] = mapped_column(
        ForeignKey("sectors.id", ondelete="RESTRICT"), nullable=True
    )

    shift_id: Mapped[int | None] = mapped_column(
        ForeignKey("shifts.id", ondelete="RESTRICT"),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    subsidiary: Mapped["Subsidiary | None"] = relationship(
        "Subsidiary", back_populates="users"
    )

    attendances: Mapped[list["Attendance"]] = relationship(
        "Attendance", back_populates="user", passive_deletes=True
    )

    sector: Mapped["Sector | None"] = relationship("Sector", back_populates="users")

    shift: Mapped["Shift | None"] = relationship("Shift", back_populates="users")
