from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.notifications import NotificationMarkReadResponse, NotificationResponse
from app.services.log_service import list_logs
from app.services.notification_service import (
    dispatch_notification_channels,
    list_notifications,
    mark_notification_read,
    queue_notification,
    sync_smart_notifications,
)

router = APIRouter()


@router.get("/notifications", response_model=list[NotificationResponse])
async def get_notifications(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[NotificationResponse]:
    logs = await list_logs(db, current_user.id)
    created = await sync_smart_notifications(db, current_user, logs)
    await dispatch_notification_channels(db, current_user, created)
    notifications = await list_notifications(db, current_user.id)
    return [NotificationResponse.model_validate(item) for item in notifications]


@router.post("/notifications/{notification_id}/read", response_model=NotificationMarkReadResponse)
async def read_notification(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NotificationMarkReadResponse:
    notification = await mark_notification_read(db, current_user.id, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    return NotificationMarkReadResponse(message="Notification marked as read")


@router.post("/notifications/test", response_model=NotificationResponse)
async def send_test_notification(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NotificationResponse:
    notification = await queue_notification(
        db,
        current_user.id,
        "Test notification",
        "Your notification channels are connected and ready.",
    )
    await dispatch_notification_channels(db, current_user, [notification])
    return NotificationResponse.model_validate(notification)
