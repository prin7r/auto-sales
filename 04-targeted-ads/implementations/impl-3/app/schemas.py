"""Pydantic schemas for AI Creative Factory API."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class BriefCreate(BaseModel):
    icp: str = Field(..., description="Ideal customer profile description")
    offer: str = Field(..., description="Product/service description + CTA")
    kpi: str = Field(..., description="demo_booked | lead | purchase | signup")
    platforms: List[str] = Field(..., description="List of platforms: meta, google, vk, linkedin")
    budget_usd: Optional[float] = None
    language: str = Field(default="ru", description="ru | en | both")
    competitor_brands: Optional[List[str]] = None
    brand_voice: Optional[str] = None


class BriefResponse(BaseModel):
    id: uuid.UUID
    icp: str
    offer: str
    kpi: str
    platforms: List[str]
    status: str
    drive_folder_url: Optional[str]
    created_at: datetime
    approved_at: Optional[datetime]
    deployed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class CreativeResponse(BaseModel):
    id: uuid.UUID
    brief_id: uuid.UUID
    platform: str
    format: Optional[str]
    headline: Optional[str]
    description: Optional[str]
    body_copy: Optional[str]
    cta: Optional[str]
    image_url: Optional[str]
    status: str
    created_at: datetime
    deployed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class ApproveRequest(BaseModel):
    approved_by: str = Field(default="manual")


class RejectRequest(BaseModel):
    reason: str


class CompetitiveIntelResponse(BaseModel):
    id: uuid.UUID
    run_date: str
    brands_analyzed: Optional[List[str]]
    total_ads_found: Optional[int]
    summary_text: Optional[str]
    top_hooks: Optional[list]
    top_ctas: Optional[list]
    created_at: datetime

    model_config = {"from_attributes": True}


class MetricsResponse(BaseModel):
    creative_id: uuid.UUID
    platform: str
    metric_date: str
    impressions: int
    clicks: int
    ctr: Optional[float]
    spend_usd: Optional[float]
    conversions: int
    cpa_usd: Optional[float]
    roas: Optional[float]

    model_config = {"from_attributes": True}
