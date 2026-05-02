"""ORM models for leads, conversations, drip sequences."""
from datetime import datetime
from sqlalchemy import String, Integer, Float, DateTime, Boolean, Text, JSON, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base
import enum


class LeadSource(str, enum.Enum):
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    FORM = "form"
    MANUAL = "manual"
    REFERRAL = "referral"


class QualificationStatus(str, enum.Enum):
    PENDING = "pending"
    QUALIFIED = "qualified"
    DISQUALIFIED = "disqualified"
    NURTURE = "nurture"


class PipelineStage(str, enum.Enum):
    NEW = "new"
    BOT_QUALIFIED = "bot_qualified"
    DEMO_BOOKED = "demo_booked"
    PROPOSAL = "proposal"
    WON = "won"
    LOST = "lost"


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    external_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    kommo_deal_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Contact info
    full_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    telegram_username: Mapped[str | None] = mapped_column(String(128), nullable=True)
    telegram_chat_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    whatsapp_phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(256), nullable=True)

    # Company
    company_name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    company_size: Mapped[str | None] = mapped_column(String(64), nullable=True)
    role: Mapped[str | None] = mapped_column(String(128), nullable=True)
    ad_budget_range: Mapped[str | None] = mapped_column(String(128), nullable=True)
    pain_point: Mapped[str | None] = mapped_column(String(512), nullable=True)

    # Pipeline
    source: Mapped[LeadSource] = mapped_column(SAEnum(LeadSource), default=LeadSource.TELEGRAM)
    stage: Mapped[PipelineStage] = mapped_column(SAEnum(PipelineStage), default=PipelineStage.NEW)
    qualification_status: Mapped[QualificationStatus] = mapped_column(
        SAEnum(QualificationStatus), default=QualificationStatus.PENDING
    )
    qualification_score: Mapped[int] = mapped_column(Integer, default=0)
    assigned_rep_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Drip
    drip_enrolled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    drip_step: Mapped[int] = mapped_column(Integer, default=0)
    demo_booked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cal_booking_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    messages: Mapped[list["Message"]] = relationship("Message", back_populates="lead")
    drip_events: Mapped[list["DripEvent"]] = relationship("DripEvent", back_populates="lead")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id"), index=True)
    direction: Mapped[str] = mapped_column(String(8))  # "in" | "out"
    platform: Mapped[str] = mapped_column(String(32))  # "telegram" | "whatsapp"
    content: Mapped[str] = mapped_column(Text)
    external_message_id: Mapped[str | None] = mapped_column(String(256), nullable=True)
    sent_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    lead: Mapped["Lead"] = relationship("Lead", back_populates="messages")


class DripEvent(Base):
    __tablename__ = "drip_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lead_id: Mapped[int] = mapped_column(ForeignKey("leads.id"), index=True)
    sequence_id: Mapped[str] = mapped_column(String(128))
    step: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default="pending")  # pending|sent|failed
    scheduled_at: Mapped[datetime] = mapped_column(DateTime)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    lead: Mapped["Lead"] = relationship("Lead", back_populates="drip_events")


class QualificationQuestion(Base):
    """Salesbot qualification question definitions."""
    __tablename__ = "qualification_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order: Mapped[int] = mapped_column(Integer)
    question_text: Mapped[str] = mapped_column(Text)
    question_key: Mapped[str] = mapped_column(String(64))  # pain_point | budget | is_decision_maker
    options: Mapped[list] = mapped_column(JSON, default=list)
    scores: Mapped[dict] = mapped_column(JSON, default=dict)  # {option_value: score}
    active: Mapped[bool] = mapped_column(Boolean, default=True)
