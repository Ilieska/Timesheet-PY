from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, get_redis
from app.config.config import settings
from app.config.security import clear_session_cookie, set_session_cookie
from app.db.session import get_db
from app.models.users import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    LoginResponse,
    MessageResponse,
    ResetPasswordRequest,
)
from app.schemas.users import UserReadLogin
from app.services.auth import (
    login_user,
    logout_session,
)
from app.services.password_reset import (
    request_password_reset,
    reset_password_with_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
):
    result = await login_user(db, redis_client, payload.email, payload.password)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    user, session_id = result
    set_session_cookie(response, session_id)
    return {"user": user}


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    redis_client: Redis = Depends(get_redis),
):
    session_id = request.cookies.get(settings.security.session_cookie.NAME)

    if not session_id:
        clear_session_cookie(response)
        return None

    if session_id:
        await logout_session(redis_client, session_id)

    clear_session_cookie(response)
    return None


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
):
    await request_password_reset(db, redis_client, payload.email)
    return {"message": "If the email exists, a reset link has been sent."}


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
    redis_client: Redis = Depends(get_redis),
):
    success = await reset_password_with_token(
        db, redis_client, payload.token, payload.new_password
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )

    return {"message": "Password has been reset successfully."}


@router.get("/me", response_model=UserReadLogin)
async def me(current_user: User = Depends(get_current_user)):
    return current_user
