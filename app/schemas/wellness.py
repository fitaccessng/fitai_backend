from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WellnessGenerateRequest(BaseModel):
    refresh: bool = True


class WellnessUpdate(BaseModel):
    available_foods: dict | None = None
    fitness_level: str | None = None
    generated_meals: dict | None = None
    meal_completion: dict | None = None
    water_intake: int | None = None
    macro_target: dict | None = None
    workout_queue: dict | None = None
    workout_sessions: list | None = None
    streak_days: int | None = None
    sleep_hours: float | None = None
    recovery_notes: str | None = None
    progress_photos: list | None = None
    measurements: dict | None = None
    body_scans: list | None = None
    weight_entries: list | None = None
    notification_preferences: dict | None = None
    ui_preferences: dict | None = None


class WellnessResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    available_foods: dict
    fitness_level: str
    generated_meals: dict | None = None
    meal_completion: dict
    water_intake: int
    macro_target: dict
    workout_queue: dict | None = None
    workout_sessions: list
    streak_days: int
    sleep_hours: float
    recovery_notes: str
    progress_photos: list
    measurements: dict
    body_scans: list
    weight_entries: list
    notification_preferences: dict
    ui_preferences: dict
    updated_at: datetime
    analytics: dict
