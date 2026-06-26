from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel, EmailStr


class MailSettings(BaseModel):
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_FROM_NAME: str = "TimesheetApp"
    MAIL_SERVER: str
    MAIL_PORT: int = 1025
    MAIL_STARTTLS: bool = False
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = False
    VALIDATE_CERTS: bool = False


class PasswordResetSettings(BaseModel):
    TOKEN_PREFIX: str = "password-reset:"
    TOKEN_TTL_SECONDS: int = 900
    FRONTEND_URL: str
    FRONTEND_RESET_PASSWORD_PATH: str = "/reset-password"


class DatabaseSettings(BaseModel):
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    DATABASE_URL: str
    DB_PORT: int | None = None
    ECHO_SQL: bool = False
    TEST_DATABASE_URL: str | None = None


class RedisSettings(BaseModel):
    URL: str
    SESSION_PREFIX: str = "session:"
    USER_SESSIONS_PREFIX: str = "user-sessions:"
    TEST_REDIS_URL: str | None = None


class SessionCookieSettings(BaseModel):
    NAME: str = "session_id"
    HTTPONLY: bool = True
    SECURE: bool = False
    SAMESITE: str = "lax"
    DOMAIN: str | None = None
    PATH: str = "/"
    MAX_AGE: int = 3600


class SecuritySettings(BaseModel):
    session_cookie: SessionCookieSettings


class AdminSettings(BaseModel):
    FIRST_ADMIN_EMAIL: EmailStr
    FIRST_ADMIN_PASSWORD: str
    FIRST_ADMIN_FIRST_NAME: str
    FIRST_ADMIN_LAST_NAME: str
    FIRST_ADMIN_PHONE: str | None = None


class AllowOriginsSettings(BaseModel):
    FRONTEND_URL: str


class UploadSignatureSettings(BaseModel):
    UPLOAD_DIR: str
    PUBLIC_UPLOAD_PREFIX: str = "/uploads/signatures"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024


class Settings(BaseSettings):
    database: DatabaseSettings
    security: SecuritySettings
    admin: AdminSettings
    redis: RedisSettings
    mail: MailSettings
    password_reset: PasswordResetSettings
    allow_origins: AllowOriginsSettings
    upload_signature: UploadSignatureSettings

    model_config = SettingsConfigDict(
        env_file=".env", env_nested_delimiter="__", extra="ignore"
    )


settings = Settings()
