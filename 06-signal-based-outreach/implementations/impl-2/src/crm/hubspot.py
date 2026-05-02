"""
HubSpot CRM integration for champion deal creation.
"""
import structlog
import httpx
from typing import Optional

from src.config import get_settings
from src.signals.models import JobChangeSignal

logger = structlog.get_logger(__name__)
settings = get_settings()

HS_API_BASE = "https://api.hubapi.com"


class HubSpotClient:
    """Creates deals in HubSpot when a champion changes jobs."""

    def __init__(self):
        self._token = settings.hubspot_access_token

    def is_configured(self) -> bool:
        return bool(self._token)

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
        """
        Create or update a deal in HubSpot for a champion signal.
        Returns deal ID or None on failure.
        """
        if not self.is_configured():
            return None

        deal_name = f"[CHAMPION] {signal.contact_full_name} → {signal.new_company_name}"

        deal_props = {
            "dealname": deal_name,
            "dealstage": "appointmentscheduled",
            "pipeline": settings.hubspot_pipeline_id,
            "lead_source": "Champion Signal",
            "description": (
                f"Job change signal detected.\n"
                f"Previous: {signal.previous_company or '?'} / {signal.previous_role or '?'}\n"
                f"New: {signal.new_company_name} / {signal.new_role}\n"
                f"ICP score: {signal.icp_score}/10\n"
                f"Tier: {signal.relationship_tier}"
            ),
        }

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    f"{HS_API_BASE}/crm/v3/objects/deals",
                    json={"properties": deal_props},
                    headers=self._headers(),
                )
                if resp.status_code not in (200, 201):
                    logger.error(
                        "[CHAMPION_TRACKER_HUBSPOT] Deal creation failed",
                        status=resp.status_code,
                        body=resp.text[:200],
                    )
                    return None

                deal = resp.json()
                deal_id = deal.get("id")

                # Associate contact if we have their HubSpot ID
                if contact.get("crm_contact_id") and deal_id:
                    await self._associate_contact(deal_id, contact["crm_contact_id"], client)

                logger.info("[CHAMPION_TRACKER_HUBSPOT] Deal created", deal_id=deal_id, name=deal_name)
                return deal_id

        except Exception as exc:
            logger.error("[CHAMPION_TRACKER_HUBSPOT] Exception", error=str(exc))
            return None

    async def _associate_contact(self, deal_id: str, contact_id: str, client: httpx.AsyncClient) -> None:
        url = f"{HS_API_BASE}/crm/v4/objects/deals/{deal_id}/associations/contacts/{contact_id}"
        await client.put(
            url,
            json=[{"associationCategory": "HUBSPOT_DEFINED", "associationTypeId": 3}],
            headers=self._headers(),
        )
