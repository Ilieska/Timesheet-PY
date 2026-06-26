from sqlalchemy.ext.asyncio import AsyncSession
import app.repositories.dashboard_repository as repo


async def get_dashboard_stats(db: AsyncSession):
    users_count = await repo.get_users_count(db)
    sectors_count = await repo.get_sectors_count(db)
    subsidiaries_count = await repo.get_subsidiaries_count(db)

    return {
        "users_count": users_count,
        "sectors_count": sectors_count,
        "subsidiaries_count": subsidiaries_count,
    }
