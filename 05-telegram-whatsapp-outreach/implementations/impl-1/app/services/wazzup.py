"""Wazzup API client — messenger bridge for Telegram + WhatsApp → Kommo."""
import hmac
import hashlib
import json
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

WAZZUP_API_BASE = "https://api.wazzup24.com/v3"


class WazzupClient:
    """
    Async client for Wazzup API v3.
    Wazzup bridges Telegram personal accounts + WhatsApp to Kommo.
    Docs: https://wazzup24.com/api
    """

    def __init__(self):
        self._headers = {
            "Authorization": f"Bearer {settings.wazzup_api_key}",
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{WAZZUP_API_BASE}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _post(self, path: str, data: dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{WAZZUP_API_BASE}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    # --- Channels ---
    async def get_channels(self) -> list[dict]:
        """List all connected channels (Telegram + WhatsApp accounts)."""
        data = await self._get("/channels")
        return data.get("channels", [])

    async def get_channel_status(self, channel_id: str) -> dict:
        """Check if a channel is connected and working."""
        return await self._get(f"/channels/{channel_id}")

    # --- Messages ---
    async def send_message(
        self,
        channel_id: str,
        chat_id: str,
        text: str,
        platform: str = "telegram",
    ) -> dict:
        """
        Send a message via Wazzup to Telegram or WhatsApp.
        channel_id: your Wazzup channel ID
        chat_id: Telegram @username or WhatsApp phone (+7XXXXXXXXXX)
        """
        payload = {
            "channelId": channel_id,
            "chatType": platform,  # "telegram" | "whatsapp"
            "chatId": chat_id,
            "text": text,
        }
        result = await self._post("/messages", payload)
        logger.info("wazzup.message.sent", platform=platform, chat_id=chat_id)
        return result

    async def send_telegram_message(self, chat_id: str, text: str) -> dict:
        return await self.send_message(
            channel_id=settings.wazzup_channel_id_tg,
            chat_id=chat_id,
            text=text,
            platform="telegram",
        )

    async def send_whatsapp_message(self, phone: str, text: str) -> dict:
        """Send WhatsApp message. phone must be in +7XXXXXXXXXX format."""
        return await self.send_message(
            channel_id=settings.wazzup_channel_id_wa,
            chat_id=phone,
            text=text,
            platform="whatsapp",
        )

    # --- Contacts ---
    async def get_contacts(self, channel_id: str | None = None) -> list[dict]:
        params = {}
        if channel_id:
            params["channelId"] = channel_id
        data = await self._get("/contacts", params=params)
        return data.get("contacts", [])

    # --- Webhook verification ---
    def verify_webhook_signature(self, body: bytes, signature: str) -> bool:
        """
        Verify Wazzup webhook HMAC-SHA256 signature.
        Wazzup sends X-Wazzup-Signature header.
        """
        expected = hmac.new(
            settings.wazzup_webhook_secret.encode(),
            body,
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    def parse_webhook_event(self, raw: dict) -> dict:
        """
        Parse a Wazzup webhook event into a normalized dict.
        Returns: {event_type, platform, chat_id, sender_name, text, timestamp}
        """
        messages = raw.get("messages", [])
        if not messages:
            return {}
        msg = messages[0]
        return {
            "event_type": "message_in",
            "platform": msg.get("channelType", "telegram"),
            "chat_id": msg.get("chatId", ""),
            "sender_name": msg.get("senderName", ""),
            "text": msg.get("text", ""),
            "timestamp": msg.get("timestamp", ""),
            "channel_id": msg.get("channelId", ""),
            "raw": msg,
        }
