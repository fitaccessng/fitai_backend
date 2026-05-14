from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MealPlanRequest(BaseModel):
    refresh: bool = True


class MealPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    weekly_plan: dict
    food_analysis: dict
    generated_at: datetime

