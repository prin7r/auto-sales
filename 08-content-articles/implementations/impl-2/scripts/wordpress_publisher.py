"""
WordPress Publisher
Publishes articles to dual WordPress installations (RU + EN).
WordPress REST API v2 with application password auth.
Dzen sync is automatic via WordPress RU RSS feed — no extra API needed.
"""

import os
import json
import logging
import base64
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [WORDPRESS] %(message)s")
logger = logging.getLogger(__name__)

WP_RU_URL = os.environ["WORDPRESS_RU_URL"].rstrip("/")
WP_RU_USERNAME = os.environ["WORDPRESS_RU_USERNAME"]
WP_RU_APP_PASSWORD = os.environ["WORDPRESS_RU_APP_PASSWORD"]

WP_EN_URL = os.environ["WORDPRESS_EN_URL"].rstrip("/")
WP_EN_USERNAME = os.environ["WORDPRESS_EN_USERNAME"]
WP_EN_APP_PASSWORD = os.environ["WORDPRESS_EN_APP_PASSWORD"]

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "russian_stack")
POSTGRES_USER = os.getenv("POSTGRES_USER", "russia")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _auth_header(username: str, app_password: str) -> dict:
    token = base64.b64encode(f"{username}:{app_password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def _markdown_to_html(md_text: str) -> str:
    """Basic markdown → WordPress-compatible HTML conversion."""
    import re

    html = md_text
    # Headers
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    # Bold/italic
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    # Code blocks
    html = re.sub(r'```[\w]*\n(.*?)```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
    # Paragraphs (double newline → p tags)
    paragraphs = html.split("\n\n")
    processed = []
    for p in paragraphs:
        p = p.strip()
        if p and not p.startswith("<h") and not p.startswith("<pre"):
            p = f"<p>{p}</p>"
        processed.append(p)
    html = "\n\n".join(processed)
    return html


def publish_to_wordpress(
    site: str,
    title: str,
    body_md: str,
    slug: Optional[str] = None,
    tags: Optional[list] = None,
    category: Optional[str] = None,
    meta_description: Optional[str] = None,
    status: str = "publish",
) -> dict:
    """
    Publish article to WordPress via REST API.
    site: 'ru' or 'en'
    """
    if site == "ru":
        base_url = WP_RU_URL
        auth = _auth_header(WP_RU_USERNAME, WP_RU_APP_PASSWORD)
    else:
        base_url = WP_EN_URL
        auth = _auth_header(WP_EN_USERNAME, WP_EN_APP_PASSWORD)

    logger.info(f"WordPress {site.upper()}: publishing '{title[:60]}'")

    content_html = _markdown_to_html(body_md)

    # Build post payload
    post_data = {
        "title": title,
        "content": content_html,
        "status": status,
    }
    if slug:
        post_data["slug"] = slug
    if meta_description:
        post_data["excerpt"] = meta_description

    # Handle tags (create if not exist, returns tag IDs)
    if tags:
        tag_ids = _get_or_create_tags(base_url, auth, tags)
        post_data["tags"] = tag_ids

    # Handle category
    if category:
        cat_id = _get_or_create_category(base_url, auth, category)
        if cat_id:
            post_data["categories"] = [cat_id]

    headers = {**auth, "Content-Type": "application/json"}

    with httpx.Client(timeout=30) as client:
        resp = client.post(f"{base_url}/wp-json/wp/v2/posts", headers=headers, json=post_data)

    if resp.status_code not in (200, 201):
        logger.error(f"WordPress {site.upper()} publish failed: {resp.status_code} {resp.text[:300]}")
        return {"success": False, "error": resp.text[:300]}

    post = resp.json()
    post_url = post.get("link", "")
    post_id = post.get("id")

    logger.info(f"WordPress {site.upper()} published: {post_url} (ID: {post_id})")

    return {
        "success": True,
        "post_id": post_id,
        "url": post_url,
        "site": site,
        "status": post.get("status"),
    }


def _get_or_create_tags(base_url: str, auth: dict, tag_names: list) -> list:
    """Get or create WordPress tags by name, returns list of IDs."""
    headers = {**auth, "Content-Type": "application/json"}
    tag_ids = []

    for name in tag_names[:10]:  # WordPress tag limit
        with httpx.Client(timeout=15) as client:
            resp = client.get(
                f"{base_url}/wp-json/wp/v2/tags",
                headers=auth,
                params={"search": name, "per_page": 1},
            )

        existing = resp.json() if resp.status_code == 200 else []
        if existing:
            tag_ids.append(existing[0]["id"])
        else:
            # Create new tag
            with httpx.Client(timeout=15) as client:
                create_resp = client.post(
                    f"{base_url}/wp-json/wp/v2/tags",
                    headers=headers,
                    json={"name": name},
                )
            if create_resp.status_code in (200, 201):
                tag_ids.append(create_resp.json()["id"])

    return tag_ids


def _get_or_create_category(base_url: str, auth: dict, category_name: str) -> Optional[int]:
    """Get or create WordPress category, returns ID."""
    headers = {**auth, "Content-Type": "application/json"}

    with httpx.Client(timeout=15) as client:
        resp = client.get(
            f"{base_url}/wp-json/wp/v2/categories",
            headers=auth,
            params={"search": category_name, "per_page": 1},
        )

    existing = resp.json() if resp.status_code == 200 else []
    if existing:
        return existing[0]["id"]

    with httpx.Client(timeout=15) as client:
        create_resp = client.post(
            f"{base_url}/wp-json/wp/v2/categories",
            headers=headers,
            json={"name": category_name},
        )

    if create_resp.status_code in (200, 201):
        return create_resp.json()["id"]
    return None


def publish_article(article: dict, article_id: Optional[int] = None) -> dict:
    """
    Publish both RU and EN versions of an article.
    Returns dict with both publication results.
    """
    results = {}

    # Publish RU version
    if article.get("body_ru") and article.get("title_ru"):
        ru_result = publish_to_wordpress(
            site="ru",
            title=article["title_ru"],
            body_md=article["body_ru"],
            slug=article.get("slug_ru"),
            tags=article.get("tags_ru", []) or article.get("suggested_tags", []),
            meta_description=article.get("meta_description_ru"),
        )
        results["wordpress_ru"] = ru_result

        if ru_result.get("success") and article_id:
            _log_distribution(article_id, "wordpress_ru", ru_result.get("url"), str(ru_result.get("post_id")))

    # Publish EN version (only if English content exists)
    if article.get("body_en") and article.get("title_en"):
        en_result = publish_to_wordpress(
            site="en",
            title=article["title_en"],
            body_md=article["body_en"],
            slug=article.get("slug_en"),
            tags=article.get("tags_en", []),
            meta_description=article.get("meta_description_en"),
        )
        results["wordpress_en"] = en_result

        if en_result.get("success") and article_id:
            _log_distribution(article_id, "wordpress_en", en_result.get("url"), str(en_result.get("post_id")))

    return results


def _log_distribution(article_id: int, channel: str, url: str, ext_id: str) -> None:
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO distribution_log
                       (article_id, channel, action, success, external_url, external_id)
                       VALUES (%s, %s, 'publish', TRUE, %s, %s)""",
                    (article_id, channel, url, ext_id),
                )
    except Exception as e:
        logger.warning(f"DB log failed (non-fatal): {e}")


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="WordPress Publisher — RU + EN dual publishing")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--site", choices=["ru", "en", "both"], default="both")
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    if args.dry_run:
        logger.info("Dry run — skipping actual WordPress API calls")
        print(json.dumps({"dry_run": True, "title_ru": article.get("title_ru"),
                          "title_en": article.get("title_en")}, indent=2))
        sys.exit(0)

    results = publish_article(article, args.article_id)
    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
