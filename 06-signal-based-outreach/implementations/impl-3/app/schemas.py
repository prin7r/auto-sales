"""Pydantic schemas for Signal-to-Sequence Engine API."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class SignalCreate(BaseModel):
    signal_type: str = Field(..., description="hiring | champion_job_change | funding | web_visit")
    company_name: str
    company_domain: Optional[str] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    signal_detail: Optional[str] = None
    source: Optional[str] = None
    source_url: Optional[str] = None
    contact_name: Optional[str] = None
    contact_title: Optional[str] = None
    contact_email: Optional[str] = None
    contact_linkedin: Optional[str] = None
    contact_telegram: Optional[str] = None
    contact_phone: Optional[str] = None
    language: Optional[str] = "auto"  # auto | ru | en
    relationship_tier: str = Field(default="cold")
    raw_data: Optional[dict] = None


class SignalResponse(BaseModel):
    id: uuid.UUID
    signal_type: str
    company_name: str
    contact_email: Optional[str]
    language: str
    priority: int
    sequence_id: Optional[uuid.UUID]
    created_at: datetime

    model_config = {"from_attributes": True}


class SequenceResponse(BaseModel):
    id: uuid.UUID
    signal_id: Optional[uuid.UUID]
    contact_email: str
    contact_name: Optional[str]
    company_name: Optional[str]
    language: str
    signal_type: Optional[str]
    prompt_variant: str
    status: str
    replied: bool
    generated_at: datetime
    started_at: Optional[datetime]

    model_config = {"from_attributes": True}


class TouchpointResponse(BaseModel):
    id: uuid.UUID
    sequence_id: uuid.UUID
    touch_index: int
    channel: str
    subject: Optional[str]
    body: str
    scheduled_at: Optional[datetime]
    sent_at: Optional[datetime]
    status: str
    opens: int
    replied: bool

    model_config = {"from_attributes": True}


class FeedbackCreate(BaseModel):
    sequence_id: uuid.UUID
    event_type: str = Field(..., description="open | reply | bounce | unsubscribe")
    touchpoint_index: Optional[int] = None
    reply_text: Optional[str] = None
