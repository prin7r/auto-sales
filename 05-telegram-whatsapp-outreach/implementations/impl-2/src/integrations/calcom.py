"""
Cal.com booking integration.
Used to fetch available slots and create demo bookings.
"""
import structlog
import httpx
from typing import Optional
from datetime import datetime, timedelta

from src.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class CalComClient:
    """Thin wrapper around Cal.com v1 API."""

    def __init__(self):
        self._base = settings.calcom_api_base
        self._api_key = settings.calcom_api_key
        self._event_slug = settings.calcom_event_type_slug
        self._username = settings.calcom_username

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    async def get_available_slots(
        self,
        days_ahead: int = 7,
    ) -> list[dict]:
        """
        Return next N available time slots.
        Returns list of {"startTime": ISO8601, "endTime": ISO8601}
        """
        if not self._api_key:
            logger.warning("[AI_SALES_AGENT_CALCOM] No Cal.com API key configured, returning empty slots")
            return []

        date_from = datetime.utcnow()
        date_to = date_from + timedelta(days=days_ahead)

        params = {
            "username": self._username,
            "eventTypeSlug": self._event_slug,
            "startTime": date_from.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "endTime": date_to.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{self._base}/slots",
                params=params,
                headers=self._headers(),
            )
            resp.raise_for_status()
            data = resp.json()

        slots = []
        for date_str, day_slots in data.get("slots", {}).items():
            for slot in day_slots[:2]:  # max 2 per day
                slots.append(slot)
                if len(slots) >= 6:
                    break
            if len(slots) >= 6:
                break

        logger.debug("[AI_SALES_AGENT_CALCOM] Got available slots", count=len(slots))
        return slots

    async def create_booking(
        self,
        *,
        name: str,
        email: str,
        start_time: str,
        notes: Optional[str] = None,
    ) -> Optional[dict]:
        """
        Create a booking in Cal.com.
        Returns booking details dict or None on failure.
        """
        if not self._api_key:
            logger.warning("[AI_SALES_AGENT_CALCOM] No Cal.com API key, cannot create booking")
            return None

        # Get event type ID from slug
        event_type_id = await self._get_event_type_id()
        if not event_type_id:
            return None

        payload = {
            "eventTypeId": event_type_id,
            "start": start_time,
            "responses": {
                "name": name,
                "email": email,
                "notes": notes or "",
            },
            "timeZone": "Europe/Moscow",
            "language": "ru",
        }

        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self._base}/bookings",
                json=payload,
                headers=self._headers(),
            )
            if resp.status_code not in (200, 201):
                logger.error(
                    "[AI_SALES_AGENT_CALCOM] Booking creation failed",
                    status=resp.status_code,
                    body=resp.text[:300],
                )
                return None
            data = resp.json()

        logger.info(
            "[AI_SALES_AGENT_CALCOM] Booking created",
            uid=data.get("uid"),
            start=data.get("startTime"),
        )
        return data

    async def _get_event_type_id(self) -> Optional[int]:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{self._base}/event-types",
                params={"username": self._username},
                headers=self._headers(),
            )
            if resp.status_code != 200:
                return None
            data = resp.json()
            for et in data.get("event_types", []):
                if et.get("slug") == self._event_slug:
                    return et["id"]
        return None

    def format_slots_message(self, slots: list[dict], language: str = "ru") -> str:
        """Format available slots as a human-readable message."""
        if not slots:
            if language == "ru":
                return "К сожалению, свободных слотов нет. Напишите нам — подберём удобное время."
            return "No available slots found. Please write to us and we'll find a convenient time."

        lines = []
        for i, slot in enumerate(slots[:5], 1):
            start = slot.get("time", slot.get("startTime", ""))
            try:
                dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
                formatted = dt.strftime("%d %b, %H:%M") if language == "ru" else dt.strftime("%b %d, %H:%M")
                lines.append(f"{i}. {formatted} UTC")
            except (ValueError, AttributeError):
                lines.append(f"{i}. {start}")

        if language == "ru":
            header = "Доступные слоты для демо-звонка:"
            footer = "\nОтветьте номером слота или предложите свой вариант."
        else:
            header = "Available demo call slots:"
            footer = "\nReply with a slot number or suggest your preferred time."

        return header + "\n" + "\n".join(lines) + footer
