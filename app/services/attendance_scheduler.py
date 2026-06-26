from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.db.session import SessionLocal
import app.services.attendance as attendance_service


scheduler = AsyncIOScheduler(timezone="UTC")


async def auto_checkout_job() -> None:
    async with SessionLocal() as db:
        await attendance_service.run_auto_check_out(db)


async def auto_checkin_job() -> None:
    async with SessionLocal() as db:
        await attendance_service.run_auto_check_in(db)


def start_attendance_scheduler() -> None:

    if not scheduler.get_job("attendance-auto-checkout"):
        scheduler.add_job(
            auto_checkout_job,
            trigger=IntervalTrigger(minutes=1),
            id="attendance-auto-checkout",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    if not scheduler.get_job("attendance-auto-checkin"):
        scheduler.add_job(
            auto_checkin_job,
            trigger=IntervalTrigger(minutes=1),
            id="attendance-auto-checkin",
            replace_existing=True,
            max_instances=1,
            coalesce=True,
        )

    if not scheduler.running:
        scheduler.start()


def stop_attendance_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
