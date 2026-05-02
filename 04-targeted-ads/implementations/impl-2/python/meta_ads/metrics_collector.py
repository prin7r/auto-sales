"""
Meta Ads Metrics Collector
Fetches campaign performance metrics via Marketing API.
"""

from datetime import date, timedelta
from typing import Any
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adsinsights import AdsInsights
from .client import get_ad_account, init_api


def get_campaign_metrics(
    days: int = 7,
    campaign_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Fetch campaign-level metrics for the last N days.

    Returns list with: campaign_id, campaign_name, spend, impressions,
    clicks, conversions, conversion_value, roas, cpa.
    """
    init_api()
    account = get_ad_account()

    date_from = (date.today() - timedelta(days=days)).strftime("%Y-%m-%d")
    date_to = date.today().strftime("%Y-%m-%d")

    params = {
        "time_range": {"since": date_from, "until": date_to},
        "level": "campaign",
        "fields": [
            AdsInsights.Field.campaign_id,
            AdsInsights.Field.campaign_name,
            AdsInsights.Field.spend,
            AdsInsights.Field.impressions,
            AdsInsights.Field.clicks,
            AdsInsights.Field.ctr,
            AdsInsights.Field.cpm,
            AdsInsights.Field.cpp,
            AdsInsights.Field.reach,
            "actions",            # Conversions by type
            "action_values",      # Conversion values
            "cost_per_action_type",
        ],
        "breakdowns": [],
    }

    if campaign_ids:
        params["filtering"] = [
            {"field": "campaign.id", "operator": "IN", "value": campaign_ids}
        ]

    insights = account.get_insights(params=params)

    results = []
    for row in insights:
        spend = float(row.get("spend", 0))
        clicks = int(row.get("clicks", 0))

        # Extract leads/conversions from actions
        actions = row.get("actions", [])
        action_values = row.get("action_values", [])

        # Target: lead form submissions or purchase events
        lead_types = {"lead", "complete_registration", "submit_application"}
        conversions = sum(
            float(a.get("value", 0))
            for a in actions
            if a.get("action_type") in lead_types
        )
        conversion_value = sum(
            float(av.get("value", 0))
            for av in action_values
            if av.get("action_type") in lead_types
        )

        roas = (conversion_value / spend) if spend > 0 else 0.0
        cpa = (spend / conversions) if conversions > 0 else 0.0

        results.append({
            "platform": "meta",
            "campaign_id": row.get("campaign_id"),
            "campaign_name": row.get("campaign_name"),
            "spend_usd": round(spend, 2),
            "impressions": int(row.get("impressions", 0)),
            "clicks": clicks,
            "ctr_pct": round(float(row.get("ctr", 0)), 3),
            "cpm_usd": round(float(row.get("cpm", 0)), 2),
            "conversions": round(conversions, 2),
            "conversion_value_usd": round(conversion_value, 2),
            "roas": round(roas, 3),
            "cpa_usd": round(cpa, 2),
            "date_range": f"{date_from}:{date_to}",
        })

    return results


def get_account_summary(days: int = 1) -> dict[str, Any]:
    """Get account-level aggregated metrics."""
    metrics = get_campaign_metrics(days=days)
    if not metrics:
        return {
            "platform": "meta",
            "total_spend_usd": 0,
            "total_conversions": 0,
            "total_conversion_value": 0,
            "roas": 0,
            "cpa_usd": 0,
            "campaigns": 0,
        }

    total_spend = sum(m["spend_usd"] for m in metrics)
    total_conv = sum(m["conversions"] for m in metrics)
    total_value = sum(m["conversion_value_usd"] for m in metrics)

    return {
        "platform": "meta",
        "total_spend_usd": round(total_spend, 2),
        "total_conversions": round(total_conv, 2),
        "total_conversion_value": round(total_value, 2),
        "roas": round(total_value / total_spend, 3) if total_spend > 0 else 0,
        "cpa_usd": round(total_spend / total_conv, 2) if total_conv > 0 else 0,
        "campaigns": len(metrics),
        "days": days,
    }
