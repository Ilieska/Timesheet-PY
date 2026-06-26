from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

import app.repositories.user_repository as repo
from app.config.config import settings
from app.config.security import (
    generate_session_id,
    verify_password,
)
from app.db.redis import (
    build_session_key,
    build_user_sessions_key,
)
from app.models.users import User
from app.utils.normalizers import normalize_email


async def authenticate_user(
    db: AsyncSession, user_email: str, password: str
) -> User | None:
    user = await repo.get_user_by_email(db, normalize_email(user_email))

    if user is None:
        return None

    if not user.is_active:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


async def login_user(
    db: AsyncSession, redis_client: Redis, user_email: str, password: str
) -> tuple[User, str] | None:
    user = await authenticate_user(db, user_email, password)

    if user is None:
        return None

    session_id = generate_session_id()
    session_key = build_session_key(session_id)
    user_sessions_key = build_user_sessions_key(user.id)

    await redis_client.setex(
        session_key,
        settings.security.session_cookie.MAX_AGE,
        str(user.id),
    )
    await redis_client.sadd(user_sessions_key, session_key)
    await redis_client.expire(
        user_sessions_key, settings.security.session_cookie.MAX_AGE
    )

    return user, session_id


async def get_user_from_session(
    db: AsyncSession,
    redis_client: Redis,
    session_id: str,
) -> User | None:
    session_key = build_session_key(session_id)
    user_id = await redis_client.get(session_key)

    if user_id is None:
        return None

    try:
        parsed_user_id = int(user_id)
    except ValueError:
        return None

    return await repo.get_user_by_id(db, parsed_user_id)


async def logout_session(redis_client: Redis, session_id: str) -> None:
    session_key = build_session_key(session_id)
    user_id = await redis_client.get(session_key)

    if user_id is not None:
        await redis_client.srem(
            build_user_sessions_key(int(user_id)),
            session_key,
        )

    await redis_client.delete(session_key)


async def revoke_all_user_sessions(redis_client: Redis, user_id: int) -> None:
    user_sessions_key = build_user_sessions_key(user_id)
    session_keys = list(await redis_client.smembers(user_sessions_key))

    if session_keys:
        await redis_client.delete(*session_keys)

    await redis_client.delete(user_sessions_key)
