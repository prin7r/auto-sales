"""Celery tasks: daily Telegram report."""
import asyncio
import structlog
from app.celery_app import celery_app
from app.services.telegram_reporter import TelegramReporter

logger = structlog.get_logger(__name__)


@celery_app.task(
    name="app.tasks.report_tasks.send_daily_report",
    bind=True,
    max_retries=2,
    default_retry_delay=300,
    queue="reports",
)
def send_daily_report(self):
    """Weekday morning: send ROMI report to Telegram."""
    from datetime import datetime
    # Only Mon–Fri
    if datetime.utcnow().weekday() >= 5:
        return {"skipped": "weekend"}
    try:
        reporter = TelegramReporter()
        result = asyncio.run(reporter.send_daily_report())
        logger.info("task.send_daily_report.done", sent=result)
        return {"sent": result}
    except Exception as exc:
        logger.error("task.send_daily_report.error", error=str(exc))
        raise self.retry(exc=exc)
