from math import ceil
from typing import Literal

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.sectors import Sector
from app.models.subsidiaries import Subsidiary
from app.models.users import User
from app.schemas.users import EmployeesListResponse
from app.utils.normalizers import normalize_email


def _employee_query():
    return select(User).options(
        selectinload(User.sector),
        selectinload(User.subsidiary),
    )


async def update_signature_url(
    db: AsyncSession,
    employee: User,
    signature_url: str,
) -> User:
    employee.signature_url = signature_url

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    await db.refresh(employee)

    return employee


async def update_employee_status(
    db: AsyncSession,
    employee: User,
    is_active: bool,
) -> User:
    employee.is_active = is_active

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    await db.refresh(employee)

    return employee


async def count_users_by_sector(db: AsyncSession, sector_id: int) -> int:
    result = await db.scalar(
        select(func.count(User.id)).where(User.sector_id == sector_id)
    )
    return result or 0


async def count_shifts_by_sector(
    db: AsyncSession,
    sector_id: int,
) -> int:
    result = await db.scalar(
        select(func.count(func.distinct(User.shift_id))).where(
            User.sector_id == sector_id
        )
    )

    return result or 0


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, user_email: str) -> User | None:
    normalized_email = normalize_email(user_email)

    result = await db.execute(select(User).where(User.email == normalized_email))
    return result.scalar_one_or_none()


async def get_all_users(db: AsyncSession) -> list[User]:

    query = select(User).options(
        selectinload(User.subsidiary),
        selectinload(User.sector),
        selectinload(User.shift),
    )

    result = await db.execute(query)
    return result.scalars().all()


async def list_users(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["first_name"] = "first_name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> EmployeesListResponse:
    # search

    query = select(User).options(
        selectinload(User.subsidiary),
        selectinload(User.sector),
        selectinload(User.shift),
    )

    count_query = select(func.count(User.id))

    if search and search.strip():
        search_text = f"%{search.strip()}%"
        search_filter = or_(
            User.first_name.ilike(search_text),
            User.last_name.ilike(search_text),
            User.sector.has(Sector.name.ilike(search_text)),
            User.subsidiary.has(Subsidiary.name.ilike(search_text)),
        )

        query = query.where(search_filter)
        count_query = count_query.where(search_filter)

    # sort

    order_column = getattr(User, sort_by, User.first_name)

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


async def list_users_by_sector(
    db: AsyncSession,
    sector_id: int,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["first_name"] = "first_name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> list[User]:
    # search

    query = select(User).options(
        selectinload(User.subsidiary),
        selectinload(User.sector),
        selectinload(User.shift),
    )

    if sector_id is not None:
        query = query.where(User.sector_id == sector_id)

    if search and search.strip():
        search_text = f"%{search.strip()}%"
        query = query.where(
            or_(
                User.first_name.ilike(search_text),
                User.last_name.ilike(search_text),
                User.sector.has(Sector.name.ilike(search_text)),
                User.subsidiary.has(Subsidiary.name.ilike(search_text)),
            )
        )

    # sort

    order_column = getattr(User, sort_by, User.first_name)

    if sort_direction == "desc":
        query = query.order_by(desc(order_column))
    else:
        query = query.order_by(asc(order_column))

    query = query.offset(offset).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()


async def update_user_password(
    db: AsyncSession, user: User, new_password_hash: str
) -> User:
    user.password_hash = new_password_hash

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


async def add_employee(
    db: AsyncSession,
    data: dict,
) -> User:

    employee = User(**data)
    db.add(employee)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    await db.refresh(employee)
    result = await db.execute(_employee_query().where(User.id == employee.id))
    return result.scalar_one()


async def update_employee(
    db: AsyncSession,
    employee: User,
    data: dict,
) -> User:
    for key, value in data.items():
        setattr(employee, key, value)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise

    result = await db.execute(_employee_query().where(User.id == employee.id))
    return result.scalar_one()


async def delete_employee(db: AsyncSession, id: int) -> User | None:

    employee_to_delete = await db.get(User, id)

    if employee_to_delete is None:
        return None

    await db.delete(employee_to_delete)
    await db.commit()

    return employee_to_delete
