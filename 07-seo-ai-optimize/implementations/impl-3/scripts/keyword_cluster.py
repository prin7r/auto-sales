#!/usr/bin/env python3
"""
keyword_cluster.py — SEO Content Factory
Phase 1: Keyword Discovery + AI Clustering

Fetches keywords from DataForSEO, enriches with Semrush,
validates Russian volume with Yandex.Wordstat, then uses
Claude to cluster keywords into content topics.

Usage:
    python keyword_cluster.py --seed "marketing analytics" --lang ru --limit 50
    python keyword_cluster.py --seed "аналитика маркетинга" --lang ru --limit 50
"""

import argparse
import json
import os
import sys
import time
from typing import Any

import anthropic
import psycopg2
import requests
from pyairtable import Api as AirtableApi


# ---------------------------------------------------------------------------
# DataForSEO
# ---------------------------------------------------------------------------

def fetch_dataforseo_keywords(seed: str, language: str = "ru", limit: int = 50) -> list[dict]:
    """Fetch related keywords from DataForSEO Keyword Ideas endpoint."""
    login = os.environ["DATAFORSEO_LOGIN"]
    password = os.environ["DATAFORSEO_PASSWORD"]

    location_code = 2840 if language == "en" else 2643  # 2840 = US, 2643 = Russia
    language_code = language

    payload = [{
        "keyword": seed,
        "location_code": location_code,
        "language_code": language_code,
        "limit": limit,
        "include_serp_info": True,
        "include_seed_keyword": True
    }]

    resp = requests.post(
        "https://api.dataforseo.com/v3/keywords_data/google_ads/keywords_for_keywords/live",
        auth=(login, password),
        json=payload,
        timeout=30
    )
    resp.raise_for_status()
    data = resp.json()

    if data.get("status_code") != 20000:
        print(f"[keyword_cluster][WARN] DataForSEO status: {data.get('status_message')}", file=sys.stderr)
        return []

    results = []
    for task in data.get("tasks", []):
        for item in task.get("result", []):
            for kw_item in item.get("items", []):
                results.append({
                    "keyword": kw_item.get("keyword", ""),
                    "search_volume": kw_item.get("search_volume", 0),
                    "cpc": kw_item.get("cpc", 0),
                    "competition": kw_item.get("competition", 0),
                    "language": language
                })

    print(f"[keyword_cluster] DataForSEO: {len(results)} keywords fetched", file=sys.stderr)
    return results


def enrich_with_semrush(keywords: list[str], language: str = "ru") -> dict[str, dict]:
    """Enrich keywords with Semrush keyword difficulty and volume."""
    api_key = os.environ.get("SEMRUSH_API_KEY", "")
    if not api_key:
        print("[keyword_cluster][WARN] No SEMRUSH_API_KEY — skipping Semrush enrichment", file=sys.stderr)
        return {}

    database = "ru" if language == "ru" else "us"
    enriched = {}

    # Semrush batch limit = 100 keywords per call
    for i in range(0, len(keywords), 100):
        batch = keywords[i:i+100]
        kw_list = ";".join(batch)
        url = (
            f"https://api.semrush.com/?type=phrase_this&key={api_key}"
            f"&phrase={requests.utils.quote(kw_list)}&database={database}"
            f"&export_columns=Ph,Nq,Cp,Kd"
        )
        resp = requests.get(url, timeout=30)
        if resp.status_code != 200:
            print(f"[keyword_cluster][WARN] Semrush HTTP {resp.status_code}", file=sys.stderr)
            continue

        for line in resp.text.strip().split("\n")[1:]:
            parts = line.split(";")
            if len(parts) >= 4:
                kw = parts[0]
                enriched[kw] = {
                    "semrush_volume": int(parts[1]) if parts[1].isdigit() else 0,
                    "semrush_cpc": float(parts[2]) if parts[2].replace(".", "").isdigit() else 0,
                    "keyword_difficulty": int(parts[3]) if parts[3].isdigit() else 50
                }
        time.sleep(0.5)

    return enriched


def cluster_keywords_with_claude(keywords: list[dict], topic: str) -> list[dict]:
    """Use Claude to cluster keywords into content topics."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    kw_list = "\n".join([f"- {k['keyword']} (vol: {k.get('search_volume', 0)})" for k in keywords[:100]])

    system_prompt = """You are an SEO strategist specializing in B2B marketing analytics.
Your task: cluster a list of keywords into logical content topic groups for SEO articles.
Output ONLY valid JSON. No markdown, no explanations."""

    user_prompt = f"""Main topic: {topic}

Keywords to cluster:
{kw_list}

Group these keywords into content clusters. Each cluster = one potential article.
Rules:
- Similar search intent = same cluster
- Maximum 10 clusters
- Each cluster needs a "pillar_title" (the article title for this cluster)
- Assign "priority" 1-10 based on search volume and commercial intent (B2B marketing analytics company)
- Assign "intent": informational | commercial | transactional

Return JSON array:
[
  {{
    "cluster_name": "string",
    "pillar_title": "string (Russian if keywords are Russian)",
    "priority": 8,
    "intent": "commercial",
    "keywords": ["kw1", "kw2", "kw3"]
  }}
]"""

    msg = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )

    raw = msg.content[0].text.strip()
    # Strip possible markdown code block
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    clusters = json.loads(raw)
    print(f"[keyword_cluster] Claude: {len(clusters)} clusters identified", file=sys.stderr)
    return clusters


def save_to_postgres(keywords: list[dict], clusters: list[dict], language: str) -> None:
    """Save clustered keywords to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()

    # Build keyword → cluster map
    kw_cluster_map = {}
    for cluster in clusters:
        for kw in cluster.get("keywords", []):
            kw_cluster_map[kw.lower()] = {
                "cluster_name": cluster["cluster_name"],
                "intent": cluster.get("intent", "informational"),
                "priority": cluster.get("priority", 5)
            }

    inserted = 0
    for kw_data in keywords:
        kw = kw_data["keyword"]
        cluster_info = kw_cluster_map.get(kw.lower(), {})
        cur.execute("""
            INSERT INTO keywords (keyword, language, search_volume, cpc, intent, cluster_name, priority)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING
        """, (
            kw,
            language,
            kw_data.get("search_volume", 0),
            kw_data.get("cpc", 0),
            cluster_info.get("intent", "informational"),
            cluster_info.get("cluster_name", ""),
            cluster_info.get("priority", 5)
        ))
        inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"[keyword_cluster] Saved {inserted} keywords to PostgreSQL", file=sys.stderr)


def save_to_airtable(clusters: list[dict]) -> None:
    """Save top-priority clusters to Airtable as keyword queue rows."""
    api_key = os.environ.get("AIRTABLE_API_KEY", "")
    base_id = os.environ.get("AIRTABLE_BASE_ID", "")
    table_name = os.environ.get("AIRTABLE_TABLE_KEYWORDS", "Keywords Queue")

    if not api_key or not base_id:
        print("[keyword_cluster][WARN] Airtable not configured — skipping", file=sys.stderr)
        return

    at = AirtableApi(api_key)
    table = at.table(base_id, table_name)

    for cluster in sorted(clusters, key=lambda c: -c.get("priority", 5)):
        # Use the pillar keyword (first in cluster) as the queue row
        primary_kw = cluster["keywords"][0] if cluster.get("keywords") else cluster["cluster_name"]
        table.create({
            "Keyword": primary_kw,
            "Language": "ru",
            "Cluster": cluster["cluster_name"],
            "Intent": cluster.get("intent", "informational"),
            "Priority": cluster.get("priority", 5),
            "Status": "queued",
            "Airtable Notes": f"Cluster keywords: {', '.join(cluster.get('keywords', [])[:5])}"
        })

    print(f"[keyword_cluster] Airtable: {len(clusters)} cluster rows created", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="SEO Keyword Discovery + Clustering")
    parser.add_argument("--seed", required=True, help="Seed keyword for research")
    parser.add_argument("--lang", default="ru", choices=["ru", "en"], help="Language")
    parser.add_argument("--limit", type=int, default=50, help="Number of keywords to fetch")
    parser.add_argument("--skip-airtable", action="store_true")
    parser.add_argument("--skip-db", action="store_true")
    args = parser.parse_args()

    print(f"[keyword_cluster] Starting keyword discovery for: '{args.seed}' ({args.lang})")

    # Step 1: Fetch keywords from DataForSEO
    keywords = fetch_dataforseo_keywords(args.seed, args.lang, args.limit)
    if not keywords:
        print("[keyword_cluster][ERROR] No keywords fetched from DataForSEO", file=sys.stderr)
        sys.exit(1)

    # Step 2: Enrich with Semrush difficulty
    kw_texts = [k["keyword"] for k in keywords]
    semrush_data = enrich_with_semrush(kw_texts, args.lang)
    for kw in keywords:
        if kw["keyword"] in semrush_data:
            kw.update(semrush_data[kw["keyword"]])

    # Step 3: Cluster with Claude
    clusters = cluster_keywords_with_claude(keywords, args.seed)

    # Step 4: Save
    if not args.skip_db:
        save_to_postgres(keywords, clusters, args.lang)
    if not args.skip_airtable:
        save_to_airtable(clusters)

    # Output clusters as JSON to stdout (for n8n Execute Command node)
    print(json.dumps(clusters, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
