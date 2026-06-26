from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.utils.normalizers import normalize_optional_email


class SubsidiaryListResponse(BaseModel):
    data: list[SubsidiaryRead]
    total: int
    # current_page: int


class SubsidiaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone_number: str | None = None
    address: str
    email: EmailStr | None = None


class SubsidiaryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=30)
    phone_number: str | None = Field(
        default=None,
        min_length=9,
        max_length=30,
        pattern=r"^\d{3}\s\d{3}\s\d{3}$|^02\s\d{3}\s\d{4}$",
    )
    address: str = Field(
        min_length=1,
        max_length=100,
    )
    email: EmailStr | None = None

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        return normalize_optional_email(value)


class SubsidiaryUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=30)
    phone_number: str | None = Field(
        default=None,
        min_length=9,
        max_length=30,
        pattern=r"^\d{3}\s\d{3}\s\d{3}$|^02\s\d{3}\s\d{4}$",
    )
    address: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        return normalize_optional_email(value)
