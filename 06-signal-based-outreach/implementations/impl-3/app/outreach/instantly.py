"""Instantly.ai integration — deploy email sequences."""
from __future__ import annotations

import os
from typing import List

import httpx
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Sequence, Touchpoint

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)

INSTANTLY_BASE = "https://api.instantly.ai/api/v2"


def deploy_sequence(sequence_id: str):
    """Create an Instantly.ai sequence and add all email touchpoints."""
    api_key = os.environ.get("INSTANTLY_API_KEY")
    if not api_key:
        logger.warning("[INSTANTLY] INSTANTLY_API_KEY not set — skipping email deployment")
        return

    with Session() as db:
        seq = db.query(Sequence).filter(Sequence.id == sequence_id).first()
        if not seq:
            logger.error(f"[INSTANTLY] Sequence {sequence_id} not found")
            return

        email_touches = [t for t in seq.touchpoints if t.channel == "email"]
        if not email_touches:
            logger.warning(f"[INSTANTLY] No email touchpoints for sequence {sequence_id}")
            return

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        }

        # Create lead in Instantly v2 API
        lead_resp = httpx.post(
            f"{INSTANTLY_BASE}/leads",
            headers=headers,
            json={
                "campaign": os.environ.get("INSTANTLY_CAMPAIGN_ID", ""),
                "skip_if_in_workspace": True,
                "leads": [{
                    "email": seq.contact_email,
                    "first_name": (seq.contact_name or "").split()[0],
                    "last_name": " ".join((seq.contact_name or "").split()[1:]),
                    "company_name": seq.company_name or "",
                    "personalization": email_touches[0].body if email_touches else "",
                    "custom_variables": {
                        "signal_type": seq.signal_type or "",
                        "language": seq.language,
                        "sequence_id": str(seq.id),
                    },
                }],
            },
            timeout=30,
        )

        if lead_resp.is_success:
            data = lead_resp.json()
            instantly_id = data.get("id") or str(seq.id)
            seq.instantly_sequence_id = instantly_id
            db.commit()
            logger.info(f"[INSTANTLY] Lead {seq.contact_email} added to campaign (seq={sequence_id})")
        else:
            logger.error(f"[INSTANTLY] Failed to add lead: {lead_resp.status_code} {lead_resp.text}")


def process_instantly_webhook(event: dict, db):
    """Handle Instantly.ai webhook events (opens, replies, bounces)."""
    from app.feedback.ab_tracker import record_event

    event_type = event.get("event_type", "")
    email = event.get("lead_email", "")
    custom_vars = event.get("custom_variables", {})
    sequence_id = custom_vars.get("sequence_id")

    if not sequence_id:
        return

    if event_type in ("email_opened", "lead.opened"):
        record_event(sequence_id, "open", db=db)
    elif event_type in ("email_replied", "lead.replied"):
        record_event(sequence_id, "reply", reply_text=event.get("reply_body", ""), db=db)
    elif event_type in ("email_bounced", "lead.bounced"):
        record_event(sequence_id, "bounce", db=db)
