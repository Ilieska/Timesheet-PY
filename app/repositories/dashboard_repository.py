from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.sectors import Sector
from app.models.subsidiaries import Subsidiary
from app.models.users import User


async def get_users_count(db: AsyncSession) -> int:
    result = await db.execute(select(func.count(User.id))) or 0
    return result.scalar()


async def get_sectors_count(db: AsyncSession) -> int:
    result = await db.execute(select(func.count(Sector.id))) or 0
    return result.scalar()


async def get_subsidiaries_count(db: AsyncSession) -> int:
    result = await db.execute(select(func.count(Subsidiary.id))) or 0
    return result.scalar()
