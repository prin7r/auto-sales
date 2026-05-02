"""FastAPI entry point for AI Creative Factory."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import List, Optional
from uuid import UUID

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import Base, Brief, Creative, CompetitiveIntel
from app.schemas import (
    ApproveRequest,
    BriefCreate,
    BriefResponse,
    CompetitiveIntelResponse,
    CreativeResponse,
    RejectRequest,
)
from app.celery_app import (
    run_creative_pipeline,
    run_competitive_intel,
    deploy_approved_creatives,
)

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Creative Factory",
    description="Automated AI creative production and multi-platform deployment",
    version="1.0.0",
    lifespan=lifespan,
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Briefs ────────────────────────────────────────────────────────────────────

@app.post("/api/briefs", response_model=BriefResponse, status_code=201)
def create_brief(payload: BriefCreate, db: Session = Depends(get_db)):
    """Submit a new campaign brief. Triggers AI creative pipeline."""
    valid_platforms = {"meta", "google", "vk", "linkedin"}
    invalid = set(payload.platforms) - valid_platforms
    if invalid:
        raise HTTPException(400, f"Unknown platforms: {invalid}")

    brief = Brief(**payload.model_dump())
    db.add(brief)
    db.commit()
    db.refresh(brief)

    # Kick off async creative pipeline
    run_creative_pipeline.delay(str(brief.id))

    return brief


@app.get("/api/briefs", response_model=List[BriefResponse])
def list_briefs(
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Brief)
    if status:
        q = q.filter(Brief.status == status)
    return q.order_by(Brief.created_at.desc()).limit(50).all()


@app.get("/api/briefs/{brief_id}", response_model=BriefResponse)
def get_brief(brief_id: UUID, db: Session = Depends(get_db)):
    brief = db.query(Brief).filter(Brief.id == brief_id).first()
    if not brief:
        raise HTTPException(404, "Brief not found")
    return brief


@app.post("/api/briefs/{brief_id}/approve", response_model=BriefResponse)
def approve_brief(
    brief_id: UUID,
    payload: ApproveRequest = ApproveRequest(),
    db: Session = Depends(get_db),
):
    """Approve staged creatives for multi-platform deployment."""
    brief = db.query(Brief).filter(Brief.id == brief_id).first()
    if not brief:
        raise HTTPException(404, "Brief not found")
    if brief.status != "staged":
        raise HTTPException(400, f"Brief is in status '{brief.status}', expected 'staged'")

    from datetime import datetime, timezone
    brief.status = "approved"
    brief.approved_at = datetime.now(timezone.utc)

    # Mark all staged creatives as approved
    for c in brief.creatives:
        if c.status == "staged":
            c.status = "approved"
            c.approved_by = payload.approved_by

    db.commit()
    db.refresh(brief)

    # Trigger deployment task
    deploy_approved_creatives.delay(str(brief_id))

    return brief


@app.post("/api/briefs/{brief_id}/reject")
def reject_brief(
    brief_id: UUID,
    payload: RejectRequest,
    db: Session = Depends(get_db),
):
    """Reject creative batch with feedback."""
    brief = db.query(Brief).filter(Brief.id == brief_id).first()
    if not brief:
        raise HTTPException(404, "Brief not found")

    brief.status = "rejected"
    for c in brief.creatives:
        if c.status == "staged":
            c.status = "rejected"
            c.rejection_reason = payload.reason
    db.commit()
    return {"status": "rejected", "brief_id": str(brief_id)}


# ── Creatives ─────────────────────────────────────────────────────────────────

@app.get("/api/creatives", response_model=List[CreativeResponse])
def list_creatives(
    status: Optional[str] = Query(None),
    platform: Optional[str] = Query(None),
    brief_id: Optional[UUID] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Creative)
    if status:
        q = q.filter(Creative.status == status)
    if platform:
        q = q.filter(Creative.platform == platform)
    if brief_id:
        q = q.filter(Creative.brief_id == brief_id)
    return q.order_by(Creative.created_at.desc()).limit(100).all()


@app.get("/api/creatives/{creative_id}", response_model=CreativeResponse)
def get_creative(creative_id: UUID, db: Session = Depends(get_db)):
    c = db.query(Creative).filter(Creative.id == creative_id).first()
    if not c:
        raise HTTPException(404, "Creative not found")
    return c


# ── Competitive Intelligence ───────────────────────────────────────────────────

@app.get("/api/competitive-intel", response_model=List[CompetitiveIntelResponse])
def list_competitive_intel(db: Session = Depends(get_db)):
    return (
        db.query(CompetitiveIntel)
        .order_by(CompetitiveIntel.created_at.desc())
        .limit(10)
        .all()
    )


@app.post("/api/competitive-intel/run")
def trigger_competitive_intel():
    """Trigger an immediate competitive intelligence analysis run."""
    task = run_competitive_intel.delay()
    return {"task_id": task.id, "status": "queued"}


# ── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "ai-creative-factory"}
