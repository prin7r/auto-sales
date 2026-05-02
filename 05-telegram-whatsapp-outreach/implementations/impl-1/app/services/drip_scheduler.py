"""
BotHelp drip sequence scheduler.

5-message sequence (Days 0, 3, 7, 14, 21):
  D0:  Welcome + free insight report
  D3:  Case study with metrics
  D7:  Educational content (methodology)
  D14: Soft pitch (demo offer + Cal.com link)
  D21: Urgency / breakup message

Leads are enrolled via BotHelp API.
BotHelp handles the actual send timing.
This module manages enrollment state in our DB.
"""
from datetime import datetime, timedelta
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import get_settings
from app.services.bothelp import BotHelpClient
from app.services.kommo import KommoClient
from app.services.cal_com import CalComClient
from app.models.lead import Lead, DripEvent

logger = structlog.get_logger(__name__)
settings = get_settings()


class DripScheduler:
    """Manages drip sequence enrollment and lifecycle."""

    SEQUENCE_MAP = [
        (0, "bothelp_sequence_welcome", "Welcome message + free report"),
        (3, "bothelp_sequence_case_study", "Case study with client metrics"),
        (7, "bothelp_sequence_educational", "Educational: analytics methodology"),
        (14, "bothelp_sequence_demo_offer", "Demo offer + Cal.com link"),
        (21, "bothelp_sequence_breakup", "Urgency / breakup message"),
    ]

    def __init__(self):
        self.bothelp = BotHelpClient()
        self.kommo = KommoClient()
        self.cal = CalComClient()

    async def enroll_lead(self, lead: Lead, db: AsyncSession) -> bool:
        """
        Enroll a lead in the BotHelp drip sequence.
        Creates DripEvent records for audit tracking.
        """
        if not lead.telegram_chat_id:
            logger.warning("drip.enroll.no_telegram_id", lead_id=lead.id)
            return False

        try:
            # Subscribe to welcome sequence (BotHelp handles D3, D7, D14, D21 internally)
            await self.bothelp.subscribe_to_sequence(
                telegram_user_id=lead.telegram_chat_id,
                sequence_id=settings.bothelp_sequence_welcome,
            )

            # Record enrollment
            lead.drip_enrolled_at = datetime.utcnow()
            lead.drip_step = 1

            # Create event records
            enrolled_at = datetime.utcnow()
            for day_offset, sequence_attr, description in self.SEQUENCE_MAP:
                event = DripEvent(
                    lead_id=lead.id,
                    sequence_id=getattr(settings, sequence_attr),
                    step=day_offset,
                    status="scheduled",
                    scheduled_at=enrolled_at + timedelta(days=day_offset),
                )
                db.add(event)

            await db.commit()
            logger.info("drip.enroll.success", lead_id=lead.id, chat_id=lead.telegram_chat_id)
            return True

        except Exception as e:
            logger.error("drip.enroll.error", lead_id=lead.id, error=str(e))
            await db.rollback()
            return False

    async def unenroll_lead(self, lead: Lead, reason: str = "demo_booked") -> bool:
        """
        Remove lead from drip sequences (e.g., after demo booked).
        """
        if not lead.telegram_chat_id:
            return False
        try:
            # Unsubscribe from all active sequences
            for _, sequence_attr, _ in self.SEQUENCE_MAP:
                seq_id = getattr(settings, sequence_attr)
                if seq_id:
                    await self.bothelp.unsubscribe_from_sequence(
                        telegram_user_id=lead.telegram_chat_id,
                        sequence_id=seq_id,
                    )
            logger.info("drip.unenroll.success", lead_id=lead.id, reason=reason)
            return True
        except Exception as e:
            logger.error("drip.unenroll.error", lead_id=lead.id, error=str(e))
            return False

    async def get_drip_analytics(self) -> dict:
        """Fetch open/click/reply/unsub rates from BotHelp."""
        stats = {}
        for _, sequence_attr, description in self.SEQUENCE_MAP:
            seq_id = getattr(settings, sequence_attr)
            if seq_id:
                seq_stats = await self.bothelp.get_sequence_stats(seq_id)
                stats[description] = seq_stats
        return stats

    async def send_demo_offer_manual(self, lead: Lead) -> str:
        """
        Send the demo offer message manually (for high-priority leads).
        Returns the Cal.com booking link.
        """
        booking_link = self.cal.generate_booking_link()
        msg = (
            f"👋 Привет! Мы готовы провести для вас персональную демо-сессию.\n\n"
            f"За 30 минут покажем:\n"
            f"✅ Как видеть ROMI в реальном времени по каждому каналу\n"
            f"✅ Автоматическое перераспределение бюджета по ROMI\n"
            f"✅ Атрибуцию звонков и сделок\n\n"
            f"🗓️ Забронировать время: {booking_link}"
        )
        from app.services.wazzup import WazzupClient
        wazzup = WazzupClient()
        if lead.telegram_chat_id:
            await wazzup.send_telegram_message(chat_id=lead.telegram_chat_id, text=msg)
        return booking_link
