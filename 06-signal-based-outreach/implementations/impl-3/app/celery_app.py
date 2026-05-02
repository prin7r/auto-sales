"""Celery tasks for Signal-to-Sequence Engine."""
from __future__ import annotations

import os
from celery import Celery
from celery.schedules import crontab

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "signal_engine",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.celery_app"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "app.celery_app.process_signal": {"queue": "signals"},
        "app.celery_app.send_due_touchpoints": {"queue": "sequences"},
        "app.celery_app.run_monthly_review": {"queue": "feedback"},
        "app.celery_app.compute_analytics": {"queue": "feedback"},
    },
    beat_schedule={
        # Send due touchpoints every hour
        "send-touchpoints-hourly": {
            "task": "app.celery_app.send_due_touchpoints",
            "schedule": crontab(minute=0),
        },
        # Monthly A/B prompt review (1st of each month at 09:00 UTC)
        "monthly-prompt-review": {
            "task": "app.celery_app.run_monthly_review",
            "schedule": crontab(day_of_month=1, hour=9, minute=0),
        },
        # Daily analytics
        "daily-analytics": {
            "task": "app.celery_app.compute_analytics",
            "schedule": crontab(hour=7, minute=0),
        },
    },
)


@celery.task(name="app.celery_app.process_signal", bind=True, max_retries=2)
def process_signal(self, signal_id: str):
    """Generate AI sequence for a new signal event."""
    from app.ai_engine.sequence_generator import SequenceGenerator
    try:
        gen = SequenceGenerator()
        gen.generate_for_signal(signal_id)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)


@celery.task(name="app.celery_app.send_due_touchpoints")
def send_due_touchpoints():
    """Send all touchpoints scheduled for the current hour."""
    from datetime import datetime, timedelta, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.models import Touchpoint, Sequence
    from app.outreach.telegram_sender import send_telegram_dm
    from app.outreach.heyreach import send_linkedin_inmail

    DATABASE_URL = os.environ["DATABASE_URL"]
    eng = create_engine(DATABASE_URL, pool_pre_ping=True)
    Sess = sessionmaker(bind=eng)
    now = datetime.now(timezone.utc)
    window = now + timedelta(hours=1)

    with Sess() as db:
        due = (
            db.query(Touchpoint)
            .join(Sequence)
            .filter(
                Touchpoint.status == "pending",
                Touchpoint.scheduled_at <= window,
                Sequence.status.in_(["active", "generating"]),
            )
            .all()
        )

        for tp in due:
            seq = db.query(Sequence).filter(Sequence.id == tp.sequence_id).first()
            if not seq:
                continue

            sent = False
            if tp.channel == "telegram" and seq.signal and seq.signal.contact_telegram:
                sent = send_telegram_dm(seq.signal.contact_telegram, tp.body)
            elif tp.channel == "linkedin" and seq.signal and seq.signal.contact_linkedin:
                sent = send_linkedin_inmail(
                    seq.signal.contact_linkedin,
                    tp.body,
                    subject=tp.subject or "",
                )
            # Email is handled by Instantly.ai — mark as sent
            elif tp.channel == "email":
                sent = True  # Instantly manages email scheduling

            if sent:
                tp.status = "sent"
                tp.sent_at = now

        db.commit()


@celery.task(name="app.celery_app.run_monthly_review")
def run_monthly_review():
    """Monthly A/B feedback loop analysis."""
    from app.feedback.ab_tracker import run_monthly_prompt_review
    run_monthly_prompt_review()


@celery.task(name="app.celery_app.compute_analytics")
def compute_analytics():
    """Compute daily analytics snapshot."""
    from datetime import date
    from sqlalchemy import create_engine, func
    from sqlalchemy.orm import sessionmaker
    from app.models import Signal, Sequence, ABResult

    DATABASE_URL = os.environ["DATABASE_URL"]
    eng = create_engine(DATABASE_URL, pool_pre_ping=True)
    Sess = sessionmaker(bind=eng)

    with Sess() as db:
        total_signals = db.query(Signal).count()
        total_seqs = db.query(Sequence).count()
        replied = db.query(Sequence).filter(Sequence.replied == True).count()

        from loguru import logger
        logger.info(
            f"[ANALYTICS] Daily: signals={total_signals} sequences={total_seqs} "
            f"replied={replied} reply_rate={replied/max(total_seqs,1):.1%}"
        )
