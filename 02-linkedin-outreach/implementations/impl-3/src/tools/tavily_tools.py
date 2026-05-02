"""
Tavily Search API Client
Real-time web research for prospect/company intelligence
"""

import os
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)


class TavilyTools:
    """Tavily search wrapper for the SDR agent."""

    BASE_URL = "https://api.tavily.com"

    def __init__(self):
        self.api_key = os.environ["TAVILY_API_KEY"]

    def search(
        self,
        query: str,
        max_results: int = 5,
        search_depth: str = "basic",
    ) -> list[dict]:
        """Search the web and return structured results."""
        logger.info(f"[TAVILY] Searching: '{query[:80]}'")

        response = requests.post(
            f"{self.BASE_URL}/search",
            json={
                "api_key": self.api_key,
                "query": query,
                "max_results": min(max_results, 10),
                "search_depth": search_depth,
                "include_answer": True,
                "include_raw_content": False,
            },
            timeout=15,
        )

        if not response.ok:
            raise RuntimeError(
                f"Tavily error {response.status_code}: {response.text[:200]}"
            )

        data = response.json()
        results = []

        # Include the direct answer if available
        if data.get("answer"):
            results.append({
                "type": "answer",
                "content": data["answer"],
                "url": None,
            })

        for r in data.get("results", []):
            results.append({
                "type": "result",
                "title": r.get("title"),
                "content": r.get("content", "")[:500],
                "url": r.get("url"),
                "published_date": r.get("published_date"),
            })

        logger.info(f"[TAVILY] Found {len(results)} results")
        return results

    def research_company(self, company_name: str, extra_context: str = "") -> dict:
        """Comprehensive company research for prospect qualification."""
        queries = [
            f"{company_name} marketing analytics strategy challenges 2026",
            f"{company_name} funding news recent",
            f"{company_name} marketing team size growth",
        ]
        if extra_context:
            queries.append(f"{company_name} {extra_context}")

        all_results = []
        for q in queries:
            try:
                results = self.search(q, max_results=3)
                all_results.extend(results)
            except Exception as e:
                logger.warning(f"[TAVILY] Query failed: {q} — {e}")

        return {
            "company": company_name,
            "research_items": all_results,
            "summary": self._summarize_results(all_results),
        }

    def _summarize_results(self, results: list[dict]) -> str:
        """Extract key facts from research results."""
        facts = []
        for r in results:
            content = r.get("content", "")
            if content and len(content) > 50:
                facts.append(content[:200])
        return " | ".join(facts[:5]) if facts else "No significant findings"
