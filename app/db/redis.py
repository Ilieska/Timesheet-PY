import redis.asyncio as redis

from app.config.config import settings


def create_redis_client(url: str | None = None) -> redis.Redis:
    return redis.from_url(
        url or settings.redis.URL,
        encoding="utf-8",
        decode_responses=True,
    )


def build_session_key(session_id: str) -> str:
    return f"{settings.redis.SESSION_PREFIX}{session_id}"


def build_user_sessions_key(user_id: int) -> str:
    return f"{settings.redis.USER_SESSIONS_PREFIX}{user_id}"


def build_password_reset_key(token: str) -> str:
    return f"{settings.password_reset.TOKEN_PREFIX}{token}"
