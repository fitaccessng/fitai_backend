from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.plan import Notification
from app.models.user import User
from app.services.wellness_service import build_analytics, get_or_create_wellness
from app.utils.email import send_email


async def queue_notification(
    db: AsyncSession,
    user_id: int,
    subject: str,
    body: str,
    status: str = "unread",
) -> Notification:
    notification = Notification(user_id=user_id, subject=subject, body=body, status=status, sent_at=datetime.utcnow())
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification


async def deliver_notification(db: AsyncSession, user: User, notification: Notification) -> Notification:
    await send_email(user.email, notification.subject, notification.body)
    notification.sent_at = datetime.utcnow()
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification


async def list_notifications(db: AsyncSession, user_id: int) -> list[Notification]:
    result = await db.scalars(select(Notification).where(Notification.user_id == user_id).order_by(Notification.sent_at.desc(), Notification.id.desc()))
    return list(result.all())


async def mark_notification_read(db: AsyncSession, user_id: int, notification_id: int) -> Notification | None:
    notification = await db.scalar(
        select(Notification).where(Notification.id == notification_id, Notification.user_id == user_id)
    )
    if not notification:
        return None
    notification.status = "read"
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification


async def sync_smart_notifications(db: AsyncSession, user: User, logs: list) -> list[Notification]:
    wellness = await get_or_create_wellness(db, user)
    analytics = build_analytics(logs, user.profile, wellness)
    day_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    rules = [
        (
            analytics["missedWorkoutAlert"].startswith("You skipped"),
            "Workout consistency alert",
            analytics["missedWorkoutAlert"],
        ),
        (
            (wellness.water_intake or 0) < 4,
            "Hydration reminder",
            "Your water intake is low today. Aim for another 2 to 4 glasses before evening.",
        ),
        (
            (wellness.sleep_hours or 0) < 6,
            "Recovery reminder",
            "Sleep is trending low. A lighter session or earlier bedtime may help recovery.",
        ),
        (
            analytics["consistencyScore"] < 45,
            "Momentum nudge",
            "A short session today can protect your streak and improve your weekly consistency score.",
        ),
    ]

    created: list[Notification] = []
    for should_create, subject, body in rules:
        if not should_create:
            continue
        existing = await db.scalar(
            select(Notification).where(
                Notification.user_id == user.id,
                Notification.subject == subject,
                Notification.sent_at >= day_start,
            )
        )
        if existing:
            continue
        created.append(await queue_notification(db, user.id, subject, body))

    return created


async def dispatch_notification_channels(
    db: AsyncSession,
    user: User,
    notifications: list[Notification],
) -> list[Notification]:
    if not notifications:
        return []

    wellness = await get_or_create_wellness(db, user)
    notification_preferences = ((wellness.measurements or {}).get("_notification_preferences")) or {}
    email_enabled = notification_preferences.get("email_enabled", True)

    delivered: list[Notification] = []
    if email_enabled:
        for notification in notifications:
            delivered.append(await deliver_notification(db, user, notification))

    return delivered
