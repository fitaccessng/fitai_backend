import re

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import ScheduleType, WorkoutPlan
from app.models.user import User
from app.schemas.workout import WorkoutPlanRequest
from app.services.calculation_service import determine_goal_strategy
from app.services.schedule_service import upsert_default_schedule
from app.utils.workout_rules import build_workout_routines


async def generate_workout_plan(db: AsyncSession, user: User, _: WorkoutPlanRequest) -> WorkoutPlan:
    strategy = determine_goal_strategy(user.profile.weight, user.profile.target_weight)
    habits = user.profile.dietary_habits or ""
    fitness_level_match = re.search(r"Fitness level:\s*(beginner|intermediate|advanced)", habits, re.IGNORECASE)
    fitness_level = fitness_level_match.group(1).lower() if fitness_level_match else "beginner"
    morning, evening, notes = build_workout_routines(
        goal=strategy,
        body_type=user.profile.desired_body_type.value if user.profile.desired_body_type else "toned",
        daily_minutes=user.profile.daily_workout_minutes or 30,
        gym_access=user.profile.has_gym_access,
        fitness_level=fitness_level,
    )
    plan = WorkoutPlan(user_id=user.id, morning_routine=morning, evening_routine=evening, notes=notes)
    db.add(plan)
    await upsert_default_schedule(
        db,
        user.id,
        [
            ("Morning workout", ScheduleType.workout, "06:30"),
            ("Evening recovery", ScheduleType.workout, "18:30"),
        ],
    )
    await db.commit()
    await db.refresh(plan)
    return plan


async def get_latest_workout_plan(db: AsyncSession, user_id: int) -> WorkoutPlan | None:
    return await db.scalar(select(WorkoutPlan).where(WorkoutPlan.user_id == user_id).order_by(WorkoutPlan.generated_at.desc()))
