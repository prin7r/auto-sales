"""Celery tasks: weekly analytics report."""
import asyncio
import structlog
from app.celery_app import celery_app

logger = structlog.get_logger(__name__)


@celery_app.task(
    name="app.tasks.report_tasks.send_weekly_report",
    bind=True,
    max_retries=2,
    queue="reports",
)
def send_weekly_report(self):
    """Monday morning: send pipeline + drip analytics to Telegram sales channel."""
    try:
        result = asyncio.run(_send_weekly_report_async())
        logger.info("task.weekly_report.done", result=result)
        return result
    except Exception as exc:
        logger.error("task.weekly_report.error", error=str(exc))
        raise self.retry(exc=exc)


async def _send_weekly_report_async() -> dict:
    from app.services.kommo import KommoClient
    from app.services.bothelp import BotHelpClient
    from app.core.config import get_settings
    import httpx

    settings = get_settings()
    kommo = KommoClient()
    bothelp = BotHelpClient()

    pipeline_stats = await kommo.get_pipeline_stats()
    bot_stats = await bothelp.get_overall_stats()

    # Format report
    total = pipeline_stats.get("total_deals", 0)
    by_stage = pipeline_stats.get("by_stage", {})
    won = by_stage.get(str(settings.kommo_stage_won), 0)
    demo = by_stage.get(str(settings.kommo_stage_demo_booked), 0)

    text = (
        f"📊 *Weekly CRM Report*\n\n"
        f"📥 Total deals: *{total}*\n"
        f"🗓️ Demos booked: *{demo}*\n"
        f"✅ Won this week: *{won}*\n\n"
        f"🤖 *Bot Stats:*\n"
        f"  • Total subscribers: {bot_stats.get('total_subscribers', 'N/A')}\n"
        f"  • Active: {bot_stats.get('active_subscribers', 'N/A')}\n"
    )

    if settings.telegram_bot_token and settings.telegram_sales_channel_id:
        async with httpx.AsyncClient(timeout=15) as client:
            await client.post(
                f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
                json={
                    "chat_id": settings.telegram_sales_channel_id,
                    "text": text,
                    "parse_mode": "Markdown",
                },
            )

    return {"pipeline": pipeline_stats, "bot": bot_stats}
