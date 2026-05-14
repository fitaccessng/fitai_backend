import asyncio
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import SessionLocal
from app.models.plan import Notification, Schedule
from app.models.user import DailyLog, User
from app.tasks.celery_app import celery_app
from app.utils.email import send_email


@celery_app.task(name="app.tasks.jobs.send_due_reminders")
def send_due_reminders() -> str:
    asyncio.run(_send_due_reminders_async())
    return "ok"


@celery_app.task(name="app.tasks.jobs.send_weekly_reports")
def send_weekly_reports() -> str:
    asyncio.run(_send_weekly_reports_async())
    return "ok"


async def _send_due_reminders_async() -> None:
    now = datetime.utcnow().time().replace(second=0, microsecond=0)
    async with SessionLocal() as db:
        users = list(
            (
                await db.scalars(
                    select(User)
                    .options(selectinload(User.schedules))
                    .where(User.is_active.is_(True))
                )
            ).all()
        )

        for user in users:
            due_items = [
                item for item in user.schedules if item.is_enabled and item.scheduled_time.hour == now.hour
            ]
            for schedule in due_items:
                subject = f"PulsePilot reminder: {schedule.title}"
                body = (
                    f"Hi {user.full_name}, this is your {schedule.schedule_type.value} reminder for "
                    f"{schedule.scheduled_time.strftime('%H:%M')} UTC."
                )
                await send_email(user.email, subject, body)
                db.add(Notification(user_id=user.id, subject=subject, body=body, status="sent", sent_at=datetime.utcnow()))

        await db.commit()


async def _send_weekly_reports_async() -> None:
    week_ago = datetime.utcnow() - timedelta(days=7)
    async with SessionLocal() as db:
        users = list(
            (
                await db.scalars(
                    select(User)
                    .options(selectinload(User.logs), selectinload(User.profile))
                    .where(User.is_active.is_(True))
                )
            ).all()
        )

        for user in users:
            weekly_logs = [log for log in user.logs if log.logged_at >= week_ago]
            consistency = min(100, len(weekly_logs) * 8)
            subject = "Your PulsePilot weekly report"
            body = (
                f"Hi {user.full_name},\n\n"
                f"Consistency score: {consistency}%\n"
                f"Logs recorded: {len(weekly_logs)}\n"
                f"Projected goal timeline: {user.profile.projected_goal_weeks or 'not available'} weeks\n\n"
                "Recommendation: keep logging meals, hydration, and completed workouts to improve adaptation."
            )
            await send_email(user.email, subject, body)
            db.add(Notification(user_id=user.id, subject=subject, body=body, status="sent", sent_at=datetime.utcnow()))

        await db.commit()
