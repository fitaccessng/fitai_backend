from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject: str
    body: str
    status: str
    sent_at: datetime | None = None


class NotificationMarkReadResponse(BaseModel):
    message: str
