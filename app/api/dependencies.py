from fastapi import Depends, HTTPException, Request, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.config import settings
from app.db.session import get_db
from app.models.users import User
from app.services.auth import get_user_from_session


def get_redis(request: Request) -> Redis:
    return request.app.state.redis


async def get_current_user(
    request: Request, db: AsyncSession = Depends(get_db)
) -> User:

    session_id = request.cookies.get(settings.security.session_cookie.NAME)

    if not session_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    redis_client = get_redis(request)
    user = await get_user_from_session(db, redis_client, session_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    return user


async def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user
