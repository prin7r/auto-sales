"""Signal router — validates and routes incoming signal events."""
from __future__ import annotations

from typing import Dict, Any

from loguru import logger

VALID_SIGNAL_TYPES = {
    "hiring",
    "champion_job_change",
    "funding",
    "web_visit",
    "content_engagement",
}


def validate_signal(payload: Dict[str, Any]) -> tuple[bool, str]:
    """Validate a signal event payload. Returns (is_valid, error_message)."""
    if not payload.get("signal_type"):
        return False, "signal_type is required"
    if payload["signal_type"] not in VALID_SIGNAL_TYPES:
        return False, f"Unknown signal_type: {payload['signal_type']}. Valid: {VALID_SIGNAL_TYPES}"
    if not payload.get("company_name"):
        return False, "company_name is required"
    return True, ""


def estimate_priority(signal_type: str, relationship_tier: str) -> int:
    """Estimate signal priority (1=critical, 2=high, 3=medium, 4=low)."""
    tier_weights = {
        "past_customer": 0,
        "lost_deal": 0,
        "trial": 1,
        "engaged": 1,
        "cold": 2,
    }
    type_weights = {
        "champion_job_change": 0,
        "hiring": 1,
        "funding": 1,
        "web_visit": 2,
        "content_engagement": 3,
    }
    raw = tier_weights.get(relationship_tier, 2) + type_weights.get(signal_type, 2)
    return max(1, min(4, raw + 1))
