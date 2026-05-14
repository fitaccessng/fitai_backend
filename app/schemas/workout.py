from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WorkoutPlanRequest(BaseModel):
    refresh: bool = True


class WorkoutPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    morning_routine: list[dict]
    evening_routine: list[dict]
    notes: str
    generated_at: datetime

