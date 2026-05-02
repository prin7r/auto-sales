"""Celery app for Russia CRM Stack."""
from celery import Celery
from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "russia_crm_stack",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.drip_tasks", "app.tasks.report_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    redbeat_redis_url=settings.redis_url,
    redbeat_key_prefix="crm:beat:",

    beat_schedule={
        # Check for drip leads that need their next step — daily
        "drip-step-check-daily": {
            "task": "app.tasks.drip_tasks.check_drip_steps",
            "schedule": 86400,
            "options": {"queue": "drip"},
        },
        # Weekly analytics report to Telegram
        "weekly-report-monday": {
            "task": "app.tasks.report_tasks.send_weekly_report",
            "schedule": 604800,
            "options": {"queue": "reports"},
        },
    },
)
