from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.dependencies import get_current_admin
from app.db.session import get_db
from app.models.users import User
from app.schemas.sectors import (
    SectorCreate,
    SectorListResponse,
    SectorRead,
    SectorUpdate,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.users import UserRead
from app.services.sectors import (
    add_sector,
    list_sectors,
    update_sector,
    delete_sector,
)
from app.services.users import get_all_employees_by_sector

router = APIRouter(prefix="/sectors", tags=["sectors"])


@router.get("/read", response_model=SectorListResponse)
async def get_sectors(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    search: str | None = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = Query("asc"),
):
    return await list_sectors(
        db=db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


@router.post("/add", status_code=status.HTTP_201_CREATED)
async def add_new_sector(
    sector: SectorCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    created = await add_sector(db, sector)
    return created


@router.put("/edit/{id}", response_model=SectorRead)
async def edit_sector(
    id: int,
    sector: SectorUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    updated = await update_sector(db, id, sector)

    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sector not found",
        )

    return updated


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def erase_sector(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):

    deleted = await delete_sector(db, id)

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sector not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{id}/users", response_model=list[UserRead])
async def get_sector_users(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    search: str | None = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = Query("asc"),
):
    return await get_all_employees_by_sector(
        db=db,
        sector_id=id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )
