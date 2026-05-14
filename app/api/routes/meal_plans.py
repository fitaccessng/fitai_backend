from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.meal_plan import MealPlanRequest, MealPlanResponse
from app.services.meal_service import generate_meal_plan, get_latest_meal_plan

router = APIRouter()


@router.post("/generate-meal-plan", response_model=MealPlanResponse)
async def create_meal_plan(
    payload: MealPlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MealPlanResponse:
    plan = await generate_meal_plan(db, current_user, payload)
    return MealPlanResponse.model_validate(plan)


@router.get("/meal-plan", response_model=MealPlanResponse | None)
async def fetch_meal_plan(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MealPlanResponse | None:
    plan = await get_latest_meal_plan(db, current_user.id)
    return MealPlanResponse.model_validate(plan) if plan else None

