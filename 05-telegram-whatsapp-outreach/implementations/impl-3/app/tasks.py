"""Celery tasks for WhatsApp Global Outreach — drip sequences and analytics."""
from __future__ import annotations

import os
from celery import Celery
from celery.schedules import crontab

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "whatsapp_outreach",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.tasks"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        # Send due drip touchpoints every 30 minutes
        "drip-sender": {
            "task": "app.tasks.send_due_drip_messages",
            "schedule": crontab(minute="*/30"),
        },
        # Daily analytics snapshot
        "daily-analytics": {
            "task": "app.tasks.compute_daily_analytics",
            "schedule": crontab(hour=6, minute=0),
        },
        # Follow up with non-responders after 24h
        "followup-nonresponders": {
            "task": "app.tasks.send_followup_templates",
            "schedule": crontab(hour="*/6", minute=0),
        },
    },
)


@celery.task(name="app.tasks.send_due_drip_messages")
def send_due_drip_messages():
    """Send drip touchpoints that are due now."""
    from datetime import datetime, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.models import DripEnrollment, Lead
    from app.whatsapp.client import WhatsAppClient

    DATABASE_URL = os.environ["DATABASE_URL"]
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    wa = WhatsAppClient()

    now = datetime.now(timezone.utc)

    with Session() as db:
        due = (
            db.query(DripEnrollment)
            .filter(
                DripEnrollment.status == "active",
                DripEnrollment.next_touch_at <= now,
            )
            .all()
        )

        for enrollment in due:
            lead = db.query(Lead).filter(Lead.id == enrollment.lead_id).first()
            if not lead:
                continue

            touch = enrollment.current_touch
            template = _get_drip_template(touch)

            if template:
                wa.send_template(
                    phone=lead.phone,
                    template_name=template,
                    language_code="en",
                    components=[
                        {"type": "body", "parameters": [{"type": "text", "text": lead.name or "there"}]}
                    ],
                )

            # Advance to next touch
            next_delays = [24, 72, 168, 336]  # hours between touches
            if touch < 4:
                enrollment.current_touch = touch + 1
                delay_hours = next_delays[touch] if touch < len(next_delays) else 168
                from datetime import timedelta
                enrollment.next_touch_at = now + timedelta(hours=delay_hours)
            else:
                enrollment.status = "completed"

        db.commit()


def _get_drip_template(touch: int) -> str | None:
    """Map touch index to WhatsApp template name."""
    templates = {
        0: os.environ.get("TEMPLATE_WELCOME_CTWA", "wa_welcome_ctwa"),
        1: "wa_case_study",
        2: "wa_education_content",
        3: os.environ.get("TEMPLATE_DEMO_INVITE", "wa_demo_invite"),
        4: "wa_breakup",
    }
    return templates.get(touch)


@celery.task(name="app.tasks.send_followup_templates")
def send_followup_templates():
    """Send 24h follow-up to non-responding leads."""
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.models import Lead, Conversation
    from app.whatsapp.client import WhatsAppClient
    from sqlalchemy import func

    DATABASE_URL = os.environ["DATABASE_URL"]
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)
    wa = WhatsAppClient()
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=24)

    with Session() as db:
        # Leads contacted but no inbound reply in 24h
        contacted_leads = (
            db.query(Lead)
            .filter(
                Lead.status == "contacted",
                Lead.last_contacted <= cutoff,
            )
            .limit(50)
            .all()
        )

        for lead in contacted_leads:
            has_reply = (
                db.query(Conversation)
                .filter(
                    Conversation.lead_id == lead.id,
                    Conversation.direction == "inbound",
                    Conversation.sent_at >= cutoff,
                )
                .first()
            )
            if not has_reply:
                template = os.environ.get("TEMPLATE_FOLLOWUP_24H", "wa_followup_24h")
                wa.send_template(
                    phone=lead.phone,
                    template_name=template,
                    language_code="en",
                )


@celery.task(name="app.tasks.compute_daily_analytics")
def compute_daily_analytics():
    """Compute and store daily analytics snapshot."""
    from datetime import date
    from sqlalchemy import create_engine, func
    from sqlalchemy.orm import sessionmaker
    from app.models import Lead, DripEnrollment, FlowResponse
    from app.models import Base

    DATABASE_URL = os.environ["DATABASE_URL"]
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
    Session = sessionmaker(bind=engine)

    with Session() as db:
        today = date.today()
        total = db.query(Lead).count()
        wa_count = db.query(Lead).filter(Lead.channel == "whatsapp").count()
        tg_count = db.query(Lead).filter(Lead.channel == "telegram").count()
        flows_completed = db.query(FlowResponse).count()
        qualified = db.query(Lead).filter(Lead.status == "qualified").count()
        demos = db.query(Lead).filter(Lead.status == "demo_booked").count()

        from loguru import logger
        logger.info(
            f"[ANALYTICS] Daily snapshot: total={total} wa={wa_count} tg={tg_count} "
            f"flows={flows_completed} qualified={qualified} demos={demos}"
        )
