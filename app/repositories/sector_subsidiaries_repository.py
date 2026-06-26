from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.association_tables import sector_subsidiaries


async def sector_has_more_than_one_subsidiary(db: AsyncSession, id: int) -> bool:
    result = await db.execute(
        select(sector_subsidiaries.c.subsidiary_id)
        .where(sector_subsidiaries.c.sector_id == id)
        .limit(2)
    )
    return len(result.scalars().all()) > 1


async def subsidiary_sectors_count(db: AsyncSession, subsidiary_id: int) -> int:
    result = (
        await db.execute(
            select(func.count())
            .select_from(sector_subsidiaries)
            .where(sector_subsidiaries.c.subsidiary_id == subsidiary_id)
        )
    ) or 0
    return result.scalar()
