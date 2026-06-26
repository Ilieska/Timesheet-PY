from math import ceil
from typing import Literal

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.models.sectors import Sector
from app.models.subsidiaries import Subsidiary
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.subsidiaries import SubsidiaryListResponse


async def get_main_subsidiary(db: AsyncSession):
    result = await db.execute(
        select(Subsidiary).where(Subsidiary.parent_id.is_(None)).limit(1)
    )
    return result.scalar_one_or_none()


async def list_subsidiaries(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> SubsidiaryListResponse:
    # search

    query = select(Subsidiary).options(selectinload(Subsidiary.sectors))
    count_query = select(func.count(Subsidiary.id))

    if search and search.strip():
        search_text = f"%{search.strip()}%"
        search_filter = or_(
            Subsidiary.name.ilike(search_text),
            Subsidiary.address.ilike(search_text),
            Subsidiary.email.ilike(search_text),
            Subsidiary.phone_number.ilike(search_text),
            Subsidiary.sectors.any(Sector.name.ilike(search_text)),
        )

        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # sort

    order_column = getattr(Subsidiary, sort_by, Subsidiary.name)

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


async def get_subsidiary_by_id(db: AsyncSession, id: int) -> Subsidiary | None:
    return await db.get(Subsidiary, id)


async def get_subsidiaries_by_ids(
    db: AsyncSession,
    ids: list[int],
) -> list[Subsidiary]:
    result = await db.execute(select(Subsidiary).where(Subsidiary.id.in_(ids)))
    return result.scalars().all()


async def create_subsidiary(
    db: AsyncSession,
    data: dict,
) -> Subsidiary:

    subsidiary = Subsidiary(**data)

    db.add(subsidiary)

    await db.commit()
    await db.refresh(subsidiary)
    return subsidiary


async def update_subsidiary(
    db: AsyncSession,
    id: int,
    data: dict,
) -> Subsidiary | None:

    subsidiary_to_update = await db.get(Subsidiary, id)

    if subsidiary_to_update is None:
        return None

    for key, value in data.items():
        if hasattr(subsidiary_to_update, key):
            setattr(subsidiary_to_update, key, value)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    await db.refresh(subsidiary_to_update)
    return subsidiary_to_update


async def delete_subsidiary(db: AsyncSession, id: int) -> Subsidiary | None:

    subsidiary_to_delete = await db.get(Subsidiary, id)

    if subsidiary_to_delete is None:
        return None

    await db.delete(subsidiary_to_delete)
    await db.commit()

    return subsidiary_to_delete
