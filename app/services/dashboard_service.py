from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Schedule
from app.models.user import DailyLog, User
from app.schemas.dashboard import DashboardResponse
from app.schemas.logs import DailyLogResponse
from app.schemas.meal_plan import MealPlanResponse
from app.schemas.profile import ProfileResponse
from app.schemas.workout import WorkoutPlanResponse
from app.services.meal_service import get_latest_meal_plan
from app.services.wellness_service import get_or_create_wellness, serialize_wellness
from app.services.workout_service import get_latest_workout_plan


async def build_dashboard(db: AsyncSession, user: User) -> DashboardResponse:
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_logs = list(
        (
            await db.scalars(
                select(DailyLog).where(DailyLog.user_id == user.id).order_by(DailyLog.logged_at.desc()).limit(10)
            )
        ).all()
    )
    all_logs = list((await db.scalars(select(DailyLog).where(DailyLog.user_id == user.id).order_by(DailyLog.logged_at.desc()))).all())
    total_logs = await db.scalar(
        select(func.count(DailyLog.id)).where(DailyLog.user_id == user.id, DailyLog.logged_at >= week_ago)
    )
    schedules = list((await db.scalars(select(Schedule).where(Schedule.user_id == user.id))).all())
    meal_plan = await get_latest_meal_plan(db, user.id)
    workout = await get_latest_workout_plan(db, user.id)
    wellness = await get_or_create_wellness(db, user)
    wellness_payload = serialize_wellness(wellness, all_logs, user.profile)

    today_plan = {
        "meals": wellness_payload.get("generated_meals", {}).get("meals", []) if wellness_payload.get("generated_meals") else [item.title for item in schedules if item.schedule_type.value == "meal"],
        "workouts": [item.title for item in schedules if item.schedule_type.value == "workout"],
        "hydration": [item.title for item in schedules if item.schedule_type.value == "water"],
    }
    weekly_stats = {
        "consistency_score": wellness_payload["analytics"]["consistencyScore"],
        "logs_this_week": total_logs or 0,
        "goal_projection_weeks": wellness_payload["analytics"]["goalPrediction"],
        "streak_days": wellness_payload["streak_days"],
    }

    return DashboardResponse(
        profile=ProfileResponse.from_orm_bundle(user, user.profile),
        today_plan=today_plan,
        weekly_stats=weekly_stats,
        analytics=wellness_payload["analytics"],
        wellness=wellness_payload,
        latest_meal_plan=MealPlanResponse.model_validate(meal_plan) if meal_plan else None,
        latest_workout_plan=WorkoutPlanResponse.model_validate(workout) if workout else None,
        recent_logs=[DailyLogResponse.model_validate(item) for item in recent_logs],
    )
