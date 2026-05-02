"""
Daily ROMI report delivered to Telegram.

Runs Mon–Fri at 09:00 MSK (06:00 UTC) via Celery beat.
Pulls data from Roistat and formats a structured message.
"""
from datetime import datetime, timedelta
import httpx
import structlog
from app.core.config import get_settings
from app.services.roistat import RoistatClient

logger = structlog.get_logger(__name__)
settings = get_settings()

TELEGRAM_API_BASE = "https://api.telegram.org"


class TelegramReporter:
    """Sends formatted daily performance report to Telegram chat."""

    def __init__(self):
        self.roistat = RoistatClient()
        self.bot_token = settings.telegram_bot_token
        self.chat_id = settings.telegram_report_chat_id

    async def send_daily_report(self) -> bool:
        """Generate and send the daily ROMI report."""
        date_to = datetime.utcnow().strftime("%Y-%m-%d")
        date_from = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")
        last_7_from = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")

        try:
            today_data = await self.roistat.get_analytics(date_from, date_to)
            week_data = await self.roistat.get_analytics(last_7_from, date_to)
            romi_by_channel = await self.roistat.get_channel_romi(last_7_from, date_to)
        except Exception as e:
            logger.error("telegram_reporter.data_fetch_error", error=str(e))
            await self._send_message(f"Report error: {e}")
            return False

        message = self._format_report(
            date_from, date_to, today_data, week_data, romi_by_channel
        )
        return await self._send_message(message)

    def _format_report(
        self,
        date_from: str,
        date_to: str,
        today: dict,
        week: dict,
        romi_by_channel: dict[str, float],
    ) -> str:
        """Build the Telegram message with Markdown formatting."""
        # Aggregate today's totals
        today_items = today.get("data", {}).get("items", [])
        total_spend = sum(
            float(i.get("metrics", {}).get("cost", {}).get("value", 0))
            for i in today_items
        )
        total_leads = sum(
            int(i.get("metrics", {}).get("leadCount", {}).get("value", 0))
            for i in today_items
        )
        total_revenue = sum(
            float(i.get("metrics", {}).get("revenue", {}).get("value", 0))
            for i in today_items
        )
        overall_romi = round(total_revenue / total_spend * 100 - 100, 1) if total_spend > 0 else 0

        lines = [
            f"📊 *Daily Report — {date_from}*",
            "",
            f"💰 Spend: *{total_spend:,.0f} ₽*",
            f"🎯 Leads: *{total_leads}*",
            f"💵 Revenue: *{total_revenue:,.0f} ₽*",
            f"📈 Overall ROMI: *{overall_romi}%*",
            "",
            "🔍 *ROMI by Channel (7d):*",
        ]

        target = settings.target_romi
        for channel, romi in sorted(romi_by_channel.items(), key=lambda x: -x[1]):
            emoji = "✅" if romi >= target else "⚠️" if romi >= target * 0.7 else "❌"
            lines.append(f"  {emoji} {channel}: *{romi:.0f}%*")

        lines += [
            "",
            f"🎯 Target ROMI: {target:.0f}%",
            f"⏰ Generated: {datetime.utcnow().strftime('%H:%M UTC')}",
        ]

        return "\n".join(lines)

    async def _send_message(self, text: str) -> bool:
        """Send a Telegram message."""
        if not self.bot_token or not self.chat_id:
            logger.warning("telegram_reporter.not_configured")
            return False

        url = f"{TELEGRAM_API_BASE}/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "Markdown",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(url, json=payload)
            if r.status_code == 200:
                logger.info("telegram_reporter.message_sent")
                return True
            else:
                logger.error("telegram_reporter.send_error", status=r.status_code, body=r.text)
                return False
