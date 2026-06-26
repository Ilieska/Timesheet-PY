from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.association_tables import sector_subsidiaries

if TYPE_CHECKING:
    from app.models.users import User
    from app.models.sectors import Sector


class Subsidiary(Base):
    __tablename__ = "subsidiaries"
    __table_args__ = (
        UniqueConstraint(
            "name",
            "address",
            name="uq_subsidiary_duplicate",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    name: Mapped[str] = mapped_column(String(30), nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(30), nullable=True)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=True,
        index=True,
    )

    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("subsidiaries.id"),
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

    parent: Mapped[Subsidiary | None] = relationship(
        "Subsidiary",
        remote_side=[id],
        back_populates="children",
    )
    children: Mapped[list[Subsidiary]] = relationship(
        "Subsidiary",
        back_populates="parent",
    )
    users: Mapped[list[User]] = relationship(
        "User",
        back_populates="subsidiary",
    )
    sectors: Mapped[list["Sector"]] = relationship(
        "Sector",
        secondary=sector_subsidiaries,
        back_populates="subsidiaries",
    )
