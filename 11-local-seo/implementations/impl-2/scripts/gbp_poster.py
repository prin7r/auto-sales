"""
gbp_poster.py — Google Business Profile post publisher

Generates B2B-appropriate GBP posts using Claude and publishes via GBP API.
Posts are 300-400 words, professional tone, B2B analytics focus.

Usage:
  python gbp_poster.py           # publish one post (next topic from queue)
  python gbp_poster.py --test    # test GBP API connection
  python gbp_poster.py --dry-run # preview without publishing
"""

import os
import sys
import json
import argparse
import requests
import psycopg2
import anthropic
from datetime import datetime, timezone
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
GBP_LOCATION_ID = os.environ["GBP_LOCATION_ID"]
GBP_REFRESH_TOKEN = os.environ["GBP_REFRESH_TOKEN"]
GBP_CLIENT_ID = os.environ["GBP_CLIENT_ID"]
GBP_CLIENT_SECRET = os.environ["GBP_CLIENT_SECRET"]
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "Marketing Analytics Company")
BUSINESS_DESC = os.getenv("BUSINESS_DESCRIPTION", "B2B marketing analytics platform")
BUSINESS_SERVICES = os.getenv("BUSINESS_SERVICES", "marketing analytics, attribution, ROI tracking")
BUSINESS_ICP = os.getenv("BUSINESS_ICP", "Marketing directors and CMOs")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'local_seo')} "
    f"user={os.getenv('POSTGRES_USER', 'local_seo')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

GBP_POSTS_API_BASE = "https://mybusiness.googleapis.com/v4"  # localPosts still at v4
GBP_INFO_API_BASE = "https://mybusinessinformation.googleapis.com/v1"  # location info at v1
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def get_gbp_access_token() -> str:
    """Exchange refresh token for GBP access token."""
    resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "client_id": GBP_CLIENT_ID,
            "client_secret": GBP_CLIENT_SECRET,
            "refresh_token": GBP_REFRESH_TOKEN,
            "grant_type": "refresh_token",
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_next_topic() -> str:
    """Get the least-recently-used posting topic from DB."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, topic FROM post_topics
                WHERE language = 'en'
                ORDER BY last_used ASC NULLS FIRST, use_count ASC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if row:
                # Update last_used
                cur.execute(
                    "UPDATE post_topics SET last_used=NOW(), use_count=use_count+1 WHERE id=%s",
                    (row[0],),
                )
                conn.commit()
                return row[1]
    finally:
        conn.close()
    return "B2B marketing analytics insights and benchmarks"


def generate_gbp_post(topic: str) -> dict:
    """Generate GBP post content using Claude."""
    with open("/app/templates/gbp-post-prompt.txt") as f:
        system_prompt = f.read()

    user_message = f"""Topic: {topic}

Business: {BUSINESS_NAME}
Description: {BUSINESS_DESC}
Services: {BUSINESS_SERVICES}
Target audience: {BUSINESS_ICP}

Write a Google Business Profile post (300-400 words).
Return JSON: {{"summary": "...", "call_to_action_type": "LEARN_MORE", "call_to_action_url": "https://your-site.com"}}
The summary field should contain the full post text."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )

    text = message.content[0].text.strip()
    if "```" in text:
        text = text.split("```")[1].lstrip("json").strip().rsplit("```", 1)[0]
    return json.loads(text)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def publish_to_gbp(post_data: dict, access_token: str) -> dict:
    """Publish post to Google Business Profile."""
    resp = requests.post(
        f"{GBP_POSTS_API_BASE}/{GBP_LOCATION_ID}/localPosts",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json={
            "languageCode": "en-US",
            "summary": post_data.get("summary", ""),
            "callToAction": {
                "actionType": post_data.get("call_to_action_type", "LEARN_MORE"),
                "url": post_data.get("call_to_action_url", ""),
            },
            "topicType": "STANDARD",
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()


def save_post_to_db(content: str, topic: str, external_id: str):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO gbp_posts (platform, content, topic, post_type, external_id)
                VALUES ('google', %s, %s, 'update', %s)
                """,
                (content, topic, external_id),
            )
            conn.commit()
    finally:
        conn.close()


def test_connection() -> bool:
    """Test GBP API connectivity."""
    try:
        token = get_gbp_access_token()
        resp = requests.get(
            f"{GBP_INFO_API_BASE}/{GBP_LOCATION_ID}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            print(f"[GBP_POSTER] Connected. Location: {data.get('locationName', 'unknown')}")
            return True
        print(f"[GBP_POSTER] GBP API returned HTTP {resp.status_code}")
        return False
    except Exception as e:
        print(f"[GBP_POSTER] Connection failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="GBP Post Publisher")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    topic = get_next_topic()
    print(f"[GBP_POSTER] Generating post for topic: {topic!r}")

    post_data = generate_gbp_post(topic)
    summary = post_data.get("summary", "")
    print(f"[GBP_POSTER] Generated: {summary[:100]}...")

    if args.dry_run:
        print("[GBP_POSTER] [DRY RUN] Post not published")
        print(json.dumps(post_data, indent=2, ensure_ascii=False))
        return

    token = get_gbp_access_token()
    result = publish_to_gbp(post_data, token)
    external_id = result.get("name", "")

    save_post_to_db(summary, topic, external_id)
    print(f"[GBP_POSTER] Published successfully. ID: {external_id}")


if __name__ == "__main__":
    main()
