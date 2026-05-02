"""
Kommo (amoCRM) integration.
Creates deals and contacts when leads are BANT-qualified.
"""
import structlog
import httpx
from typing import Optional

from src.config import get_settings
from src.agent.bant import BANTScores

logger = structlog.get_logger(__name__)
settings = get_settings()


class KommoClient:
    """Wraps Kommo REST API for deal/contact creation."""

    def __init__(self):
        self._base = settings.kommo_base_url.rstrip("/")
        self._token = settings.kommo_access_token

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
        }

    async def create_qualified_deal(
        self,
        *,
        user_id: str,
        channel: str,
        first_name: str,
        last_name: str = "",
        phone: str = "",
        email: str = "",
        company_name: str = "",
        bant: BANTScores,
        booking_link: str = "",
    ) -> Optional[str]:
        """
        Create a contact + deal in Kommo for a BANT-qualified lead.
        Returns deal ID as string or None on failure.
        """
        if not self._token or not self._base:
            logger.warning("[AI_SALES_AGENT_KOMMO] Not configured, skipping deal creation")
            return None

        # Create contact first
        contact_id = await self._create_contact(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            email=email,
        )

        # Create deal
        deal_name = f"{first_name} {last_name} — {company_name or channel}" .strip(" —")
        pain_str = ", ".join(bant.pain_points) if bant.pain_points else "Not specified"

        payload = [{
            "name": deal_name,
            "pipeline_id": settings.kommo_pipeline_id,
            "status_id": settings.kommo_stage_bot_qualified,
            "custom_fields_values": [
                {"field_code": "LEAD_SOURCE", "values": [{"value": f"AI Bot ({channel})"}]},
                {"field_code": "BANT_BUDGET", "values": [{"value": str(bant.budget_usd or "")}]},
                {"field_code": "BANT_AUTHORITY", "values": [{"value": str(bant.authority_score)}]},
                {"field_code": "BANT_NEED", "values": [{"value": pain_str}]},
                {"field_code": "BANT_TIMELINE", "values": [{"value": f"{bant.timeline_months or '?'} months"}]},
                {"field_code": "BANT_SCORE", "values": [{"value": str(bant.total)}]},
            ],
            "_embedded": {
                "contacts": [{"id": contact_id}] if contact_id else [],
            },
            "tags": [{"name": "ai-qualified"}, {"name": channel}],
        }]

        if booking_link:
            payload[0]["custom_fields_values"].append(
                {"field_code": "CALCOM_LINK", "values": [{"value": booking_link}]}
            )

        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self._base}/api/v4/leads",
                json=payload,
                headers=self._headers(),
            )
            if resp.status_code not in (200, 201):
                logger.error(
                    "[AI_SALES_AGENT_KOMMO] Deal creation failed",
                    status=resp.status_code,
                    body=resp.text[:300],
                )
                return None

            data = resp.json()
            deals = data.get("_embedded", {}).get("leads", [])
            deal_id = str(deals[0]["id"]) if deals else None
            logger.info("[AI_SALES_AGENT_KOMMO] Deal created", deal_id=deal_id, name=deal_name)
            return deal_id

    async def _create_contact(
        self,
        first_name: str,
        last_name: str = "",
        phone: str = "",
        email: str = "",
    ) -> Optional[int]:
        payload = [{
            "first_name": first_name,
            "last_name": last_name,
            "custom_fields_values": [],
        }]
        if phone:
            payload[0]["custom_fields_values"].append(
                {"field_code": "PHONE", "values": [{"enum_code": "WORK", "value": phone}]}
            )
        if email:
            payload[0]["custom_fields_values"].append(
                {"field_code": "EMAIL", "values": [{"enum_code": "WORK", "value": email}]}
            )

        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(
                f"{self._base}/api/v4/contacts",
                json=payload,
                headers=self._headers(),
            )
            if resp.status_code not in (200, 201):
                logger.warning("[AI_SALES_AGENT_KOMMO] Contact creation failed", status=resp.status_code)
                return None
            data = resp.json()
            contacts = data.get("_embedded", {}).get("contacts", [])
            return contacts[0]["id"] if contacts else None
