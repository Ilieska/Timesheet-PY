from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Response,
    UploadFile,
    status,
)

from app.api.dependencies import get_current_admin
from app.db.session import get_db
from app.models.users import User
from app.schemas.users import (
    EmployeesListResponse,
    UserCreate,
    UserCreateResponse,
    UserDeactivate,
    UserDeactivateResponse,
    UserRead,
    UserUpdate,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.users import (
    add_employee,
    delete_employee,
    get_all_employees,
    status_employee_func,
    update_employee,
)

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("/read", response_model=EmployeesListResponse)
async def get_employees(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    search: str | None = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: Literal["first_name", "last_name"] = "first_name",
    sort_direction: Literal["asc", "desc"] = Query("asc"),
):
    return await get_all_employees(
        db=db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


@router.post(
    "/add", response_model=UserCreateResponse, status_code=status.HTTP_201_CREATED
)
async def add_new_employee(
    employee: UserCreate = Depends(UserCreate.as_form),
    signature: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    created = await add_employee(
        db=db,
        employee=employee,
        signature=signature,
    )
    return created


@router.put("/edit/{id}", response_model=UserRead)
async def edit_employee(
    id: int,
    employee: UserUpdate = Depends(UserUpdate.as_form),
    signature: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    updated = await update_employee(
        db=db,
        id=id,
        employee=employee,
        signature=signature,
    )

    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    return updated


@router.delete("/delete/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def erase_employee(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):

    deleted = await delete_employee(db, id)

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/deactivate/{id}", response_model=UserDeactivateResponse)
async def set_as_inactive(
    id: int,
    employee: UserDeactivate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
):
    deactivated = await status_employee_func(db, id, employee)

    if deactivated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    return deactivated


# @router.post("/signature", response_model=SignatureUploadResponse)
# async def upload_user_signature(
#     id: int,
#     file: UploadFile = File(...),
#     db: AsyncSession = Depends(get_db),
#     current_user: User = Depends(get_current_admin),
# ):
#     uploaded = await upload_signature(
#         db=db,
#         id=id,
#         file=file,
#     )

#     if uploaded is None:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Employee not found",
#         )

#     return uploaded
