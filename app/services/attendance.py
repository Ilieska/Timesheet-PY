from datetime import date, datetime, timedelta, timezone
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.attendance import Attendance
from app.models.users import User
import app.repositories.attendance_repository as repo
import app.repositories.user_repository as user_repo
from app.schemas.attendance import AttendanceReadRecord, UserAttendanceState


def build_shift_checkin_utc(
    shift_start_time,
    shift_end_time,
    now_utc: datetime,
) -> tuple[datetime, datetime]:
    now_utc = now_utc.astimezone(timezone.utc)

    shift_start_utc = datetime.combine(
        now_utc.date(),
        shift_start_time,
        tzinfo=timezone.utc,
    )

    shift_end_utc = datetime.combine(
        now_utc.date(),
        shift_end_time,
        tzinfo=timezone.utc,
    )

    if shift_end_utc <= shift_start_utc:
        shift_end_utc += timedelta(days=1)

    return shift_start_utc, shift_end_utc


async def check_in(db: AsyncSession, user: User) -> Attendance | None:
    open_attendance = await repo.get_open_attendance_by_user_id(db, user.id)

    if open_attendance is not None:
        return None

    return await repo.create_check_in(
        db=db,
        user_id=user.id,
        shift_id=user.shift_id,
    )


async def check_out(db: AsyncSession, user_id: int) -> Attendance | None:
    open_attendance = await repo.get_open_attendance_by_user_id(db, user_id)

    if open_attendance is None:
        return None

    return await repo.create_check_out(db, open_attendance)


async def run_auto_check_out(db: AsyncSession) -> list[Attendance]:
    return await repo.auto_check_out_expired(db)


async def run_auto_check_in(db: AsyncSession) -> list[Attendance]:
    current_time = datetime.now(timezone.utc)

    users = await repo.get_auto_checkin_users(db)
    attendances: list[Attendance] = []

    for user in users:
        shift_start_utc, shift_end_utc = build_shift_checkin_utc(
            shift_start_time=user.shift.start_time,
            shift_end_time=user.shift.end_time,
            now_utc=current_time,
        )

        if current_time < shift_start_utc:
            continue

        if current_time >= shift_end_utc:
            continue

        open_attendance = await repo.get_open_attendance_by_user_id(
            db=db,
            user_id=user.id,
        )
        if open_attendance is not None:
            continue

        existing_attendance = await repo.get_attendance_for_user_on_date(
            db=db,
            user_id=user.id,
            start_at=shift_start_utc,
            end_at=shift_end_utc,
        )
        if existing_attendance is not None:
            continue

        attendance = await repo.create_auto_check_in(
            db=db,
            user_id=user.id,
            shift_id=user.shift_id,
            check_in_time=shift_start_utc,
            auto_checkout=shift_end_utc,
        )

        if attendance is not None:
            attendances.append(attendance)

    return attendances


async def attendance_state(db: AsyncSession, user_id: int) -> Attendance | None:
    open_attendance = await repo.get_open_attendance_by_user_id(db, user_id)
    return open_attendance


async def all_users_state(db: AsyncSession) -> list[UserAttendanceState] | None:
    users = await user_repo.get_all_users(db)
    attendances = await repo.get_all_attendances(db)

    active_user_ids = {
        attendance.user_id
        for attendance in attendances
        if attendance.check_out_time is None
    }

    return [
        UserAttendanceState(
            user_id=user.id,
            is_logged_in=user.id in active_user_ids,
        )
        for user in users
    ]


async def attendances_by_user(
    db: AsyncSession,
    user_id: int,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["check_in_time"] = "check_in_time",
    sort_direction: Literal["asc", "desc"] = "asc",
    from_date: date | None = None,
    to_date: date | None = None,
):
    result = await repo.get_attendances_by_user(
        db,
        user_id=user_id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
        from_date=from_date,
        to_date=to_date,
    )

    attendances = result["data"]

    data = [
        AttendanceReadRecord(
            id=a.id,
            user_id=a.user_id,
            check_in_time=a.check_in_time,
            check_out_time=a.check_out_time,
            auto_checkout=a.auto_checkout,
            worked_hours=await worked_hours_by_user(
                a.check_in_time,
                a.check_out_time,
            ),
            user=a.user,
        )
        for a in attendances
    ]

    return {
        "data": data,
        "total": result["total"],
    }


async def worked_hours_by_user(
    check_in_time: datetime,
    check_out_time: datetime | None,
) -> float | None:

    if check_out_time is None:
        return None

    worked_time = check_out_time - check_in_time

    if worked_time.total_seconds() < 0:
        worked_time = timedelta(0)

    total_seconds = int(worked_time.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60

    return f"{hours:02d}:{minutes:02d}"
