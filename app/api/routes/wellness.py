from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.wellness import WellnessGenerateRequest, WellnessResponse, WellnessUpdate
from app.services.wellness_service import (
    fetch_logs,
    generate_daily_meals,
    generate_workout_queue,
    get_or_create_wellness,
    serialize_wellness,
    update_wellness,
)

router = APIRouter()


@router.get("/wellness", response_model=WellnessResponse)
async def get_wellness(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WellnessResponse:
    wellness = await get_or_create_wellness(db, current_user)
    logs = await fetch_logs(db, current_user.id)
    return WellnessResponse(**serialize_wellness(wellness, logs, current_user.profile))


@router.put("/wellness", response_model=WellnessResponse)
async def put_wellness(
    payload: WellnessUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WellnessResponse:
    wellness = await update_wellness(db, current_user, payload)
    logs = await fetch_logs(db, current_user.id)
    return WellnessResponse(**serialize_wellness(wellness, logs, current_user.profile))


@router.post("/wellness/generate-meals", response_model=WellnessResponse)
async def create_daily_meals(
    _: WellnessGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WellnessResponse:
    wellness = await generate_daily_meals(db, current_user)
    logs = await fetch_logs(db, current_user.id)
    return WellnessResponse(**serialize_wellness(wellness, logs, current_user.profile))


@router.post("/wellness/generate-workout", response_model=WellnessResponse)
async def create_guided_workout(
    _: WellnessGenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> WellnessResponse:
    wellness = await generate_workout_queue(db, current_user)
    logs = await fetch_logs(db, current_user.id)
    return WellnessResponse(**serialize_wellness(wellness, logs, current_user.profile))
