"""Celery tasks: audience sync."""
import asyncio
import structlog
from app.celery_app import celery_app
from app.services.audience_sync import AudienceSyncService

logger = structlog.get_logger(__name__)


@celery_app.task(
    name="app.tasks.sync_tasks.sync_audiences",
    bind=True,
    max_retries=3,
    default_retry_delay=300,
    queue="sync",
)
def sync_audiences(self):
    """Daily CRM → Yandex + VK audience sync."""
    try:
        service = AudienceSyncService()
        result = asyncio.run(service.run())
        logger.info("task.sync_audiences.done", result=result)
        return result
    except Exception as exc:
        logger.error("task.sync_audiences.error", error=str(exc))
        raise self.retry(exc=exc)
