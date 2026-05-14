from celery import Celery

from app.core.config import settings

celery_app = Celery("pulsepilot", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.beat_schedule = {
    "send-reminders-every-hour": {
        "task": "app.tasks.jobs.send_due_reminders",
        "schedule": 3600.0,
    },
    "weekly-reports-every-monday": {
        "task": "app.tasks.jobs.send_weekly_reports",
        "schedule": 604800.0,
    },
}
celery_app.conf.timezone = "UTC"

