"""Pydantic schemas for WhatsApp Global Outreach API."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class LeadResponse(BaseModel):
    id: uuid.UUID
    phone: str
    name: Optional[str]
    email: Optional[str]
    company: Optional[str]
    industry: Optional[str]
    role: Optional[str]
    channel: str
    status: str
    icp_score: Optional[int]
    source: Optional[str]
    apollo_enriched: bool
    created_at: datetime
    qualified_at: Optional[datetime]

    model_config = {"from_attributes": True}


class MessageSendRequest(BaseModel):
    phone: str = Field(..., description="E.164 phone number (e.g. +447911123456)")
    message: str = Field(..., description="Plain text message to send")


class FlowResponseSchema(BaseModel):
    company_name: Optional[str]
    company_size: Optional[str]
    industry: Optional[str]
    ad_budget_range: Optional[str]
    goal: Optional[str]
    email: Optional[str]
    preferred_call_time: Optional[str]
