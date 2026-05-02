"""
Research Agent — Tier 2 pipeline, Step 1
Combines Perplexity + BuzzSumo + Firecrawl to produce a structured research brief.
"""

import os
import json
import logging
from typing import Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO, format="%(asctime)s [RESEARCH_AGENT] %(message)s")
logger = logging.getLogger(__name__)

PERPLEXITY_API_KEY = os.environ["PERPLEXITY_API_KEY"]
BUZZSUMO_API_KEY = os.environ["BUZZSUMO_API_KEY"]
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def query_perplexity(topic: str, language: str = "en") -> dict:
    """Query Perplexity for factual research and sources."""
    logger.info(f"Querying Perplexity for: {topic!r} (lang={language})")

    system_prompt = (
        "You are a professional B2B content researcher specializing in marketing analytics. "
        "Provide factual, data-driven research with specific statistics, named sources, "
        "and real-world examples. Focus on insights relevant to B2B marketing leaders."
    )

    user_prompt = f"""Research the following topic for a B2B marketing analytics company blog:

Topic: {topic}
Language preference: {language}

Provide:
1. Key statistics and data points (with sources and years)
2. Top 3 competing articles/opinions on this topic
3. Unique angles or contrarian views
4. 5 expert quotes or named case studies (real companies if possible)
5. 5 high-value sub-topics to cover
6. Current market context (2025-2026)

Return JSON with keys: statistics, competitors, unique_angles, case_studies, sub_topics, market_context"""

    headers = {
        "Authorization": f"Bearer {PERPLEXITY_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "sonar-pro",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "return_citations": True,
    }

    with httpx.Client(timeout=60) as client:
        resp = client.post("https://api.perplexity.ai/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()

    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    citations = data.get("citations", [])

    # Parse JSON from content, handle markdown code blocks
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()

    try:
        research = json.loads(content)
    except json.JSONDecodeError:
        research = {"raw": content}

    research["citations"] = citations
    logger.info(f"Perplexity returned {len(citations)} citations")
    return research


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def query_buzzsumo(topic: str) -> dict:
    """Query BuzzSumo for top-performing content on this topic."""
    logger.info(f"Querying BuzzSumo for: {topic!r}")

    headers = {"Authorization": f"Bearer {BUZZSUMO_API_KEY}"}
    params = {
        "q": topic,
        "num_results": 10,
        "sort": "total_shares",
        "result_type": "articles",
        "language": "en",
    }

    with httpx.Client(timeout=30) as client:
        resp = client.get(
            "https://api.buzzsumo.com/search/articles.json",
            headers=headers,
            params=params,
        )
        resp.raise_for_status()

    data = resp.json()
    results = data.get("results", [])

    top_articles = [
        {
            "title": a.get("title"),
            "url": a.get("url"),
            "total_shares": a.get("total_shares", 0),
            "linkedin_shares": a.get("linkedin_shares", 0),
            "published_date": a.get("published_date"),
            "domain": a.get("domain_name"),
        }
        for a in results[:5]
    ]

    logger.info(f"BuzzSumo returned {len(top_articles)} top articles")
    return {"top_articles": top_articles, "total_results": data.get("total_results", 0)}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def scrape_competitor_article(url: str) -> Optional[str]:
    """Scrape a competitor article via Firecrawl for content gap analysis."""
    if not FIRECRAWL_API_KEY:
        logger.warning("FIRECRAWL_API_KEY not set, skipping competitor scrape")
        return None

    logger.info(f"Scraping competitor article: {url}")
    headers = {"Authorization": f"Bearer {FIRECRAWL_API_KEY}", "Content-Type": "application/json"}
    payload = {"url": url, "formats": ["markdown"]}

    with httpx.Client(timeout=45) as client:
        resp = client.post("https://api.firecrawl.dev/v1/scrape", headers=headers, json=payload)
        resp.raise_for_status()

    data = resp.json()
    return data.get("data", {}).get("markdown", "")


def run_research(topic: str, language: str = "en") -> dict:
    """
    Full research pipeline for a Tier 2 article topic.
    Returns a structured research brief ready for the Writing Agent.
    """
    logger.info(f"Starting research for topic: {topic!r}")

    # Step 1: Perplexity deep research
    perplexity_data = query_perplexity(topic, language)

    # Step 2: BuzzSumo competitive landscape
    buzzsumo_data = query_buzzsumo(topic)

    # Step 3: Scrape top competitor article for content gap
    competitor_content = None
    if buzzsumo_data["top_articles"]:
        top_url = buzzsumo_data["top_articles"][0]["url"]
        competitor_content = scrape_competitor_article(top_url)

    research_brief = {
        "topic": topic,
        "language": language,
        "perplexity": perplexity_data,
        "competitive_landscape": buzzsumo_data,
        "top_competitor_content_preview": (competitor_content or "")[:3000],  # first 3k chars
        "research_summary": _summarize_research(topic, perplexity_data, buzzsumo_data),
    }

    logger.info(f"Research complete for: {topic!r}")
    return research_brief


def _summarize_research(topic: str, perplexity: dict, buzzsumo: dict) -> str:
    """Generate a concise brief summary for the writing agent."""
    stats = perplexity.get("statistics", [])
    angles = perplexity.get("unique_angles", [])
    top_articles = buzzsumo.get("top_articles", [])

    summary_lines = [
        f"Topic: {topic}",
        f"Key statistics found: {len(stats)}",
        f"Unique angles identified: {len(angles)}",
        f"Top competing articles: {len(top_articles)}",
    ]

    if top_articles:
        top = top_articles[0]
        summary_lines.append(
            f"Highest-performing competitor: '{top['title']}' ({top['total_shares']:,} shares)"
        )

    return "\n".join(summary_lines)


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Research Agent — Tier 2 pipeline")
    parser.add_argument("--topic", required=True, help="Article topic to research")
    parser.add_argument("--language", default="en", choices=["en", "ru"])
    parser.add_argument("--output", default="-", help="Output file path (- for stdout)")
    args = parser.parse_args()

    result = run_research(args.topic, args.language)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        logger.info(f"Research saved to: {args.output}")
