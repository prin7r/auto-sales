"""Kommo (amoCRM Russia) API client."""
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class KommoClient:
    """Async wrapper for Kommo CRM API v4."""

    def __init__(self):
        self.base_url = settings.kommo_base_url
        self._headers = {
            "Authorization": f"Bearer {settings.kommo_access_token}",
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{self.base_url}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _post(self, path: str, data: list | dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{self.base_url}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _patch(self, path: str, data: list | dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.patch(f"{self.base_url}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    # --- Contacts ---
    async def create_contact(
        self,
        name: str,
        phone: str | None = None,
        email: str | None = None,
        telegram: str | None = None,
        company: str | None = None,
    ) -> dict:
        """Create or upsert a contact in Kommo."""
        custom_fields = []
        if phone:
            custom_fields.append({"field_code": "PHONE", "values": [{"value": phone}]})
        if email:
            custom_fields.append({"field_code": "EMAIL", "values": [{"value": email}]})

        payload = [{"name": name, "custom_fields_values": custom_fields}]
        if company:
            payload[0]["_embedded"] = {"companies": [{"name": company}]}

        result = await self._post("/api/v4/contacts", payload)
        contact = result.get("_embedded", {}).get("contacts", [{}])[0]
        logger.info("kommo.contact.created", contact_id=contact.get("id"), name=name)
        return contact

    async def get_contact(self, contact_id: int) -> dict:
        data = await self._get(f"/api/v4/contacts/{contact_id}")
        return data

    # --- Deals (Leads in Kommo) ---
    async def create_deal(
        self,
        contact_id: int,
        name: str,
        pipeline_id: int | None = None,
        status_id: int | None = None,
        custom_fields: list | None = None,
    ) -> dict:
        """Create a new deal in Kommo CRM pipeline."""
        payload: dict = {
            "name": name,
            "_embedded": {"contacts": [{"id": contact_id}]},
        }
        if pipeline_id or settings.kommo_pipeline_id:
            payload["pipeline_id"] = pipeline_id or settings.kommo_pipeline_id
        if status_id or settings.kommo_stage_new:
            payload["status_id"] = status_id or settings.kommo_stage_new
        if custom_fields:
            payload["custom_fields_values"] = custom_fields

        result = await self._post("/api/v4/leads", [payload])
        deal = result.get("_embedded", {}).get("leads", [{}])[0]
        logger.info("kommo.deal.created", deal_id=deal.get("id"), name=name)
        return deal

    async def move_deal_stage(self, deal_id: int, status_id: int) -> dict:
        """Move a deal to a different pipeline stage."""
        result = await self._patch(f"/api/v4/leads/{deal_id}", {"status_id": status_id})
        logger.info("kommo.deal.stage_changed", deal_id=deal_id, status_id=status_id)
        return result

    async def set_deal_custom_field(self, deal_id: int, field_id: int, value: str) -> dict:
        """Set a custom field on a deal."""
        return await self._patch(f"/api/v4/leads/{deal_id}", {
            "custom_fields_values": [{"field_id": field_id, "values": [{"value": value}]}]
        })

    async def assign_deal(self, deal_id: int, rep_user_id: int) -> dict:
        """Assign a deal to a sales rep."""
        result = await self._patch(f"/api/v4/leads/{deal_id}", {"responsible_user_id": rep_user_id})
        logger.info("kommo.deal.assigned", deal_id=deal_id, rep_id=rep_user_id)
        return result

    async def get_deals(self, status_ids: list[int] | None = None, page: int = 1) -> list[dict]:
        params: dict = {"page": page, "limit": 250}
        data = await self._get("/api/v4/leads", params=params)
        deals = data.get("_embedded", {}).get("leads", [])
        if status_ids:
            deals = [d for d in deals if d.get("status_id") in status_ids]
        return deals

    # --- Notes (for Wazzup sync) ---
    async def add_note(self, deal_id: int, text: str) -> dict:
        """Add a text note to a deal (logs conversation snippets)."""
        payload = [{
            "entity_id": deal_id,
            "note_type": "common",
            "params": {"text": text[:500]},
        }]
        result = await self._post("/api/v4/leads/notes", payload)
        return result

    # --- Users ---
    async def get_users(self) -> list[dict]:
        data = await self._get("/api/v4/users")
        return data.get("_embedded", {}).get("users", [])

    # --- Pipeline analytics ---
    async def get_pipeline_stats(self) -> dict:
        """
        Returns conversion stats per stage.
        Used for weekly analytics report.
        """
        # Kommo doesn't have a single analytics endpoint — we aggregate from deals
        all_deals = []
        page = 1
        while True:
            batch = await self.get_deals(page=page)
            if not batch:
                break
            all_deals.extend(batch)
            page += 1

        stats: dict[str, int] = {}
        for deal in all_deals:
            stage = str(deal.get("status_id", "unknown"))
            stats[stage] = stats.get(stage, 0) + 1

        return {
            "total_deals": len(all_deals),
            "by_stage": stats,
        }
