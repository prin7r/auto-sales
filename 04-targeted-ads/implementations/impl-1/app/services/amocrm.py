"""amoCRM API client — contacts, deals, audience export."""
import httpx
from typing import Any
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class AmoCRMClient:
    """Thin async wrapper around amoCRM REST API v4."""

    BASE_URL = settings.amocrm_base_url

    def __init__(self):
        self._headers = {
            "Authorization": f"Bearer {settings.amocrm_access_token}",
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{self.BASE_URL}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _patch(self, path: str, data: list[dict]) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.patch(f"{self.BASE_URL}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    async def get_contacts_page(self, page: int = 1, limit: int = 250) -> list[dict]:
        """Fetch a page of contacts from amoCRM."""
        data = await self._get("/api/v4/contacts", params={"page": page, "limit": limit})
        return data.get("_embedded", {}).get("contacts", [])

    async def get_all_contacts(self) -> list[dict]:
        """Paginate through all contacts."""
        contacts = []
        page = 1
        while True:
            batch = await self.get_contacts_page(page=page)
            if not batch:
                break
            contacts.extend(batch)
            page += 1
            logger.info("amocrm.contacts.page_loaded", page=page, total=len(contacts))
        return contacts

    async def get_deals(self, status_id: int | None = None) -> list[dict]:
        """Fetch deals, optionally filtered by pipeline status."""
        params: dict[str, Any] = {"limit": 250}
        if status_id:
            params["filter[statuses][0][status_id]"] = status_id
        data = await self._get("/api/v4/leads", params=params)
        return data.get("_embedded", {}).get("leads", [])

    async def get_closed_deals(self) -> list[dict]:
        """Return won deals for offline conversion upload."""
        # Status 142 = Won in default amoCRM pipeline
        return await self.get_deals(status_id=142)

    def extract_audience_emails(self, contacts: list[dict]) -> list[str]:
        """Extract email addresses for audience upload."""
        emails = []
        for c in contacts:
            for field in c.get("custom_fields_values", []) or []:
                if field.get("field_code") == "EMAIL":
                    for val in field.get("values", []):
                        if val.get("value"):
                            emails.append(val["value"].lower().strip())
        return list(set(emails))

    def extract_audience_phones(self, contacts: list[dict]) -> list[str]:
        """Extract phone numbers for audience upload."""
        phones = []
        for c in contacts:
            for field in c.get("custom_fields_values", []) or []:
                if field.get("field_code") == "PHONE":
                    for val in field.get("values", []):
                        raw = val.get("value", "")
                        # Normalize to +7XXXXXXXXXX
                        digits = "".join(d for d in raw if d.isdigit())
                        if len(digits) == 11 and digits.startswith("7"):
                            phones.append(f"+{digits}")
                        elif len(digits) == 10:
                            phones.append(f"+7{digits}")
        return list(set(phones))
