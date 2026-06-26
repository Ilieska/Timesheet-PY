from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.users import User
from app.schemas.attendance import AttendanceRead, UserAttendanceState
from sqlalchemy.ext.asyncio import AsyncSession
import app.services.attendance as attendance_service

router = APIRouter(prefix="/attendance", tags=["attendance"])


@router.post(
    "/check-in",
    response_model=AttendanceRead,
    status_code=status.HTTP_201_CREATED,
)
async def check_in(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attendance = await attendance_service.check_in(db, current_user)

    if attendance is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already checked in",
        )

    return attendance


@router.post("/check-out", response_model=AttendanceRead)
async def check_out(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attendance = await attendance_service.check_out(db, current_user.id)

    if attendance is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User does not have an active check-in",
        )

    return attendance


@router.get("/state", response_model=AttendanceRead)
async def attendance_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attendance = await attendance_service.attendance_state(db, current_user.id)

    if attendance is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active attendance found",
        )

    return attendance


@router.get("/states", response_model=list[UserAttendanceState])
async def attendances_state(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    attendances = await attendance_service.all_users_state(db)

    if attendances is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active attendances found",
        )

    return attendances
