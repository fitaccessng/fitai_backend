from pydantic import BaseModel

from app.schemas.logs import DailyLogResponse
from app.schemas.meal_plan import MealPlanResponse
from app.schemas.profile import ProfileResponse
from app.schemas.workout import WorkoutPlanResponse


class DashboardResponse(BaseModel):
    profile: ProfileResponse
    today_plan: dict
    weekly_stats: dict
    analytics: dict
    wellness: dict
    latest_meal_plan: MealPlanResponse | None = None
    latest_workout_plan: WorkoutPlanResponse | None = None
    recent_logs: list[DailyLogResponse]
