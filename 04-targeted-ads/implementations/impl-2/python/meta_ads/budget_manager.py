"""
Meta Ads Budget Manager
Updates campaign budgets via Marketing API.
"""

import os
from typing import Any
from facebook_business.adobjects.campaign import Campaign
from .client import init_api


def get_campaign_budget(campaign_id: str) -> dict[str, Any] | None:
    """Fetch current budget for a campaign."""
    init_api()
    campaign = Campaign(campaign_id)
    fields = [
        Campaign.Field.id,
        Campaign.Field.name,
        Campaign.Field.daily_budget,
        Campaign.Field.lifetime_budget,
        Campaign.Field.status,
        Campaign.Field.buying_type,
    ]
    data = campaign.api_get(fields=fields)
    daily = data.get("daily_budget")
    lifetime = data.get("lifetime_budget")
    return {
        "campaign_id": campaign_id,
        "campaign_name": data.get("name"),
        "daily_budget_usd": float(daily) / 100 if daily else None,
        "lifetime_budget_usd": float(lifetime) / 100 if lifetime else None,
        "status": data.get("status"),
    }


def update_campaign_daily_budget(
    campaign_id: str,
    new_budget_usd: float,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Update daily budget for a Meta campaign.

    Args:
        campaign_id: Meta campaign ID
        new_budget_usd: New daily budget in USD
        dry_run: If True, simulate only

    Returns:
        Status dict
    """
    if new_budget_usd < 1.0:
        return {"status": "error", "error": "Budget must be at least $1.00"}

    min_budget_usd = 5.0
    if new_budget_usd < min_budget_usd:
        new_budget_usd = min_budget_usd

    if dry_run:
        return {
            "status": "dry_run",
            "campaign_id": campaign_id,
            "new_budget_usd": new_budget_usd,
            "message": "Dry run — no API call made",
        }

    init_api()
    campaign = Campaign(campaign_id)
    # Meta API takes budget in cents (USD * 100)
    budget_cents = int(new_budget_usd * 100)

    try:
        campaign.api_update(params={"daily_budget": budget_cents})
        return {
            "status": "success",
            "campaign_id": campaign_id,
            "new_budget_usd": new_budget_usd,
            "new_budget_cents": budget_cents,
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def shift_budget_from_google_to_meta(
    meta_campaign_id: str,
    shift_amount_usd: float,
    current_meta_budget_usd: float,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Increase Meta campaign budget by shift_amount_usd (budget moved from Google).
    The Google side reduction is handled separately in google_ads/budget_manager.py.
    """
    new_budget = current_meta_budget_usd + shift_amount_usd

    result = update_campaign_daily_budget(
        campaign_id=meta_campaign_id,
        new_budget_usd=new_budget,
        dry_run=dry_run,
    )
    result["budget_shift"] = {
        "direction": "google_to_meta",
        "shift_amount_usd": shift_amount_usd,
        "old_meta_budget": current_meta_budget_usd,
        "new_meta_budget": new_budget,
    }
    return result
