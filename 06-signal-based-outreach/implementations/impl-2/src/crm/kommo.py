"""
Kommo (amoCRM) integration for champion deal creation.
"""
import structlog
import httpx
from typing import Optional

from src.config import get_settings
from src.signals.models import JobChangeSignal

logger = structlog.get_logger(__name__)
settings = get_settings()


class KommoChampionClient:
    """Creates deals in Kommo when a champion changes jobs."""

    def __init__(self):
        self._base = settings.kommo_base_url.rstrip("/")
        self._token = settings.kommo_access_token

    def is_configured(self) -> bool:
        return bool(self._token and self._base)

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }

    async def create_champion_deal(
        self,
        signal: JobChangeSignal,
        contact: dict,
    ) -> Optional[str]:
        """Create deal in Kommo for champion signal. Returns deal ID or None."""
        if not self.is_configured():
            return None

        deal_name = f"[CHAMPION] {signal.contact_full_name} → {signal.new_company_name}"

        payload = [{
            "name": deal_name,
            "pipeline_id": settings.kommo_pipeline_id,
            "custom_fields_values": [
                {"field_code": "LEAD_SOURCE", "values": [{"value": "Champion Signal"}]},
                {"field_code": "NOTES", "values": [{"value": (
                    f"Job change: {signal.previous_company or '?'} → {signal.new_company_name}\n"
                    f"Role: {signal.new_role}\n"
                    f"ICP score: {signal.icp_score}/10\n"
                    f"Tier: {signal.relationship_tier}"
                )}]},
            ],
            "tags": [{"name": "champion"}, {"name": signal.relationship_tier}],
        }]

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    f"{self._base}/api/v4/leads",
                    json=payload,
                    headers=self._headers(),
                )
                if resp.status_code not in (200, 201):
                    logger.error(
                        "[CHAMPION_TRACKER_KOMMO] Deal creation failed",
                        status=resp.status_code,
                        body=resp.text[:200],
                    )
                    return None

                data = resp.json()
                deals = data.get("_embedded", {}).get("leads", [])
                deal_id = str(deals[0]["id"]) if deals else None
                logger.info("[CHAMPION_TRACKER_KOMMO] Deal created", deal_id=deal_id)
                return deal_id

        except Exception as exc:
            logger.error("[CHAMPION_TRACKER_KOMMO] Exception", error=str(exc))
            return None
