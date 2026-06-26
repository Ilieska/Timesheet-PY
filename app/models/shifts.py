from datetime import time
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.users import User


class UserShift(str, Enum):
    FIRST = "first"
    SECOND = "second"
    THIRD = "third"


class Shift(Base):
    __tablename__ = "shifts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    shift: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=UserShift.FIRST.value,
    )

    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)

    users: Mapped[list["User"]] = relationship("User", back_populates="shift")
