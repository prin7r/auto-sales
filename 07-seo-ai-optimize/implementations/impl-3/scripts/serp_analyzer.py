#!/usr/bin/env python3
"""
serp_analyzer.py — SEO Content Factory
Phase 2: SERP Analysis + Content Brief Generation

Analyzes top-10 SERP results for a keyword and uses Firecrawl
to extract competitor content, then generates a structured brief
with Claude.

Usage:
    python serp_analyzer.py --keyword "сквозная аналитика" --lang ru
"""

import argparse
import json
import os
import sys
from typing import Any

import anthropic
import psycopg2
import requests


def fetch_serp_results(keyword: str, language: str = "ru") -> list[dict]:
    """Fetch top-10 SERP results from DataForSEO."""
    login = os.environ["DATAFORSEO_LOGIN"]
    password = os.environ["DATAFORSEO_PASSWORD"]

    # Language and location for Yandex or Google
    if language == "ru":
        engine = "yandex"
        location_code = 2643
        language_code = "ru"
    else:
        engine = "google"
        location_code = 2840  # US
        language_code = "en"

    payload = [{
        "keyword": keyword,
        "location_code": location_code,
        "language_code": language_code,
        "depth": 10
    }]

    url = f"https://api.dataforseo.com/v3/serp/{engine}/organic/live/regular"
    resp = requests.post(url, auth=(login, password), json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    if data.get("status_code") != 20000:
        print(f"[serp_analyzer][WARN] DataForSEO SERP: {data.get('status_message')}", file=sys.stderr)
        return []

    results = []
    for task in data.get("tasks", []):
        for result in task.get("result", []):
            for item in result.get("items", []):
                if item.get("type") == "organic":
                    results.append({
                        "url": item.get("url", ""),
                        "title": item.get("title", ""),
                        "description": item.get("description", ""),
                        "rank_position": item.get("rank_absolute", 0)
                    })

    print(f"[serp_analyzer] SERP: {len(results)} results for '{keyword}'", file=sys.stderr)
    return results[:10]


def extract_competitor_content(urls: list[str]) -> list[dict]:
    """Extract content from competitor URLs using Firecrawl."""
    firecrawl_key = os.environ.get("FIRECRAWL_API_KEY", "")
    if not firecrawl_key:
        print("[serp_analyzer][WARN] No FIRECRAWL_API_KEY — skipping content extraction", file=sys.stderr)
        return []

    extracted = []
    for url in urls[:5]:  # Top 5 competitors only
        try:
            resp = requests.post(
                "https://api.firecrawl.dev/v1/scrape",
                headers={"Authorization": f"Bearer {firecrawl_key}", "Content-Type": "application/json"},
                json={
                    "url": url,
                    "formats": ["markdown"],
                    "onlyMainContent": True,
                    "timeout": 20000
                },
                timeout=30
            )
            if resp.status_code == 200:
                content_data = resp.json()
                markdown = content_data.get("data", {}).get("markdown", "")
                # Truncate to first 3000 chars to keep context manageable
                extracted.append({
                    "url": url,
                    "content": markdown[:3000],
                    "word_count": len(markdown.split())
                })
                print(f"[serp_analyzer] Extracted {len(markdown.split())} words from {url}", file=sys.stderr)
            else:
                print(f"[serp_analyzer][WARN] Firecrawl {resp.status_code} for {url}", file=sys.stderr)
        except Exception as e:
            print(f"[serp_analyzer][WARN] Firecrawl failed for {url}: {e}", file=sys.stderr)

    return extracted


def generate_brief_with_claude(
    keyword: str,
    serp_results: list[dict],
    competitor_content: list[dict],
    language: str = "ru"
) -> dict:
    """Generate structured content brief using Claude."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    serp_summary = "\n".join([
        f"{i+1}. [{r['rank_position']}] {r['title']} — {r['url']}\n   {r['description'][:150]}"
        for i, r in enumerate(serp_results[:7])
    ])

    competitor_summary = "\n\n".join([
        f"URL: {c['url']}\n{c['content'][:500]}"
        for c in competitor_content[:3]
    ]) or "No competitor content extracted"

    lang_instruction = "Russian" if language == "ru" else "English"

    system_prompt = """You are an SEO strategist and content architect for B2B marketing analytics.
Generate structured content briefs that will be used to write SEO articles.
Output ONLY valid JSON. No markdown blocks, no explanation."""

    user_prompt = f"""Create a content brief for this keyword:

KEYWORD: {keyword}
LANGUAGE: {lang_instruction}

TOP SERP RESULTS:
{serp_summary}

COMPETITOR CONTENT SAMPLES:
{competitor_summary}

Generate a content brief that:
1. Identifies content gaps vs competitors
2. Creates a strong H2 outline (6-8 sections)
3. Suggests semantic terms to include
4. Provides a GEO hint (answer-first paragraph guide)
5. Suggests appropriate schema type

Return JSON:
{{
  "keyword": "{keyword}",
  "title_suggestion": "string (compelling H1 title)",
  "meta_description": "string (150-160 chars, includes keyword)",
  "h2_outline": ["H2 section 1", "H2 section 2", ...],
  "semantic_terms": ["term1", "term2", ...],
  "geo_hint": "string (40-60 word answer-first paragraph template)",
  "schema_type": "Article|HowTo|FAQPage",
  "word_count_target": 2500,
  "content_gaps": ["gap1 vs competitors", "gap2"],
  "unique_angle": "string (what makes our article different)"
}}"""

    msg = client.messages.create(
        model=model,
        max_tokens=2048,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )

    raw = msg.content[0].text.strip()
    # Strip markdown code block if present
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

    brief = json.loads(raw)
    print(f"[serp_analyzer] Brief generated for '{keyword}'", file=sys.stderr)
    return brief


def save_brief_to_db(brief: dict, language: str) -> int:
    """Save content brief to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO content_briefs
            (keyword, title_suggestion, meta_description, h2_outline,
             semantic_terms, word_count_target, schema_type, geo_hint, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'ready')
        RETURNING id
    """, (
        brief["keyword"],
        brief.get("title_suggestion", ""),
        brief.get("meta_description", ""),
        json.dumps(brief.get("h2_outline", []), ensure_ascii=False),
        brief.get("semantic_terms", []),
        brief.get("word_count_target", 2500),
        brief.get("schema_type", "Article"),
        brief.get("geo_hint", "")
    ))
    brief_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    print(f"[serp_analyzer] Brief saved with ID {brief_id}", file=sys.stderr)
    return brief_id


def main():
    parser = argparse.ArgumentParser(description="SERP Analyzer + Brief Generator")
    parser.add_argument("--keyword", required=True, help="Target keyword")
    parser.add_argument("--lang", default="ru", choices=["ru", "en"])
    parser.add_argument("--skip-db", action="store_true")
    args = parser.parse_args()

    # Step 1: SERP analysis
    serp_results = fetch_serp_results(args.keyword, args.lang)

    # Step 2: Competitor content extraction
    competitor_urls = [r["url"] for r in serp_results[:5]]
    competitor_content = extract_competitor_content(competitor_urls)

    # Step 3: Generate brief with Claude
    brief = generate_brief_with_claude(args.keyword, serp_results, competitor_content, args.lang)
    brief["language"] = args.lang

    # Step 4: Save to DB
    if not args.skip_db:
        brief_id = save_brief_to_db(brief, args.lang)
        brief["db_id"] = brief_id

    print(json.dumps(brief, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
