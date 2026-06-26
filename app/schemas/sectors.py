from pydantic import BaseModel, ConfigDict, Field


class SectorListResponse(BaseModel):
    data: list[SectorReadShifts]
    total: int
    # current_page: int


class SectorSubsidiaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class SectorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    subsidiaries: list[SectorSubsidiaryRead]
    employee_count: int


class SectorReadShifts(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    subsidiaries: list[SectorSubsidiaryRead]
    employee_count: int
    shifts_count: int


class SectorCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=30)
    subsidiary_ids: list[int] = Field(min_length=1)


class SectorUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=30)
    subsidiary_ids: list[int] | None = Field(default=None, min_length=1)
