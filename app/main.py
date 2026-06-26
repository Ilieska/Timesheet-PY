from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles


from app.api.attendance import router as attendance_router
from app.api.auth import router as auth_router
from app.api.downloads import router as downloads_router
from app.api.admin.subsidiary import router as subsidiary_router
from app.api.admin.sector import router as sector_router
from app.api.admin.employees import router as employees_router
from app.api.admin.dashboard import router as dashboard_router
from app.api.admin.record import router as record_router

from app.api.exception_handlers import register_exception_handlers
from app.db.redis import create_redis_client
from app.services.attendance_scheduler import (
    start_attendance_scheduler,
    stop_attendance_scheduler,
)

from app.config.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_url = getattr(app.state, "redis_url", None)
    should_run_scheduler = not getattr(app.state, "testing", False)

    app.state.redis = create_redis_client(redis_url)

    if should_run_scheduler:
        start_attendance_scheduler()
    try:
        yield
    finally:
        if should_run_scheduler:
            stop_attendance_scheduler()
        await app.state.redis.aclose()


Path("uploads/signatures").mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Timesheet API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", settings.allow_origins.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/uploads",
    StaticFiles(directory="uploads"),
    name="uploads",
)


@app.get("/health", tags=["health"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


register_exception_handlers(app)

app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(attendance_router)
app.include_router(subsidiary_router)
app.include_router(sector_router)
app.include_router(employees_router)
app.include_router(record_router)
app.include_router(downloads_router)
