from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.shifts import Shift


async def get_shift_by_id(db: AsyncSession, shift_id: int) -> Shift | None:
    result = await db.execute(select(Shift).where(Shift.id == shift_id))
    return result.scalar_one_or_none()
