from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_admin
from app.db.session import get_db
from app.models.users import User
from app.schemas.subsidiaries import (
    SubsidiaryCreate,
    SubsidiaryListResponse,
    SubsidiaryRead,
    SubsidiaryUpdate,
)
from app.services.subsidiaries import (
    add_subsidiary,
    delete_subsidiary,
    list_subsidiaries,
    update_subsidiary,
)

router = APIRouter(prefix="/subsidiaries", tags=["subsidiaries"])


@router.get("/read", response_model=SubsidiaryListResponse)
async def get_subsidiaries(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    search: str | None = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: Literal["name"] = "name",
    sort_direction: Literal["asc", "desc"] = Query("asc"),
):
    return await list_subsidiaries(
        db=db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


@router.post("/add", response_model=SubsidiaryRead, status_code=status.HTTP_201_CREATED)
async def add_new_subsidiary(
    subsidiary: SubsidiaryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    try:
        created = await add_subsidiary(db, subsidiary)
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Subsidiary could not be created because related data is invalid or already exists",
        )

    return created


@router.put("/edit/{id}", response_model=SubsidiaryRead)
async def edit_subsidiary(
    id: int,
    subsidiary: SubsidiaryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    try:
        updated = await update_subsidiary(db, id, subsidiary)

        if updated is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subsidiary not found",
            )

        return updated

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Subsidiary could not be updated because related data is invalid or already exists",
        )


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def erase_subsidiary(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):

    deleted = await delete_subsidiary(db, id)

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subsidiary not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
