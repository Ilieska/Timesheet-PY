import secrets
from urllib.parse import urlencode

from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from app.config.config import settings
from app.config.security import hash_password
from app.db.redis import build_password_reset_key
import app.repositories.user_repository as repo
from app.services.auth import revoke_all_user_sessions
from app.services.mailer import send_password_reset_email
from app.utils.normalizers import normalize_email


def build_password_reset_link(token: str) -> str:
    base = (settings.password_reset.FRONTEND_URL or "http://localhost:3000").rstrip(
        "/"
    )  # base = settings.password_reset.FRONTEND_URL.rstrip("/")
    path = settings.password_reset.FRONTEND_RESET_PASSWORD_PATH

    if not path.startswith("/"):
        path = f"/{path}"

    return f"{base}{path}?{urlencode({'token': token})}"


async def request_password_reset(
    db: AsyncSession,
    redis_client: Redis,
    user_email: str,
) -> None:
    user = await repo.get_user_by_email(db, normalize_email(user_email))
    if user is None:
        return

    token = secrets.token_urlsafe(32)
    redis_key = build_password_reset_key(token)

    try:
        await redis_client.setex(
            redis_key,
            settings.password_reset.TOKEN_TTL_SECONDS,
            str(user.id),
        )

        reset_link = build_password_reset_link(token)
        await send_password_reset_email(user.email, user.first_name, reset_link)

    except Exception:
        await redis_client.delete(redis_key)
        raise


async def reset_password_with_token(
    db: AsyncSession,
    redis_client: Redis,
    token: str,
    new_password: str,
) -> bool:
    redis_key = build_password_reset_key(token)
    user_id = await redis_client.get(redis_key)

    if user_id is None:
        return False

    user = await repo.get_user_by_id(db, int(user_id))

    if user is None:
        await redis_client.delete(redis_key)
        return False
    try:
        await repo.update_user_password(db, user, hash_password(new_password))
        await revoke_all_user_sessions(redis_client, user.id)
        await redis_client.delete(redis_key)
    except Exception:
        raise

    return True
