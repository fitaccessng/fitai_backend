from pydantic import BaseModel, ConfigDict

from app.models.user import BodyType, Gender, Profile, User


class ProfileUpdate(BaseModel):
    full_name: str | None = None
    weight: float | None = None
    height: float | None = None
    age: int | None = None
    gender: Gender | None = None
    target_weight: float | None = None
    desired_body_type: BodyType | None = None
    has_gym_access: bool | None = None
    daily_workout_minutes: int | None = None
    dietary_habits: str | None = None


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    weight: float | None = None
    height: float | None = None
    age: int | None = None
    gender: Gender | None = None
    target_weight: float | None = None
    desired_body_type: BodyType | None = None
    has_gym_access: bool = False
    daily_workout_minutes: int | None = None
    dietary_habits: str | None = None
    bmi: float | None = None
    daily_calorie_needs: int | None = None
    projected_goal_weeks: int | None = None

    @classmethod
    def from_orm_bundle(cls, user: User, profile: Profile) -> "ProfileResponse":
        return cls(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            weight=profile.weight,
            height=profile.height,
            age=profile.age,
            gender=profile.gender,
            target_weight=profile.target_weight,
            desired_body_type=profile.desired_body_type,
            has_gym_access=profile.has_gym_access,
            daily_workout_minutes=profile.daily_workout_minutes,
            dietary_habits=profile.dietary_habits,
            bmi=profile.bmi,
            daily_calorie_needs=profile.daily_calorie_needs,
            projected_goal_weeks=profile.projected_goal_weeks,
        )
