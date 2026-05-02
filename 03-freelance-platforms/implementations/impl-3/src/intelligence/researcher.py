"""
Deep Research Layer
Tavily API research per top job + Upwork client history
"""

import os
import logging
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

TAVILY_API_KEY = os.environ["TAVILY_API_KEY"]
TAVILY_URL = "https://api.tavily.com/search"

APIFY_API_URL = "https://api.apify.com/v2"
APIFY_TOKEN = os.environ["APIFY_API_TOKEN"]
UPWORK_CLIENT_ACTOR = os.getenv(
    "APIFY_UPWORK_CLIENT_ACTOR_ID", "apify/upwork-client-profile-scraper"
)


def research_client(job: dict) -> dict:
    """
    Research the client company using Tavily.
    Returns enriched context for proposal generation.
    """
    client_country = job.get("client_country", "")
    title = job.get("title", "")
    description = job.get("description", "")[:500]

    # Extract company name from description (heuristic)
    company_hint = _extract_company_name(description)

    queries = []
    if company_hint:
        queries.append(f"{company_hint} marketing analytics strategy challenges 2026")
        queries.append(f"{company_hint} company funding news team size")

    queries.append(
        f"B2B company marketing analytics {' '.join(title.split()[:4])} 2026"
    )

    research_facts = []
    for query in queries[:2]:  # Limit to 2 queries per job (cost control)
        try:
            result = _tavily_search(query)
            research_facts.extend(result.get("results", [])[:2])
        except Exception as e:
            logger.warning(f"Tavily query failed: {query[:50]} — {e}")

    # Also get the direct answer
    if research_facts:
        summary = " | ".join(
            r.get("content", "")[:200] for r in research_facts[:3] if r.get("content")
        )
    else:
        summary = "No specific research available — use job description context"

    return {
        "company_hint": company_hint,
        "client_country": client_country,
        "research_summary": summary,
        "research_items": research_facts[:5],
        "job_id": job.get("id"),
    }


def get_upwork_client_history(client_profile_url: str) -> dict:
    """
    Get Upwork client history via Apify actor.
    Returns total_spent, reviews, past_projects.
    """
    if not client_profile_url:
        return {}

    try:
        start_url = f"{APIFY_API_URL}/acts/{UPWORK_CLIENT_ACTOR}/runs"
        resp = requests.post(
            start_url,
            json={"runInput": {"profileUrl": client_profile_url}},
            params={"waitForFinish": 60},
            headers={"Authorization": f"Bearer {APIFY_TOKEN}"},
            timeout=90,
        )
        if not resp.ok:
            return {}

        run_data = resp.json()
        dataset_id = run_data.get("data", {}).get("defaultDatasetId")
        if not dataset_id:
            return {}

        items_resp = requests.get(
            f"{APIFY_API_URL}/datasets/{dataset_id}/items",
            params={"format": "json", "limit": 1},
            headers={"Authorization": f"Bearer {APIFY_TOKEN}"},
            timeout=20,
        )
        if not items_resp.ok or not items_resp.json():
            return {}

        data = items_resp.json()[0]
        return {
            "total_spent": data.get("totalSpent"),
            "total_reviews": data.get("totalReviews"),
            "avg_rating": data.get("avgRating"),
            "past_projects": [
                {"title": p.get("title"), "amount": p.get("amount")}
                for p in data.get("pastProjects", [])[:5]
            ],
            "hire_rate": data.get("hireRate"),
        }
    except Exception as e:
        logger.warning(f"Client history fetch failed: {e}")
        return {}


def _tavily_search(query: str, max_results: int = 5) -> dict:
    """Execute a Tavily search and return results."""
    resp = requests.post(
        TAVILY_URL,
        json={
            "api_key": TAVILY_API_KEY,
            "query": query,
            "max_results": max_results,
            "search_depth": "basic",
            "include_answer": True,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def _extract_company_name(text: str) -> str:
    """Heuristic: extract company name from job description."""
    # Look for common patterns like "We are Company X" or "Company X is looking"
    import re
    patterns = [
        r"(?:We are|Our company is|at) ([A-Z][a-zA-Z0-9\s&]+?)(?:,|\.|is|are|has)",
        r"([A-Z][a-zA-Z0-9]+(?:\s[A-Z][a-zA-Z0-9]+){0,2}) is (?:looking|hiring|seeking)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            name = match.group(1).strip()
            if 3 <= len(name) <= 50:  # Sanity check on length
                return name
    return ""
