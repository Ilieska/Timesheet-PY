from pydantic import BaseModel


class DashboardStats(BaseModel):
    users_count: int
    sectors_count: int
    subsidiaries_count: int
