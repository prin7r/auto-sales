"""Celery tasks: drip sequence management."""
import asyncio
import structlog
from app.celery_app import celery_app

logger = structlog.get_logger(__name__)


@celery_app.task(
    name="app.tasks.drip_tasks.check_drip_steps",
    bind=True,
    max_retries=2,
    queue="drip",
)
def check_drip_steps(self):
    """
    Daily check: BotHelp handles actual sending.
    This task records completion status and updates Kommo notes.
    """
    try:
        result = asyncio.run(_check_drip_steps_async())
        logger.info("task.check_drip_steps.done", result=result)
        return result
    except Exception as exc:
        logger.error("task.check_drip_steps.error", error=str(exc))
        raise self.retry(exc=exc)


async def _check_drip_steps_async() -> dict:
    from app.services.drip_scheduler import DripScheduler
    scheduler = DripScheduler()
    stats = await scheduler.get_drip_analytics()
    return {"drip_analytics": stats}
