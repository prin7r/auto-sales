#!/usr/bin/env python3
"""
buffer_scheduler.py — Content Repurposing Engine
Phase 3: Schedule posts to Buffer (LinkedIn + Twitter)

Fetches generated content from PostgreSQL and schedules
via Buffer API with optimal timing.

Usage:
    python buffer_scheduler.py --article-id 42
    python buffer_scheduler.py --asset-id 17 --platform linkedin
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

import psycopg2
import requests


BUFFER_API_BASE = "https://api.bufferapp.com/1"


def get_buffer_headers() -> dict:
    return {"Authorization": f"Bearer {os.environ['BUFFER_ACCESS_TOKEN']}"}


def get_next_optimal_slot(platform: str) -> str:
    """Get the next optimal posting time for the platform.

    B2B optimal times:
    - LinkedIn: Tuesday/Thursday 8-10am or 12pm (Moscow time)
    - Twitter: Tuesday/Thursday 9am or 6pm (Moscow time)
    """
    now = datetime.utcnow()
    # Add 3h for Moscow time
    moscow_now = now + timedelta(hours=3)

    weekday = moscow_now.weekday()  # 0=Monday

    # Find next Tue (1) or Thu (3)
    days_to_tue = (1 - weekday) % 7 or 7
    days_to_thu = (3 - weekday) % 7 or 7
    days_ahead = min(days_to_tue, days_to_thu)

    if days_ahead == 0:
        days_ahead = 7

    next_slot = moscow_now + timedelta(days=days_ahead)

    if platform == "linkedin":
        next_slot = next_slot.replace(hour=9, minute=0, second=0, microsecond=0)
    else:  # twitter
        next_slot = next_slot.replace(hour=9, minute=30, second=0, microsecond=0)

    # Convert back to UTC
    next_slot_utc = next_slot - timedelta(hours=3)
    return next_slot_utc.strftime("%Y-%m-%dT%H:%M:%SZ")


def get_asset_from_db(asset_id: int = None, article_id: int = None, format_name: str = None) -> list[dict]:
    """Load generated assets from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()

    if asset_id:
        cur.execute("SELECT id, format, content, platform, source_article_id FROM repurposed_assets WHERE id = %s", (asset_id,))
    elif article_id and format_name:
        cur.execute("SELECT id, format, content, platform, source_article_id FROM repurposed_assets WHERE source_article_id = %s AND format = %s AND status = 'generated'", (article_id, format_name))
    elif article_id:
        cur.execute("SELECT id, format, content, platform, source_article_id FROM repurposed_assets WHERE source_article_id = %s AND status = 'generated' AND format IN ('linkedin_post', 'twitter_thread')", (article_id,))
    else:
        raise ValueError("Provide asset_id or article_id")

    rows = cur.fetchall()
    cur.close()
    conn.close()

    return [{"id": r[0], "format": r[1], "content": r[2], "platform": r[3], "article_id": r[4]} for r in rows]


def schedule_linkedin_post(content: str) -> dict:
    """Schedule LinkedIn post via Buffer API."""
    profile_id = os.environ.get("BUFFER_LINKEDIN_PROFILE_ID", "")
    if not profile_id:
        print("[buffer_scheduler][ERROR] BUFFER_LINKEDIN_PROFILE_ID not set", file=sys.stderr)
        return {"error": "No LinkedIn profile configured"}

    scheduled_at = get_next_optimal_slot("linkedin")

    resp = requests.post(
        f"{BUFFER_API_BASE}/updates/create.json",
        headers=get_buffer_headers(),
        data={
            "profile_ids[]": profile_id,
            "text": content[:1300],
            "scheduled_at": scheduled_at
        },
        timeout=15
    )

    if resp.status_code in (200, 201):
        result = resp.json()
        return {
            "success": True,
            "buffer_update_id": result.get("updates", [{}])[0].get("id", ""),
            "scheduled_at": scheduled_at,
            "platform": "linkedin"
        }
    else:
        print(f"[buffer_scheduler][WARN] Buffer LinkedIn error: {resp.status_code} {resp.text[:200]}", file=sys.stderr)
        return {"success": False, "error": resp.text[:200]}


def schedule_twitter_thread(content: str) -> dict:
    """Schedule Twitter/X thread via Buffer API.

    Buffer handles threads when content is split by double newlines with 1/ 2/ ... markers.
    """
    profile_id = os.environ.get("BUFFER_TWITTER_PROFILE_ID", "")
    if not profile_id:
        print("[buffer_scheduler][ERROR] BUFFER_TWITTER_PROFILE_ID not set", file=sys.stderr)
        return {"error": "No Twitter profile configured"}

    # Parse thread tweets
    tweets = []
    for line in content.strip().split("\n"):
        line = line.strip()
        if line and (line[:2].rstrip("/").isdigit() or tweets):
            tweets.append(line)
    tweets = tweets[:10]

    scheduled_at = get_next_optimal_slot("twitter")

    # Buffer supports thread scheduling with multiple text fields
    data = {"profile_ids[]": profile_id, "scheduled_at": scheduled_at}
    for i, tweet in enumerate(tweets):
        data[f"text[{i}]"] = tweet[:280]

    resp = requests.post(
        f"{BUFFER_API_BASE}/updates/create.json",
        headers=get_buffer_headers(),
        data=data,
        timeout=15
    )

    if resp.status_code in (200, 201):
        result = resp.json()
        return {
            "success": True,
            "buffer_update_id": result.get("updates", [{}])[0].get("id", ""),
            "scheduled_at": scheduled_at,
            "platform": "twitter",
            "tweets_count": len(tweets)
        }
    else:
        print(f"[buffer_scheduler][WARN] Buffer Twitter error: {resp.status_code}", file=sys.stderr)
        return {"success": False, "error": resp.text[:200]}


def update_asset_status(asset_id: int, buffer_update_id: str, scheduled_at: str) -> None:
    """Update asset status in PostgreSQL after scheduling."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        UPDATE repurposed_assets
        SET status = 'scheduled', buffer_update_id = %s, scheduled_for = %s
        WHERE id = %s
    """, (buffer_update_id, scheduled_at, asset_id))
    conn.commit()
    cur.close()
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="Buffer Social Media Scheduler")
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--asset-id", type=int)
    parser.add_argument("--platform", choices=["linkedin", "twitter", "both"], default="both")
    args = parser.parse_args()

    results = []

    if args.asset_id:
        assets = get_asset_from_db(asset_id=args.asset_id)
    else:
        assets = get_asset_from_db(article_id=args.article_id)

    for asset in assets:
        fmt = asset["format"]

        if fmt == "linkedin_post" and args.platform in ("linkedin", "both"):
            result = schedule_linkedin_post(asset["content"])
            result["asset_id"] = asset["id"]
            if result.get("success"):
                update_asset_status(asset["id"], result["buffer_update_id"], result["scheduled_at"])
            results.append(result)

        elif fmt == "twitter_thread" and args.platform in ("twitter", "both"):
            result = schedule_twitter_thread(asset["content"])
            result["asset_id"] = asset["id"]
            if result.get("success"):
                update_asset_status(asset["id"], result["buffer_update_id"], result["scheduled_at"])
            results.append(result)

    print(json.dumps({
        "scheduled": len([r for r in results if r.get("success")]),
        "failed": len([r for r in results if not r.get("success")]),
        "results": results
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
