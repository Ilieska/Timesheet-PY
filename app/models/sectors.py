from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.association_tables import sector_subsidiaries
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.subsidiaries import Subsidiary
    from app.models.users import User


class Sector(Base):
    __tablename__ = "sectors"
    __table_args__ = (UniqueConstraint("name", name="uq_sector_name"),)

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(30), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    subsidiaries: Mapped[list[Subsidiary]] = relationship(
        "Subsidiary",
        secondary=sector_subsidiaries,
        back_populates="sectors",
    )

    users: Mapped[list[User]] = relationship(
        "User",
        back_populates="sector",
    )
