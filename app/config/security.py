import re
import secrets
from fastapi import Response
from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher
from app.config.config import settings

password_hash = PasswordHash((BcryptHasher(),))


def validate_password_strength(password: str) -> bool:
    # Pattern: 8+ chars, 1 upper, 1 lower, 1 digit, 1 special
    pattern = (
        r"^(?=.*[a-z])"
        r"(?=.*[A-Z])"
        r"(?=.*\d)"
        r"(?=.*[@$!%*#?&])"
        r"[A-Za-z\d@$!#%*?&]{8,}$"
    )

    return bool(re.match(pattern, password))


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def generate_session_id() -> str:
    return secrets.token_urlsafe(48)


def set_session_cookie(response: Response, session_id: str) -> None:

    cookie = settings.security.session_cookie

    response.set_cookie(
        key=cookie.NAME,
        value=session_id,
        max_age=cookie.MAX_AGE,
        httponly=cookie.HTTPONLY,
        secure=cookie.SECURE,
        samesite=cookie.SAMESITE,
        domain=cookie.DOMAIN,
        path=cookie.PATH,
    )


def clear_session_cookie(response: Response) -> None:

    cookie = settings.security.session_cookie

    response.delete_cookie(
        key=cookie.NAME,
        domain=cookie.DOMAIN,
        path=cookie.PATH,
        httponly=cookie.HTTPONLY,
        secure=cookie.SECURE,
        samesite=cookie.SAMESITE,
    )
