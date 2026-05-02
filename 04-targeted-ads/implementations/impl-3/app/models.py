"""SQLAlchemy ORM models for AI Creative Factory."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger, Boolean, Column, Date, DateTime, Decimal,
    ForeignKey, Integer, SmallInteger, String, Text, UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Brief(Base):
    __tablename__ = "briefs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    icp = Column(Text, nullable=False)
    offer = Column(Text, nullable=False)
    kpi = Column(String(50), nullable=False)
    platforms = Column(ARRAY(Text), nullable=False)
    budget_usd = Column(Decimal(10, 2))
    language = Column(String(10), default="ru")
    competitor_brands = Column(ARRAY(Text))
    brand_voice = Column(Text)
    status = Column(String(30), default="pending")
    competitive_intel_json = Column(JSONB)
    drive_folder_url = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    approved_at = Column(DateTime(timezone=True))
    deployed_at = Column(DateTime(timezone=True))

    directions = relationship("CreativeDirection", back_populates="brief", cascade="all, delete-orphan")
    creatives = relationship("Creative", back_populates="brief", cascade="all, delete-orphan")


class CreativeDirection(Base):
    __tablename__ = "creative_directions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brief_id = Column(UUID(as_uuid=True), ForeignKey("briefs.id", ondelete="CASCADE"), nullable=False)
    direction_index = Column(SmallInteger, nullable=False)
    angle = Column(Text, nullable=False)
    hook = Column(Text, nullable=False)
    emotional_angle = Column(Text)
    recommended_format = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    brief = relationship("Brief", back_populates="directions")
    creatives = relationship("Creative", back_populates="direction")


class Creative(Base):
    __tablename__ = "creatives"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brief_id = Column(UUID(as_uuid=True), ForeignKey("briefs.id", ondelete="CASCADE"), nullable=False)
    direction_id = Column(UUID(as_uuid=True), ForeignKey("creative_directions.id"))
    platform = Column(String(20), nullable=False)
    format = Column(String(50))
    headline = Column(Text)
    description = Column(Text)
    body_copy = Column(Text)
    cta = Column(String(100))
    image_prompt = Column(Text)
    image_url = Column(Text)
    drive_file_id = Column(Text)
    platform_ad_id = Column(Text)
    status = Column(String(30), default="generating")
    approved_by = Column(Text)
    rejection_reason = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    deployed_at = Column(DateTime(timezone=True))

    brief = relationship("Brief", back_populates="creatives")
    direction = relationship("CreativeDirection", back_populates="creatives")
    metrics = relationship("CreativeMetric", back_populates="creative", cascade="all, delete-orphan")


class CreativeMetric(Base):
    __tablename__ = "creative_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creative_id = Column(UUID(as_uuid=True), ForeignKey("creatives.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(20), nullable=False)
    metric_date = Column(Date, nullable=False)
    impressions = Column(BigInteger, default=0)
    clicks = Column(BigInteger, default=0)
    ctr = Column(Decimal(8, 6))
    spend_usd = Column(Decimal(10, 2))
    conversions = Column(Integer, default=0)
    cpa_usd = Column(Decimal(10, 2))
    roas = Column(Decimal(8, 4))
    fetched_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("creative_id", "metric_date"),)

    creative = relationship("Creative", back_populates="metrics")


class CompetitiveIntel(Base):
    __tablename__ = "competitive_intel"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_date = Column(Date, nullable=False, server_default=func.current_date())
    brands_analyzed = Column(ARRAY(Text))
    countries = Column(ARRAY(Text))
    total_ads_found = Column(Integer)
    top_hooks = Column(JSONB)
    top_ctas = Column(JSONB)
    winning_formats = Column(JSONB)
    emotional_angles = Column(JSONB)
    raw_apify_dataset_id = Column(Text)
    analysis_json = Column(JSONB)
    summary_text = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CreativeLibrary(Base):
    __tablename__ = "creative_library"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creative_id = Column(UUID(as_uuid=True), ForeignKey("creatives.id"))
    platform = Column(String(20), nullable=False)
    hook_type = Column(String(100))
    audience_segment = Column(Text)
    format = Column(String(50))
    headline = Column(Text)
    peak_ctr = Column(Decimal(8, 6))
    peak_roas = Column(Decimal(8, 4))
    runs_count = Column(Integer, default=1)
    added_at = Column(DateTime(timezone=True), server_default=func.now())
