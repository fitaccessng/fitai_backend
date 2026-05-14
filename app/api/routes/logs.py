from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.logs import DailyLogCreate, DailyLogResponse
from app.services.log_service import create_log, list_logs

router = APIRouter()


@router.post("/log", response_model=DailyLogResponse)
async def log_entry(
    payload: DailyLogCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DailyLogResponse:
    log = await create_log(db, current_user.id, payload)
    return DailyLogResponse.model_validate(log)


@router.get("/logs", response_model=list[DailyLogResponse])
async def get_logs(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[DailyLogResponse]:
    logs = await list_logs(db, current_user.id)
    return [DailyLogResponse.model_validate(item) for item in logs]

