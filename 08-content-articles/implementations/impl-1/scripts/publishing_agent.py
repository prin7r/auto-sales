"""
Publishing Agent — Tier 2 pipeline, Step 4
Publishes article + formatted assets to all configured channels:
- WordPress (EN + optional RU)
- Buffer (LinkedIn, Twitter/X)
- Beehiiv (newsletter digest)
- Medium (canonical syndication)
Logs every action to PostgreSQL distribution_log.
"""

import os
import json
import logging
import base64
from datetime import datetime, timezone, timedelta
from typing import Optional
import httpx
import psycopg2
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO, format="%(asctime)s [PUBLISHING_AGENT] %(message)s")
logger = logging.getLogger(__name__)

# WordPress
WP_EN_URL = os.getenv("WP_EN_URL", "")
WP_EN_USER = os.getenv("WP_EN_USER", "")
WP_EN_APP_PASSWORD = os.getenv("WP_EN_APP_PASSWORD", "")
WP_RU_URL = os.getenv("WP_RU_URL", "")
WP_RU_USER = os.getenv("WP_RU_USER", "")
WP_RU_APP_PASSWORD = os.getenv("WP_RU_APP_PASSWORD", "")

# Buffer
BUFFER_ACCESS_TOKEN = os.getenv("BUFFER_ACCESS_TOKEN", "")
BUFFER_PROFILE_LINKEDIN = os.getenv("BUFFER_PROFILE_LINKEDIN", "")
BUFFER_PROFILE_TWITTER = os.getenv("BUFFER_PROFILE_TWITTER", "")

# Beehiiv
BEEHIIV_API_KEY = os.getenv("BEEHIIV_API_KEY", "")
BEEHIIV_PUBLICATION_ID = os.getenv("BEEHIIV_PUBLICATION_ID", "")

# Medium
MEDIUM_INTEGRATION_TOKEN = os.getenv("MEDIUM_INTEGRATION_TOKEN", "")
MEDIUM_AUTHOR_ID = os.getenv("MEDIUM_AUTHOR_ID", "")

# DB
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "content_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "cosmos")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def log_distribution(article_id: Optional[str], asset_id: Optional[str],
                     channel: str, action: str, success: bool,
                     response_code: Optional[int] = None,
                     response_body: Optional[str] = None,
                     error_message: Optional[str] = None):
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO distribution_log
                       (article_id, asset_id, channel, action, success, response_code, response_body, error_message)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (article_id, asset_id, channel, action, success,
                     response_code, response_body[:2000] if response_body else None, error_message),
                )
    except Exception as e:
        logger.error(f"Failed to log distribution event: {e}")


def _wp_auth_header(user: str, app_password: str) -> str:
    credentials = base64.b64encode(f"{user}:{app_password}".encode()).decode()
    return f"Basic {credentials}"


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def publish_wordpress(
    wp_url: str, wp_user: str, wp_app_password: str,
    title: str, body_markdown: str,
    meta_description: str = "",
    tags: Optional[list] = None,
    categories: Optional[list] = None,
    article_id: Optional[str] = None,
    utm_campaign: str = "",
) -> dict:
    """Publish article to WordPress via REST API."""
    logger.info(f"Publishing to WordPress: {wp_url!r}, title={title!r}")

    headers = {
        "Authorization": _wp_auth_header(wp_user, wp_app_password),
        "Content-Type": "application/json",
    }

    payload = {
        "title": title,
        "content": body_markdown,
        "status": "publish",
        "excerpt": meta_description,
        "tags": tags or [],
        "categories": categories or [],
        "meta": {
            "_yoast_wpseo_metadesc": meta_description,
        },
    }

    with httpx.Client(timeout=30) as client:
        resp = client.post(f"{wp_url}/wp-json/wp/v2/posts", headers=headers, json=payload)

    success = resp.status_code in (200, 201)
    data = resp.json() if resp.text else {}
    post_url = data.get("link", "")
    post_id = data.get("id")

    log_distribution(article_id, None, "wordpress", "publish", success,
                     resp.status_code, json.dumps({"id": post_id, "link": post_url}),
                     None if success else resp.text[:500])

    if not success:
        logger.error(f"WordPress publish failed: {resp.status_code} {resp.text[:200]}")
        resp.raise_for_status()

    logger.info(f"WordPress published: {post_url}")
    return {"post_id": post_id, "url": post_url}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def schedule_buffer(
    profile_id: str,
    content: str,
    platform_name: str,
    scheduled_at: Optional[datetime] = None,
    article_id: Optional[str] = None,
) -> dict:
    """Schedule a post via Buffer API."""
    logger.info(f"Scheduling Buffer post for {platform_name}: {content[:80]!r}...")

    if not BUFFER_ACCESS_TOKEN or not profile_id:
        logger.warning(f"Buffer {platform_name} credentials not configured, skipping")
        return {}

    headers = {
        "Authorization": f"Bearer {BUFFER_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "profile_ids": [profile_id],
        "text": content,
    }

    if scheduled_at:
        payload["scheduled_at"] = scheduled_at.isoformat()

    with httpx.Client(timeout=20) as client:
        resp = client.post("https://api.bufferapp.com/1/updates/create.json", headers=headers, json=payload)

    success = resp.status_code == 200
    data = resp.json() if resp.text else {}
    update_id = data.get("updates", [{}])[0].get("id") if success else None

    log_distribution(article_id, None, f"buffer_{platform_name}", "schedule", success,
                     resp.status_code, json.dumps({"update_id": update_id}),
                     None if success else resp.text[:500])

    if not success:
        logger.warning(f"Buffer {platform_name} schedule failed: {resp.status_code}")

    return {"update_id": update_id}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def publish_beehiiv(
    subject: str,
    content_html: str,
    preview_text: str = "",
    article_id: Optional[str] = None,
    send_now: bool = False,
) -> dict:
    """Create newsletter post in Beehiiv (as draft or send)."""
    if not BEEHIIV_API_KEY or not BEEHIIV_PUBLICATION_ID:
        logger.warning("Beehiiv credentials not configured, skipping")
        return {}

    logger.info(f"Creating Beehiiv post: {subject!r}")

    headers = {
        "Authorization": f"Bearer {BEEHIIV_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "subject": subject,
        "content": {"free": content_html},
        "preview_text": preview_text or subject,
        "status": "confirmed" if send_now else "draft",
    }

    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"https://api.beehiiv.com/v2/publications/{BEEHIIV_PUBLICATION_ID}/posts",
            headers=headers,
            json=payload,
        )

    success = resp.status_code in (200, 201)
    data = resp.json() if resp.text else {}
    post_id = data.get("data", {}).get("id")
    web_url = data.get("data", {}).get("web_url", "")

    log_distribution(article_id, None, "beehiiv", "publish" if send_now else "draft", success,
                     resp.status_code, json.dumps({"post_id": post_id, "web_url": web_url}),
                     None if success else resp.text[:500])

    if not success:
        logger.warning(f"Beehiiv failed: {resp.status_code} {resp.text[:200]}")

    return {"post_id": post_id, "web_url": web_url}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def publish_medium(
    title: str,
    content_markdown: str,
    tags: Optional[list] = None,
    canonical_url: Optional[str] = None,
    article_id: Optional[str] = None,
) -> dict:
    """Publish to Medium as canonical syndication."""
    if not MEDIUM_INTEGRATION_TOKEN or not MEDIUM_AUTHOR_ID:
        logger.warning("Medium credentials not configured, skipping")
        return {}

    logger.info(f"Publishing to Medium: {title!r}")

    headers = {
        "Authorization": f"Bearer {MEDIUM_INTEGRATION_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "title": title,
        "contentFormat": "markdown",
        "content": content_markdown,
        "tags": (tags or [])[:5],  # Medium max 5 tags
        "publishStatus": "public",
    }
    if canonical_url:
        payload["canonicalUrl"] = canonical_url

    with httpx.Client(timeout=30) as client:
        resp = client.post(
            f"https://api.medium.com/v1/users/{MEDIUM_AUTHOR_ID}/posts",
            headers=headers,
            json=payload,
        )

    success = resp.status_code in (200, 201)
    data = resp.json() if resp.text else {}
    medium_url = data.get("data", {}).get("url", "")

    log_distribution(article_id, None, "medium", "publish", success,
                     resp.status_code, json.dumps({"url": medium_url}),
                     None if success else resp.text[:500])

    if not success:
        logger.warning(f"Medium failed: {resp.status_code}")

    return {"url": medium_url}


def run_publishing(
    article: dict,
    formats: dict,
    article_id: Optional[str] = None,
    language: str = "en",
    publish_wordpress_en: bool = True,
    publish_wordpress_ru: bool = False,
    schedule_linkedin: bool = True,
    schedule_twitter: bool = True,
    publish_beehiiv_newsletter: bool = True,
    publish_medium_canonical: bool = True,
) -> dict:
    """
    Orchestrate full publishing pipeline for one article.
    Returns dict of published URLs and IDs per channel.
    """
    logger.info(f"Starting publishing pipeline for article: {article.get('title')!r}")

    results = {}
    title = article.get("title", "Untitled")
    body_en = article.get("body_en") or article.get("body", "")
    body_ru = article.get("body_ru", "")
    meta = article.get("meta_description", "")
    keywords = article.get("seo_keywords", [])
    utm = article.get("utm_campaign", f"tier2-{datetime.now(timezone.utc).strftime('%Y%m')}")

    # 1. WordPress EN
    if publish_wordpress_en and WP_EN_URL and body_en:
        wp_result = publish_wordpress(
            WP_EN_URL, WP_EN_USER, WP_EN_APP_PASSWORD,
            title, body_en, meta, keywords, None, article_id, utm,
        )
        results["wordpress_en"] = wp_result
        canonical_url = wp_result.get("url")
    else:
        canonical_url = None

    # 2. WordPress RU
    if publish_wordpress_ru and WP_RU_URL and body_ru:
        wp_ru_result = publish_wordpress(
            WP_RU_URL, WP_RU_USER, WP_RU_APP_PASSWORD,
            f"{title} (RU)", body_ru, meta, keywords, None, article_id, utm,
        )
        results["wordpress_ru"] = wp_ru_result

    # 3. LinkedIn (via Buffer)
    linkedin_content = formats.get("linkedin_post", "")
    if schedule_linkedin and linkedin_content:
        # Schedule for next Tuesday or Thursday at 10am
        now = datetime.now(timezone.utc)
        days_ahead = (1 - now.weekday()) % 7  # Next Tuesday
        if days_ahead == 0:
            days_ahead = 7
        scheduled = now.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=days_ahead)

        li_result = schedule_buffer(
            BUFFER_PROFILE_LINKEDIN, linkedin_content, "linkedin", scheduled, article_id
        )
        results["buffer_linkedin"] = li_result

    # 4. Twitter/X (via Buffer)
    twitter_content = formats.get("twitter_thread", "")
    if schedule_twitter and twitter_content:
        # Schedule for next Thursday
        now = datetime.now(timezone.utc)
        days_ahead = (3 - now.weekday()) % 7
        if days_ahead == 0:
            days_ahead = 7
        scheduled = now.replace(hour=11, minute=0, second=0, microsecond=0) + timedelta(days=days_ahead)

        tw_result = schedule_buffer(
            BUFFER_PROFILE_TWITTER,
            twitter_content[:280],  # First tweet
            "twitter",
            scheduled,
            article_id,
        )
        results["buffer_twitter"] = tw_result

    # 5. Beehiiv newsletter digest
    newsletter_content = formats.get("newsletter_digest", "")
    if publish_beehiiv_newsletter and newsletter_content:
        # Convert plain text to minimal HTML
        html_content = f"<p>{newsletter_content.replace(chr(10), '</p><p>')}</p>"
        beehiiv_result = publish_beehiiv(
            subject=f"Read: {title}",
            content_html=html_content,
            preview_text=meta or newsletter_content[:120],
            article_id=article_id,
            send_now=False,  # Create as draft for review
        )
        results["beehiiv"] = beehiiv_result

    # 6. Medium canonical
    if publish_medium_canonical and body_en:
        medium_result = publish_medium(
            title=title,
            content_markdown=body_en,
            tags=keywords[:5],
            canonical_url=canonical_url,
            article_id=article_id,
        )
        results["medium"] = medium_result

    logger.info(f"Publishing complete. Channels: {list(results.keys())}")
    return results


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Publishing Agent")
    parser.add_argument("--article-file", help="JSON from writing_agent.py")
    parser.add_argument("--formats-file", help="JSON from platform_agent.py")
    parser.add_argument("--article-id", help="PostgreSQL article UUID")
    parser.add_argument("--language", default="en")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)
    with open(args.formats_file, encoding="utf-8") as f:
        formats = json.load(f)

    results = run_publishing(article, formats, args.article_id, args.language)

    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
