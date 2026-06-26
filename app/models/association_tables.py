from sqlalchemy import Column, ForeignKey, Table

from app.models.base import Base

sector_subsidiaries = Table(
    "sector_subsidiaries",
    Base.metadata,
    Column("sector_id", ForeignKey("sectors.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "subsidiary_id",
        ForeignKey("subsidiaries.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
)
