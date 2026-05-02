"""
Manual Queue Manager
Creates and manages Airtable queue entries for Habr, VC.ru, and Spark.ru.
AI formats the content; human pastes it (15 min/article).
Also sends Telegram notification to reviewer.
"""

import os
import json
import logging
from typing import Optional
import httpx
import psycopg2
import anthropic

logging.basicConfig(level=logging.INFO, format="%(asctime)s [MANUAL_QUEUE] %(message)s")
logger = logging.getLogger(__name__)

AIRTABLE_API_KEY = os.environ["AIRTABLE_API_KEY"]
AIRTABLE_BASE_ID = os.environ["AIRTABLE_BASE_ID"]
AIRTABLE_MANUAL_QUEUE_TABLE = os.getenv("AIRTABLE_MANUAL_QUEUE_TABLE", "ManualQueue")
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_APPROVAL_CHAT_ID = os.getenv("TELEGRAM_APPROVAL_CHAT_ID", "")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "russian_stack")
POSTGRES_USER = os.getenv("POSTGRES_USER", "russia")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

AIRTABLE_BASE_URL = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}"


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _airtable_headers() -> dict:
    return {
        "Authorization": f"Bearer {AIRTABLE_API_KEY}",
        "Content-Type": "application/json",
    }


def _format_habr_article(article: dict) -> str:
    """Format article for Habr publication (markdown, expert tone, hubs selection)."""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""Отформатируй эту статью для публикации на Habr.com.

Требования Habr:
- Заголовок: точный, технический, без кликбейта
- Вступление: 2-3 предложения зачем читать, для кого статья
- Структура: H2/H3 разделы с техническими подробностями
- Список хабов (не более 4): выбери подходящие из: Маркетинг, Бизнес-модели, Аналитика, Управление продуктом, Карьера в IT
- Теги (3-5): конкретные технические/профессиональные теги
- Заключение: практические выводы, призыв к обсуждению в комментариях
- Тон: уважительный к читателям Habr (высокая техническая грамотность аудитории)
- НЕ добавляй рекламные CTA, не упоминай "наша компания предлагает"

ИСХОДНАЯ СТАТЬЯ:
{article.get('body_ru', '')}

Верни JSON:
{{
  "title": "заголовок для Habr",
  "formatted_content": "полный текст статьи в markdown для Habr",
  "hubs": ["хаб1", "хаб2"],
  "tags": ["тег1", "тег2", "тег3"],
  "intro": "вступление для анонса"
}}"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=6000,
        messages=[{"role": "user", "content": prompt}],
    )

    response = message.content[0].text.strip()
    json_text = response
    if json_text.startswith("```"):
        lines = json_text.split("\n")
        json_text = "\n".join(lines[1:-1])

    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        return {"title": article.get("title_ru", ""), "formatted_content": response}


def _format_vcru_article(article: dict) -> str:
    """Format article for VC.ru (business angle, shorter, with practical takeaways)."""
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""Отформатируй эту статью для публикации на VC.ru.

Требования VC.ru:
- Заголовок: цепляющий, с конкретной цифрой или результатом
- Колонка: Маркетинг
- Длина: 1000-2000 слов (VC.ru аудитория предпочитает более короткие материалы)
- Структура: проблема → кейс/данные → решение → что делать завтра
- Тон: практический бизнес-совет от практика, не академический
- Можно первое лицо ("мы в [компании]...") если есть кейс
- Теги: 3-5 релевантных тегов

ИСХОДНАЯ СТАТЬЯ:
{article.get('body_ru', '')}

Верни JSON:
{{
  "title": "заголовок для VC.ru",
  "formatted_content": "адаптированный текст для VC.ru",
  "column": "Маркетинг",
  "tags": ["тег1", "тег2"]
}}"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    response = message.content[0].text.strip()
    json_text = response
    if json_text.startswith("```"):
        lines = json_text.split("\n")
        json_text = "\n".join(lines[1:-1])

    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        return {"title": article.get("title_ru", ""), "formatted_content": response}


def create_airtable_record(platform: str, formatted: dict, article_id: Optional[int] = None) -> dict:
    """Create Airtable record in ManualQueue table."""
    platform_notes = ""
    if platform == "habr":
        hubs = formatted.get("hubs", [])
        tags = formatted.get("tags", [])
        platform_notes = f"Хабы: {', '.join(hubs)}\nТеги: {', '.join(tags)}"
    elif platform == "vcru":
        tags = formatted.get("tags", [])
        column = formatted.get("column", "Маркетинг")
        platform_notes = f"Колонка: {column}\nТеги: {', '.join(tags)}"

    fields = {
        "Platform": platform.upper().replace("VCRU", "VC.ru").replace("HABR", "Habr"),
        "Title": formatted.get("title", ""),
        "Status": "Ready to Post",
        "Formatted Content": formatted.get("formatted_content", ""),
        "Platform Notes": platform_notes,
        "Priority": 7,
    }
    if article_id:
        fields["Article DB ID"] = article_id

    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"{AIRTABLE_BASE_URL}/{AIRTABLE_MANUAL_QUEUE_TABLE}",
            headers=_airtable_headers(),
            json={"fields": fields},
        )

    if resp.status_code in (200, 201):
        record_id = resp.json().get("id")
        record_url = f"https://airtable.com/{AIRTABLE_BASE_ID}/{record_id}"
        logger.info(f"Airtable {platform} queue entry: {record_id}")

        if article_id:
            _log_db(article_id, platform, record_id)

        return {"record_id": record_id, "url": record_url}

    logger.error(f"Airtable error: {resp.status_code} {resp.text[:200]}")
    return {"error": resp.text[:200]}


def _send_telegram_notification(records: dict, article: dict) -> None:
    """Notify reviewer of new manual queue entries."""
    if not TELEGRAM_APPROVAL_CHAT_ID or not TELEGRAM_BOT_TOKEN:
        return

    lines = [
        "📋 *Новые статьи в очереди на публикацию*",
        "",
        f"*Тема:* {article.get('title_ru', '')[:80]}",
        "",
    ]

    for platform, result in records.items():
        if result.get("record_id"):
            url = result.get("url", "")
            lines.append(f"• {platform}: [Открыть в Airtable]({url})")

    lines += [
        "",
        "Действие: войди в Habr/VC.ru, скопируй контент из Airtable, опубликуй.",
        "Время: ~15 мин на статью.",
        "После публикации отметь статус *Posted* в Airtable.",
    ]

    text = "\n".join(lines)
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_APPROVAL_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
    }
    with httpx.Client(timeout=15) as client:
        client.post(url, json=payload)


def _log_db(article_id: int, platform: str, airtable_id: str) -> None:
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO manual_queue
                       (article_id, platform, formatted_content, status, airtable_id, telegram_notification_sent)
                       VALUES (%s, %s, '', 'ready', %s, TRUE)
                       ON CONFLICT (airtable_id) DO NOTHING""",
                    (article_id, platform, airtable_id),
                )
    except Exception as e:
        logger.warning(f"DB log failed (non-fatal): {e}")


def queue_article_for_manual_posting(
    article: dict,
    platforms: list = None,
    article_id: Optional[int] = None,
) -> dict:
    """
    Format article for each platform and create Airtable queue entries.
    platforms: list of 'habr', 'vcru', 'spark' (default: ['habr', 'vcru'])
    """
    if platforms is None:
        platforms = ["habr", "vcru"]

    logger.info(f"Creating manual queue entries for platforms: {platforms}")
    results = {}

    for platform in platforms:
        logger.info(f"Formatting for {platform}...")

        if platform == "habr":
            formatted = _format_habr_article(article)
        elif platform == "vcru":
            formatted = _format_vcru_article(article)
        else:
            logger.warning(f"Unknown platform: {platform} — skipping")
            continue

        record = create_airtable_record(platform, formatted, article_id)
        results[platform] = record

    # Send single Telegram notification for all platforms
    _send_telegram_notification(results, article)

    logger.info(f"Manual queue entries created: {list(results.keys())}")
    return results


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Manual Queue Manager — Habr/VC.ru formatting + Airtable queue")
    parser.add_argument("--article-file", required=True)
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--platforms", default="habr,vcru", help="Comma-separated platforms")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.article_file, encoding="utf-8") as f:
        article = json.load(f)

    platforms = [p.strip() for p in args.platforms.split(",")]
    results = queue_article_for_manual_posting(article, platforms, args.article_id)

    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
