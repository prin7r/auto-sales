"""
indexnow_submitter.py — IndexNow bulk URL submission

Submits URLs to both Bing (which relays to Yandex + other partners) and Google's
IndexNow endpoint after meta rewrites, schema updates, or content changes.

Usage:
  python indexnow_submitter.py --url=URL                # submit one URL
  python indexnow_submitter.py --urls=url1,url2         # submit list
  python indexnow_submitter.py --from-db --since=24h    # submit recently updated URLs from DB
"""

import os
import sys
import json
import argparse
import requests
import psycopg2
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

INDEXNOW_KEY = os.environ["INDEXNOW_KEY"]
INDEXNOW_KEY_LOCATION = os.getenv("INDEXNOW_KEY_LOCATION", "")
WP_SITE_URL = os.environ["WP_SITE_URL"].rstrip("/")
WP_HOST = WP_SITE_URL.replace("https://", "").replace("http://", "")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'seo_sentinel')} "
    f"user={os.getenv('POSTGRES_USER', 'seo_sentinel')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

# IndexNow submission endpoints
INDEXNOW_ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
    "https://yandex.com/indexnow",
]


def submit_urls(urls: list[str], trigger_reason: str = "manual") -> dict:
    """Submit URLs to all IndexNow endpoints. Max 10K URLs per request."""
    if not urls:
        return {"submitted": 0, "errors": []}

    payload = {
        "host": WP_HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": INDEXNOW_KEY_LOCATION,
        "urlList": urls[:10000],
    }

    results = {"submitted": len(urls), "endpoints": {}, "errors": []}

    for endpoint in INDEXNOW_ENDPOINTS:
        try:
            resp = requests.post(
                endpoint,
                json=payload,
                headers={"Content-Type": "application/json; charset=utf-8"},
                timeout=15,
            )
            results["endpoints"][endpoint] = resp.status_code
            if resp.status_code not in (200, 202):
                results["errors"].append(f"{endpoint}: HTTP {resp.status_code}")
        except Exception as e:
            results["errors"].append(f"{endpoint}: {e}")

    # Record in DB
    record_submissions(urls, trigger_reason, results)

    print(f"[INDEXNOW] Submitted {len(urls)} URLs")
    for ep, code in results["endpoints"].items():
        status = "OK" if code in (200, 202) else f"ERROR {code}"
        print(f"  {ep}: {status}")

    return results


def record_submissions(urls: list[str], trigger_reason: str, results: dict):
    """Record submissions in the DB for tracking."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            for url in urls:
                # Use first endpoint's response code as representative
                codes = list(results.get("endpoints", {}).values())
                response_code = codes[0] if codes else 0
                cur.execute(
                    """
                    INSERT INTO indexnow_submissions
                      (url, trigger_reason, response_code)
                    VALUES (%s, %s, %s)
                    """,
                    (url, trigger_reason, response_code),
                )
            conn.commit()
    finally:
        conn.close()


def get_recently_updated_urls(since_hours: int = 24) -> list[str]:
    """Fetch URLs updated in the last N hours from meta_rewrites and schema_coverage."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=since_hours)
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            # URLs with meta rewrites
            cur.execute(
                "SELECT DISTINCT url FROM meta_rewrites WHERE rewritten_at >= %s",
                (cutoff,),
            )
            meta_urls = [r[0] for r in cur.fetchall()]

            # URLs with schema updates
            cur.execute(
                "SELECT DISTINCT url FROM schema_coverage WHERE last_updated >= %s",
                (cutoff,),
            )
            schema_urls = [r[0] for r in cur.fetchall()]

    finally:
        conn.close()

    all_urls = list(set(meta_urls + schema_urls))
    print(f"[INDEXNOW] Found {len(all_urls)} recently updated URLs ({since_hours}h window)")
    return all_urls


def main():
    parser = argparse.ArgumentParser(description="IndexNow URL Submitter")
    parser.add_argument("--url", help="Submit a single URL")
    parser.add_argument("--urls", help="Comma-separated URLs to submit")
    parser.add_argument("--from-db", action="store_true", help="Submit recently updated URLs from DB")
    parser.add_argument("--since", default="24h", help="Time window for --from-db (e.g. 24h, 48h)")
    args = parser.parse_args()

    if args.url:
        submit_urls([args.url], trigger_reason="manual")

    elif args.urls:
        url_list = [u.strip() for u in args.urls.split(",") if u.strip()]
        submit_urls(url_list, trigger_reason="manual_batch")

    elif args.from_db:
        hours = int(args.since.replace("h", ""))
        urls = get_recently_updated_urls(since_hours=hours)
        if urls:
            submit_urls(urls, trigger_reason="db_batch")
        else:
            print("[INDEXNOW] No recently updated URLs found")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
