"""
Google Ads Metrics Collector
Fetches campaign performance metrics for cross-platform comparison.
"""

from datetime import date, timedelta
from typing import Any
from .client import get_client, get_customer_id


def get_campaign_metrics(
    days: int = 7,
    campaign_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    """
    Fetch campaign metrics for the last N days.

    Returns list of dicts with: campaign_id, campaign_name, impressions,
    clicks, cost_micros, conversions, conversion_value, roas.
    """
    client = get_client()
    customer_id = get_customer_id()
    ga_service = client.get_service("GoogleAdsService")

    date_from = (date.today() - timedelta(days=days)).strftime("%Y-%m-%d")
    date_to = date.today().strftime("%Y-%m-%d")

    campaign_filter = ""
    if campaign_ids:
        ids_str = ", ".join(campaign_ids)
        campaign_filter = f"AND campaign.id IN ({ids_str})"

    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            campaign.bidding_strategy_type,
            campaign_budget.amount_micros,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.all_conversions,
            metrics.all_conversions_value,
            metrics.average_cpc,
            metrics.ctr,
            metrics.average_cpm
        FROM campaign
        WHERE segments.date BETWEEN '{date_from}' AND '{date_to}'
          AND campaign.status != 'REMOVED'
          {campaign_filter}
        ORDER BY metrics.cost_micros DESC
    """

    results = []
    response = ga_service.search(customer_id=customer_id, query=query)

    for row in response:
        cost_usd = row.metrics.cost_micros / 1_000_000
        conv_value = row.metrics.conversions_value
        roas = (conv_value / cost_usd) if cost_usd > 0 else 0.0
        cpa = (cost_usd / row.metrics.conversions) if row.metrics.conversions > 0 else 0.0

        results.append({
            "platform": "google",
            "campaign_id": str(row.campaign.id),
            "campaign_name": row.campaign.name,
            "status": row.campaign.status.name,
            "budget_usd": row.campaign_budget.amount_micros / 1_000_000,
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "cost_usd": round(cost_usd, 2),
            "conversions": row.metrics.conversions,
            "conversion_value_usd": round(conv_value, 2),
            "roas": round(roas, 3),
            "cpa_usd": round(cpa, 2),
            "ctr_pct": round(row.metrics.ctr * 100, 3),
            "avg_cpc_usd": round(row.metrics.average_cpc / 1_000_000, 2),
            "date_range": f"{date_from}:{date_to}",
        })

    return results


def get_account_summary(days: int = 1) -> dict[str, Any]:
    """Get top-level account metrics for quick dashboard view."""
    metrics = get_campaign_metrics(days=days)
    if not metrics:
        return {
            "platform": "google",
            "total_cost_usd": 0,
            "total_conversions": 0,
            "total_conversion_value": 0,
            "roas": 0,
            "cpa": 0,
            "campaigns": 0,
        }

    total_cost = sum(m["cost_usd"] for m in metrics)
    total_conv = sum(m["conversions"] for m in metrics)
    total_value = sum(m["conversion_value_usd"] for m in metrics)

    return {
        "platform": "google",
        "total_cost_usd": round(total_cost, 2),
        "total_conversions": round(total_conv, 2),
        "total_conversion_value": round(total_value, 2),
        "roas": round(total_value / total_cost, 3) if total_cost > 0 else 0,
        "cpa_usd": round(total_cost / total_conv, 2) if total_conv > 0 else 0,
        "campaigns": len(metrics),
        "days": days,
    }
