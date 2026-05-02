#!/usr/bin/env python3
"""
medium_syndicator.py — Content Repurposing Engine
Phase 3: Publish canonical article to Medium

Publishes article to Medium with canonical URL pointing
back to the original. This gives SEO syndication benefits.

Usage:
    python medium_syndicator.py --article-id 42
"""

import argparse
import json
import os
import sys

import psycopg2
import requests


def get_medium_article(article_id: int) -> dict:
    """Load Medium article content from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()

    # Try medium_article format first, fall back to newsletter_digest
    cur.execute("""
        SELECT ra.id, ra.content, sa.title, sa.url, sa.language
        FROM repurposed_assets ra
        JOIN source_articles sa ON ra.source_article_id = sa.id
        WHERE ra.source_article_id = %s
          AND ra.format IN ('medium_article', 'newsletter_digest')
          AND ra.status = 'generated'
        ORDER BY CASE ra.format WHEN 'medium_article' THEN 1 ELSE 2 END
        LIMIT 1
    """, (article_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise ValueError(f"No publishable content for article ID {article_id}")

    return {
        "asset_id": row[0],
        "content": row[1],
        "title": row[2],
        "canonical_url": row[3],
        "language": row[4]
    }


def publish_to_medium(article: dict) -> dict:
    """Publish article to Medium with canonical link."""
    token = os.environ["MEDIUM_INTEGRATION_TOKEN"]
    author_id = os.environ["MEDIUM_AUTHOR_ID"]

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # Medium accepts HTML or Markdown content
    # Add canonical disclaimer at the end
    content = article["content"]
    canonical_note = f"\n\n---\n*Оригинал статьи: [{article['canonical_url']}]({article['canonical_url']})*"
    if article["language"] == "en":
        canonical_note = f"\n\n---\n*Originally published at [{article['canonical_url']}]({article['canonical_url']})*"

    content_with_canonical = content + canonical_note

    payload = {
        "title": article["title"],
        "contentFormat": "markdown",
        "content": content_with_canonical,
        "canonicalUrl": article["canonical_url"],
        "publishStatus": "draft",  # Always draft first — human reviews before publishing
        "notifyFollowers": False
    }

    resp = requests.post(
        f"https://api.medium.com/v1/users/{author_id}/posts",
        headers=headers,
        json=payload,
        timeout=30
    )

    if resp.status_code in (200, 201):
        post = resp.json().get("data", {})
        return {
            "success": True,
            "medium_post_id": post.get("id", ""),
            "medium_url": post.get("url", ""),
            "status": post.get("publishStatus", "draft"),
            "note": "Created as draft — publish manually on Medium.com after review"
        }
    else:
        print(f"[medium][WARN] API error: {resp.status_code} {resp.text[:300]}", file=sys.stderr)
        return {"success": False, "error": resp.text[:300]}


def update_asset_status(asset_id: int, medium_post_id: str) -> None:
    """Update PostgreSQL after creating Medium draft."""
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
        SET status = 'scheduled', medium_post_id = %s
        WHERE id = %s
    """, (medium_post_id, asset_id))
    conn.commit()
    cur.close()
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="Medium Canonical Syndicator")
    parser.add_argument("--article-id", type=int, required=True)
    args = parser.parse_args()

    article = get_medium_article(args.article_id)
    print(f"[medium] Syndicating: {article['title']}", file=sys.stderr)

    result = publish_to_medium(article)

    if result.get("success"):
        update_asset_status(article["asset_id"], result["medium_post_id"])
        print(f"[medium] Draft created: {result['medium_url']}", file=sys.stderr)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
