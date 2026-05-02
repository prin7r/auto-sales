"""
Rep notification system.
Sends qualified lead alerts to the sales team Telegram channel.
"""
import structlog
import httpx
from typing import Optional

from src.config import get_settings
from src.agent.bant import BANTScores

logger = structlog.get_logger(__name__)
settings = get_settings()


class NotificationService:
    """Sends structured lead notifications to Telegram channels/reps."""

    TG_API = "https://api.telegram.org/bot{token}/sendMessage"

    def __init__(self):
        self._token = settings.telegram_bot_token
        self._channel_id = settings.notify_channel_id

    async def send_qualified_lead_alert(
        self,
        *,
        user_id: str,
        channel: str,
        first_name: str,
        company_name: str = "",
        bant: BANTScores,
        booking_link: str = "",
        kommo_deal_id: Optional[str] = None,
        calcom_slots_message: str = "",
    ) -> bool:
        """
        Send a structured qualified lead notification to the rep channel.
        Returns True if sent successfully.
        """
        if not self._token or not self._channel_id:
            logger.warning("[AI_SALES_AGENT_NOTIFY] Not configured, skipping notification")
            return False

        # Build alert message
        bant_flags = {
            "B": "✅" if bant.budget_score else "❌",
            "A": "✅" if bant.authority_score else "❌",
            "N": "✅" if bant.need_score else "❌",
            "T": "✅" if bant.timeline_score else "❌",
        }

        pain_str = ", ".join(bant.pain_points[:3]) if bant.pain_points else "—"
        budget_str = f"~${bant.budget_usd:,}" if bant.budget_usd else bant.budget_raw or "?"
        timeline_str = f"{bant.timeline_months} mo." if bant.timeline_months else bant.timeline_raw or "?"

        lines = [
            f"🎯 <b>[QUALIFIED LEAD]</b>",
            f"",
            f"👤 <b>{first_name}</b>{'  |  ' + company_name if company_name else ''}",
            f"📱 Channel: {channel}  |  User ID: <code>{user_id}</code>",
            f"",
            f"<b>BANT Score: {bant.total}/4</b>",
            f"  Budget {bant_flags['B']}: {budget_str}",
            f"  Authority {bant_flags['A']}: {'Decision maker' if bant.is_decision_maker else 'Group'}",
            f"  Need {bant_flags['N']}: {pain_str}",
            f"  Timeline {bant_flags['T']}: {timeline_str}",
        ]

        if kommo_deal_id:
            kommo_url = f"{settings.kommo_base_url}/leads/detail/{kommo_deal_id}"
            lines.append(f"")
            lines.append(f"🔗 <a href='{kommo_url}'>Open in Kommo</a>")

        if booking_link:
            lines.append(f"📅 <a href='{booking_link}'>Book Demo (Cal.com)</a>")

        lines.extend([
            f"",
            f"<i>Commands:</i>",
            f"  /takeover {user_id} — take over from AI",
            f"  /release {user_id} — return to AI",
        ])

        text = "\n".join(lines)

        success = await self._send_telegram_message(self._channel_id, text)
        if success:
            logger.info(
                "[AI_SALES_AGENT_NOTIFY] Qualified lead alert sent",
                user_id=user_id,
                bant_score=bant.total,
            )
        return success

    async def send_booking_notification(
        self,
        *,
        first_name: str,
        email: str,
        company_name: str,
        demo_time: str,
        booking_uid: str,
    ) -> bool:
        """Notify reps when a demo is booked."""
        text = (
            f"📅 <b>[DEMO BOOKED]</b>\n\n"
            f"👤 {first_name} | {company_name}\n"
            f"📧 {email}\n"
            f"🕐 {demo_time}\n"
            f"🆔 Booking: <code>{booking_uid}</code>"
        )
        return await self._send_telegram_message(self._channel_id, text)

    async def _send_telegram_message(self, chat_id: str, text: str) -> bool:
        url = self.TG_API.format(token=self._token)
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                return resp.status_code == 200
        except Exception as exc:
            logger.error("[AI_SALES_AGENT_NOTIFY] Telegram send failed", error=str(exc))
            return False
