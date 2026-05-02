"""
Telegram sender for champion outreach DMs and channel notifications.
"""
import structlog
import httpx

from src.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

TG_API = "https://api.telegram.org/bot{token}"


class TelegramSender:
    """Sends Telegram messages — both DMs to contacts and notifications to rep channel."""

    def __init__(self):
        self._token = settings.telegram_bot_token
        self._notify_channel = settings.telegram_notify_channel

    def is_configured(self) -> bool:
        return bool(self._token)

    async def send_dm(self, username: str, text: str) -> bool:
        """
        Send a DM to a user by @username.
        Note: Bot can only DM users who have started a conversation with it.
        Returns True if sent successfully.
        """
        if not self.is_configured():
            logger.warning("[CHAMPION_TRACKER_TG] Not configured, skipping DM", username=username)
            return False

        # Remove @ prefix if present
        username = username.lstrip("@")

        try:
            # First, resolve username to chat_id
            chat_id = await self._resolve_username(username)
            if not chat_id:
                logger.info("[CHAMPION_TRACKER_TG] Could not resolve username", username=username)
                return False

            return await self._send_to_chat(chat_id, text)
        except Exception as exc:
            logger.error("[CHAMPION_TRACKER_TG] DM send error", username=username, error=str(exc))
            return False

    async def send_channel(self, text: str) -> bool:
        """Send notification to the rep channel."""
        if not self.is_configured() or not self._notify_channel:
            return False
        return await self._send_to_chat(self._notify_channel, text, parse_mode="HTML")

    async def _resolve_username(self, username: str) -> str | None:
        """Resolve @username to chat_id via getChat API."""
        url = f"{TG_API.format(token=self._token)}/getChat"
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(url, params={"chat_id": f"@{username}"})
                data = resp.json()
                if data.get("ok"):
                    return str(data["result"]["id"])
        except Exception:
            pass
        return None

    async def _send_to_chat(
        self,
        chat_id: str,
        text: str,
        parse_mode: str = "HTML",
    ) -> bool:
        url = f"{TG_API.format(token=self._token)}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(url, json=payload)
                if resp.status_code == 200 and resp.json().get("ok"):
                    logger.info("[CHAMPION_TRACKER_TG] Message sent", chat_id=chat_id)
                    return True
                else:
                    logger.warning(
                        "[CHAMPION_TRACKER_TG] Send returned non-OK",
                        status=resp.status_code,
                        body=resp.text[:200],
                    )
                    return False
        except Exception as exc:
            logger.error("[CHAMPION_TRACKER_TG] Send exception", chat_id=chat_id, error=str(exc))
            return False
