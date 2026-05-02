"""FastAPI routes — webhook receivers + manual trigger endpoints."""
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from pydantic import BaseModel
import asyncio
import structlog
from app.services.audience_sync import AudienceSyncService
from app.services.budget_engine import BudgetRebalanceEngine
from app.services.creative_monitor import CreativeMonitor
from app.services.telegram_reporter import TelegramReporter

logger = structlog.get_logger(__name__)
router = APIRouter()


# --- Health ---
@router.get("/health")
async def health():
    return {"status": "ok"}


# --- amoCRM Webhook receiver ---
class AmoCRMWebhookPayload(BaseModel):
    leads: dict | None = None
    contacts: dict | None = None
    unsorted: dict | None = None


@router.post("/webhooks/amocrm")
async def amocrm_webhook(payload: AmoCRMWebhookPayload, background_tasks: BackgroundTasks):
    """
    Receive amoCRM webhooks for deal status changes.
    Used to trigger offline conversion upload to Yandex/VK when deal is Won.
    """
    logger.info("webhook.amocrm.received", has_leads=bool(payload.leads))

    if payload.leads and payload.leads.get("status"):
        # Deal status changed → check for Won status → upload conversion
        for lead in payload.leads["status"]:
            if str(lead.get("status_id")) == "142":  # Won
                background_tasks.add_task(_upload_won_conversion, lead)

    return {"ok": True}


async def _upload_won_conversion(lead: dict):
    """Background task: upload won deal as offline conversion to Yandex."""
    from app.services.yandex_direct import YandexDirectClient
    try:
        client = YandexDirectClient()
        yclid = lead.get("custom_fields", {}).get("yclid", "")
        if yclid:
            await client.upload_offline_conversions([{
                "yclid": yclid,
                "goal_id": 1,  # Replace with your Yandex Metrika goal ID
                "datetime": lead.get("closed_at", ""),
                "revenue": float(lead.get("price", 0)),
            }])
    except Exception as e:
        logger.error("webhook.won_conversion.error", error=str(e))


# --- Manual triggers (protected in production by auth middleware) ---
@router.post("/api/sync-audiences")
async def trigger_audience_sync():
    """Manually trigger CRM → audience sync."""
    service = AudienceSyncService()
    result = await service.run()
    return result


@router.post("/api/budget-rebalance")
async def trigger_budget_rebalance():
    """Manually trigger ROMI budget rebalancing."""
    engine = BudgetRebalanceEngine()
    result = await engine.run()
    return result


@router.post("/api/creative-pause")
async def trigger_creative_monitor():
    """Manually trigger creative performance monitor."""
    monitor = CreativeMonitor()
    result = await monitor.run()
    return result


@router.post("/api/report")
async def trigger_report():
    """Manually send daily ROMI report to Telegram."""
    reporter = TelegramReporter()
    sent = await reporter.send_daily_report()
    return {"sent": sent}
