"""
Weekly Learning Workflow
Sunday 8 PM: analyze message_performance → generate prompt improvements
Triggered by n8n cron → webhook_server.py → here
"""

import logging

logger = logging.getLogger(__name__)


def run() -> str:
    """
    Run the weekly learning session.

    Analyzes the past week's outreach performance and generates
    recommendations for message angle improvements.

    Returns:
        Agent analysis and recommendations string.
    """
    from ..agent.sdr_agent import SDRAgent

    logger.info("[WEEKLY_LEARNING] Starting weekly analysis session")

    agent = SDRAgent()
    result = agent.weekly_learning_session()

    logger.info(f"[WEEKLY_LEARNING] Complete: {result[:100]}")
    return result
