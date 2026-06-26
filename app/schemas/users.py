from typing import Any, Literal

from fastapi import Form, HTTPException
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from app.config.security import validate_password_strength
from app.utils.normalizers import normalize_email


class EmployeesListResponse(BaseModel):
    data: list[UserRead]
    total: int
    # current_page: int


class UserSubsidiaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserSectorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserReadLogin(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str = Field(min_length=1, max_length=30)
    last_name: str = Field(min_length=1, max_length=30)
    role: str
    email: EmailStr
    is_active: bool


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    phone_number: str | None = None
    username: str
    email: EmailStr
    is_active: bool
    subsidiary: UserSubsidiaryRead | None = None
    sector: UserSectorRead | None = None
    shift_id: int | None = None
    role: str
    auto_attendance: bool


class UserCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=30)
    last_name: str = Field(min_length=1, max_length=30)
    phone_number: str | None = Field(
        default=None,
        min_length=9,
        max_length=30,
        pattern=r"^\d{3}\s\d{3}\s\d{3}$|^02\s\d{3}\s\d{4}$",
    )
    username: str = Field(min_length=1, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8, max_length=255)
    # signature_url: str = Field(min_length=1, max_length=255)
    subsidiary_id: int
    sector_id: int
    shift_id: int
    role: Literal["admin", "user"] | None = Field(default="user")
    auto_attendance: bool

    # Field Validators
    @field_validator(
        "first_name",
        "last_name",
        "phone_number",
        "username",
        "email",
        "password",
        mode="before",
    )
    def empty_string_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        return value

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return normalize_email(value)

    # Model Validators
    @model_validator(mode="after")
    def validate_new_password(self):
        if len(self.password.encode("utf-8")) > 72:
            raise ValueError("Password cannot be longer than 72 bytes")

        if not validate_password_strength(self.password):
            raise ValueError(
                "Password must be at least 8 characters long and contain uppercase, lowercase, number, and special character"
            )

        return self

    # Form
    @classmethod
    def as_form(
        cls,
        first_name: str = Form(...),
        last_name: str = Form(...),
        phone_number: str | None = Form(None),
        username: str = Form(...),
        email: EmailStr = Form(...),
        password: str = Form(...),
        subsidiary_id: int = Form(...),
        sector_id: int = Form(...),
        shift_id: int = Form(...),
        role: Literal["admin", "user"] = Form("user"),
        auto_attendance: bool = Form(...),
    ):
        try:
            return cls(
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                username=username,
                email=email,
                password=password,
                subsidiary_id=subsidiary_id,
                sector_id=sector_id,
                shift_id=shift_id,
                role=role,
                auto_attendance=auto_attendance,
            )
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=e.errors()[0]["msg"])


class UserCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    phone_number: str | None = None
    username: str
    email: EmailStr
    is_active: bool
    subsidiary: UserSubsidiaryRead | None = None
    sector: UserSectorRead | None = None
    shift_id: int | None = None
    role: str
    auto_attendance: bool


class UserDeactivate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    is_active: bool | None = None


class UserDeactivateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    is_active: bool | None = None


class SignatureUploadResponse(BaseModel):
    signature_url: str


class UserUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str | None = Field(default=None, min_length=1, max_length=30)
    last_name: str | None = Field(default=None, min_length=1, max_length=30)
    phone_number: str | None = Field(
        default=None,
        min_length=9,
        max_length=30,
        pattern=r"^\d{3}\s\d{3}\s\d{3}$|^02\s\d{3}\s\d{4}$",
    )
    username: str | None = Field(default=None, min_length=1, max_length=30)
    email: EmailStr | None = None
    password: str | None = Field(min_length=8, max_length=255)
    # signature_url: str | None = Field(default=None, min_length=1, max_length=255)
    subsidiary_id: int | None = None
    sector_id: int | None = None
    shift_id: int | None = None
    role: Literal["admin", "user"] | None = None
    is_active: bool | None = None
    auto_attendance: bool | None = None

    # Field Validators
    @field_validator(
        "first_name",
        "last_name",
        "phone_number",
        "username",
        "email",
        "password",
        mode="before",
    )
    def empty_string_to_none(cls, value: Any) -> Any:
        if value == "":
            return None
        return value

    @field_validator("email", mode="before")
    def validate_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_email(value)

    # Model Validators
    @model_validator(mode="after")
    def validate_new_password(self):
        if len((self.password or "").encode("utf-8")) > 72:
            raise ValueError("Password cannot be longer than 72 bytes")

        if self.password is not None and not validate_password_strength(self.password):
            raise ValueError(
                "Password must be at least 8 characters long and contain uppercase, lowercase, number, and special character"
            )
        return self

    # Form
    @classmethod
    def as_form(
        cls,
        first_name: str | None = Form(None),
        last_name: str | None = Form(None),
        phone_number: str | None = Form(None),
        username: str | None = Form(None),
        email: EmailStr | None = Form(None),
        password: str | None = Form(None),
        subsidiary_id: int | None = Form(None),
        sector_id: int | None = Form(None),
        shift_id: int | None = Form(None),
        role: Literal["admin", "user"] | None = Form(None),
        is_active: bool | None = Form(None),
        auto_attendance: bool | None = Form(None),
    ):
        try:
            return cls(
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number,
                username=username,
                email=email,
                password=password,
                subsidiary_id=subsidiary_id,
                sector_id=sector_id,
                shift_id=shift_id,
                role=role,
                is_active=is_active,
                auto_attendance=auto_attendance,
            )
        except ValidationError as e:
            raise HTTPException(status_code=422, detail=e.errors()[0]["msg"])
