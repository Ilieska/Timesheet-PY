from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttendanceListResponse(BaseModel):
    data: list[AttendanceReadRecord]
    total: int
    # current_page: int


class UserAttendanceInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    signature_url: str


class AttendanceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    check_in_time: datetime
    check_out_time: datetime | None
    auto_checkout: datetime | None


class AttendanceReadRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    check_in_time: datetime
    check_out_time: datetime | None
    auto_checkout: datetime | None

    pause: str = "01:00"
    worked_hours: str | None

    user: UserAttendanceInfo


class UserAttendanceState(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    is_logged_in: bool
