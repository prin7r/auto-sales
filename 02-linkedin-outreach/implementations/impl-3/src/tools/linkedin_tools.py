"""
LinkedIn Tools — via linkedin-mcp-server (Patchright-based)
Safety: max 10 profile reads/day, business hours only, residential proxy
"""

import os
import logging
from datetime import datetime, time

import requests

logger = logging.getLogger(__name__)

MCP_URL = os.getenv("LINKEDIN_MCP_URL", "http://localhost:8080")
MAX_READS_PER_DAY = int(os.getenv("MAX_LINKEDIN_READS_PER_DAY", "10"))
BUSINESS_HOURS_START = int(os.getenv("BUSINESS_HOURS_START", "9"))
BUSINESS_HOURS_END = int(os.getenv("BUSINESS_HOURS_END", "19"))


class LinkedInTools:
    """LinkedIn MCP client with safety limits."""

    def __init__(self):
        self._reads_today = 0
        self._reads_date = None
        logger.info(
            f"[LINKEDIN] Initialized. Max reads/day: {MAX_READS_PER_DAY}"
        )

    def _check_safety(self) -> None:
        """Enforce daily read limits and business hours."""
        now = datetime.now()
        today = now.date()

        # Reset daily counter
        if self._reads_date != today:
            self._reads_today = 0
            self._reads_date = today

        if self._reads_today >= MAX_READS_PER_DAY:
            raise RuntimeError(
                f"[LINKEDIN] Daily read limit reached ({MAX_READS_PER_DAY}). "
                "Wait until tomorrow."
            )

        hour = now.hour
        if not (BUSINESS_HOURS_START <= hour < BUSINESS_HOURS_END):
            raise RuntimeError(
                f"[LINKEDIN] Outside business hours ({BUSINESS_HOURS_START}–{BUSINESS_HOURS_END}). "
                f"Current hour: {hour}"
            )

    def _mcp_call(self, tool: str, params: dict) -> dict:
        """Call the linkedin-mcp-server."""
        response = requests.post(
            f"{MCP_URL}/call_tool",
            json={"tool": tool, "parameters": params},
            timeout=30,
        )
        if not response.ok:
            raise RuntimeError(
                f"linkedin-mcp-server error {response.status_code}: {response.text[:200]}"
            )
        return response.json()

    def search(
        self,
        keywords: str,
        company_size: str = "",
        industry: str = "",
        limit: int = 10,
    ) -> list[dict]:
        """Search LinkedIn for prospects."""
        self._check_safety()
        self._reads_today += 1

        logger.info(
            f"[LINKEDIN] Search: '{keywords}' (reads today: {self._reads_today})"
        )

        result = self._mcp_call(
            "search_people",
            {
                "keywords": keywords,
                "company_size": company_size,
                "industry": industry,
                "limit": min(limit, 25),
            },
        )
        return result.get("results", [])

    def get_profile(self, linkedin_url: str) -> dict:
        """Get full LinkedIn profile."""
        self._check_safety()
        self._reads_today += 1

        logger.info(
            f"[LINKEDIN] Get profile: {linkedin_url} (reads today: {self._reads_today})"
        )

        result = self._mcp_call(
            "get_profile",
            {"profile_url": linkedin_url},
        )
        return result.get("profile", {})

    def get_post_reactions(self, post_url: str) -> list[dict]:
        """Get people who reacted to a LinkedIn post (signal detection)."""
        self._check_safety()
        self._reads_today += 1

        result = self._mcp_call(
            "get_post_reactions",
            {"post_url": post_url},
        )
        return result.get("reactions", [])
