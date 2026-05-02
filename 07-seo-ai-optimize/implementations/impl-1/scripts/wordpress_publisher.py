#!/usr/bin/env python3
"""
WordPress Publisher — Dual-Market SEO Stack
Publishes approved articles to WordPress EN and RU instances via REST API.
Handles Yoast SEO meta, schema injection, and slug management.
"""

import base64
import json
import logging
import os
import re
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [WP_PUBLISHER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

# WordPress EN config
WP_EN_URL = os.getenv("WP_EN_URL", "").rstrip("/")
WP_EN_USER = os.getenv("WP_EN_USERNAME", "")
WP_EN_PASS = os.getenv("WP_EN_APP_PASSWORD", "")
WP_EN_AUTHOR = int(os.getenv("WP_EN_AUTHOR_ID", "1"))
WP_EN_CATEGORY = int(os.getenv("WP_EN_CATEGORY_ID", "1"))

# WordPress RU config
WP_RU_URL = os.getenv("WP_RU_URL", "").rstrip("/")
WP_RU_USER = os.getenv("WP_RU_USERNAME", "")
WP_RU_PASS = os.getenv("WP_RU_APP_PASSWORD", "")
WP_RU_AUTHOR = int(os.getenv("WP_RU_AUTHOR_ID", "1"))
WP_RU_CATEGORY = int(os.getenv("WP_RU_CATEGORY_ID", "1"))


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "seo_tracker"),
        user=os.getenv("POSTGRES_USER", "seo_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def _wp_auth_header(username: str, app_password: str) -> str:
    creds = base64.b64encode(f"{username}:{app_password}".encode()).decode()
    return f"Basic {creds}"


def _inject_schema_into_body(body_html: str, schema_json: str) -> str:
    """Append schema JSON-LD script tag to article body."""
    script_tag = f'\n<script type="application/ld+json">\n{schema_json}\n</script>'
    return body_html + script_tag


def publish_to_wordpress(
    site_url: str,
    username: str,
    app_password: str,
    author_id: int,
    category_id: int,
    article: dict,
) -> Optional[dict]:
    """
    Create a WordPress post via REST API.
    Returns post data dict with id, link.
    Docs: https://developer.wordpress.org/rest-api/reference/posts/
    """
    headers = {
        "Authorization": _wp_auth_header(username, app_password),
        "Content-Type": "application/json",
    }

    body_with_schema = _inject_schema_into_body(
        article.get("body_html", ""),
        article.get("schema_json_ld", "{}"),
    )

    post_data = {
        "title": article.get("title", ""),
        "content": body_with_schema,
        "slug": article.get("slug", ""),
        "status": "publish",
        "author": author_id,
        "categories": [category_id],
        "meta": {
            # Yoast SEO fields (requires Yoast SEO plugin)
            "_yoast_wpseo_title": article.get("title", ""),
            "_yoast_wpseo_metadesc": article.get("meta_description", ""),
            "_yoast_wpseo_focuskw": article.get("focus_keyword", ""),
        },
    }

    try:
        resp = requests.post(
            f"{site_url}/wp-json/wp/v2/posts",
            json=post_data,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        post = resp.json()
        log.info(f"Published to {site_url}: post_id={post['id']}, url={post.get('link', '')}")
        return {"id": post["id"], "link": post.get("link", ""), "slug": post.get("slug", "")}
    except requests.RequestException as e:
        log.error(f"WordPress publish error ({site_url}): {e}")
        if hasattr(e, "response") and e.response is not None:
            log.error(f"  Response: {e.response.text[:500]}")
        return None


def publish_approved_articles() -> dict:
    """Find approved articles and publish them to the appropriate WordPress site."""
    stats = {"attempted": 0, "published_en": 0, "published_ru": 0, "failed": 0}

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT id, language, title, slug, meta_description,
                           body_html, schema_json_ld, focus_keyword, word_count
                    FROM articles
                    WHERE status = 'approved'
                      AND wp_post_id IS NULL
                    ORDER BY id ASC
                    LIMIT 20
                    """
                )
                articles = cur.fetchall()
                log.info(f"Found {len(articles)} approved articles to publish")

                for art in articles:
                    stats["attempted"] += 1
                    language = art["language"]

                    if language == "en":
                        result = publish_to_wordpress(
                            site_url=WP_EN_URL,
                            username=WP_EN_USER,
                            app_password=WP_EN_PASS,
                            author_id=WP_EN_AUTHOR,
                            category_id=WP_EN_CATEGORY,
                            article=dict(art),
                        )
                    elif language == "ru":
                        result = publish_to_wordpress(
                            site_url=WP_RU_URL,
                            username=WP_RU_USER,
                            app_password=WP_RU_PASS,
                            author_id=WP_RU_AUTHOR,
                            category_id=WP_RU_CATEGORY,
                            article=dict(art),
                        )
                    else:
                        log.warning(f"Unknown language '{language}' for article {art['id']}")
                        stats["failed"] += 1
                        continue

                    if result:
                        cur.execute(
                            """
                            UPDATE articles
                            SET wp_post_id = %s,
                                wp_post_url = %s,
                                status = 'published',
                                published_at = NOW(),
                                updated_at = NOW()
                            WHERE id = %s
                            """,
                            (result["id"], result["link"], art["id"]),
                        )
                        if language == "en":
                            stats["published_en"] += 1
                        else:
                            stats["published_ru"] += 1
                    else:
                        stats["failed"] += 1

    finally:
        conn.close()

    log.info(f"Publishing complete: {stats}")
    return stats


def handle_telegram_review_decision(article_id: int, decision: str, note: str = "") -> None:
    """
    Called from n8n webhook when human approves/rejects article via Telegram.
    Updates article status in DB.
    """
    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                new_status = "approved" if decision == "approve" else "rejected"
                cur.execute(
                    """
                    UPDATE articles
                    SET status = %s,
                        reviewer_note = %s,
                        review_decision_at = NOW(),
                        updated_at = NOW()
                    WHERE id = %s
                    """,
                    (new_status, note, article_id),
                )
                cur.execute(
                    """
                    UPDATE review_queue
                    SET decision = %s,
                        decided_at = NOW(),
                        reviewer_note = %s
                    WHERE article_id = %s
                    """,
                    (decision, note, article_id),
                )
                log.info(f"Article {article_id} marked as {new_status}")
    finally:
        conn.close()


if __name__ == "__main__":
    stats = publish_approved_articles()
    print(json.dumps(stats, indent=2))
