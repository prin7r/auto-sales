"""
Metrics API Routes
Expose Google Ads and Meta metrics to n8n.
"""

from fastapi import APIRouter, Query
from typing import Any

router = APIRouter()


@router.get("/summary")
async def get_combined_summary(days: int = Query(default=1, ge=1, le=90)) -> dict[str, Any]:
    """Get combined Google + Meta performance summary."""
    from google_ads.metrics_collector import get_account_summary as google_summary
    from meta_ads.metrics_collector import get_account_summary as meta_summary

    try:
        google = google_summary(days=days)
    except Exception as e:
        google = {"platform": "google", "error": str(e)}

    try:
        meta = meta_summary(days=days)
    except Exception as e:
        meta = {"platform": "meta", "error": str(e)}

    # Combined totals
    total_cost = (google.get("total_cost_usd", 0) or 0) + (meta.get("total_spend_usd", 0) or 0)
    total_conv = (google.get("total_conversions", 0) or 0) + (meta.get("total_conversions", 0) or 0)
    total_value = (google.get("total_conversion_value", 0) or 0) + (meta.get("total_conversion_value", 0) or 0)

    return {
        "days": days,
        "google": google,
        "meta": meta,
        "combined": {
            "total_cost_usd": round(total_cost, 2),
            "total_conversions": round(total_conv, 2),
            "total_conversion_value": round(total_value, 2),
            "blended_roas": round(total_value / total_cost, 3) if total_cost > 0 else 0,
            "blended_cpa_usd": round(total_cost / total_conv, 2) if total_conv > 0 else 0,
        }
    }


@router.get("/google")
async def get_google_metrics(days: int = Query(default=7, ge=1, le=90)) -> dict[str, Any]:
    """Get Google Ads campaign metrics."""
    from google_ads.metrics_collector import get_campaign_metrics
    campaigns = get_campaign_metrics(days=days)
    return {"platform": "google", "days": days, "campaigns": campaigns}


@router.get("/meta")
async def get_meta_metrics(days: int = Query(default=7, ge=1, le=90)) -> dict[str, Any]:
    """Get Meta Ads campaign metrics."""
    from meta_ads.metrics_collector import get_campaign_metrics
    campaigns = get_campaign_metrics(days=days)
    return {"platform": "meta", "days": days, "campaigns": campaigns}
