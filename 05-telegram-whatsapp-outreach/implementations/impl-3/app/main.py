"""FastAPI entry point — WhatsApp-Primary Global Outreach Stack."""
from __future__ import annotations

import hashlib
import hmac
import os
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Query, Request
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base, Lead, Conversation, DripEnrollment
from app.schemas import LeadResponse, MessageSendRequest
from app.whatsapp.client import WhatsAppClient
from app.whatsapp.flows import handle_flow_response
from app.agent.qualification import QualificationAgent
from app.integrations.apollo import enrich_lead
from app.integrations.hubspot import create_hubspot_contact_and_deal

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

VERIFY_TOKEN = os.environ.get("META_WEBHOOK_VERIFY_TOKEN", "verify_token")
APP_SECRET = os.environ.get("META_APP_SECRET", "")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="WhatsApp Global Outreach",
    description="WhatsApp-primary B2B outreach for international markets",
    version="1.0.0",
    lifespan=lifespan,
)

wa_client = WhatsAppClient()
ai_agent = QualificationAgent()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── WhatsApp Webhook ───────────────────────────────────────────────────────────

@app.get("/webhook/whatsapp")
def verify_whatsapp_webhook(
    hub_mode: str = Query(alias="hub.mode", default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default=""),
    hub_challenge: str = Query(alias="hub.challenge", default=""),
):
    """Meta webhook verification (GET request)."""
    if hub_mode == "subscribe" and hub_verify_token == VERIFY_TOKEN:
        logger.info("[WHATSAPP_WEBHOOK] Verified successfully")
        return int(hub_challenge)
    raise HTTPException(403, "Webhook verification failed")


@app.post("/webhook/whatsapp")
async def receive_whatsapp_message(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Receive incoming WhatsApp messages and flow responses."""
    body = await request.body()

    # Verify signature (production security)
    if APP_SECRET:
        sig = request.headers.get("X-Hub-Signature-256", "")
        expected = "sha256=" + hmac.new(
            APP_SECRET.encode(), body, hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(sig, expected):
            raise HTTPException(403, "Invalid signature")

    data = await request.json()

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            # Handle incoming messages
            for msg in value.get("messages", []):
                background_tasks.add_task(
                    process_incoming_message,
                    msg,
                    value.get("contacts", [{}])[0],
                )

            # Handle WhatsApp Flow responses
            for flow_resp in value.get("statuses", []):
                if flow_resp.get("type") == "interactive":
                    background_tasks.add_task(
                        handle_flow_response,
                        flow_resp,
                        db,
                    )

    return {"status": "ok"}


async def process_incoming_message(msg: Dict[str, Any], contact: Dict[str, Any]):
    """Process an inbound WhatsApp message."""
    db = SessionLocal()
    try:
        phone = msg.get("from", "")
        name = contact.get("profile", {}).get("name", "")
        msg_type = msg.get("type", "text")
        text = msg.get("text", {}).get("body", "") if msg_type == "text" else ""

        logger.info(f"[WHATSAPP_WEBHOOK] Inbound from {phone}: {text[:100]}")

        # Route Russian numbers to Telegram
        if _is_russian_number(phone):
            _route_to_telegram(phone, name, text)
            return

        # Find or create lead
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if not lead:
            lead = Lead(
                phone=phone,
                name=name,
                channel="whatsapp",
                status="new",
            )
            db.add(lead)
            db.commit()
            db.refresh(lead)

            # Enrich and send welcome + flow
            enrich_lead(lead.id)
            _send_welcome_flow(lead)

        # Log conversation
        conv = Conversation(
            lead_id=lead.id,
            wamid=msg.get("id"),
            direction="inbound",
            message_type=msg_type,
            content={"text": text, "raw": msg},
        )
        db.add(conv)
        db.commit()

        # If lead is in qualification conversation, route to AI agent
        if lead.status in ("contacted", "flow_sent"):
            ai_response = ai_agent.respond(lead, text, db)
            if ai_response:
                wa_client.send_text(phone, ai_response)
                db.add(Conversation(
                    lead_id=lead.id,
                    direction="outbound",
                    message_type="text",
                    content={"text": ai_response},
                    ai_generated=True,
                ))
                db.commit()

    except Exception as e:
        logger.error(f"[WHATSAPP_WEBHOOK] Error processing message from {msg.get('from')}: {e}")
    finally:
        db.close()


def _is_russian_number(phone: str) -> bool:
    """Check if phone number has +7 prefix (Russia)."""
    clean = phone.strip().lstrip("+")
    return clean.startswith("7") and len(clean) == 11


def _route_to_telegram(phone: str, name: str, text: str):
    """Forward Russian lead to Telegram AI agent (impl-2)."""
    import httpx

    webhook_url = os.environ.get("TELEGRAM_AGENT_WEBHOOK_URL")
    if not webhook_url:
        logger.warning("[WHATSAPP] Telegram agent webhook not configured")
        return

    try:
        httpx.post(
            webhook_url,
            json={"phone": phone, "name": name, "message": text, "source": "whatsapp_redirect"},
            timeout=5,
        )
        logger.info(f"[WHATSAPP] Routed RU lead {phone} to Telegram agent")
    except Exception as e:
        logger.error(f"[WHATSAPP] Telegram routing failed: {e}")


def _send_welcome_flow(lead: Lead):
    """Send welcome template + WhatsApp Flow to new lead."""
    template_name = os.environ.get("TEMPLATE_WELCOME_CTWA", "wa_welcome_ctwa")
    wa_client.send_template(
        phone=lead.phone,
        template_name=template_name,
        language_code=os.environ.get("TEMPLATE_LANGUAGE", "en"),
        components=[
            {
                "type": "body",
                "parameters": [{"type": "text", "text": lead.name or "there"}],
            }
        ],
    )


# ── REST API ───────────────────────────────────────────────────────────────────

@app.get("/api/leads", response_model=List[LeadResponse])
def list_leads(
    status: Optional[str] = Query(None),
    channel: Optional[str] = Query(None),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    q = db.query(Lead)
    if status:
        q = q.filter(Lead.status == status)
    if channel:
        q = q.filter(Lead.channel == channel)
    return q.order_by(Lead.created_at.desc()).limit(limit).all()


@app.get("/api/leads/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: UUID, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    return lead


@app.post("/api/leads/{lead_id}/qualify")
def manually_qualify(lead_id: UUID, db: Session = Depends(get_db)):
    """Manually mark a lead as qualified."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    from datetime import datetime, timezone
    lead.status = "qualified"
    lead.qualified_at = datetime.now(timezone.utc)
    db.commit()
    create_hubspot_contact_and_deal(lead)
    return {"status": "qualified", "lead_id": str(lead_id)}


@app.post("/api/messages/send")
def send_message(
    payload: MessageSendRequest,
    db: Session = Depends(get_db),
):
    """Send outbound WhatsApp message to a lead."""
    lead = db.query(Lead).filter(Lead.phone == payload.phone).first()
    wa_client.send_text(payload.phone, payload.message)

    if lead:
        db.add(Conversation(
            lead_id=lead.id,
            direction="outbound",
            message_type="text",
            content={"text": payload.message},
        ))
        db.commit()
    return {"status": "sent"}


@app.get("/api/analytics")
def get_analytics(db: Session = Depends(get_db)):
    """Basic outreach performance metrics."""
    from sqlalchemy import func
    total = db.query(Lead).count()
    by_status = db.query(Lead.status, func.count(Lead.id)).group_by(Lead.status).all()
    by_channel = db.query(Lead.channel, func.count(Lead.id)).group_by(Lead.channel).all()
    return {
        "total_leads": total,
        "by_status": dict(by_status),
        "by_channel": dict(by_channel),
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "whatsapp-global-outreach"}
