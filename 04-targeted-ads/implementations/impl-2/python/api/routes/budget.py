"""
Budget Rebalancing API Routes
Called by n8n budget-rebalancer workflow every 6 hours.
"""

import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any

router = APIRouter()


class RebalanceRequest(BaseModel):
    google_roas: float = Field(description="Current Google ROAS (last 7 days)")
    meta_roas: float = Field(description="Current Meta ROAS (last 7 days)")
    google_campaign_id: str = Field(description="Google Ads campaign ID to adjust")
    meta_campaign_id: str = Field(description="Meta campaign ID to adjust")
    google_current_budget_usd: float = Field(description="Current Google daily budget in USD")
    meta_current_budget_usd: float = Field(description="Current Meta daily budget in USD")
    dry_run: bool = Field(default=False, description="If true, simulate only")


class RebalanceResult(BaseModel):
    action: str
    direction: str | None
    shift_pct: float | None
    shift_amount_usd: float | None
    google_result: dict | None
    meta_result: dict | None
    message: str
    needs_human_confirmation: bool = False


@router.post("/rebalance")
async def rebalance_budgets(req: RebalanceRequest) -> dict[str, Any]:
    """
    ROAS-based budget rebalancer.

    Logic:
    - Google ROAS high, Meta low → shift % from Meta to Google
    - Meta ROAS high, Google low → shift % from Google to Meta
    - Both high → maintain/scale
    - Either direction > 30% → require human confirmation
    """
    from google_ads.budget_manager import (
        update_campaign_daily_budget as google_update,
        shift_budget_between_campaigns as google_shift,
    )
    from meta_ads.budget_manager import (
        update_campaign_daily_budget as meta_update,
        shift_budget_from_google_to_meta,
    )

    roas_high = float(os.environ.get("ROAS_HIGH_THRESHOLD", "4.0"))
    roas_low = float(os.environ.get("ROAS_LOW_THRESHOLD", "1.5"))
    max_shift_pct = float(os.environ.get("BUDGET_MAX_SHIFT_PCT", "20"))
    human_threshold = float(os.environ.get("BUDGET_HUMAN_CONFIRM_THRESHOLD_PCT", "30"))

    google_roas = req.google_roas
    meta_roas = req.meta_roas

    # Determine action
    if google_roas > roas_high and meta_roas < roas_low:
        # Google performing, Meta struggling → move budget to Google
        shift_pct = min(20.0, max_shift_pct)
        shift_amount = req.meta_current_budget_usd * (shift_pct / 100)

        if shift_pct > human_threshold:
            return {
                "action": "shift_to_google",
                "direction": "meta→google",
                "shift_pct": shift_pct,
                "shift_amount_usd": shift_amount,
                "google_result": None,
                "meta_result": None,
                "message": f"Shift of {shift_pct}% requires human confirmation",
                "needs_human_confirmation": True,
            }

        # Reduce Meta
        meta_result = meta_update(
            campaign_id=req.meta_campaign_id,
            new_budget_usd=req.meta_current_budget_usd - shift_amount,
            dry_run=req.dry_run,
        )

        # Increase Google
        google_new_budget = req.google_current_budget_usd + shift_amount
        google_result = google_update(
            campaign_id=req.google_campaign_id,
            new_budget_usd=google_new_budget,
            dry_run=req.dry_run,
        )

        return {
            "action": "shift_to_google",
            "direction": "meta→google",
            "shift_pct": shift_pct,
            "shift_amount_usd": round(shift_amount, 2),
            "google_result": google_result,
            "meta_result": meta_result,
            "message": f"Shifted ${shift_amount:.2f} from Meta to Google (Google ROAS: {google_roas:.2f}, Meta ROAS: {meta_roas:.2f})",
            "needs_human_confirmation": False,
        }

    elif meta_roas > roas_high and google_roas < roas_low:
        # Meta performing, Google struggling → move budget to Meta
        shift_pct = min(20.0, max_shift_pct)
        shift_amount = req.google_current_budget_usd * (shift_pct / 100)

        if shift_pct > human_threshold:
            return {
                "action": "shift_to_meta",
                "direction": "google→meta",
                "shift_pct": shift_pct,
                "shift_amount_usd": shift_amount,
                "google_result": None,
                "meta_result": None,
                "message": f"Shift of {shift_pct}% requires human confirmation",
                "needs_human_confirmation": True,
            }

        # Reduce Google
        google_result = google_update(
            campaign_id=req.google_campaign_id,
            new_budget_usd=req.google_current_budget_usd - shift_amount,
            dry_run=req.dry_run,
        )

        # Increase Meta
        meta_result = meta_update(
            campaign_id=req.meta_campaign_id,
            new_budget_usd=req.meta_current_budget_usd + shift_amount,
            dry_run=req.dry_run,
        )

        return {
            "action": "shift_to_meta",
            "direction": "google→meta",
            "shift_pct": shift_pct,
            "shift_amount_usd": round(shift_amount, 2),
            "google_result": google_result,
            "meta_result": meta_result,
            "message": f"Shifted ${shift_amount:.2f} from Google to Meta (Meta ROAS: {meta_roas:.2f}, Google ROAS: {google_roas:.2f})",
            "needs_human_confirmation": False,
        }

    elif google_roas > roas_high and meta_roas > roas_high:
        return {
            "action": "maintain",
            "direction": None,
            "shift_pct": 0,
            "shift_amount_usd": 0,
            "google_result": None,
            "meta_result": None,
            "message": f"Both platforms performing well (Google ROAS: {google_roas:.2f}, Meta ROAS: {meta_roas:.2f}). No shift needed.",
            "needs_human_confirmation": False,
        }

    else:
        return {
            "action": "no_change",
            "direction": None,
            "shift_pct": 0,
            "shift_amount_usd": 0,
            "google_result": None,
            "meta_result": None,
            "message": f"Neither threshold met. Google ROAS: {google_roas:.2f}, Meta ROAS: {meta_roas:.2f}. Monitoring.",
            "needs_human_confirmation": False,
        }
