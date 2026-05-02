"""
Google Ads Budget Manager
Updates campaign budgets via Google Ads API.
"""

import os
from typing import Any
from google.ads.googleads.errors import GoogleAdsException
from .client import get_client, get_customer_id, handle_google_ads_exception


def get_campaign_budget_id(campaign_id: str) -> str | None:
    """Get the budget ID associated with a campaign."""
    client = get_client()
    customer_id = get_customer_id()
    ga_service = client.get_service("GoogleAdsService")

    query = f"""
        SELECT campaign.id, campaign_budget.id, campaign_budget.amount_micros
        FROM campaign
        WHERE campaign.id = {campaign_id}
    """
    response = ga_service.search(customer_id=customer_id, query=query)
    for row in response:
        return str(row.campaign_budget.id)
    return None


def update_campaign_daily_budget(
    campaign_id: str,
    new_budget_usd: float,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Update daily budget for a campaign.

    Args:
        campaign_id: Google Ads campaign ID
        new_budget_usd: New daily budget in USD
        dry_run: If True, simulate without making actual API call

    Returns:
        Dict with status and details
    """
    if new_budget_usd < 1.0:
        return {"status": "error", "error": "Budget must be at least $1.00"}

    max_shift_pct = float(os.environ.get("BUDGET_MAX_SHIFT_PCT", "20"))
    min_budget_usd = 10.0

    if new_budget_usd < min_budget_usd:
        new_budget_usd = min_budget_usd

    if dry_run:
        return {
            "status": "dry_run",
            "campaign_id": campaign_id,
            "new_budget_usd": new_budget_usd,
            "message": "Dry run — no API call made",
        }

    client = get_client()
    customer_id = get_customer_id()

    budget_id = get_campaign_budget_id(campaign_id)
    if not budget_id:
        return {"status": "error", "error": f"Budget ID not found for campaign {campaign_id}"}

    campaign_budget_service = client.get_service("CampaignBudgetService")
    campaign_budget_operation = client.get_type("CampaignBudgetOperation")

    budget = campaign_budget_operation.update
    budget.resource_name = campaign_budget_service.campaign_budget_path(
        customer_id, budget_id
    )
    budget.amount_micros = int(new_budget_usd * 1_000_000)

    field_mask = client.get_type("FieldMask")
    field_mask.paths.append("amount_micros")
    campaign_budget_operation.update_mask.CopyFrom(field_mask)

    try:
        response = campaign_budget_service.mutate_campaign_budgets(
            customer_id=customer_id,
            operations=[campaign_budget_operation],
        )
        return {
            "status": "success",
            "campaign_id": campaign_id,
            "budget_id": budget_id,
            "new_budget_usd": new_budget_usd,
            "resource_name": response.results[0].resource_name,
        }
    except GoogleAdsException as ex:
        handle_google_ads_exception(ex)


def shift_budget_between_campaigns(
    source_campaign_id: str,
    target_campaign_id: str,
    shift_pct: float,
    source_current_budget_usd: float,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Transfer shift_pct% of budget from source to target campaign.

    Enforces max shift cap from BUDGET_MAX_SHIFT_PCT env var.
    """
    max_shift_pct = float(os.environ.get("BUDGET_MAX_SHIFT_PCT", "20"))
    human_confirm_threshold = float(os.environ.get("BUDGET_HUMAN_CONFIRM_THRESHOLD_PCT", "30"))

    if shift_pct > human_confirm_threshold:
        return {
            "status": "needs_human_confirmation",
            "requested_shift_pct": shift_pct,
            "threshold_pct": human_confirm_threshold,
            "message": f"Shift of {shift_pct}% exceeds {human_confirm_threshold}% threshold — human confirmation required",
        }

    actual_shift_pct = min(shift_pct, max_shift_pct)
    shift_amount_usd = source_current_budget_usd * (actual_shift_pct / 100)

    new_source_budget = source_current_budget_usd - shift_amount_usd
    # Note: target budget increase is tracked separately via n8n + Meta
    # (Google budget is pulled from source and added to Meta budget or vice versa)

    result = update_campaign_daily_budget(
        campaign_id=source_campaign_id,
        new_budget_usd=new_source_budget,
        dry_run=dry_run,
    )

    result["shift_details"] = {
        "shift_pct": actual_shift_pct,
        "shift_amount_usd": round(shift_amount_usd, 2),
        "source_old_budget": source_current_budget_usd,
        "source_new_budget": round(new_source_budget, 2),
    }

    return result
