"""
HeyReach API Client
LinkedIn sequence automation via HeyReach Agency plan
"""

import os
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)

BASE_URL = os.getenv("HEYREACH_API_URL", "https://api.heyreach.io/api/public")

CAMPAIGN_IDS = {
    "COLD": os.getenv("HEYREACH_CAMPAIGN_COLD", ""),
    "SIGNAL": os.getenv("HEYREACH_CAMPAIGN_SIGNAL", ""),
    "WARM": os.getenv("HEYREACH_CAMPAIGN_WARM", ""),
}


class HeyReachTools:
    """HeyReach API wrapper for the SDR agent."""

    def __init__(self):
        self.api_key = os.environ["HEYREACH_API_KEY"]
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json",
        })

    def _request(self, method: str, endpoint: str, **kwargs) -> Any:
        url = f"{BASE_URL}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        if not response.ok:
            raise RuntimeError(
                f"HeyReach {method} {endpoint} failed: "
                f"{response.status_code} {response.text[:200]}"
            )
        return response.json()

    def get_campaigns(self) -> list[dict]:
        """List all HeyReach campaigns."""
        return self._request("GET", "/campaign/GetAll")

    def add_to_campaign(
        self,
        linkedin_url: str,
        campaign_id: str,
        connection_note: str,
        custom_variables: dict | None = None,
    ) -> dict:
        """Add a prospect to a HeyReach campaign."""
        # Resolve campaign ID alias
        actual_campaign_id = CAMPAIGN_IDS.get(campaign_id, campaign_id)
        if not actual_campaign_id:
            raise ValueError(f"Unknown campaign alias: {campaign_id}")

        # Validate connection note length
        if len(connection_note) > 280:
            connection_note = connection_note[:277] + "..."
            logger.warning(
                f"[HEYREACH] Connection note truncated to 280 chars for {linkedin_url}"
            )

        payload = {
            "campaignId": actual_campaign_id,
            "leads": [
                {
                    "linkedinProfileUrl": linkedin_url,
                    "connectionNoteText": connection_note,
                    "customVariables": custom_variables or {},
                }
            ],
        }

        result = self._request("POST", "/lead/AddLeadsToCampaign", json=payload)
        logger.info(f"[HEYREACH] Added {linkedin_url} to campaign {campaign_id}")
        return result

    def get_replies(
        self, campaign_id: str = "", since_hours: int = 24
    ) -> list[dict]:
        """Get new replies from HeyReach campaigns."""
        params: dict[str, Any] = {"limit": 100, "status": "NEW"}
        if campaign_id:
            actual_id = CAMPAIGN_IDS.get(campaign_id, campaign_id)
            params["campaignId"] = actual_id

        result = self._request("GET", "/inbox/GetMessages", params=params)
        messages = result if isinstance(result, list) else result.get("items", [])

        logger.info(f"[HEYREACH] Found {len(messages)} new replies")
        return messages

    def send_message(self, lead_id: str, message: str) -> dict:
        """Send a direct message to a connected prospect."""
        if len(message) > 600:
            logger.warning(f"[HEYREACH] Message truncated from {len(message)} chars")
            message = message[:597] + "..."

        payload = {
            "leadId": lead_id,
            "message": message,
        }
        return self._request("POST", "/inbox/SendMessage", json=payload)

    def pause_lead(self, lead_id: str, campaign_id: str) -> dict:
        """Pause a lead in a campaign (when unsubscribed or not interested)."""
        actual_id = CAMPAIGN_IDS.get(campaign_id, campaign_id)
        return self._request(
            "POST",
            "/lead/UpdateLeadStatus",
            json={"leadId": lead_id, "campaignId": actual_id, "status": "PAUSED"},
        )

    def get_campaign_stats(self, campaign_id: str) -> dict:
        """Get campaign performance statistics."""
        actual_id = CAMPAIGN_IDS.get(campaign_id, campaign_id)
        return self._request(
            "GET", f"/analytics/GetCampaignStats?campaignId={actual_id}"
        )
