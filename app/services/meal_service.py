from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import MealPlan, Schedule, ScheduleType
from app.models.user import User
from app.schemas.meal_plan import MealPlanRequest
from app.services.calculation_service import determine_goal_strategy
from app.services.schedule_service import upsert_default_schedule
from app.utils.food_rules import analyze_food_habits, build_weekly_meal_plan


async def generate_meal_plan(db: AsyncSession, user: User, _: MealPlanRequest) -> MealPlan:
    dietary_habits = user.profile.dietary_habits or ""
    food_analysis = analyze_food_habits(dietary_habits)
    strategy = determine_goal_strategy(user.profile.weight, user.profile.target_weight)
    weekly_plan = build_weekly_meal_plan(food_analysis, strategy)
    plan = MealPlan(user_id=user.id, weekly_plan=weekly_plan, food_analysis=food_analysis)
    db.add(plan)
    await upsert_default_schedule(
        db,
        user.id,
        [
            ("Breakfast", ScheduleType.meal, "07:30"),
            ("Lunch", ScheduleType.meal, "13:00"),
            ("Dinner", ScheduleType.meal, "19:00"),
            ("Hydration", ScheduleType.water, "10:00"),
            ("Hydration", ScheduleType.water, "15:00"),
        ],
    )
    await db.commit()
    await db.refresh(plan)
    return plan


async def get_latest_meal_plan(db: AsyncSession, user_id: int) -> MealPlan | None:
    return await db.scalar(select(MealPlan).where(MealPlan.user_id == user_id).order_by(MealPlan.generated_at.desc()))

