"""
yandex_poster.py — Yandex Business API post publisher (Russian)

Generates Russian-language B2B posts using Claude with a Russian system prompt
and publishes via Yandex Business API.

Usage:
  python yandex_poster.py           # publish one Russian post
  python yandex_poster.py --test    # test Yandex Business API connection
  python yandex_poster.py --dry-run # preview without publishing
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
YANDEX_OAUTH_TOKEN = os.environ["YANDEX_OAUTH_TOKEN"]
YANDEX_COMPANY_ID = os.environ["YANDEX_COMPANY_ID"]
BUSINESS_NAME_RU = os.getenv("BUSINESS_NAME_RU", "Маркетинговая Аналитика")
BUSINESS_DESC_RU = os.getenv("BUSINESS_DESCRIPTION_RU", "B2B платформа маркетинговой аналитики")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'local_seo')} "
    f"user={os.getenv('POSTGRES_USER', 'local_seo')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

YANDEX_API_BASE = "https://api.business.yandex.ru/v1"
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

YANDEX_HEADERS = {
    "Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}",
    "Content-Type": "application/json",
}


def get_next_topic_ru() -> str:
    """Get least-recently-used Russian posting topic."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, topic FROM post_topics
                WHERE language = 'ru'
                ORDER BY last_used ASC NULLS FIRST, use_count ASC
                LIMIT 1
                """
            )
            row = cur.fetchone()
            if row:
                cur.execute(
                    "UPDATE post_topics SET last_used=NOW(), use_count=use_count+1 WHERE id=%s",
                    (row[0],),
                )
                conn.commit()
                return row[1]
    finally:
        conn.close()
    return "Маркетинговая аналитика: метрики и бенчмарки для B2B"


def generate_yandex_post_ru(topic: str) -> str:
    """Generate Russian Yandex Business post using Claude with Russian system prompt."""
    with open("/app/templates/yandex-post-prompt-ru.txt") as f:
        system_prompt = f.read()

    user_message = f"""Тема поста: {topic}

Компания: {BUSINESS_NAME_RU}
Описание: {BUSINESS_DESC_RU}

Напишите пост для Яндекс Бизнеса (200-300 слов).
Верните только текст поста, без пояснений."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )
    return message.content[0].text.strip()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def publish_to_yandex_business(post_text: str) -> dict:
    """
    Publish post to Yandex Business via REST API.
    Note: Yandex Business API post endpoint may vary — check current documentation.
    """
    # Yandex Business API: POST /v1/companies/{company_id}/posts
    resp = requests.post(
        f"{YANDEX_API_BASE}/companies/{YANDEX_COMPANY_ID}/posts",
        headers=YANDEX_HEADERS,
        json={
            "text": post_text,
            "type": "UPDATE",
        },
        timeout=20,
    )

    if resp.status_code == 404:
        # Alternative endpoint format
        resp = requests.post(
            f"https://api.business.yandex.ru/v2/businesses/{YANDEX_COMPANY_ID}/posts",
            headers=YANDEX_HEADERS,
            json={"content": post_text},
            timeout=20,
        )

    if resp.status_code not in (200, 201):
        print(f"[YANDEX_POSTER] API returned HTTP {resp.status_code}: {resp.text[:200]}")
        return {}

    return resp.json()


def save_post_to_db(content: str, topic: str, external_id: str = ""):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO gbp_posts (platform, content, topic, post_type, external_id)
                VALUES ('yandex', %s, %s, 'update', %s)
                """,
                (content, topic, external_id or "unknown"),
            )
            conn.commit()
    finally:
        conn.close()


def test_connection() -> bool:
    """Test Yandex Business API connectivity."""
    try:
        resp = requests.get(
            f"{YANDEX_API_BASE}/companies/{YANDEX_COMPANY_ID}",
            headers=YANDEX_HEADERS,
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            print(f"[YANDEX_POSTER] Connected. Company: {data.get('name', 'unknown')}")
            return True
        print(f"[YANDEX_POSTER] API returned HTTP {resp.status_code}: {resp.text[:100]}")
        return False
    except Exception as e:
        print(f"[YANDEX_POSTER] Connection failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Yandex Business Post Publisher")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    topic = get_next_topic_ru()
    print(f"[YANDEX_POSTER] Generating Russian post for: {topic!r}")

    post_text = generate_yandex_post_ru(topic)
    print(f"[YANDEX_POSTER] Generated ({len(post_text.split())} words): {post_text[:100]}...")

    if args.dry_run:
        print("[YANDEX_POSTER] [DRY RUN] Not published")
        print(post_text)
        return

    result = publish_to_yandex_business(post_text)
    external_id = result.get("id", "")

    save_post_to_db(post_text, topic, str(external_id))
    print(f"[YANDEX_POSTER] Published. ID: {external_id}")


if __name__ == "__main__":
    main()
