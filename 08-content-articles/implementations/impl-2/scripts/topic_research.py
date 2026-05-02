"""
Topic Research
Uses Keys.so + Yandex.Wordstat to discover Russian B2B content opportunities.
Populates topic queue in Airtable and PostgreSQL.
"""

import os
import json
import logging
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [TOPIC_RESEARCH] %(message)s")
logger = logging.getLogger(__name__)

KEYS_SO_API_KEY = os.environ["KEYS_SO_API_KEY"]
KEYS_SO_REGION = os.getenv("KEYS_SO_REGION", "ru")
AIRTABLE_API_KEY = os.environ["AIRTABLE_API_KEY"]
AIRTABLE_BASE_ID = os.environ["AIRTABLE_BASE_ID"]
AIRTABLE_TOPICS_TABLE = os.getenv("AIRTABLE_TOPICS_TABLE", "TopicQueue")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "russian_stack")
POSTGRES_USER = os.getenv("POSTGRES_USER", "russia")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

KEYS_SO_BASE = "https://api.keys.so/api"
WORDSTAT_API_BASE = "https://wordstat.yandex.ru"  # Note: Wordstat has no official API; use via scraping or third-party


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _airtable_headers() -> dict:
    return {
        "Authorization": f"Bearer {AIRTABLE_API_KEY}",
        "Content-Type": "application/json",
    }


def get_keysso_top_pages(domain: str, limit: int = 20) -> list:
    """
    Get competitor's top pages by organic traffic from Keys.so.
    Returns list of {url, traffic, keywords} dicts.
    """
    logger.info(f"Keys.so: fetching top pages for {domain}")

    params = {
        "key": KEYS_SO_API_KEY,
        "domain": domain,
        "region": KEYS_SO_REGION,
        "limit": limit,
        "sort": "traffic",
    }

    with httpx.Client(timeout=30) as client:
        resp = client.get(f"{KEYS_SO_BASE}/domain/pages", params=params)

    if resp.status_code != 200:
        logger.error(f"Keys.so error: {resp.status_code} {resp.text[:200]}")
        return []

    data = resp.json()
    pages = data.get("data", data.get("pages", []))
    logger.info(f"Keys.so: {len(pages)} top pages for {domain}")
    return pages


def get_keysso_keywords(domain: str, limit: int = 50) -> list:
    """
    Get organic keywords for a competitor domain.
    Returns list of {keyword, position, traffic, volume} dicts.
    """
    logger.info(f"Keys.so: fetching keywords for {domain}")

    params = {
        "key": KEYS_SO_API_KEY,
        "domain": domain,
        "region": KEYS_SO_REGION,
        "limit": limit,
        "sort": "traffic",
    }

    with httpx.Client(timeout=30) as client:
        resp = client.get(f"{KEYS_SO_BASE}/domain/keywords", params=params)

    if resp.status_code != 200:
        logger.error(f"Keys.so keywords error: {resp.status_code}")
        return []

    data = resp.json()
    keywords = data.get("data", data.get("keywords", []))
    logger.info(f"Keys.so: {len(keywords)} keywords for {domain}")
    return keywords


def analyze_content_gaps(
    our_domain: str,
    competitor_domains: list,
) -> list:
    """
    Find keywords where competitors rank but we don't.
    Returns list of content gap opportunities.
    """
    logger.info(f"Analyzing content gaps: {our_domain} vs {len(competitor_domains)} competitors")

    our_keywords = set()
    our_kws = get_keysso_keywords(our_domain, limit=200)
    for kw in our_kws:
        our_keywords.add(kw.get("keyword", "").lower())

    gaps = []
    for comp in competitor_domains:
        comp_kws = get_keysso_keywords(comp, limit=100)
        for kw_data in comp_kws:
            kw = kw_data.get("keyword", "").lower()
            if kw and kw not in our_keywords:
                volume = kw_data.get("volume", kw_data.get("traffic", 0))
                gaps.append({
                    "keyword": kw,
                    "competitor_domain": comp,
                    "search_volume": volume,
                    "competitor_position": kw_data.get("position", 0),
                })

    # Deduplicate and sort by volume
    seen = set()
    unique_gaps = []
    for g in sorted(gaps, key=lambda x: x["search_volume"], reverse=True):
        if g["keyword"] not in seen:
            seen.add(g["keyword"])
            unique_gaps.append(g)

    logger.info(f"Content gaps found: {len(unique_gaps)}")
    return unique_gaps[:50]


def keyword_to_topic(keyword: str, volume: int) -> dict:
    """Convert a keyword into a content topic entry."""
    # Simple heuristic: keyword → article title suggestion
    # In production: could call Claude to expand keyword → full topic brief
    return {
        "title_ru": f"Как использовать {keyword}: практическое руководство",
        "keywords_ru": [keyword],
        "search_volume": volume,
        "source": "keys_so",
        "priority": min(10, max(1, volume // 100)),
    }


def save_topics_to_db(topics: list) -> int:
    """Save topics to PostgreSQL. Returns count of new topics inserted."""
    saved = 0
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for topic in topics:
                try:
                    cur.execute(
                        """INSERT INTO topics
                           (title_ru, keywords_ru, search_volume, source, priority, status)
                           VALUES (%s, %s, %s, %s, %s, 'queue')
                           ON CONFLICT DO NOTHING""",
                        (
                            topic["title_ru"],
                            topic.get("keywords_ru", []),
                            topic.get("search_volume", 0),
                            topic.get("source", "manual"),
                            topic.get("priority", 5),
                        ),
                    )
                    saved += cur.rowcount
                except Exception as e:
                    logger.warning(f"Topic save failed: {e}")
    logger.info(f"Saved {saved} new topics to DB")
    return saved


def save_topics_to_airtable(topics: list) -> list:
    """Create Airtable records for topic queue."""
    created_ids = []
    for topic in topics[:20]:  # Batch limit
        fields = {
            "Title RU": topic.get("title_ru", ""),
            "Keywords": ", ".join(topic.get("keywords_ru", [])),
            "Search Volume": topic.get("search_volume", 0),
            "Source": topic.get("source", "keys_so"),
            "Priority": topic.get("priority", 5),
            "Status": "Queue",
        }

        with httpx.Client(timeout=15) as client:
            resp = client.post(
                f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TOPICS_TABLE}",
                headers=_airtable_headers(),
                json={"fields": fields},
            )

        if resp.status_code in (200, 201):
            created_ids.append(resp.json().get("id"))

    logger.info(f"Created {len(created_ids)} Airtable topic records")
    return created_ids


def get_next_topic(priority_min: int = 5) -> Optional[dict]:
    """Get next topic from queue by priority."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id, title_ru, keywords_ru, search_volume, notes
                   FROM topics
                   WHERE status = 'queue' AND priority >= %s
                   ORDER BY priority DESC, created_at ASC
                   LIMIT 1""",
                (priority_min,),
            )
            row = cur.fetchone()

    if not row:
        return None

    return {
        "id": row[0],
        "title_ru": row[1],
        "keywords_ru": row[2] or [],
        "search_volume": row[3],
        "notes": row[4],
    }


def populate_queue(
    competitor_domains: list = None,
    our_domain: str = None,
) -> dict:
    """
    Full topic discovery pipeline:
    1. Analyze competitor content gaps via Keys.so
    2. Save to DB + Airtable
    Returns summary.
    """
    if competitor_domains is None:
        competitor_domains = [
            "roistat.com", "calltouch.ru", "comagic.ru",
        ]

    topics = []

    if our_domain and competitor_domains:
        gaps = analyze_content_gaps(our_domain, competitor_domains)
        for gap in gaps[:30]:
            topic = keyword_to_topic(gap["keyword"], gap["search_volume"])
            topic["source"] = "keys_so_gap"
            topics.append(topic)

    # Add high-volume keyword topics directly
    for comp in competitor_domains[:2]:
        kws = get_keysso_keywords(comp, limit=30)
        for kw_data in kws:
            kw = kw_data.get("keyword", "")
            vol = kw_data.get("volume", 0)
            if kw and vol > 100:
                topics.append(keyword_to_topic(kw, vol))

    saved_count = save_topics_to_db(topics)
    airtable_ids = save_topics_to_airtable(topics[:20])

    return {
        "topics_discovered": len(topics),
        "topics_saved_db": saved_count,
        "airtable_records": len(airtable_ids),
    }


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Topic Research — Keys.so + Wordstat")
    parser.add_argument("--populate-queue", action="store_true")
    parser.add_argument("--our-domain")
    parser.add_argument("--competitors", help="Comma-separated competitor domains")
    parser.add_argument("--next-topic", action="store_true", help="Get next queued topic")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.next_topic:
        topic = get_next_topic()
        result = topic or {"error": "No topics in queue"}
    elif args.populate_queue:
        competitors = [d.strip() for d in (args.competitors or "").split(",") if d.strip()]
        result = populate_queue(
            competitor_domains=competitors or None,
            our_domain=args.our_domain,
        )
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
