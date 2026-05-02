#!/usr/bin/env python3
"""
wordpress_publisher.py — SEO Content Factory
Phase 5: Publishing to WordPress via REST API

Publishes articles to WordPress with:
- Full content + meta (Yoast SEO fields)
- JSON-LD schema injection
- Featured image from GPT-image-1
- Updates PostgreSQL with post ID and URL

Usage:
    python wordpress_publisher.py --article-id 42
    python wordpress_publisher.py --article-id 42 --lang ru --status publish
"""

import argparse
import base64
import json
import os
import sys

import psycopg2
import requests


def get_article_from_db(article_id: int) -> dict:
    """Load article from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        SELECT id, keyword, title, slug, content, meta_description, schema_json, language, word_count
        FROM articles WHERE id = %s
    """, (article_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise ValueError(f"Article ID {article_id} not found")

    return {
        "id": row[0],
        "keyword": row[1],
        "title": row[2],
        "slug": row[3],
        "content": row[4],
        "meta_description": row[5],
        "schema_json": row[6],
        "language": row[7],
        "word_count": row[8]
    }


def get_wp_config(lang: str) -> dict:
    """Get WordPress configuration for the given language."""
    if lang == "ru":
        return {
            "url": os.environ.get("WORDPRESS_RU_URL", os.environ.get("WORDPRESS_URL", "")),
            "username": os.environ.get("WORDPRESS_RU_USERNAME", os.environ.get("WORDPRESS_USERNAME", "")),
            "password": os.environ.get("WORDPRESS_RU_APP_PASSWORD", os.environ.get("WORDPRESS_APP_PASSWORD", ""))
        }
    return {
        "url": os.environ.get("WORDPRESS_URL", ""),
        "username": os.environ.get("WORDPRESS_USERNAME", ""),
        "password": os.environ.get("WORDPRESS_APP_PASSWORD", "")
    }


def wp_auth_header(config: dict) -> dict:
    """Generate WordPress Basic Auth header."""
    credentials = f"{config['username']}:{config['password']}"
    token = base64.b64encode(credentials.encode()).decode()
    return {"Authorization": f"Basic {token}", "Content-Type": "application/json"}


def generate_featured_image(keyword: str, wp_config: dict, headers: dict) -> int | None:
    """Generate featured image using OpenAI GPT-image-1 and upload to WordPress."""
    openai_key = os.environ.get("OPENAI_API_KEY", "")
    if not openai_key:
        print("[wordpress_publisher][INFO] No OPENAI_API_KEY — skipping featured image", file=sys.stderr)
        return None

    try:
        # Generate image
        resp = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
            json={
                "model": "gpt-image-1.5",
                "prompt": f"Professional B2B marketing analytics illustration for article about: {keyword}. Clean, modern, corporate style. No text.",
                "n": 1,
                "size": "1792x1024",
                "quality": "standard"
            },
            timeout=60
        )
        resp.raise_for_status()
        image_data = resp.json()["data"][0]

        # Image can be URL or b64_json
        if "url" in image_data:
            img_resp = requests.get(image_data["url"], timeout=30)
            img_bytes = img_resp.content
        else:
            img_bytes = base64.b64decode(image_data["b64_json"])

        # Upload to WordPress media library
        upload_resp = requests.post(
            f"{wp_config['url']}/wp-json/wp/v2/media",
            headers={
                "Authorization": headers["Authorization"],
                "Content-Disposition": f'attachment; filename="{keyword[:30].replace(" ", "-")}.png"',
                "Content-Type": "image/png"
            },
            data=img_bytes,
            timeout=60
        )
        upload_resp.raise_for_status()
        media_id = upload_resp.json()["id"]
        print(f"[wordpress_publisher] Featured image uploaded: media ID {media_id}", file=sys.stderr)
        return media_id

    except Exception as e:
        print(f"[wordpress_publisher][WARN] Image generation failed: {e}", file=sys.stderr)
        return None


def publish_to_wordpress(article: dict, status: str = "publish") -> dict:
    """Publish article to WordPress via REST API."""
    lang = article.get("language", "ru")
    wp_config = get_wp_config(lang)
    headers = wp_auth_header(wp_config)

    # Prepare slug
    slug = article.get("slug") or article["keyword"].lower().replace(" ", "-").replace(".", "-")[:60]

    # Embed JSON-LD schema into content
    content = article.get("content", "")
    if article.get("schema_json"):
        content = f'{content}\n<script type="application/ld+json">{article["schema_json"]}</script>'

    # Generate featured image
    featured_image_id = generate_featured_image(article["keyword"], wp_config, headers)

    # Build post payload
    post_data = {
        "title": article["title"],
        "slug": slug,
        "content": content,
        "status": status,
        "comment_status": "closed",
        "ping_status": "closed",
        "meta": {
            "_yoast_wpseo_metadesc": article.get("meta_description", ""),
            "_yoast_wpseo_title": f"{article['title']} - %%sitename%%"
        }
    }

    if featured_image_id:
        post_data["featured_media"] = featured_image_id

    # Create post
    resp = requests.post(
        f"{wp_config['url']}/wp-json/wp/v2/posts",
        headers=headers,
        json=post_data,
        timeout=30
    )
    resp.raise_for_status()
    post = resp.json()

    result = {
        "wp_post_id": post["id"],
        "wp_post_url": post["link"],
        "slug": post["slug"],
        "status": post["status"]
    }

    print(f"[wordpress_publisher] Published: {result['wp_post_url']}", file=sys.stderr)
    return result


def update_db_after_publish(article_id: int, wp_result: dict) -> None:
    """Update PostgreSQL with WordPress post ID and URL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    from datetime import datetime
    cur.execute("""
        UPDATE articles
        SET wp_post_id = %s, wp_post_url = %s, status = 'published', published_at = %s
        WHERE id = %s
    """, (
        wp_result["wp_post_id"],
        wp_result["wp_post_url"],
        datetime.utcnow(),
        article_id
    ))
    conn.commit()
    cur.close()
    conn.close()


def main():
    parser = argparse.ArgumentParser(description="WordPress Publisher")
    parser.add_argument("--article-id", type=int, required=True)
    parser.add_argument("--lang", default="ru", choices=["ru", "en"])
    parser.add_argument("--status", default="publish", choices=["publish", "draft", "pending"])
    args = parser.parse_args()

    article = get_article_from_db(args.article_id)
    if args.lang:
        article["language"] = args.lang

    wp_result = publish_to_wordpress(article, args.status)
    update_db_after_publish(args.article_id, wp_result)

    print(json.dumps({
        "article_id": args.article_id,
        "wp_post_id": wp_result["wp_post_id"],
        "wp_post_url": wp_result["wp_post_url"],
        "status": "published"
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
