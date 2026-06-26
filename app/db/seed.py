import asyncio
from datetime import time

from app.config.config import settings
from sqlalchemy import select

from app.config.security import hash_password
from app.db.session import SessionLocal
from app.models.shifts import Shift
from app.models.users import User, UserRole
from app.utils.normalizers import normalize_email


async def seed_admin() -> None:
    email = normalize_email(settings.admin.FIRST_ADMIN_EMAIL)
    password = settings.admin.FIRST_ADMIN_PASSWORD
    first_name = settings.admin.FIRST_ADMIN_FIRST_NAME
    last_name = settings.admin.FIRST_ADMIN_LAST_NAME
    phone_number = settings.admin.FIRST_ADMIN_PHONE

    async with SessionLocal() as session:
        result = await session.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()

        if existing_user is not None:
            print(f"Admin already exists: {existing_user.email}")
            return

        admin = User(
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number or None,
            role=UserRole.ADMIN.value,
            email=email,
            password_hash=hash_password(password),
            is_active=True,
            subsidiary_id=None,
            sector_id=None,
        )
        session.add(admin)
        await session.commit()
        await session.refresh(admin)

        print(f"Created admin user: id = {admin.id}, email = {admin.email}")


async def seed_shifts() -> None:
    async with SessionLocal() as session:
        result = await session.execute(select(Shift))
        existing_shifts = result.scalars().all()

        if existing_shifts:
            print("Shifts already exist")
            return

        shifts = [
            Shift(
                shift="FIRST",
                start_time=time(8, 0),
                end_time=time(16, 0),
            ),
            Shift(
                shift="SECOND",
                start_time=time(14, 0),
                end_time=time(20, 0),
            ),
            Shift(
                shift="THIRD",
                start_time=time(23, 0),
                end_time=time(7, 0),
            ),
        ]

        session.add_all(shifts)
        await session.commit()

        print("Default shifts created")


async def run_seed():
    await seed_admin()
    await seed_shifts()


if __name__ == "__main__":
    asyncio.run(run_seed())
