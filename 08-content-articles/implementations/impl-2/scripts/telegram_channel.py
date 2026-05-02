"""
Telegram Channel Publisher
Sends article teasers to company Telegram channel.
Formats for Telegram Markdown with link preview enabled.
"""

import os
import json
import logging
import re
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [TELEGRAM_CHANNEL] %(message)s")
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "")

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


def _escape_markdown_v2(text: str) -> str:
    """Escape special chars for Telegram MarkdownV2."""
    special = r'\_*[]()~`>#+-=|{}.!'
    for char in special:
        text = text.replace(char, f"\\{char}")
    return text


def format_channel_teaser(article: dict) -> str:
    """
    Format article teaser for Telegram channel.
    Style: hook stat or question + 3 key points + link.
    Max ~800 chars for good preview.
    """
    title = article.get("title_ru", "")
    body = article.get("body_ru", "")
    url = article.get("wordpress_ru_url", article.get("wordpress_en_url", ""))

    # Extract key stat from body (first number with % or рублей/тыс)
    stat_match = re.search(r'(\d+[\.,]?\d*\s*%[^.]{0,60}\.)', body)
    hook = stat_match.group(1) if stat_match else ""

    # Extract 3 meaningful sentences (not headers, not too short)
    clean = re.sub(r'^#+\s.*$', '', body, flags=re.MULTILINE)
    clean = re.sub(r'\*+', '', clean)
    sentences = re.split(r'(?<=[.!?])\s+', clean)
    good_sentences = [s.strip() for s in sentences if 40 < len(s.strip()) < 200][:3]

    lines = [f"📊 *{title}*", ""]

    if hook:
        lines.append(f"💡 {hook}")
        lines.append("")

    if good_sentences:
        lines.append("В статье:")
        for s in good_sentences[:2]:
            lines.append(f"• {s}")
        lines.append("")

    if url:
        lines.append(f"🔗 [Читать полностью]({url})")

    teaser = "\n".join(lines)
    return teaser[:1000]


def post_to_channel(
    article: dict,
    custom_text: Optional[str] = None,
    article_id: Optional[int] = None,
    parse_mode: str = "Markdown",
) -> dict:
    """
    Post article teaser to Telegram channel.
    Returns dict with message_id and success status.
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHANNEL_ID:
        logger.warning("Telegram channel not configured — skipping")
        return {"skipped": True, "reason": "credentials_not_configured"}

    text = custom_text or format_channel_teaser(article)
    logger.info(f"Telegram: posting to {TELEGRAM_CHANNEL_ID}: {text[:80]!r}...")

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHANNEL_ID,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": False,
    }

    with httpx.Client(timeout=15) as client:
        resp = client.post(url, json=payload)

    data = resp.json()
    success = data.get("ok", False)
    message_id = data.get("result", {}).get("message_id")

    if not success:
        logger.error(f"Telegram post failed: {data.get('description', 'unknown error')}")
        return {"success": False, "error": data.get("description")}

    logger.info(f"Telegram channel post sent (message_id={message_id})")

    if article_id:
        try:
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """INSERT INTO distribution_log
                           (article_id, channel, action, success, external_id)
                           VALUES (%s, 'telegram_channel', 'publish', TRUE, %s)""",
                        (article_id, str(message_id)),
                    )
        except Exception as e:
            logger.warning(f"DB log failed (non-fatal): {e}")

    return {"success": True, "message_id": message_id, "channel": TELEGRAM_CHANNEL_ID}


def send_stat_card(stat: str, source: str, article_url: str) -> dict:
    """Post a standalone stat card — used for retroactive repurposing."""
    text = f"📈 *Факт дня*\n\n{stat}\n\n_Источник: {source}_\n\n🔗 {article_url}"
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHANNEL_ID,
        "text": text,
        "parse_mode": "Markdown",
    }
    with httpx.Client(timeout=15) as client:
        resp = client.post(url, json=payload)
    data = resp.json()
    return {"success": data.get("ok", False), "message_id": data.get("result", {}).get("message_id")}


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Telegram Channel Publisher")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--custom-text")
    parser.add_argument("--stat-card", action="store_true")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    result = post_to_channel(article, args.custom_text, args.article_id)
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
