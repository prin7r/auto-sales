"""Celery tasks: budget rebalancing and creative monitoring."""
import asyncio
import structlog
from app.celery_app import celery_app
from app.services.budget_engine import BudgetRebalanceEngine
from app.services.creative_monitor import CreativeMonitor

logger = structlog.get_logger(__name__)


@celery_app.task(
    name="app.tasks.budget_tasks.rebalance_budgets",
    bind=True,
    max_retries=2,
    default_retry_delay=600,
    queue="default",
)
def rebalance_budgets(self):
    """ROMI-driven budget rebalancing across all platforms (every 4h)."""
    try:
        engine = BudgetRebalanceEngine()
        result = asyncio.run(engine.run())
        logger.info("task.rebalance_budgets.done", result=result)
        return result
    except Exception as exc:
        logger.error("task.rebalance_budgets.error", error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(
    name="app.tasks.budget_tasks.monitor_creatives",
    bind=True,
    max_retries=2,
    default_retry_delay=120,
    queue="default",
)
def monitor_creatives(self):
    """Hourly creative performance monitor — pauses underperformers."""
    try:
        monitor = CreativeMonitor()
        result = asyncio.run(monitor.run())
        logger.info("task.monitor_creatives.done", result=result)
        return result
    except Exception as exc:
        logger.error("task.monitor_creatives.error", error=str(exc))
        raise self.retry(exc=exc)
