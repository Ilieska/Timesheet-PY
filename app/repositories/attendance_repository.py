from datetime import date, datetime, timedelta, timezone
from math import ceil
from typing import Literal

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.attendance import Attendance
from sqlalchemy.exc import IntegrityError

from app.models.users import User


async def get_attendances_by_user(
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
    # search

    query = select(Attendance).options(selectinload(Attendance.user))
    count_query = select(func.count(Attendance.id))

    if search and search.strip():
        search_text = f"%{search.strip()}%"
        search_filter = or_(
            Attendance.check_in_time.ilike(search_text),
            Attendance.check_out_time.ilike(search_text),
        )

        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    if user_id is not None:
        query = query.where(Attendance.user_id == user_id)
        count_query = count_query.where(Attendance.user_id == user_id)

    if from_date:
        query = query.where(Attendance.check_in_time >= from_date)
        count_query = count_query.where(Attendance.check_in_time >= from_date)

    if to_date:
        query = query.where(Attendance.check_in_time <= to_date)
        count_query = count_query.where(Attendance.check_in_time <= to_date)

    # sort

    order_column = getattr(Attendance, sort_by, Attendance.check_in_time)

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


async def get_open_attendance_by_user_id(
    db: AsyncSession, user_id: int
) -> Attendance | None:
    result = await db.execute(
        select(Attendance)
        .where(Attendance.user_id == user_id, Attendance.check_out_time.is_(None))
        .order_by(Attendance.check_in_time.desc())
    )

    return result.scalars().first()


async def get_all_attendances(
    db: AsyncSession,
) -> list[Attendance]:
    result = await db.execute(
        select(Attendance).order_by(Attendance.check_in_time.desc())
    )

    return result.scalars().all()


async def get_auto_checkin_users(db: AsyncSession) -> list[User]:
    result = await db.execute(
        select(User)
        .options(selectinload(User.shift))
        .where(
            User.auto_attendance.is_(True),
            User.shift_id.is_not(None),
            User.is_active.is_(True),
        )
    )

    return result.scalars().all()


async def get_attendance_for_user_on_date(
    db: AsyncSession,
    user_id: int,
    start_at: datetime,
    end_at: datetime,
) -> Attendance | None:
    result = await db.execute(
        select(Attendance).where(
            Attendance.user_id == user_id,
            Attendance.check_in_time >= start_at,
            Attendance.check_in_time < end_at,
        )
    )

    return result.scalars().first()


async def create_check_in(
    db: AsyncSession,
    user_id: int,
    shift_id: int | None,
) -> Attendance | None:
    check_in_at = datetime.now(timezone.utc)

    attendance = Attendance(
        user_id=user_id,
        shift_id=shift_id,
        check_in_time=check_in_at,
        auto_checkout=check_in_at + timedelta(hours=8),
    )

    db.add(attendance)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        return None

    await db.refresh(attendance)
    return attendance


async def create_check_out(db: AsyncSession, attendance: Attendance) -> Attendance:
    attendance.check_out_time = datetime.now(timezone.utc)

    db.add(attendance)
    await db.commit()
    await db.refresh(attendance)

    return attendance


async def auto_check_out_expired(db: AsyncSession) -> list[Attendance]:
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(Attendance).where(
            Attendance.check_out_time.is_(None),
            Attendance.auto_checkout.is_not(None),
            Attendance.auto_checkout <= now,
        )
    )

    attendances = result.scalars().all()

    for attendance in attendances:
        attendance.check_out_time = attendance.auto_checkout

    if attendances:
        await db.commit()
        for attendance in attendances:
            await db.refresh(attendance)

    return attendances


async def create_auto_check_in(
    db: AsyncSession,
    user_id: int,
    shift_id: int,
    check_in_time: datetime,
    auto_checkout: datetime,
) -> Attendance | None:

    attendance = Attendance(
        user_id=user_id,
        shift_id=shift_id,
        check_in_time=check_in_time,
        auto_checkout=auto_checkout,
        auto_checkin=True,
    )

    db.add(attendance)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        return None

    await db.refresh(attendance)
    return attendance
