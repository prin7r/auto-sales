"""
screaming_frog_monitor.py — Screaming Frog Cloud API poller + alert classifier

Polls SF Cloud for the latest crawl results, classifies issues by priority
(P0/P1/P2/P3), and writes alerts to the database.

Usage:
  python screaming_frog_monitor.py          # run full crawl analysis
  python screaming_frog_monitor.py --test   # connectivity test only
"""

import os
import sys
import json
import argparse
import requests
import psycopg2
from datetime import datetime, timezone
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

SF_API_KEY = os.environ["SF_CLOUD_API_KEY"]
SF_WEBSITE_ID = os.environ["SF_CLOUD_WEBSITE_ID"]
SF_BASE_URL = "https://app.screamingfrog.co.uk/api"

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'seo_sentinel')} "
    f"user={os.getenv('POSTGRES_USER', 'seo_sentinel')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

HEADERS = {
    "Authorization": f"Bearer {SF_API_KEY}",
    "Accept": "application/json",
}

# ---- Alert classification rules ----
# Maps SF issue category → (priority, issue_type)
ISSUE_PRIORITY_MAP = {
    # P0: Crawlability breaking
    "blocked_by_robots_txt": ("P0", "robots_block"),
    "noindex": ("P0", "noindex_found"),
    "5xx_errors": ("P0", "server_error"),
    "4xx_errors": ("P0", "not_found_error"),

    # P1: Core Web Vitals
    "lcp_poor": ("P1", "cwv_lcp"),
    "cls_poor": ("P1", "cwv_cls"),
    "fid_poor": ("P1", "cwv_fid"),
    "inp_poor": ("P1", "cwv_inp"),

    # P2: Auto-fixable
    "missing_meta_description": ("P2", "missing_meta_desc"),
    "missing_title_tag": ("P2", "missing_title"),
    "duplicate_meta_description": ("P2", "duplicate_meta"),
    "missing_schema_markup": ("P2", "missing_schema"),
    "broken_internal_links": ("P2", "broken_internal_link"),
    "missing_alt_text": ("P2", "missing_alt"),
    "low_word_count": ("P2", "thin_content"),

    # P3: AI bot governance / informational
    "ai_bot_access": ("P3", "ai_bot_governance"),
    "crawl_depth_deep": ("P3", "crawl_depth"),
    "orphan_pages": ("P3", "orphan_pages"),
}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def get_latest_crawl_issues() -> list[dict]:
    """Fetch latest crawl issues from Screaming Frog Cloud API."""
    # SF Cloud API: get crawls list for website
    resp = requests.get(
        f"{SF_BASE_URL}/websites/{SF_WEBSITE_ID}/crawls",
        headers=HEADERS,
        timeout=30,
    )
    resp.raise_for_status()
    crawls = resp.json().get("data", [])
    if not crawls:
        print("[SF_MONITOR] No crawls found for website")
        return []

    # Get the most recent completed crawl
    latest = next((c for c in crawls if c.get("status") == "completed"), None)
    if not latest:
        print("[SF_MONITOR] No completed crawls available")
        return []

    crawl_id = latest["id"]
    print(f"[SF_MONITOR] Analyzing crawl ID: {crawl_id} (completed: {latest.get('completed_at')})")

    # Fetch issues for this crawl
    resp = requests.get(
        f"{SF_BASE_URL}/websites/{SF_WEBSITE_ID}/crawls/{crawl_id}/issues",
        headers=HEADERS,
        params={"per_page": 500},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("data", [])


def classify_issue(issue: dict) -> tuple[str, str, str]:
    """
    Returns (priority, issue_type, issue_detail) for a SF issue dict.
    """
    category = issue.get("category", "").lower().replace(" ", "_")
    url = issue.get("url", "")
    detail = issue.get("detail", "")

    for key, (priority, issue_type) in ISSUE_PRIORITY_MAP.items():
        if key in category:
            return priority, issue_type, f"{detail} | category={category}"

    # Default: P3 informational
    return "P3", "informational", f"category={category} | {detail}"


def save_alerts_to_db(alerts: list[dict]) -> int:
    """Write classified alerts to postgres. Returns count of new alerts."""
    if not alerts:
        return 0

    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            inserted = 0
            for alert in alerts:
                cur.execute(
                    """
                    INSERT INTO crawl_alerts
                      (url, priority, issue_type, issue_detail, status)
                    VALUES (%s, %s, %s, %s, 'open')
                    ON CONFLICT DO NOTHING
                    """,
                    (alert["url"], alert["priority"], alert["issue_type"], alert["issue_detail"]),
                )
                if cur.rowcount > 0:
                    inserted += 1
            conn.commit()
            return inserted
    finally:
        conn.close()


def get_open_alerts_by_priority() -> dict[str, list[dict]]:
    """Fetch unresolved alerts grouped by priority."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, url, priority, issue_type, issue_detail, crawl_date
                FROM crawl_alerts
                WHERE status = 'open'
                ORDER BY priority ASC, crawl_date DESC
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    result: dict[str, list[dict]] = {"P0": [], "P1": [], "P2": [], "P3": []}
    for row in rows:
        p = row[2]
        result.setdefault(p, []).append({
            "id": row[0], "url": row[1], "priority": row[2],
            "issue_type": row[3], "detail": row[4], "date": str(row[5]),
        })
    return result


def test_connection() -> bool:
    """Test SF Cloud API connectivity."""
    try:
        resp = requests.get(
            f"{SF_BASE_URL}/websites/{SF_WEBSITE_ID}",
            headers=HEADERS,
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            print(f"[SF_MONITOR] Connected to SF Cloud. Website: {data.get('data', {}).get('domain', 'unknown')}")
            return True
        else:
            print(f"[SF_MONITOR] SF Cloud returned HTTP {resp.status_code}: {resp.text[:200]}")
            return False
    except Exception as e:
        print(f"[SF_MONITOR] Connection failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Screaming Frog Cloud Monitor")
    parser.add_argument("--test", action="store_true", help="Test API connectivity only")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    print(f"[SF_MONITOR] Starting crawl analysis at {datetime.now(timezone.utc).isoformat()}")

    # Fetch and classify issues
    raw_issues = get_latest_crawl_issues()
    print(f"[SF_MONITOR] Fetched {len(raw_issues)} issues from SF Cloud")

    classified = []
    for issue in raw_issues:
        priority, issue_type, detail = classify_issue(issue)
        classified.append({
            "url": issue.get("url", ""),
            "priority": priority,
            "issue_type": issue_type,
            "issue_detail": detail,
        })

    # Count by priority
    from collections import Counter
    counts = Counter(a["priority"] for a in classified)
    print(f"[SF_MONITOR] Classified: P0={counts.get('P0',0)}, P1={counts.get('P1',0)}, P2={counts.get('P2',0)}, P3={counts.get('P3',0)}")

    # Save to DB
    new_count = save_alerts_to_db(classified)
    print(f"[SF_MONITOR] Saved {new_count} new alerts to database")

    # Output JSON for n8n webhook consumption
    open_alerts = get_open_alerts_by_priority()
    output = {
        "crawl_timestamp": datetime.now(timezone.utc).isoformat(),
        "new_alerts": new_count,
        "open_by_priority": {k: len(v) for k, v in open_alerts.items()},
        "p0_alerts": open_alerts.get("P0", [])[:10],  # Top 10 P0 for immediate action
        "p1_alerts": open_alerts.get("P1", [])[:20],
        "p2_alerts": open_alerts.get("P2", [])[:50],
    }
    print(json.dumps(output, indent=2, default=str))


if __name__ == "__main__":
    main()
