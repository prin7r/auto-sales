"""A/B feedback loop — tracks reply rates and improves system prompts monthly."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from loguru import logger
from sqlalchemy import Integer, create_engine, func
from sqlalchemy.orm import Session, sessionmaker

from app.models import ABResult, Sequence, PromptVersion, Touchpoint

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
_Session = sessionmaker(bind=engine)


def record_event(
    sequence_id: str,
    event_type: str,
    reply_text: Optional[str] = None,
    db: Optional[Session] = None,
):
    """Record a feedback event (open, reply, bounce) from Instantly webhook."""
    own_session = db is None
    if own_session:
        db = _Session()

    try:
        seq = db.query(Sequence).filter(Sequence.id == sequence_id).first()
        if not seq:
            logger.warning(f"[AB_TRACKER] Sequence {sequence_id} not found")
            return

        if event_type == "open":
            # Update existing AB result or create new
            existing = db.query(ABResult).filter(ABResult.sequence_id == seq.id).first()
            if existing:
                existing.opened = True
            else:
                db.add(ABResult(
                    sequence_id=seq.id,
                    prompt_variant=seq.prompt_variant,
                    prompt_version=seq.prompt_version,
                    signal_type=seq.signal_type,
                    language=seq.language,
                    opened=True,
                ))

        elif event_type == "reply":
            seq.replied = True
            seq.reply_at = datetime.now(timezone.utc)
            seq.status = "replied"

            existing = db.query(ABResult).filter(ABResult.sequence_id == seq.id).first()
            if existing:
                existing.replied = True
                if seq.started_at:
                    delta = datetime.now(timezone.utc) - seq.started_at
                    existing.days_to_reply = delta.days
            else:
                db.add(ABResult(
                    sequence_id=seq.id,
                    prompt_variant=seq.prompt_variant,
                    prompt_version=seq.prompt_version,
                    signal_type=seq.signal_type,
                    language=seq.language,
                    opened=True,
                    replied=True,
                ))

            # Notify CRM
            _notify_crm_reply(seq, reply_text)

        elif event_type == "bounce":
            seq.status = "bounced"

        db.commit()
        logger.info(f"[AB_TRACKER] Recorded {event_type} for sequence {sequence_id}")

    finally:
        if own_session:
            db.close()


def run_monthly_prompt_review():
    """
    Analyze A/B results, identify winning prompt patterns,
    and generate an improved prompt for next cycle.
    """
    with _Session() as db:
        # Calculate reply rates per variant per signal type
        results = (
            db.query(
                ABResult.prompt_variant,
                ABResult.signal_type,
                ABResult.language,
                func.count(ABResult.id).label("total"),
                func.sum(ABResult.replied.cast(Integer)).label("replied"),
            )
            .group_by(ABResult.prompt_variant, ABResult.signal_type, ABResult.language)
            .all()
        )

        if not results:
            logger.info("[AB_TRACKER] No A/B results yet — skipping prompt review")
            return

        # Find winning variant per signal_type + language
        winners = {}
        for row in results:
            total = row.total or 1
            reply_rate = (row.replied or 0) / total
            key = (row.signal_type, row.language)
            if key not in winners or reply_rate > winners[key]["rate"]:
                winners[key] = {
                    "variant": row.prompt_variant,
                    "rate": reply_rate,
                    "total": total,
                }

        summary = "\n".join(
            f"  {sig_type}/{lang}: Winner={v['variant']} rate={v['rate']:.1%} (n={v['total']})"
            for (sig_type, lang), v in winners.items()
        )
        logger.info(f"[AB_TRACKER] Monthly review:\n{summary}")

        # Update prompt version reply_rates in DB
        for (sig_type, lang), winner_data in winners.items():
            prompt = (
                db.query(PromptVersion)
                .filter(
                    PromptVersion.variant == winner_data["variant"],
                    PromptVersion.is_active == True,
                )
                .first()
            )
            if prompt:
                prompt.reply_rate = winner_data["rate"]

        db.commit()
        logger.info("[AB_TRACKER] Prompt review complete — update system_prompts manually based on findings")


def _notify_crm_reply(seq: Sequence, reply_text: Optional[str]):
    """Notify team of a reply via Slack/Telegram."""
    import httpx

    slack_url = os.environ.get("SLACK_WEBHOOK_URL")
    if slack_url:
        try:
            httpx.post(
                slack_url,
                json={
                    "text": (
                        f"📬 Reply received!\n"
                        f"Company: {seq.company_name}\n"
                        f"Email: {seq.contact_email}\n"
                        f"Signal: {seq.signal_type}\n"
                        f"Language: {seq.language}\n"
                        f"Preview: {(reply_text or '')[:200]}"
                    )
                },
                timeout=5,
            )
        except Exception:
            pass
