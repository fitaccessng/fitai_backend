from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.user import LogType


class DailyLogCreate(BaseModel):
    log_type: LogType
    title: str = Field(min_length=2, max_length=120)
    details: str = Field(min_length=2)
    quantity: float | None = None


class DailyLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    log_type: LogType
    title: str
    details: str
    quantity: float | None = None
    logged_at: datetime

