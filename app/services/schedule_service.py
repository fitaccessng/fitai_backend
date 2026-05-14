from datetime import time

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Schedule, ScheduleType


def _parse_time(value: str) -> time:
    hours, minutes = value.split(":")
    return time(hour=int(hours), minute=int(minutes))


async def upsert_default_schedule(
    db: AsyncSession,
    user_id: int,
    schedule_items: list[tuple[str, ScheduleType, str]],
) -> None:
    existing = await db.scalars(select(Schedule).where(Schedule.user_id == user_id))
    if existing.first():
        await db.execute(delete(Schedule).where(Schedule.user_id == user_id))

    for title, schedule_type, at in schedule_items:
        db.add(
            Schedule(
                user_id=user_id,
                title=title,
                schedule_type=schedule_type,
                scheduled_time=_parse_time(at),
                meta={},
            )
        )

