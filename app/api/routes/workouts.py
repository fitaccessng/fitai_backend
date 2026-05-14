from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.workout import WorkoutPlanRequest, WorkoutPlanResponse
from app.services.workout_service import generate_workout_plan, get_latest_workout_plan

router = APIRouter()


@router.post("/generate-workout", response_model=WorkoutPlanResponse)
async def create_workout(
    payload: WorkoutPlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WorkoutPlanResponse:
    plan = await generate_workout_plan(db, current_user, payload)
    return WorkoutPlanResponse.model_validate(plan)


@router.get("/workout", response_model=WorkoutPlanResponse | None)
async def fetch_workout(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WorkoutPlanResponse | None:
    plan = await get_latest_workout_plan(db, current_user.id)
    return WorkoutPlanResponse.model_validate(plan) if plan else None

