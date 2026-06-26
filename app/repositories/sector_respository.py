from math import ceil
from typing import Literal

from sqlalchemy import asc, desc, exists, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.sectors import Sector
from app.models.subsidiaries import Subsidiary
from app.schemas.sectors import SectorListResponse


def _sector_query():
    return select(Sector).options(
        selectinload(Sector.subsidiaries),
        selectinload(Sector.users),
    )


async def sector_has_subsidiaries(db: AsyncSession, id: int) -> bool:
    result = await db.execute(
        select(exists().where(Sector.id == id, Sector.subsidiaries.any()))
    )
    return result.scalar()


async def sector_exist(db: AsyncSession, name: str):
    result = await db.execute(select(Sector).where(Sector.name == name))
    return result.scalar_one_or_none()


async def list_sectors(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> SectorListResponse:
    # search
    query = _sector_query()
    count_query = select(func.count(Sector.id))

    if search and search.strip():
        search_text = f"%{search.strip()}%"
        search_filter = or_(
            Sector.name.ilike(search_text),
            Sector.subsidiaries.any(Subsidiary.name.ilike(search_text)),
        )

        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # sort

    order_column = getattr(Sector, sort_by, Sector.name)

    if sort_direction == "desc":
        query = query.order_by(desc(order_column))
    else:
        query = query.order_by(asc(order_column))

    query = query.offset(offset).limit(limit)

    data_result = await db.execute(query)
    total_items = await db.scalar(count_query)

    total = ceil(total_items / limit) if limit else 0
    # current_page = (offset // limit) + 1 if limit else 1

    return {
        "data": data_result.scalars().all(),
        "total": total or 0,
        # "current_page": current_page or 0,
    }


async def get_sector_by_id(db: AsyncSession, id: int) -> Sector | None:
    result = await db.execute(_sector_query().where(Sector.id == id))
    return result.scalar_one_or_none()


async def get_sectors_by_ids(
    db: AsyncSession,
    ids: list[int],
) -> list[Sector]:
    result = await db.execute(select(Sector).where(Sector.id.in_(ids)))
    return result.scalars().all()


async def create_sector(
    db: AsyncSession,
    data: dict,
) -> Sector:

    sector = Sector(**data)
    db.add(sector)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    result = await db.execute(_sector_query().where(Sector.id == sector.id))
    return result.scalar_one()


async def update_sector(
    db: AsyncSession,
    sector: Sector,
    data: dict,
) -> Sector:
    for key, value in data.items():
        setattr(sector, key, value)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    result = await db.execute(_sector_query().where(Sector.id == sector.id))
    return result.scalar_one()


async def delete_sector(db: AsyncSession, id: int) -> Sector | None:

    sector_to_delete = await db.get(Sector, id)

    if sector_to_delete is None:
        return None

    await db.delete(sector_to_delete)
    await db.commit()

    return sector_to_delete
