"""HeyReach integration — LinkedIn InMail outreach (T4 touchpoint)."""
from __future__ import annotations

import os

import httpx
from loguru import logger

HEYREACH_BASE = "https://api.heyreach.io/api/public/v2"


def send_linkedin_inmail(linkedin_url: str, message: str, subject: str = "") -> bool:
    """Send LinkedIn InMail via HeyReach API."""
    api_key = os.environ.get("HEYREACH_API_KEY")
    account_id = os.environ.get("HEYREACH_LINKEDIN_ACCOUNT_ID")

    if not api_key or not account_id:
        logger.warning("[HEYREACH] HEYREACH_API_KEY or HEYREACH_LINKEDIN_ACCOUNT_ID not set — skipping")
        return False

    try:
        headers = {
            "X-API-KEY": api_key,
            "Content-Type": "application/json",
        }

        # Add prospect to a campaign
        resp = httpx.post(
            f"{HEYREACH_BASE}/campaign/AddLeadsToCampaign",
            headers=headers,
            json={
                "campaignId": os.environ.get("HEYREACH_CAMPAIGN_ID", ""),
                "accountId": account_id,
                "leads": [{
                    "linkedInUrl": linkedin_url,
                    "customUserFields": [
                        {"name": "message", "value": message},
                        {"name": "subject", "value": subject},
                    ],
                }],
            },
            timeout=15,
        )

        if resp.is_success:
            logger.info(f"[HEYREACH] Added {linkedin_url} to LinkedIn campaign")
            return True
        logger.warning(f"[HEYREACH] Failed: {resp.status_code} {resp.text}")
        return False
    except Exception as e:
        logger.error(f"[HEYREACH] Error: {e}")
        return False
