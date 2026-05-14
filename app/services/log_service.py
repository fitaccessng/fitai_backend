from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import DailyLog
from app.schemas.logs import DailyLogCreate


async def create_log(db: AsyncSession, user_id: int, payload: DailyLogCreate) -> DailyLog:
    log = DailyLog(user_id=user_id, **payload.model_dump())
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


async def list_logs(db: AsyncSession, user_id: int) -> list[DailyLog]:
    result = await db.scalars(select(DailyLog).where(DailyLog.user_id == user_id).order_by(DailyLog.logged_at.desc()))
    return list(result.all())

