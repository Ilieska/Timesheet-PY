from sqlalchemy.ext.asyncio import AsyncSession
from app.models.shifts import Shift
import app.repositories.shift_repository as repo
from app.exceptions.exceptions import InvalidShiftError


async def _shift_exists(
    db: AsyncSession,
    shift_id: int,
) -> Shift:
    shift = await repo.get_shift_by_id(db, shift_id)

    if shift is None:
        raise InvalidShiftError()

    return shift
