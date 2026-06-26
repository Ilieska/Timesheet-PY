from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.config.security import hash_password
from app.exceptions.exceptions import (
    EmployeeAlreadyExistsError,
    FileTooLarge,
    InvalidImageType,
    NullValueNotAllowedError,
)
from app.models.users import User
import app.repositories.user_repository as repo
from app.schemas.users import (
    SignatureUploadResponse,
    UserCreate,
    UserCreateResponse,
    UserDeactivate,
    UserRead,
    UserUpdate,
)
from app.services.sectors import _resolve_sector_id, ensure_sector_in_subsidiary
from app.services.shifts import _shift_exists
from app.services.subsidiaries import _resolve_subsidiary_id
from app.utils.normalizers import normalize_email

from app.config.config import settings


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    return await repo.get_user_by_id(db, user_id)


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    return await repo.get_user_by_email(db, normalize_email(email))


async def get_all_employees(
    db: AsyncSession,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["first_name"] = "first_name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> list[User] | None:
    return await repo.list_users(
        db,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


async def get_all_employees_by_sector(
    db: AsyncSession,
    sector_id: int,
    search: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: Literal["first_name"] = "first_name",
    sort_direction: Literal["asc", "desc"] = "asc",
) -> list[User] | None:
    return await repo.list_users_by_sector(
        db,
        sector_id=sector_id,
        search=search,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )


async def add_employee(
    db: AsyncSession,
    employee: UserCreate,
    signature: UploadFile,
) -> UserCreateResponse:
    data = employee.model_dump()

    existing = await repo.get_user_by_email(db, data["email"])
    if existing:
        raise EmployeeAlreadyExistsError()

    data["password_hash"] = hash_password(data.pop("password"))

    sector = await _resolve_sector_id(db, data["sector_id"])
    subsidiary = await _resolve_subsidiary_id(db, data["subsidiary_id"])
    shift = await _shift_exists(db, data["shift_id"])

    await ensure_sector_in_subsidiary(db, sector.id, subsidiary.id)

    data.pop("subsidiary_id")
    data.pop("sector_id")
    data.pop("shift_id")

    data["sector"] = sector
    data["subsidiary"] = subsidiary
    data["shift"] = shift

    uploaded_signature = await upload_signature(
        db=db,
        file=signature,
    )

    data["signature_url"] = uploaded_signature.signature_url

    created_employee = await repo.add_employee(db, data)

    return created_employee


async def update_employee(
    db: AsyncSession,
    id: int,
    employee: UserUpdate,
    signature: UploadFile | None,
) -> UserRead | None:
    employee_to_update = await repo.get_user_by_id(db, id)
    if employee_to_update is None:
        return None

    data = employee.model_dump(exclude_unset=True)
    raw_password = data.pop("password", None)

    for key, value in data.items():
        if value is None and key not in {"phone_number"}:
            raise NullValueNotAllowedError(key)

    if raw_password:
        data["password_hash"] = hash_password(raw_password)

    if "email" in data:
        existing = await repo.get_user_by_email(db, data["email"])
        if existing and existing.id != id:
            raise EmployeeAlreadyExistsError()

    # if "password" in data:
    #     raw_password = data.pop("password")
    #     if raw_password:
    #         data["password_hash"] = hash_password(raw_password)

    new_sector_id = data.get("sector_id", employee_to_update.sector_id)
    new_subsidiary_id = data.get("subsidiary_id", employee_to_update.subsidiary_id)

    if "subsidiary_id" in data:
        subsidiary_id = data.pop("subsidiary_id")
        data["subsidiary"] = await _resolve_subsidiary_id(
            db,
            subsidiary_id,
        )

    if "sector_id" in data:
        sector_id = data.pop("sector_id")
        data["sector"] = await _resolve_sector_id(
            db,
            sector_id,
        )

    await ensure_sector_in_subsidiary(db, new_sector_id, new_subsidiary_id)

    if "shift_id" in data:
        shift_id = data.pop("shift_id")
        data["shift"] = await _shift_exists(
            db,
            shift_id,
        )
    if signature:
        uploaded_signature = await upload_signature(
            db=db,
            file=signature,
        )

        data["signature_url"] = uploaded_signature.signature_url

    updated = await repo.update_employee(db, employee_to_update, data)
    return updated


async def delete_employee(
    db: AsyncSession,
    id: int,
):
    employee_to_delete = await repo.get_user_by_id(db, id)
    if employee_to_delete is None:
        return None

    # if employee_to_delete.role == "admin":
    #     raise CannotDeleteAdminError()

    return await repo.delete_employee(db, id)


async def status_employee_func(
    db: AsyncSession,
    id: int,
    employee: UserDeactivate,
):
    employee_to_deactivate = await repo.get_user_by_id(db, id)
    if employee_to_deactivate is None:
        return None

    return await repo.update_employee_status(
        db,
        employee_to_deactivate,
        employee.is_active,
    )


async def upload_signature(
    db: AsyncSession,
    file: UploadFile,
    id: int | None = None,
) -> SignatureUploadResponse:
    employee = None

    if id is not None:
        employee = await repo.get_user_by_id(db, id)

        if employee is None:
            return None

    MAX_FILE_SIZE = settings.upload_signature.MAX_FILE_SIZE
    UPLOAD_DIR = Path(settings.upload_signature.UPLOAD_DIR)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_UPLOAD_PREFIX = settings.upload_signature.PUBLIC_UPLOAD_PREFIX
    ALLOWED_IMAGE_TYPES = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
    }

    if not file.content_type or file.content_type not in ALLOWED_IMAGE_TYPES:
        raise InvalidImageType()

    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise FileTooLarge()

    extension = ALLOWED_IMAGE_TYPES[file.content_type]
    filename = f"{uuid4().hex}{extension}"

    file_path = UPLOAD_DIR / filename

    with open(file_path, "wb") as buffer:
        buffer.write(content)

    signature_url = f"{PUBLIC_UPLOAD_PREFIX}/{filename}"

    if id is None:
        return SignatureUploadResponse(
            signature_url=signature_url,
        )

    updated_employee = await repo.update_signature_url(
        db=db,
        employee=employee,
        signature_url=signature_url,
    )

    return SignatureUploadResponse(
        signature_url=updated_employee.signature_url,
    )
