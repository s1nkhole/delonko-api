import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.constants import (
    FPG_ID_PATTERN,
    ORG_SIZE_MAX,
    ORG_SIZE_MIN,
    PSEUDONYM_PATTERN,
    QUALITATIVE_MAX,
    QUALITATIVE_MIN,
    IndicatorType,
)


def not_blank(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("поле не может быть пустым")
    return value


# ---------- проекты ----------

class ProjectCreate(BaseModel):
    name: str = Field(max_length=255)
    fpg_grant_id: str = Field(pattern=FPG_ID_PATTERN)
    start_date: datetime.date
    end_date: datetime.date
    org_size: int = Field(ge=ORG_SIZE_MIN, le=ORG_SIZE_MAX)
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        return not_blank(value)

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date не может быть раньше start_date")
        return self


class ProjectUpdate(BaseModel):
    # все поля необязательные: меняются только те, которые прислали
    name: Optional[str] = Field(default=None, max_length=255)
    fpg_grant_id: Optional[str] = Field(default=None, pattern=FPG_ID_PATTERN)
    start_date: Optional[datetime.date] = None
    end_date: Optional[datetime.date] = None
    org_size: Optional[int] = Field(default=None, ge=ORG_SIZE_MIN, le=ORG_SIZE_MAX)
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if value is None:
            return value
        return not_blank(value)

    @model_validator(mode="after")
    def check_dates(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date не может быть раньше start_date")
        return self


class ProjectCreated(BaseModel):
    id: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ProjectOut(BaseModel):
    id: str
    name: str
    fpg_grant_id: str
    start_date: datetime.date
    end_date: datetime.date
    org_size: int
    description: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)


class HistoryOut(BaseModel):
    id: int
    field: str
    old_value: Optional[str]
    new_value: Optional[str]
    changed_at: datetime.datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- мероприятия ----------

class ParticipantIn(BaseModel):
    # forbid нужен, чтобы поле вроде full_name не проходило молча
    model_config = ConfigDict(extra="forbid")

    pseudonym: str = Field(pattern=PSEUDONYM_PATTERN)
    category: str = Field(min_length=1, max_length=100)


class AttachmentIn(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    material_type: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=1, max_length=1000)


class EventCreate(BaseModel):
    title: str = Field(max_length=255)
    date: datetime.date
    location: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    participants: List[ParticipantIn] = Field(default_factory=list)
    attachments: List[AttachmentIn] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def check_title(cls, value):
        return not_blank(value)


class EventCreated(BaseModel):
    id: str
    participant_count: int


# ---------- показатели ----------

class IndicatorCreate(BaseModel):
    name: str = Field(max_length=255)
    indicator_type: IndicatorType
    value: float = Field(allow_inf_nan=False)
    target_value: Optional[float] = Field(default=None, allow_inf_nan=False)
    unit: Optional[str] = Field(default=None, max_length=50)
    period: Optional[str] = Field(default=None, max_length=50)
    event_id: Optional[str] = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        return not_blank(value)

    @model_validator(mode="after")
    def check_qualitative_range(self):
        if self.indicator_type == IndicatorType.QUALITATIVE:
            if not (QUALITATIVE_MIN <= self.value <= QUALITATIVE_MAX):
                raise ValueError(
                    f"качественный показатель должен быть от {QUALITATIVE_MIN} до {QUALITATIVE_MAX}"
                )
        return self


class IndicatorOut(BaseModel):
    id: str
    name: str
    indicator_type: str
    value: float
    target_value: Optional[float]
    unit: Optional[str]
    period: Optional[str]
    deviation_pct: Optional[float]
    warning: Optional[str]


# ---------- отчёты ----------

class ReportCreate(BaseModel):
    project_id: str
    period_start: datetime.date
    period_end: datetime.date

    @model_validator(mode="after")
    def check_period(self):
        if self.period_end < self.period_start:
            raise ValueError("period_end не может быть раньше period_start")
        return self


class ReportSummary(BaseModel):
    indicators_total: int
    indicators_with_target: int
    warnings: List[str]


class ReportOut(BaseModel):
    id: str
    project_id: str
    period_start: datetime.date
    period_end: datetime.date
    status: str
    summary: ReportSummary
    completeness_pct: int

    model_config = ConfigDict(from_attributes=True)
