"""
Morning Session Workflow
Daily 9 AM: check replies + qualify new prospects
Triggered by n8n cron → webhook → sdr_agent.morning_session()
"""

import os
import logging
from typing import Any

logger = logging.getLogger(__name__)


def run(prospects_batch: list[dict[str, Any]]) -> str:
    """
    Entry point for the morning session workflow.

    Args:
        prospects_batch: List of prospect dicts from the prospect queue.
                         Each dict should have: linkedin_url, name, company, role

    Returns:
        Agent session report string.
    """
    from ..agent.sdr_agent import SDRAgent

    logger.info(
        f"[MORNING_SESSION] Starting session with {len(prospects_batch)} prospects"
    )

    agent = SDRAgent()
    result = agent.morning_session(prospects_batch)

    logger.info(f"[MORNING_SESSION] Complete: {result[:100]}")
    return result
