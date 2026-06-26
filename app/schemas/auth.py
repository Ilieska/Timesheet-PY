from pydantic import BaseModel, EmailStr, field_validator, model_validator, Field

from app.config.security import validate_password_strength
from app.schemas.users import UserReadLogin
from app.utils.normalizers import normalize_email


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return normalize_email(value)


class LoginResponse(BaseModel):
    user: UserReadLogin


class ForgotPasswordRequest(BaseModel):
    email: EmailStr

    @field_validator("email", mode="before")
    @classmethod
    def validate_email(cls, value: str) -> str:
        return normalize_email(value)


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=255)
    confirm_new_password: str = Field(min_length=8, max_length=255)

    @model_validator(mode="after")
    def validate_new_password(self):
        if len(self.new_password.encode("utf-8")) > 72:
            raise ValueError("Password cannot be longer than 72 bytes")

        if self.new_password != self.confirm_new_password:
            raise ValueError("Passwords do not match")

        if not validate_password_strength(self.new_password):
            raise ValueError(
                "Password must be at least 8 characters long and contain uppercase, lowercase, number, and special character"
            )

        return self


class MessageResponse(BaseModel):
    message: str
