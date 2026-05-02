"""
Russian Adapter
Distributes Russian content to Dzen (via WordPress RU RSS), VK API, and Telegram.
Also handles Habr/VC.ru manual queue creation in Airtable.
"""

import os
import json
import logging
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [RUSSIAN_ADAPTER] %(message)s")
logger = logging.getLogger(__name__)

VK_ACCESS_TOKEN = os.getenv("VK_ACCESS_TOKEN", "")
VK_GROUP_ID = os.getenv("VK_GROUP_ID", "")
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")
AIRTABLE_API_KEY = os.getenv("AIRTABLE_API_KEY", "")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID", "")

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


def post_to_vk(text: str, link: str, article_id: Optional[str] = None) -> dict:
    """Post article excerpt to VK company page."""
    if not VK_ACCESS_TOKEN or not VK_GROUP_ID:
        logger.warning("VK credentials not configured, skipping VK post")
        return {}

    logger.info(f"Posting to VK group {VK_GROUP_ID}: {text[:80]!r}...")

    # VK message: excerpt + link (max 16k chars but 2000 is optimal)
    message = f"{text[:1900]}\n\nПодробнее: {link}"

    params = {
        "owner_id": f"-{VK_GROUP_ID}",  # negative = group
        "message": message,
        "access_token": VK_ACCESS_TOKEN,
        "v": "5.199",
        "from_group": 1,
    }

    with httpx.Client(timeout=20) as client:
        resp = client.post("https://api.vk.com/method/wall.post", params=params)

    data = resp.json()
    if "error" in data:
        logger.error(f"VK API error: {data['error']}")
        return {"error": data["error"]}

    post_id = data.get("response", {}).get("post_id")
    post_url = f"https://vk.com/wall-{VK_GROUP_ID}_{post_id}"
    logger.info(f"VK post created: {post_url}")

    if article_id:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO distribution_log (article_id, channel, action, success, response_body)
                       VALUES (%s, 'vk', 'publish', TRUE, %s)""",
                    (article_id, json.dumps({"post_id": post_id, "url": post_url})),
                )

    return {"post_id": post_id, "url": post_url}


def post_to_telegram_channel(text: str, article_id: Optional[str] = None) -> dict:
    """Send message to Telegram channel."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHANNEL_ID:
        logger.warning("Telegram channel not configured, skipping")
        return {}

    logger.info(f"Posting to Telegram channel {TELEGRAM_CHANNEL_ID}: {text[:80]!r}...")

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHANNEL_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }

    with httpx.Client(timeout=15) as client:
        resp = client.post(url, json=payload)

    data = resp.json()
    success = data.get("ok", False)
    msg_id = data.get("result", {}).get("message_id")

    if not success:
        logger.error(f"Telegram post failed: {data}")

    if article_id:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO distribution_log (article_id, channel, action, success, response_body)
                       VALUES (%s, 'telegram_channel', 'publish', %s, %s)""",
                    (article_id, success, json.dumps({"message_id": msg_id})),
                )

    return {"message_id": msg_id, "ok": success}


def add_to_habr_vcru_queue(
    title: str,
    habr_content: str,
    vcru_content: str,
    recommended_section: str,
    tags: list,
    article_id: Optional[str] = None,
    priority: int = 7,
) -> dict:
    """Add article to Airtable manual queue for Habr + VC.ru posting."""
    if not AIRTABLE_API_KEY or not AIRTABLE_BASE_ID:
        logger.warning("Airtable not configured, skipping manual queue")
        return {}

    logger.info(f"Adding to Habr/VC.ru manual queue: {title!r}")

    headers = {
        "Authorization": f"Bearer {AIRTABLE_API_KEY}",
        "Content-Type": "application/json",
    }

    records = []

    if habr_content:
        records.append({
            "fields": {
                "Platform": "Habr",
                "Status": "Ready to Post",
                "Formatted Content": habr_content,
                "Platform Notes": f"Section: {recommended_section}\nTags: {', '.join(tags)}",
                "Priority": priority,
            }
        })

    if vcru_content:
        records.append({
            "fields": {
                "Platform": "VC.ru",
                "Status": "Ready to Post",
                "Formatted Content": vcru_content,
                "Platform Notes": f"Column: Маркетинг\nTags: {', '.join(tags[:3])}",
                "Priority": priority,
            }
        })

    created_ids = []
    for record in records:
        with httpx.Client(timeout=20) as client:
            resp = client.post(
                f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/ManualQueue",
                headers=headers,
                json=record,
            )

        if resp.status_code in (200, 201):
            record_id = resp.json().get("id")
            created_ids.append(record_id)
            logger.info(f"Manual queue entry created: {record['fields']['Platform']} — {record_id}")
        else:
            logger.error(f"Airtable error: {resp.status_code} {resp.text[:200]}")

    return {"created_records": created_ids}


def run_russian_distribution(
    article: dict,
    repurposed_assets: dict,
    article_id: Optional[str] = None,
) -> dict:
    """
    Distribute Russian content to:
    1. VK (automated)
    2. Telegram channel (automated)
    3. Habr + VC.ru (manual queue in Airtable)
    Note: Dzen distribution is automatic via WordPress RU → RSS feed (no API needed)
    """
    logger.info(f"Starting Russian distribution for: {article.get('title', 'untitled')!r}")

    results = {}
    article_url_ru = article.get("wordpress_ru_url", "") or article.get("wordpress_en_url", "")

    # 1. VK post (automated)
    vk_text = repurposed_assets.get("assets", {}).get("telegram_stat_card", "")
    if not vk_text:
        vk_text = article.get("body_ru", "")[:500]
    if vk_text and article_url_ru:
        results["vk"] = post_to_vk(vk_text, article_url_ru, article_id)

    # 2. Telegram channel (automated)
    tg_text = repurposed_assets.get("assets", {}).get("telegram_quote_card", "")
    if not tg_text:
        tg_text = repurposed_assets.get("assets", {}).get("telegram_teaser", "")
    if tg_text:
        results["telegram"] = post_to_telegram_channel(tg_text, article_id)

    # 3. Habr + VC.ru manual queue
    habr_vcru = repurposed_assets.get("assets", {}).get("habr_vcru_brief", {})
    if habr_vcru:
        results["manual_queue"] = add_to_habr_vcru_queue(
            title=article.get("title", ""),
            habr_content=habr_vcru.get("habr_intro", ""),
            vcru_content=habr_vcru.get("vcru_intro", ""),
            recommended_section=habr_vcru.get("recommended_section", "Маркетинг"),
            tags=habr_vcru.get("suggested_tags", []),
            article_id=article_id,
        )

    logger.info(f"Russian distribution complete: {list(results.keys())}")
    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Russian Adapter — VK + Telegram + Habr/VC.ru queue")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--repurposed-file", required=True)
    parser.add_argument("--article-id")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)
    with open(args.repurposed_file, encoding="utf-8") as f:
        repurposed = json.load(f)

    results = run_russian_distribution(article, repurposed, args.article_id)
    import sys
    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
