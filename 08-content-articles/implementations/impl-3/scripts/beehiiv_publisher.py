#!/usr/bin/env python3
"""
beehiiv_publisher.py — Content Repurposing Engine
Phase 3: Publish Newsletter Digest to Beehiiv

Fetches newsletter digest from PostgreSQL and creates
a Beehiiv post (draft or published).

Usage:
    python beehiiv_publisher.py --article-id 42 --status draft
    python beehiiv_publisher.py --article-id 42 --status published
"""

import argparse
import json
import os
import sys

import psycopg2
import requests


BEEHIIV_API_BASE = "https://api.beehiiv.com/v2"


def get_headers() -> dict:
    return {
        "Authorization": f"Bearer {os.environ['BEEHIIV_API_KEY']}",
        "Content-Type": "application/json"
    }


def get_newsletter_digest(article_id: int) -> dict:
    """Load newsletter digest from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        SELECT ra.id, ra.content, sa.title, sa.url
        FROM repurposed_assets ra
        JOIN source_articles sa ON ra.source_article_id = sa.id
        WHERE ra.source_article_id = %s AND ra.format = 'newsletter_digest' AND ra.status = 'generated'
        ORDER BY ra.created_at DESC LIMIT 1
    """, (article_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise ValueError(f"No newsletter digest found for article ID {article_id}")

    return {"asset_id": row[0], "content": row[1], "title": row[2], "source_url": row[3]}


def create_beehiiv_post(digest: dict, status: str = "draft") -> dict:
    """Create a post in Beehiiv."""
    publication_id = os.environ["BEEHIIV_PUBLICATION_ID"]

    # Convert plain text/markdown to basic HTML
    content_html = f"""<p>{digest['content'].replace(chr(10), '</p><p>')}</p>"""
    content_html += f"""<p>---</p><p><a href="{digest['source_url']}">Читать полностью →</a></p>"""

    payload = {
        "publication_id": publication_id,
        "subject": f"[Digest] {digest['title']}",
        "subtitle": "Marketing Analytics Insights",
        "content": {
            "type": "html",
            "body": content_html
        },
        "status": status  # "draft" or "confirmed" for Beehiiv
    }

    resp = requests.post(
        f"{BEEHIIV_API_BASE}/publications/{publication_id}/posts",
        headers=get_headers(),
        json=payload,
        timeout=30
    )

    if resp.status_code in (200, 201):
        post = resp.json().get("data", {})
        return {
            "success": True,
            "beehiiv_post_id": post.get("id", ""),
            "web_url": post.get("web_url", ""),
            "status": post.get("status", "draft")
        }
    else:
        print(f"[beehiiv][WARN] API error: {resp.status_code} {resp.text[:300]}", file=sys.stderr)
        return {"success": False, "error": resp.text[:300], "status_code": resp.status_code}


def update_asset_status(asset_id: int, beehiiv_post_id: str) -> None:
    """Update PostgreSQL after publishing to Beehiiv."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    from datetime import datetime
    cur.execute("""
        UPDATE repurposed_assets
        SET status = 'published', beehiiv_post_id = %s, published_at = %s
        WHERE id = %s
    """, (beehiiv_post_id, datetime.utcnow(), asset_id))
    conn.commit()
    cur.close()
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="Beehiiv Newsletter Publisher")
    parser.add_argument("--article-id", type=int, required=True)
    parser.add_argument("--status", default="draft", choices=["draft", "published"])
    args = parser.parse_args()

    digest = get_newsletter_digest(args.article_id)
    print(f"[beehiiv] Creating post: {digest['title']}", file=sys.stderr)

    result = create_beehiiv_post(digest, args.status)

    if result.get("success"):
        update_asset_status(digest["asset_id"], result["beehiiv_post_id"])
        print(f"[beehiiv] Post created: {result['beehiiv_post_id']}", file=sys.stderr)
    else:
        print(f"[beehiiv][ERROR] Failed to create post", file=sys.stderr)

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
