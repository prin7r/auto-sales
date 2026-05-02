"""FastAPI entry point for AI-Native Signal-to-Sequence Engine."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import List, Optional
from uuid import UUID

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base, Signal, Sequence, Touchpoint, PromptVersion
from app.schemas import (
    FeedbackCreate,
    SignalCreate,
    SignalResponse,
    SequenceResponse,
    TouchpointResponse,
)
from app.celery_app import process_signal

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Signal-to-Sequence Engine",
    description="AI-personalized bilingual outreach sequences from any signal type",
    version="1.0.0",
    lifespan=lifespan,
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Signals ────────────────────────────────────────────────────────────────────

@app.post("/api/signals", response_model=SignalResponse, status_code=201)
def ingest_signal(payload: SignalCreate, db: Session = Depends(get_db)):
    """
    Ingest a new signal event. Triggers AI sequence generation.
    Signal types: hiring | champion_job_change | funding | web_visit | content_engagement
    """
    signal = Signal(
        signal_type=payload.signal_type,
        company_name=payload.company_name,
        company_domain=payload.company_domain,
        company_size=payload.company_size,
        industry=payload.industry,
        country=payload.country,
        signal_detail=payload.signal_detail,
        source=payload.source,
        source_url=payload.source_url,
        contact_name=payload.contact_name,
        contact_title=payload.contact_title,
        contact_email=payload.contact_email,
        contact_linkedin=payload.contact_linkedin,
        contact_telegram=payload.contact_telegram,
        contact_phone=payload.contact_phone,
        language=payload.language or "auto",
        relationship_tier=payload.relationship_tier,
        raw_data=payload.raw_data,
    )

    # Auto-set priority based on relationship tier
    tier_priority = {
        "past_customer": 1,
        "lost_deal": 1,
        "trial": 2,
        "engaged": 2,
        "cold": 3,
    }
    signal.priority = tier_priority.get(payload.relationship_tier, 3)

    db.add(signal)
    db.commit()
    db.refresh(signal)

    # Trigger async sequence generation
    process_signal.delay(str(signal.id))
    logger.info(f"[API] Signal {signal.id} ingested — type={signal.signal_type} priority={signal.priority}")

    return signal


@app.get("/api/signals", response_model=List[SignalResponse])
def list_signals(
    signal_type: Optional[str] = Query(None),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    q = db.query(Signal)
    if signal_type:
        q = q.filter(Signal.signal_type == signal_type)
    return q.order_by(Signal.created_at.desc()).limit(limit).all()


# ── Sequences ──────────────────────────────────────────────────────────────────

@app.get("/api/sequences", response_model=List[SequenceResponse])
def list_sequences(
    status: Optional[str] = Query(None),
    signal_type: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    limit: int = Query(50),
    db: Session = Depends(get_db),
):
    q = db.query(Sequence)
    if status:
        q = q.filter(Sequence.status == status)
    if signal_type:
        q = q.filter(Sequence.signal_type == signal_type)
    if language:
        q = q.filter(Sequence.language == language)
    return q.order_by(Sequence.generated_at.desc()).limit(limit).all()


@app.get("/api/sequences/{seq_id}", response_model=SequenceResponse)
def get_sequence(seq_id: UUID, db: Session = Depends(get_db)):
    seq = db.query(Sequence).filter(Sequence.id == seq_id).first()
    if not seq:
        raise HTTPException(404, "Sequence not found")
    return seq


@app.get("/api/sequences/{seq_id}/touchpoints", response_model=List[TouchpointResponse])
def get_touchpoints(seq_id: UUID, db: Session = Depends(get_db)):
    tps = (
        db.query(Touchpoint)
        .filter(Touchpoint.sequence_id == seq_id)
        .order_by(Touchpoint.touch_index)
        .all()
    )
    return tps


@app.patch("/api/sequences/{seq_id}/pause")
def pause_sequence(seq_id: UUID, db: Session = Depends(get_db)):
    seq = db.query(Sequence).filter(Sequence.id == seq_id).first()
    if not seq:
        raise HTTPException(404, "Sequence not found")
    seq.status = "paused"
    db.commit()
    return {"status": "paused", "sequence_id": str(seq_id)}


# ── Feedback (Instantly.ai webhook) ───────────────────────────────────────────

@app.post("/api/feedback")
async def receive_feedback(
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Receive feedback events from Instantly.ai webhook or manual input.
    Used for A/B tracking and reply notifications.
    """
    data = await request.json()

    from app.outreach.instantly import process_instantly_webhook
    process_instantly_webhook(data, db)
    return {"status": "recorded"}


# ── Analytics ─────────────────────────────────────────────────────────────────

@app.get("/api/analytics")
def get_analytics(db: Session = Depends(get_db)):
    """Performance metrics by signal type and language."""
    from sqlalchemy import func

    signals_by_type = dict(
        db.query(Signal.signal_type, func.count(Signal.id)).group_by(Signal.signal_type).all()
    )
    seqs_by_lang = dict(
        db.query(Sequence.language, func.count(Sequence.id)).group_by(Sequence.language).all()
    )
    total_replied = db.query(Sequence).filter(Sequence.replied == True).count()
    total_seqs = db.query(Sequence).count()

    return {
        "signals_by_type": signals_by_type,
        "sequences_by_language": seqs_by_lang,
        "total_sequences": total_seqs,
        "total_replied": total_replied,
        "overall_reply_rate": round(total_replied / max(total_seqs, 1), 4),
    }


# ── Prompts ────────────────────────────────────────────────────────────────────

@app.get("/api/prompts")
def list_prompts(db: Session = Depends(get_db)):
    """List prompt versions with A/B performance data."""
    prompts = db.query(PromptVersion).order_by(PromptVersion.version.desc()).limit(20).all()
    return [
        {
            "version": p.version,
            "variant": p.variant,
            "is_active": p.is_active,
            "reply_rate": float(p.reply_rate) if p.reply_rate else None,
            "sequences_count": p.sequences_count,
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }
        for p in prompts
    ]


@app.get("/health")
def health():
    return {"status": "ok", "service": "signal-to-sequence-engine"}
