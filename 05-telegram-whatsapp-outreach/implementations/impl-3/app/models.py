"""SQLAlchemy ORM models for WhatsApp Global Outreach."""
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


class Lead(Base):
    __tablename__ = "leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    phone = Column(String(30), unique=True, nullable=False)
    name = Column(Text)
    email = Column(Text)
    company = Column(Text)
    company_size = Column(String(50))
    industry = Column(Text)
    role = Column(Text)
    country_code = Column(String(5))
    language = Column(String(10))
    source = Column(String(100))
    utm_campaign = Column(Text)
    utm_source = Column(Text)
    icp_score = Column(Integer)
    channel = Column(String(20), default="whatsapp")
    status = Column(String(30), default="new")
    hubspot_contact_id = Column(Text)
    hubspot_deal_id = Column(Text)
    apollo_enriched = Column(Boolean, default=False)
    routing_reason = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_contacted = Column(DateTime(timezone=True))
    qualified_at = Column(DateTime(timezone=True))

    conversations = relationship("Conversation", back_populates="lead", cascade="all, delete-orphan")
    flow_responses = relationship("FlowResponse", back_populates="lead", cascade="all, delete-orphan")
    drip_enrollments = relationship("DripEnrollment", back_populates="lead", cascade="all, delete-orphan")
    qualification_scores = relationship("QualificationScore", back_populates="lead", cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    wamid = Column(Text, unique=True)
    direction = Column(String(10), nullable=False)
    message_type = Column(String(30))
    content = Column(JSONB, nullable=False)
    template_name = Column(Text)
    ai_generated = Column(Boolean, default=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())

    lead = relationship("Lead", back_populates="conversations")


class FlowResponse(Base):
    __tablename__ = "flow_responses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    flow_name = Column(String(100))
    company_name = Column(Text)
    company_size = Column(Text)
    industry = Column(Text)
    current_tools = Column(ARRAY(Text))
    ad_budget_range = Column(Text)
    goal = Column(Text)
    email = Column(Text)
    preferred_call_time = Column(Text)
    raw_response = Column(JSONB)
    completed_at = Column(DateTime(timezone=True), server_default=func.now())

    lead = relationship("Lead", back_populates="flow_responses")


class DripEnrollment(Base):
    __tablename__ = "drip_enrollments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    sequence_name = Column(String(100), default="standard_5touch")
    current_touch = Column(SmallInteger, default=0)
    next_touch_at = Column(DateTime(timezone=True))
    status = Column(String(20), default="active")
    unsubscribed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (UniqueConstraint("lead_id", "sequence_name"),)

    lead = relationship("Lead", back_populates="drip_enrollments")


class QualificationScore(Base):
    __tablename__ = "qualification_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    budget_score = Column(SmallInteger)
    authority_score = Column(SmallInteger)
    need_score = Column(SmallInteger)
    timeline_score = Column(SmallInteger)
    total_bant = Column(SmallInteger)
    ai_assessment = Column(Text)
    conversation_turns = Column(Integer)
    scored_at = Column(DateTime(timezone=True), server_default=func.now())

    lead = relationship("Lead", back_populates="qualification_scores")
