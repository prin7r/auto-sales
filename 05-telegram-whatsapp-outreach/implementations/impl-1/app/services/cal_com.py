"""Cal.com API client — demo booking integration."""
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings
from datetime import datetime, timedelta

logger = structlog.get_logger(__name__)
settings = get_settings()

CAL_API_BASE = "https://api.cal.com/v1"


class CalComClient:
    """Async client for Cal.com API v1 — demo slot booking."""

    def __init__(self):
        self._headers = {
            "Content-Type": "application/json",
        }
        self.api_key = settings.cal_api_key
        self.event_type_id = settings.cal_event_type_id

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        params = params or {}
        params["apiKey"] = self.api_key
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{CAL_API_BASE}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _post(self, path: str, data: dict) -> dict:
        data["apiKey"] = self.api_key
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{CAL_API_BASE}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    async def get_available_slots(
        self,
        days_ahead: int = 7,
    ) -> list[dict]:
        """Get available booking slots for the next N days."""
        date_from = datetime.utcnow().strftime("%Y-%m-%d")
        date_to = (datetime.utcnow() + timedelta(days=days_ahead)).strftime("%Y-%m-%d")

        data = await self._get(f"/slots/available", params={
            "eventTypeId": self.event_type_id,
            "startTime": f"{date_from}T00:00:00Z",
            "endTime": f"{date_to}T23:59:59Z",
        })
        slots = []
        for date, times in data.get("slots", {}).items():
            for slot in times:
                slots.append({"date": date, "time": slot["time"]})
        return slots

    async def create_booking(
        self,
        name: str,
        email: str,
        start_time: str,
        notes: str = "",
        metadata: dict | None = None,
    ) -> dict:
        """
        Book a demo slot.
        start_time: ISO 8601 format, e.g. "2026-04-20T10:00:00Z"
        """
        payload = {
            "eventTypeId": self.event_type_id,
            "start": start_time,
            "responses": {
                "name": name,
                "email": email,
                "notes": notes,
            },
            "metadata": metadata or {},
            "timeZone": "Europe/Moscow",
            "language": "ru",
        }
        result = await self._post("/bookings", payload)
        booking_id = result.get("uid", "")
        booking_url = result.get("attendees", [{}])[0].get("videoCallUrl", "") if result.get("attendees") else ""

        logger.info("cal.booking.created",
                    booking_id=booking_id, name=name, start=start_time)
        return {
            "booking_id": booking_id,
            "booking_url": booking_url,
            "start": start_time,
            "raw": result,
        }

    def generate_booking_link(self) -> str:
        """Return a direct booking link (no API needed)."""
        return f"https://cal.com/{settings.cal_username}/{settings.cal_event_type_id}"

    async def cancel_booking(self, booking_uid: str, reason: str = "") -> dict:
        """Cancel a booking."""
        return await self._post(f"/bookings/{booking_uid}/cancel", {"reason": reason})
