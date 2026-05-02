"""SQLAlchemy ORM models for AI Signal-to-Sequence Engine."""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger, Boolean, Column, Date, DateTime, Decimal,
    ForeignKey, Integer, SmallInteger, String, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class Signal(Base):
    __tablename__ = "signals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_type = Column(String(50), nullable=False)
    company_name = Column(Text, nullable=False)
    company_domain = Column(Text)
    company_size = Column(String(50))
    industry = Column(Text)
    country = Column(String(10))
    signal_detail = Column(Text)
    source = Column(String(100))
    source_url = Column(Text)
    contact_name = Column(Text)
    contact_title = Column(Text)
    contact_email = Column(Text)
    contact_linkedin = Column(Text)
    contact_telegram = Column(Text)
    contact_phone = Column(Text)
    language = Column(String(10), default="en")
    relationship_tier = Column(String(30), default="cold")
    priority = Column(SmallInteger, default=2)
    apollo_enriched = Column(Boolean, default=False)
    sequence_id = Column(UUID(as_uuid=True))
    raw_data = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    sequence = relationship("Sequence", foreign_keys=[sequence_id], primaryjoin="Signal.sequence_id == Sequence.id", uselist=False)


class Sequence(Base):
    __tablename__ = "sequences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_id = Column(UUID(as_uuid=True), ForeignKey("signals.id", ondelete="SET NULL"))
    contact_email = Column(Text, nullable=False)
    contact_name = Column(Text)
    company_name = Column(Text)
    language = Column(String(10), nullable=False)
    signal_type = Column(String(50))
    relationship_tier = Column(String(30))
    prompt_variant = Column(String(1), default="A")
    prompt_version = Column(Integer, default=1)
    status = Column(String(30), default="generating")
    instantly_sequence_id = Column(Text)
    replied = Column(Boolean, default=False)
    reply_at = Column(DateTime(timezone=True))
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))

    touchpoints = relationship("Touchpoint", back_populates="sequence", cascade="all, delete-orphan")
    ab_results = relationship("ABResult", back_populates="sequence", cascade="all, delete-orphan")


class Touchpoint(Base):
    __tablename__ = "touchpoints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sequence_id = Column(UUID(as_uuid=True), ForeignKey("sequences.id", ondelete="CASCADE"), nullable=False)
    touch_index = Column(SmallInteger, nullable=False)
    channel = Column(String(20), nullable=False)
    subject = Column(Text)
    body = Column(Text, nullable=False)
    scheduled_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    status = Column(String(20), default="pending")
    opens = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    replied = Column(Boolean, default=False)

    __table_args__ = (UniqueConstraint("sequence_id", "touch_index"),)

    sequence = relationship("Sequence", back_populates="touchpoints")


class PromptVersion(Base):
    __tablename__ = "prompt_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version = Column(Integer, nullable=False, unique=True)
    variant = Column(String(1), nullable=False)
    signal_types = Column(ARRAY(Text))
    language = Column(String(10))
    system_prompt = Column(Text, nullable=False)
    rationale = Column(Text)
    is_active = Column(Boolean, default=True)
    reply_rate = Column(Decimal(6, 4))
    sequences_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    retired_at = Column(DateTime(timezone=True))


class ABResult(Base):
    __tablename__ = "ab_results"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sequence_id = Column(UUID(as_uuid=True), ForeignKey("sequences.id", ondelete="CASCADE"), nullable=False)
    prompt_variant = Column(String(1), nullable=False)
    prompt_version = Column(Integer, nullable=False)
    signal_type = Column(String(50))
    language = Column(String(10))
    opened = Column(Boolean, default=False)
    replied = Column(Boolean, default=False)
    reply_sentiment = Column(String(20))
    days_to_reply = Column(Integer)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())

    sequence = relationship("Sequence", back_populates="ab_results")


class SignalAnalytic(Base):
    __tablename__ = "signal_analytics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    snapshot_date = Column(Date, nullable=False, server_default=func.current_date())
    signal_type = Column(String(50), nullable=False)
    language = Column(String(10))
    signals_received = Column(Integer, default=0)
    sequences_generated = Column(Integer, default=0)
    emails_sent = Column(Integer, default=0)
    opens = Column(Integer, default=0)
    replies = Column(Integer, default=0)
    qualified_meetings = Column(Integer, default=0)
    open_rate = Column(Decimal(6, 4))
    reply_rate = Column(Decimal(6, 4))
    cost_per_sequence = Column(Decimal(8, 4))

    __table_args__ = (UniqueConstraint("snapshot_date", "signal_type", "language"),)
