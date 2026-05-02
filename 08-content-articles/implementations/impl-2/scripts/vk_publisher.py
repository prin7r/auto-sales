"""
VK Publisher
Automated posting to VKontakte company page via VK API v5.199.
Formats article excerpts for B2B Russian audience.
"""

import os
import json
import logging
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [VK_PUBLISHER] %(message)s")
logger = logging.getLogger(__name__)

VK_ACCESS_TOKEN = os.environ["VK_ACCESS_TOKEN"]
VK_GROUP_ID = os.environ["VK_GROUP_ID"]
VK_API_VERSION = os.getenv("VK_API_VERSION", "5.199")
VK_API_BASE = "https://api.vk.com/method"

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


def _vk_call(method: str, params: dict) -> dict:
    """Generic VK API call."""
    params = {
        **params,
        "access_token": VK_ACCESS_TOKEN,
        "v": VK_API_VERSION,
    }
    with httpx.Client(timeout=20) as client:
        resp = client.post(f"{VK_API_BASE}/{method}", data=params)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"VK API error {data['error']['error_code']}: {data['error']['error_msg']}")
    return data.get("response", {})


def format_vk_post(article: dict) -> str:
    """
    Format article as VK wall post.
    VK optimal: 300–800 chars for reach, link at end.
    Includes emoji for engagement.
    """
    title = article.get("title_ru", "")
    body = article.get("body_ru", "")
    url = article.get("wordpress_ru_url", article.get("wordpress_en_url", ""))

    # Extract first meaningful paragraph (skip headers)
    import re
    # Remove markdown headers and get first 2 real paragraphs
    clean_body = re.sub(r'^#+\s.*$', '', body, flags=re.MULTILINE)
    clean_body = re.sub(r'\*+', '', clean_body)
    clean_body = re.sub(r'`+[^`]+`+', '', clean_body)

    paragraphs = [p.strip() for p in clean_body.split("\n\n") if len(p.strip()) > 50]
    excerpt = " ".join(paragraphs[:2])[:500] if paragraphs else body[:500]

    post_text = f"📊 {title}\n\n{excerpt}..."
    if url:
        post_text += f"\n\nЧитать полностью: {url}"

    # VK post limit is 16,000 chars but optimal is ~800
    return post_text[:2000]


def post_to_vk(
    article: dict,
    custom_text: Optional[str] = None,
    article_id: Optional[int] = None,
) -> dict:
    """
    Post article to VK company page.
    Returns dict with post_id and post URL.
    """
    if not VK_ACCESS_TOKEN or not VK_GROUP_ID:
        logger.warning("VK credentials not configured — skipping")
        return {"skipped": True, "reason": "credentials_not_configured"}

    post_text = custom_text or format_vk_post(article)
    logger.info(f"VK: posting to group {VK_GROUP_ID}: {post_text[:80]!r}...")

    try:
        response = _vk_call("wall.post", {
            "owner_id": f"-{VK_GROUP_ID}",
            "message": post_text,
            "from_group": 1,
        })

        post_id = response.get("post_id")
        post_url = f"https://vk.com/wall-{VK_GROUP_ID}_{post_id}"
        logger.info(f"VK posted: {post_url}")

        if article_id:
            _log_distribution(article_id, "vk", post_url, str(post_id))

        return {"success": True, "post_id": post_id, "url": post_url}

    except Exception as e:
        logger.error(f"VK post failed: {e}")
        return {"success": False, "error": str(e)}


def get_post_stats(post_id: str) -> dict:
    """Get VK post statistics (views, likes, reposts, comments)."""
    try:
        result = _vk_call("wall.getById", {
            "posts": f"-{VK_GROUP_ID}_{post_id}",
            "extended": 1,
        })

        items = result.get("items", [])
        if not items:
            return {}

        post = items[0]
        return {
            "views": post.get("views", {}).get("count", 0),
            "likes": post.get("likes", {}).get("count", 0),
            "reposts": post.get("reposts", {}).get("count", 0),
            "comments": post.get("comments", {}).get("count", 0),
        }
    except Exception as e:
        logger.warning(f"VK stats failed: {e}")
        return {}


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

    parser = argparse.ArgumentParser(description="VK Publisher — automated VK page posting")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--custom-text", help="Override auto-generated post text")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    result = post_to_vk(article, args.custom_text, args.article_id)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
