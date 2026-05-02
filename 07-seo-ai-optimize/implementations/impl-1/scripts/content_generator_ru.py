#!/usr/bin/env python3
"""
Russian Content Generator — Dual-Market SEO Stack
Generates Yandex-optimized Russian articles using YandexGPT 5 API.
NOT translation — fresh generation from brief for behavioral signal compliance.
Yandex ranks by dwell time, scroll depth, return visits = requires genuinely useful prose.
"""

import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [CONTENT_RU] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

YANDEX_CLOUD_API_KEY = os.getenv("YANDEX_CLOUD_API_KEY", "")
YANDEX_GPT_FOLDER_ID = os.getenv("YANDEX_GPT_FOLDER_ID", "")
YANDEX_GPT_MODEL = os.getenv("YANDEX_GPT_MODEL", "yandexgpt")
RU_MIN_WORDS = int(os.getenv("RU_MIN_WORD_COUNT", "1500"))

PROMPTS_DIR = Path("/prompts") if Path("/prompts").exists() else Path(__file__).parent.parent / "prompts"
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system_prompt_ru.txt"

YANDEXGPT_API_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "seo_tracker"),
        user=os.getenv("POSTGRES_USER", "seo_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def load_system_prompt() -> str:
    if SYSTEM_PROMPT_PATH.exists():
        return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")
    return DEFAULT_SYSTEM_PROMPT_RU


DEFAULT_SYSTEM_PROMPT_RU = """Ты — опытный SEO-копирайтер для B2B маркетинговой аналитики.
Пишешь статьи для Яндекса — поисковика с поведенческими факторами ранжирования.

О компании (упоминай естественно):
- Компания: платформа маркетинговой аналитики для B2B
- Преимущества: единый источник данных по всем каналам, атрибуция, ROI-дашборды
- Аудитория: CMO, директора по маркетингу, руководители маркетинга в B2B компаниях 50-500 сотрудников

Принципы написания для Яндекса:
1. ПРЯМОЙ ОТВЕТ В НАЧАЛЕ: 40-60 слов прямого ответа на главный запрос (сигнал дочитываемости)
2. Глубина и экспертность: конкретные цифры, кейсы, практические советы — не общие слова
3. Живой язык: разговорный деловой стиль, без канцеляризма и штампов
4. Структура: H2 соответствуют этапам поиска пользователя
5. Доверие (Яндекс проверяет): упоминай реальные инструменты, процессы, термины рынка
6. FAQ в конце: минимум 4 вопроса-ответа по смежным запросам
7. Длина: минимум 1500 слов (поведенческий сигнал — длина = глубина)
8. Реквизиты доверия: упоминай реальные рыночные данные, не выдумывай статистику

Запрещено:
- "В современном мире цифрового маркетинга..."
- Общие слова без конкретики
- Перевод с английского — пиши оригинально по-русски

Формат вывода (строгий JSON):
{
  "title": "H1 (60-70 символов, включает ключевое слово)",
  "meta_description": "150-160 символов, ключевое слово, призыв к действию",
  "slug": "url-slug-transliterated-hyphens",
  "body_html": "<полный HTML с H2, H3, p, ul, ol, strong>",
  "focus_keyword": "основной ключевой запрос",
  "schema_type": "Article",
  "word_count": 1600
}"""


def build_ru_content_prompt(brief: dict) -> str:
    h2_outline = brief.get("h2_outline", [])
    if isinstance(h2_outline, str):
        try:
            h2_outline = json.loads(h2_outline)
        except json.JSONDecodeError:
            h2_outline = []

    semantic_terms = brief.get("semantic_terms", [])
    if isinstance(semantic_terms, str):
        try:
            semantic_terms = json.loads(semantic_terms)
        except json.JSONDecodeError:
            semantic_terms = []

    return f"""Напиши SEO-статью для Яндекса:

Ключевой запрос: {brief.get('target_keyword', '')}
Намерение пользователя: {brief.get('intent_summary', 'информационный')}
Предлагаемый H1: {brief.get('h1_suggestion', '')}

Структура H2:
{json.dumps(h2_outline, ensure_ascii=False, indent=2)}

Семантические термины (используй органично):
{', '.join(str(t) for t in semantic_terms[:15])}

Требования:
- Минимум {RU_MIN_WORDS} слов
- Начни с прямого ответа 40-60 слов (Яндекс.Нейро учитывает)
- FAQ-блок с 4+ вопросами в конце
- Добавь JSON-LD разметку Article в конце как код
- [ВНУТРЕННЯЯ_ССЫЛКА: тема] для 2-3 ссылок

Верни ТОЛЬКО JSON без обёртки markdown."""


def call_yandexgpt(system_prompt: str, user_prompt: str) -> Optional[str]:
    """
    Call YandexGPT 5 API.
    Docs: https://yandex.cloud/en/docs/foundation-models/text-generation/api-ref/
    """
    model_uri = f"gpt://{YANDEX_GPT_FOLDER_ID}/{YANDEX_GPT_MODEL}"
    headers = {
        "Authorization": f"Api-Key {YANDEX_CLOUD_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "modelUri": model_uri,
        "completionOptions": {
            "stream": False,
        },
        "messages": [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": user_prompt},
        ],
    }
    try:
        resp = requests.post(
            YANDEXGPT_API_URL,
            json=payload,
            headers=headers,
            timeout=120,  # Long timeout — YandexGPT can be slow on long content
        )
        resp.raise_for_status()
        data = resp.json()
        alternatives = data.get("result", {}).get("alternatives", [])
        if alternatives:
            return alternatives[0].get("message", {}).get("text", "")
    except requests.RequestException as e:
        log.error(f"YandexGPT API error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            log.error(f"  Response: {e.response.text[:500]}")
    return None


def count_ru_words(html: str) -> int:
    text = re.sub(r"<[^>]+>", " ", html)
    return len(text.split())


def build_ru_schema(article: dict, url: str = "") -> str:
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.get("title", ""),
        "description": article.get("meta_description", ""),
        "url": url,
        "inLanguage": "ru",
        "author": {"@type": "Organization", "name": "Платформа маркетинговой аналитики"},
        "publisher": {
            "@type": "Organization",
            "name": "Платформа маркетинговой аналитики",
        }
    }
    return json.dumps(schema, ensure_ascii=False, indent=2)


def generate_ru_article(brief_id: int, brief: dict) -> Optional[dict]:
    """Generate a Russian article using YandexGPT 5."""
    system_prompt = load_system_prompt()
    user_prompt = build_ru_content_prompt(brief)

    log.info(f"Generating RU article for brief {brief_id}: '{brief.get('target_keyword', '')}'")
    raw_text = call_yandexgpt(system_prompt, user_prompt)

    if not raw_text:
        return None

    # Try to extract JSON from response
    try:
        # YandexGPT sometimes wraps in markdown code blocks
        json_match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", raw_text)
        if json_match:
            raw_text = json_match.group(1)
        article = json.loads(raw_text)
    except json.JSONDecodeError:
        log.error(f"YandexGPT returned non-JSON for brief {brief_id}. Storing as plain text.")
        # Wrap in minimal structure
        article = {
            "title": brief.get("h1_suggestion", brief.get("target_keyword", "")),
            "meta_description": brief.get("target_keyword", "")[:155],
            "slug": re.sub(r"[^a-z0-9-]", "-", brief.get("target_keyword", "").lower())[:80],
            "body_html": f"<p>{raw_text}</p>",
            "focus_keyword": brief.get("target_keyword", ""),
            "schema_type": "Article",
            "word_count": 0,
        }

    word_count = count_ru_words(article.get("body_html", ""))
    article["word_count"] = word_count
    article["model_used"] = f"yandexgpt/{YANDEX_GPT_MODEL}"

    if word_count < RU_MIN_WORDS * 0.8:
        log.warning(f"RU article too short: {word_count} words (min {RU_MIN_WORDS})")

    return article


def generate_pending_ru_articles(limit: int = 5) -> dict:
    stats = {"attempted": 0, "generated": 0, "too_short": 0, "failed": 0}

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT cb.id as brief_id, cb.target_keyword, cb.h1_suggestion,
                           cb.intent_summary, cb.h2_outline, cb.semantic_terms,
                           cb.schema_type, cb.word_count_target,
                           kq.id as keyword_id, kq.ru_volume
                    FROM content_briefs cb
                    JOIN keyword_queue kq ON kq.id = cb.keyword_id
                    WHERE cb.language = 'ru'
                      AND cb.status = 'pending'
                      AND NOT EXISTS (
                          SELECT 1 FROM articles a WHERE a.brief_id = cb.id AND a.language = 'ru'
                      )
                    ORDER BY kq.priority ASC, kq.ru_volume DESC
                    LIMIT %s
                    """,
                    (limit,),
                )
                briefs = cur.fetchall()
                log.info(f"Found {len(briefs)} RU briefs to generate")

                for brief in briefs:
                    stats["attempted"] += 1
                    article = generate_ru_article(brief["brief_id"], dict(brief))

                    if not article:
                        stats["failed"] += 1
                        continue

                    if article.get("word_count", 0) < RU_MIN_WORDS * 0.8:
                        stats["too_short"] += 1

                    schema_json = build_ru_schema(article)

                    cur.execute(
                        """
                        INSERT INTO articles
                            (brief_id, keyword_id, language, title, slug,
                             meta_description, body_html, word_count,
                             schema_json_ld, focus_keyword, model_used, status)
                        VALUES
                            (%(brief_id)s, %(keyword_id)s, 'ru', %(title)s, %(slug)s,
                             %(meta_description)s, %(body_html)s, %(word_count)s,
                             %(schema_json_ld)s, %(focus_keyword)s, %(model_used)s, 'pending_review')
                        RETURNING id
                        """,
                        {
                            **article,
                            "brief_id": brief["brief_id"],
                            "keyword_id": brief["keyword_id"],
                            "schema_json_ld": schema_json,
                        },
                    )
                    article_id = cur.fetchone()["id"]

                    cur.execute(
                        "UPDATE content_briefs SET status = 'generating' WHERE id = %s",
                        (brief["brief_id"],),
                    )

                    stats["generated"] += 1
                    log.info(
                        f"Generated RU article {article_id}: '{article.get('title', '')}' "
                        f"({article.get('word_count', 0)} words)"
                    )
                    time.sleep(3)  # YandexGPT has stricter rate limits

    finally:
        conn.close()

    log.info(f"RU generation complete: {stats}")
    return stats


if __name__ == "__main__":
    stats = generate_pending_ru_articles()
    print(json.dumps(stats, indent=2))
