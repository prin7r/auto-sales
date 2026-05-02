"""Celery application with RedBeat scheduler."""
from celery import Celery
from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "full_russian_stack",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.sync_tasks",
        "app.tasks.budget_tasks",
        "app.tasks.report_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,

    # RedBeat uses Redis as schedule store (survives restarts)
    redbeat_redis_url=settings.redis_url,
    redbeat_key_prefix="celery:beat:",

    beat_schedule={
        "audience-sync-daily": {
            "task": "app.tasks.sync_tasks.sync_audiences",
            "schedule": 86400,  # 24h
            "options": {"queue": "sync"},
        },
        "budget-rebalance-4h": {
            "task": "app.tasks.budget_tasks.rebalance_budgets",
            "schedule": 14400,  # 4h
            "options": {"queue": "default"},
        },
        "creative-monitor-hourly": {
            "task": "app.tasks.budget_tasks.monitor_creatives",
            "schedule": 3600,  # 1h
            "options": {"queue": "default"},
        },
        "daily-report-weekdays": {
            "task": "app.tasks.report_tasks.send_daily_report",
            "schedule": 86400,
            "options": {"queue": "reports"},
        },
    },
)
