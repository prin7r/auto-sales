"""BotHelp API client — broadcast and drip sequences."""
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings
from datetime import datetime

logger = structlog.get_logger(__name__)
settings = get_settings()

BOTHELP_API_BASE = "https://bothelp.io/api/v1"


class BotHelpClient:
    """
    Async client for BotHelp API.
    BotHelp handles Telegram broadcast + drip sequences.
    Docs: https://bothelp.io/docs/api
    """

    def __init__(self):
        self._headers = {
            "Authorization": f"Token {settings.bothelp_api_token}",
            "Content-Type": "application/json",
        }
        self.bot_id = settings.bothelp_bot_id

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{BOTHELP_API_BASE}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _post(self, path: str, data: dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{BOTHELP_API_BASE}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    # --- Subscribers ---
    async def get_subscribers(self, page: int = 1) -> list[dict]:
        """List bot subscribers."""
        data = await self._get(f"/bots/{self.bot_id}/users", params={"page": page})
        return data.get("users", [])

    async def get_subscriber_by_telegram_id(self, telegram_id: str) -> dict | None:
        """Find a subscriber by Telegram user ID."""
        # BotHelp doesn't have direct lookup — filter from list
        page = 1
        while True:
            users = await self.get_subscribers(page=page)
            if not users:
                break
            for u in users:
                if str(u.get("telegram_id")) == str(telegram_id):
                    return u
            page += 1
        return None

    # --- Sequences (Drip) ---
    async def get_sequences(self) -> list[dict]:
        """List all configured drip sequences."""
        data = await self._get(f"/bots/{self.bot_id}/sequences")
        return data.get("sequences", [])

    async def subscribe_to_sequence(self, telegram_user_id: str, sequence_id: str) -> dict:
        """
        Add a user to a drip sequence.
        Messages fire according to the sequence schedule.
        """
        result = await self._post(f"/bots/{self.bot_id}/sequences/{sequence_id}/subscribe", {
            "telegram_user_id": telegram_user_id,
        })
        logger.info("bothelp.sequence.subscribed",
                    user_id=telegram_user_id, sequence=sequence_id)
        return result

    async def unsubscribe_from_sequence(self, telegram_user_id: str, sequence_id: str) -> dict:
        """Remove a user from a drip sequence (e.g., after demo booked)."""
        result = await self._post(
            f"/bots/{self.bot_id}/sequences/{sequence_id}/unsubscribe",
            {"telegram_user_id": telegram_user_id},
        )
        logger.info("bothelp.sequence.unsubscribed",
                    user_id=telegram_user_id, sequence=sequence_id)
        return result

    # --- Broadcasts ---
    async def send_broadcast(
        self,
        message: str,
        segment_ids: list[str] | None = None,
        scheduled_at: datetime | None = None,
    ) -> dict:
        """
        Send a one-time broadcast to all subscribers or a segment.
        Broadcasts should be sent Mon–Thu 10:00–13:00 Moscow time.
        """
        payload: dict = {
            "bot_id": self.bot_id,
            "message": {"text": message},
        }
        if segment_ids:
            payload["segment_ids"] = segment_ids
        if scheduled_at:
            payload["scheduled_at"] = scheduled_at.isoformat()

        result = await self._post(f"/bots/{self.bot_id}/broadcasts", payload)
        logger.info("bothelp.broadcast.sent", message_preview=message[:50])
        return result

    # --- Analytics ---
    async def get_sequence_stats(self, sequence_id: str) -> dict:
        """Get open rate, click rate, reply rate, unsubscribe rate for a sequence."""
        return await self._get(f"/bots/{self.bot_id}/sequences/{sequence_id}/stats")

    async def get_broadcast_stats(self, broadcast_id: str) -> dict:
        """Get delivery, open, click stats for a broadcast."""
        return await self._get(f"/bots/{self.bot_id}/broadcasts/{broadcast_id}/stats")

    async def get_overall_stats(self) -> dict:
        """Bot-level metrics: total subscribers, active, churned."""
        return await self._get(f"/bots/{self.bot_id}/stats")
