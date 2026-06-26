from datetime import date
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    Query,
)

from app.api.dependencies import get_current_admin
from app.db.session import get_db
from app.models.users import User

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.attendance import AttendanceListResponse

from app.services.attendance import attendances_by_user


router = APIRouter(prefix="/record", tags=["record"])

# Same route as employees for read all


@router.get("/employee/{id}", response_model=AttendanceListResponse)
async def get_record_for_employee(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    search: str | None = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: Literal["check_in_time", "check_out_time"] = "check_in_time",
    sort_direction: Literal["asc", "desc"] = Query("asc"),
    from_date: date | None = None,
    to_date: date | None = None,
):
    return await attendances_by_user(
        db=db,
        user_id=id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
        from_date=from_date,
        to_date=to_date,
    )
