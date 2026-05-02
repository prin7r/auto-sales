"""
Reply Handler Workflow
Event-driven: HeyReach reply → Claude classification → respond or escalate
Triggered by: HeyReach webhook → n8n → webhook_server.py → here
"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def run(reply: dict[str, Any]) -> str:
    """
    Handle a single LinkedIn reply from a prospect.

    Args:
        reply: Dict with keys:
            - lead_id (str): HeyReach lead ID
            - lead_name (str): Prospect full name
            - company (str): Prospect company
            - linkedin_url (str): LinkedIn profile URL
            - message (str): Reply text
            - timestamp (str): ISO timestamp of reply
            - campaign_id (str): HeyReach campaign ID

    Returns:
        Agent action summary string.
    """
    from ..agent.sdr_agent import SDRAgent

    logger.info(
        f"[REPLY_HANDLER] Handling reply from {reply.get('lead_name', 'Unknown')} "
        f"@ {reply.get('company', 'Unknown')}"
    )

    agent = SDRAgent()
    result = agent.handle_reply(reply)

    logger.info(f"[REPLY_HANDLER] Complete: {result[:100]}")
    return result
