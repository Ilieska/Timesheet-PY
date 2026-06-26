from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession
from app.exceptions.exceptions import (
    InvalidSubsidiaryError,
    NullValueNotAllowedError,
    SubsidiaryHasSectorsError,
)
from app.schemas.subsidiaries import SubsidiaryCreate, SubsidiaryUpdate
import app.repositories.subsidiary_respository as repo
import app.repositories.sector_subsidiaries_repository as sector_subsidiaries_repo


def _unique_ids(ids: list[int]) -> list[int]:
    return list(dict.fromkeys(ids or []))


async def _resolve_subsidiaries_ids(
    db: AsyncSession,
    subsidiary_ids: list[int],
):
    normalized_ids = _unique_ids(subsidiary_ids)

    if not normalized_ids:
        raise InvalidSubsidiaryError()

    subsidiaries = await repo.get_subsidiaries_by_ids(db, normalized_ids)

    if len(subsidiaries) != len(normalized_ids):
        raise InvalidSubsidiaryError()

    subsidiaries_by_id = {subsidiary.id: subsidiary for subsidiary in subsidiaries}
    return [subsidiaries_by_id[id] for id in normalized_ids]


async def _resolve_subsidiary_id(
    db: AsyncSession,
    subsidiary_id: int,
):
    subsidiary = await repo.get_subsidiary_by_id(db, subsidiary_id)

    if subsidiary is None:
        raise InvalidSubsidiaryError()

    return subsidiary


async def list_subsidiaries(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = "asc",
):

    return await repo.list_subsidiaries(
        db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


async def add_subsidiary(db: AsyncSession, subsidiary: SubsidiaryCreate):

    data = subsidiary.model_dump()
    main = await repo.get_main_subsidiary(db)

    if main is None:
        data["parent_id"] = None
    else:
        data["parent_id"] = main.id

    return await repo.create_subsidiary(db, data)


async def update_subsidiary(
    db: AsyncSession,
    id: int,
    subsidiary: SubsidiaryUpdate,
):
    data = subsidiary.model_dump(exclude_unset=True)
    for key, value in data.items():
        if value is None and key not in {"email", "phone_number"}:
            raise NullValueNotAllowedError(key)

    return await repo.update_subsidiary(db, id, data)


async def delete_subsidiary(
    db: AsyncSession,
    id: int,
):
    sectors_count = await sector_subsidiaries_repo.subsidiary_sectors_count(db, id)
    if sectors_count > 0:
        raise SubsidiaryHasSectorsError(sectors_count)

    return await repo.delete_subsidiary(db, id)
