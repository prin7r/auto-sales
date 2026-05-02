"""
Medium Syndicator
Publishes English articles to Medium with canonical link back to WordPress EN.
Uses Medium Integration Token (personal) or Publication API.
"""

import os
import json
import logging
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [MEDIUM] %(message)s")
logger = logging.getLogger(__name__)

MEDIUM_INTEGRATION_TOKEN = os.environ["MEDIUM_INTEGRATION_TOKEN"]
MEDIUM_AUTHOR_ID = os.getenv("MEDIUM_AUTHOR_ID", "")
MEDIUM_PUBLICATION_ID = os.getenv("MEDIUM_PUBLICATION_ID", "")
MEDIUM_API_BASE = "https://api.medium.com/v1"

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


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {MEDIUM_INTEGRATION_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def get_medium_user_id() -> str:
    """Get authenticated user ID from Medium."""
    if MEDIUM_AUTHOR_ID:
        return MEDIUM_AUTHOR_ID

    with httpx.Client(timeout=15) as client:
        resp = client.get(f"{MEDIUM_API_BASE}/me", headers=_headers())

    resp.raise_for_status()
    user_id = resp.json()["data"]["id"]
    logger.info(f"Medium user ID: {user_id}")
    return user_id


def markdown_to_html(md_text: str) -> str:
    """Convert markdown to HTML for Medium (Medium accepts basic HTML)."""
    import re

    html = md_text
    html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
    html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
    html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
    html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
    html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
    html = re.sub(r'`(.+?)`', r'<code>\1</code>', html)
    html = re.sub(r'```[\w]*\n(.*?)```', r'<pre><code>\1</code></pre>', html, flags=re.DOTALL)

    # Paragraphs
    paragraphs = html.split("\n\n")
    processed = []
    for p in paragraphs:
        p = p.strip()
        if p and not any(p.startswith(tag) for tag in ("<h", "<pre", "<ul", "<ol")):
            p = f"<p>{p}</p>"
        processed.append(p)

    return "\n".join(processed)


def publish_to_medium(
    article: dict,
    canonical_url: Optional[str] = None,
    article_id: Optional[int] = None,
) -> dict:
    """
    Publish English article to Medium.
    Sets canonical URL to WordPress EN URL (SEO-safe syndication).
    """
    if not MEDIUM_INTEGRATION_TOKEN:
        logger.warning("Medium token not configured — skipping")
        return {"skipped": True}

    title = article.get("title_en", "")
    body_md = article.get("body_en", "")
    tags = article.get("tags_en", [])

    if not title or not body_md:
        logger.warning("No EN content available — skipping Medium syndication")
        return {"skipped": True, "reason": "no_en_content"}

    canonical = canonical_url or article.get("wordpress_en_url", "")
    content_html = markdown_to_html(body_md)

    logger.info(f"Medium: publishing '{title[:60]}'")

    try:
        author_id = get_medium_user_id()
    except Exception as e:
        logger.error(f"Medium auth failed: {e}")
        return {"success": False, "error": str(e)}

    post_data = {
        "title": title,
        "contentFormat": "html",
        "content": content_html,
        "tags": [t.lower().replace(" ", "-") for t in tags[:5]],  # Medium allows 5 tags
        "publishStatus": "public",
    }

    if canonical:
        post_data["canonicalUrl"] = canonical

    # Publish to publication if set, else to user profile
    if MEDIUM_PUBLICATION_ID:
        endpoint = f"{MEDIUM_API_BASE}/publications/{MEDIUM_PUBLICATION_ID}/posts"
    else:
        endpoint = f"{MEDIUM_API_BASE}/users/{author_id}/posts"

    with httpx.Client(timeout=30) as client:
        resp = client.post(endpoint, headers=_headers(), json=post_data)

    if resp.status_code not in (200, 201):
        logger.error(f"Medium publish failed: {resp.status_code} {resp.text[:300]}")
        return {"success": False, "error": resp.text[:300], "status_code": resp.status_code}

    post = resp.json().get("data", {})
    post_url = post.get("url", "")
    post_id = post.get("id", "")

    logger.info(f"Medium published: {post_url}")

    if article_id:
        try:
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """INSERT INTO distribution_log
                           (article_id, channel, action, success, external_url, external_id)
                           VALUES (%s, 'medium', 'publish', TRUE, %s, %s)""",
                        (article_id, post_url, post_id),
                    )
        except Exception as e:
            logger.warning(f"DB log failed (non-fatal): {e}")

    return {
        "success": True,
        "post_id": post_id,
        "url": post_url,
        "canonical_url": canonical,
    }


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Medium Syndicator — canonical EN article syndication")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--canonical-url", help="Override canonical URL")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    result = publish_to_medium(article, args.canonical_url, args.article_id)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
