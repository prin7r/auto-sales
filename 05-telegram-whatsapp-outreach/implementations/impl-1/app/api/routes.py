"""FastAPI routes — webhook receivers + admin endpoints."""
from fastapi import APIRouter, Request, BackgroundTasks, HTTPException, Header
from pydantic import BaseModel
import structlog
import hmac
import hashlib
from app.core.config import get_settings
from app.services.kommo import KommoClient
from app.services.wazzup import WazzupClient
from app.services.salesbot import SalesbotQualifier
from app.services.drip_scheduler import DripScheduler
from app.services.bothelp import BotHelpClient

logger = structlog.get_logger(__name__)
router = APIRouter()
settings = get_settings()

# Shared instances (stateless)
salesbot = SalesbotQualifier()


# --- Health ---
@router.get("/health")
async def health():
    return {"status": "ok"}


# --- Wazzup Webhook ---
@router.post("/webhooks/wazzup")
async def wazzup_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_wazzup_signature: str | None = Header(default=None),
):
    """
    Receive inbound messages from Wazzup (Telegram personal accounts + WhatsApp).
    Each inbound message:
      1. Creates/updates Kommo contact + deal
      2. Starts Salesbot qualification if new lead
      3. Continues existing qualification session
    """
    body = await request.body()

    # Verify signature
    if x_wazzup_signature and settings.wazzup_webhook_secret:
        wazzup = WazzupClient()
        if not wazzup.verify_webhook_signature(body, x_wazzup_signature):
            raise HTTPException(status_code=401, detail="Invalid signature")

    import json
    raw = json.loads(body)
    wazzup = WazzupClient()
    event = wazzup.parse_webhook_event(raw)

    if not event or event.get("event_type") != "message_in":
        return {"ok": True}

    background_tasks.add_task(handle_inbound_message, event)
    return {"ok": True}


async def handle_inbound_message(event: dict):
    """Process inbound message: CRM sync + qualification flow."""
    chat_id = event["chat_id"]
    platform = event["platform"]
    text = event.get("text", "").strip()
    sender_name = event.get("sender_name", "Unknown")

    logger.info("webhook.wazzup.message_in", platform=platform, chat_id=chat_id)

    kommo = KommoClient()

    # Check for existing qualification session
    session = salesbot.get_session(chat_id)

    if session:
        # Continue qualification
        is_complete = salesbot.record_answer(session, text)
        if is_complete:
            routing = await salesbot.finalize(session)
            logger.info("salesbot.qualified", chat_id=chat_id, routing=routing)
        else:
            # Ask next question
            question = salesbot.get_next_question(session)
            if question:
                wazzup = WazzupClient()
                if platform == "telegram":
                    await wazzup.send_telegram_message(chat_id, question["text"])
                else:
                    await wazzup.send_whatsapp_message(chat_id, question["text"])
    else:
        # New lead — create in Kommo and start qualification
        try:
            contact = await kommo.create_contact(name=sender_name)
            deal = await kommo.create_deal(
                contact_id=contact["id"],
                name=f"Lead from {platform}: {sender_name}",
            )
            deal_id = deal["id"]

            # Start qualification session
            session = salesbot.start_session(
                lead_id=deal_id,
                chat_id=chat_id,
                platform=platform,
            )

            # Send first question
            question = salesbot.get_next_question(session)
            if question:
                wazzup = WazzupClient()
                if platform == "telegram":
                    await wazzup.send_telegram_message(chat_id, question["text"])
                else:
                    await wazzup.send_whatsapp_message(chat_id, question["text"])

        except Exception as e:
            logger.error("handle_inbound_message.error", error=str(e))


# --- Kommo Webhook (deal status changes) ---
class KommoStatusWebhook(BaseModel):
    leads: dict | None = None


@router.post("/webhooks/kommo")
async def kommo_webhook(payload: KommoStatusWebhook):
    """
    Receive Kommo deal status changes.
    When demo is booked: remove lead from drip sequences.
    """
    if payload.leads and payload.leads.get("status"):
        for lead in payload.leads["status"]:
            if str(lead.get("status_id")) == str(settings.kommo_stage_demo_booked):
                logger.info("kommo.webhook.demo_booked", deal_id=lead.get("id"))
                # TODO: unenroll from drip using lead's Telegram chat ID
    return {"ok": True}


# --- Analytics dashboard data ---
@router.get("/api/analytics")
async def get_analytics():
    """Aggregate pipeline + drip analytics for the dashboard."""
    kommo = KommoClient()
    bothelp = BotHelpClient()

    pipeline_stats = await kommo.get_pipeline_stats()
    bot_stats = await bothelp.get_overall_stats()

    return {
        "pipeline": pipeline_stats,
        "bot": bot_stats,
    }


# --- Manual actions ---
@router.post("/api/broadcast")
async def send_broadcast(message: str, schedule_hour: int = 10):
    """Send a broadcast to all BotHelp subscribers."""
    from datetime import datetime
    bothelp = BotHelpClient()
    result = await bothelp.send_broadcast(message=message)
    return result


@router.get("/api/available-slots")
async def get_available_slots():
    """Return available Cal.com demo slots."""
    from app.services.cal_com import CalComClient
    cal = CalComClient()
    return await cal.get_available_slots()
