from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import Profile, User
from app.schemas.profile import ProfileUpdate
from app.services.calculation_service import calculate_bmi, calculate_daily_calories, calculate_goal_weeks


async def update_profile(db: AsyncSession, user: User, payload: ProfileUpdate) -> Profile:
    profile = user.profile
    updates = payload.model_dump(exclude_unset=True)

    full_name = updates.pop("full_name", None)
    if full_name:
        user.full_name = full_name

    for key, value in updates.items():
        setattr(profile, key, value)

    profile.bmi = calculate_bmi(profile.weight, profile.height)
    profile.daily_calorie_needs = calculate_daily_calories(
        profile.weight,
        profile.height,
        profile.age,
        profile.gender.value if profile.gender else None,
    )
    profile.projected_goal_weeks = calculate_goal_weeks(profile.weight, profile.target_weight)

    db.add(user)
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile
