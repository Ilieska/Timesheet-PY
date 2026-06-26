from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

import app.repositories.sector_respository as sector_repo
import app.repositories.user_repository as user_repo
from app.repositories.sector_subsidiaries_repository import (
    sector_has_more_than_one_subsidiary,
)
from app.exceptions.exceptions import (
    InvalidSectorError,
    InvalidSectorSubsidiaryError,
    NullValueNotAllowedError,
    SectorAlreadyExistsError,
    SectorHasEmployeesError,
    SectorHasSubsidiariesError,
)

from app.schemas.sectors import SectorCreate, SectorRead, SectorReadShifts, SectorUpdate
from app.services.subsidiaries import _resolve_subsidiaries_ids


def _to_read_sector(sector) -> SectorRead:
    return SectorRead(
        id=sector.id,
        name=sector.name,
        subsidiaries=sector.subsidiaries,
        employee_count=len(sector.users),
    )


async def _to_read_sector_with_shifts(
    db: AsyncSession,
    sector,
) -> SectorReadShifts:
    shifts_count = await user_repo.count_shifts_by_sector(
        db,
        sector.id,
    )

    return SectorReadShifts(
        id=sector.id,
        name=sector.name,
        subsidiaries=sector.subsidiaries,
        employee_count=len(sector.users),
        shifts_count=shifts_count,
    )


async def _count_shifts_in_sector(
    db: AsyncSession,
    sector_id: int,
):
    shifts_count = await user_repo.count_shifts_by_sector(db, sector_id)

    if shifts_count is None:
        raise InvalidSectorError()

    return shifts_count


async def _resolve_sector_id(
    db: AsyncSession,
    sector_id: int,
):
    sector = await sector_repo.get_sector_by_id(db, sector_id)

    if sector is None:
        raise InvalidSectorError()

    return sector


async def ensure_sector_in_subsidiary(
    db: AsyncSession,
    sector_id: int,
    subsidiary_id: int,
) -> None:
    sector = await sector_repo.get_sector_by_id(db, sector_id)

    if sector is None:
        raise InvalidSectorError()

    if not any(subsidiary.id == subsidiary_id for subsidiary in sector.subsidiaries):
        raise InvalidSectorSubsidiaryError()


async def list_sectors(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = "asc",
):
    result = await sector_repo.list_sectors(
        db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )

    sectors = result["data"]

    data = [
        await _to_read_sector_with_shifts(
            db,
            sector,
        )
        for sector in sectors
    ]

    return {
        "data": data,
        "total": result["total"],
    }


async def add_sector(db: AsyncSession, sector: SectorCreate) -> SectorRead:
    data = sector.model_dump()

    existing = await sector_repo.sector_exist(db, data["name"])
    if existing:
        raise SectorAlreadyExistsError()

    subsidiary_ids = data.pop("subsidiary_ids")
    data["subsidiaries"] = await _resolve_subsidiaries_ids(
        db,
        subsidiary_ids,
    )

    created = await sector_repo.create_sector(db, data)
    return _to_read_sector(created)


async def update_sector(
    db: AsyncSession,
    id: int,
    sector: SectorUpdate,
) -> SectorRead | None:
    sector_to_update = await sector_repo.get_sector_by_id(db, id)
    if sector_to_update is None:
        return None

    data = sector.model_dump(exclude_unset=True)
    for key, value in data.items():
        if value is None:
            raise NullValueNotAllowedError(key)

    if "name" in data:
        existing = await sector_repo.sector_exist(db, data["name"])
        if existing and existing.id != id:
            raise SectorAlreadyExistsError()

    if "subsidiary_ids" in data:
        subsidiary_ids = data.pop("subsidiary_ids")
        data["subsidiaries"] = await _resolve_subsidiaries_ids(
            db,
            subsidiary_ids,
        )

    updated = await sector_repo.update_sector(db, sector_to_update, data)
    return _to_read_sector(updated)


async def delete_sector(
    db: AsyncSession,
    id: int,
):
    sector_to_delete = await sector_repo.get_sector_by_id(db, id)
    if sector_to_delete is None:
        return None

    employees_count = await user_repo.count_users_by_sector(db, id)
    if employees_count > 0:
        raise SectorHasEmployeesError(employees_count)

    has_more_than_one = await sector_has_more_than_one_subsidiary(db, id)

    if has_more_than_one:
        raise SectorHasSubsidiariesError()

    return await sector_repo.delete_sector(db, id)
