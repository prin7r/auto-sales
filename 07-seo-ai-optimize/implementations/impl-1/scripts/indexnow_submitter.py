#!/usr/bin/env python3
"""
IndexNow + Yandex Webmaster Submitter — Dual-Market SEO Stack
Submits newly published URLs to IndexNow (Google + Bing + Yandex)
and explicitly to Yandex Webmaster API for faster RU indexing.
"""

import json
import logging
import os
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [INDEXNOW] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

INDEXNOW_KEY = os.getenv("INDEXNOW_KEY", "")
WP_EN_URL = os.getenv("WP_EN_URL", "").rstrip("/")
WP_RU_URL = os.getenv("WP_RU_URL", "").rstrip("/")
YANDEX_OAUTH_TOKEN = os.getenv("YANDEX_OAUTH_TOKEN", "")
YANDEX_WEBMASTER_HOST_ID = os.getenv("YANDEX_WEBMASTER_HOST_ID", "")


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "seo_tracker"),
        user=os.getenv("POSTGRES_USER", "seo_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def submit_indexnow(url: str, site_url: str) -> bool:
    """
    Submit a URL to IndexNow (Bing endpoint — propagates to Google, Yandex, others).
    Docs: https://www.indexnow.org/documentation
    """
    host = site_url.replace("https://", "").replace("http://", "").split("/")[0]
    payload = {
        "host": host,
        "key": INDEXNOW_KEY,
        "keyLocation": f"{site_url}/indexnow-key.txt",
        "urlList": [url],
    }
    try:
        resp = requests.post(
            "https://api.indexnow.org/indexnow",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15,
        )
        if resp.status_code in (200, 202):
            log.info(f"IndexNow: submitted {url} (status {resp.status_code})")
            return True
        else:
            log.warning(f"IndexNow: unexpected status {resp.status_code} for {url}: {resp.text[:200]}")
            return False
    except requests.RequestException as e:
        log.warning(f"IndexNow error for {url}: {e}")
        return False


def submit_yandex_webmaster(url: str) -> bool:
    """
    Submit URL to Yandex Webmaster API for explicit indexing request.
    Required for new RU content — Yandex may not crawl via IndexNow alone.
    Docs: https://yandex.ru/dev/webmaster/doc/dg/reference/host-recrawl-post.html
    """
    if not YANDEX_OAUTH_TOKEN or not YANDEX_WEBMASTER_HOST_ID:
        log.warning("Yandex Webmaster: missing OAUTH_TOKEN or HOST_ID, skipping")
        return False

    try:
        resp = requests.post(
            f"https://api.webmaster.yandex.net/v4/user/hosts/{YANDEX_WEBMASTER_HOST_ID}/recrawl/queue",
            json={"url": url},
            headers={
                "Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}",
                "Content-Type": "application/json",
            },
            timeout=15,
        )
        if resp.status_code in (200, 201):
            log.info(f"Yandex Webmaster: submitted {url}")
            return True
        else:
            log.warning(
                f"Yandex Webmaster: unexpected status {resp.status_code} for {url}: {resp.text[:200]}"
            )
            return False
    except requests.RequestException as e:
        log.warning(f"Yandex Webmaster error for {url}: {e}")
        return False


def submit_pending_articles() -> dict:
    """Find published articles not yet submitted to IndexNow/Yandex and submit them."""
    stats = {
        "indexnow_submitted": 0,
        "yandex_webmaster_submitted": 0,
        "failed": 0,
    }

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT id, language, wp_post_url,
                           indexnow_submitted, yandex_webmaster_submitted
                    FROM articles
                    WHERE status = 'published'
                      AND wp_post_url IS NOT NULL
                      AND (indexnow_submitted = FALSE OR yandex_webmaster_submitted = FALSE)
                    ORDER BY published_at DESC
                    LIMIT 20
                    """
                )
                articles = cur.fetchall()
                log.info(f"Found {len(articles)} articles to submit")

                for art in articles:
                    url = art["wp_post_url"]
                    lang = art["language"]
                    site_url = WP_EN_URL if lang == "en" else WP_RU_URL

                    indexnow_ok = False
                    yandex_ok = False

                    # Submit to IndexNow
                    if not art["indexnow_submitted"] and url:
                        indexnow_ok = submit_indexnow(url, site_url)
                        if indexnow_ok:
                            stats["indexnow_submitted"] += 1

                    # Submit to Yandex Webmaster (only for RU articles)
                    if lang == "ru" and not art["yandex_webmaster_submitted"] and url:
                        yandex_ok = submit_yandex_webmaster(url)
                        if yandex_ok:
                            stats["yandex_webmaster_submitted"] += 1

                    # Update DB
                    cur.execute(
                        """
                        UPDATE articles
                        SET indexnow_submitted = CASE WHEN %s THEN TRUE ELSE indexnow_submitted END,
                            yandex_webmaster_submitted = CASE WHEN %s THEN TRUE ELSE yandex_webmaster_submitted END,
                            updated_at = NOW()
                        WHERE id = %s
                        """,
                        (indexnow_ok, yandex_ok, art["id"]),
                    )

    finally:
        conn.close()

    log.info(f"Submission complete: {stats}")
    return stats


def verify_indexnow_key(site_url: str) -> bool:
    """Verify the IndexNow key file is accessible at the expected URL."""
    key_url = f"{site_url}/indexnow-key.txt"
    try:
        resp = requests.get(key_url, timeout=10)
        if resp.status_code == 200 and INDEXNOW_KEY in resp.text:
            log.info(f"IndexNow key verified at {key_url}")
            return True
        log.warning(f"IndexNow key NOT found at {key_url} (status={resp.status_code})")
        return False
    except requests.RequestException as e:
        log.warning(f"IndexNow key check error: {e}")
        return False


if __name__ == "__main__":
    # Verify keys first
    if WP_EN_URL:
        verify_indexnow_key(WP_EN_URL)
    if WP_RU_URL:
        verify_indexnow_key(WP_RU_URL)

    stats = submit_pending_articles()
    print(json.dumps(stats, indent=2))
