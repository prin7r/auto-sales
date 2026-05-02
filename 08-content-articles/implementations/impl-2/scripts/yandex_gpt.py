"""
YandexGPT 5 API Client
Generates Russian B2B content drafts using Yandex Foundation Models API.
Primary generation layer — produces native Russian prose trained on Runet.
"""

import os
import json
import logging
import time
from typing import Optional
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logging.basicConfig(level=logging.INFO, format="%(asctime)s [YANDEX_GPT] %(message)s")
logger = logging.getLogger(__name__)

YANDEX_CLOUD_API_KEY = os.environ["YANDEX_CLOUD_API_KEY"]
YANDEX_CLOUD_FOLDER_ID = os.environ["YANDEX_CLOUD_FOLDER_ID"]
YANDEX_GPT_MODEL = os.getenv("YANDEX_GPT_MODEL", "yandexgpt")
YANDEX_GPT_MAX_TOKENS = int(os.getenv("YANDEX_GPT_MAX_TOKENS", "8000"))

FOUNDATION_MODELS_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
FOUNDATION_MODELS_ASYNC_URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completionAsync"
OPERATIONS_URL = "https://operation.api.cloud.yandex.net/operations"

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")


def _load_prompt(filename: str) -> str:
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, encoding="utf-8") as f:
        return f.read()


def _model_uri() -> str:
    return f"gpt://{YANDEX_CLOUD_FOLDER_ID}/{YANDEX_GPT_MODEL}/latest"


def _headers() -> dict:
    return {
        "Authorization": f"Api-Key {YANDEX_CLOUD_API_KEY}",
        "x-folder-id": YANDEX_CLOUD_FOLDER_ID,
        "Content-Type": "application/json",
    }


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=5, max=30),
    retry=retry_if_exception_type(httpx.HTTPError),
)
def generate_article_draft(
    topic: str,
    keywords: list,
    target_words: int = 2000,
    brand_context: Optional[str] = None,
) -> dict:
    """
    Generate a Russian B2B article draft using YandexGPT 5.
    Returns dict with body_ru, title_ru, word_count, token_usage.
    """
    logger.info(f"YandexGPT 5: generating draft for topic: {topic!r}")

    system_prompt = _load_prompt("yandex_gpt_system.txt")
    if brand_context:
        system_prompt += f"\n\nКонтекст компании:\n{brand_context}"

    keywords_str = ", ".join(keywords) if keywords else "маркетинговая аналитика, B2B"

    user_prompt = f"""Напиши экспертную статью для B2B-аудитории на тему:

**{topic}**

Требования:
- Объём: {target_words}–{int(target_words * 1.3)} слов
- Ключевые слова для органичного включения: {keywords_str}
- Структура: проблема → исследование → решение → практические выводы
- Не менее 3 конкретных примеров или кейсов
- Не менее 3 статистических данных с указанием источника
- Профессиональный тон, технические детали там, где уместно
- Заголовок H1 в начале, подзаголовки H2/H3

Возврати статью в формате JSON:
{{
  "title": "заголовок статьи",
  "body": "полный текст статьи с markdown-разметкой",
  "summary": "краткое резюме 2-3 предложения",
  "suggested_tags": ["тег1", "тег2", "тег3"],
  "meta_description": "SEO-описание до 160 символов"
}}"""

    payload = {
        "modelUri": _model_uri(),
        "completionOptions": {
            "stream": False,
            "maxTokens": str(YANDEX_GPT_MAX_TOKENS),
        },
        "messages": [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": user_prompt},
        ],
    }

    with httpx.Client(timeout=120) as client:
        resp = client.post(FOUNDATION_MODELS_URL, headers=_headers(), json=payload)

    resp.raise_for_status()
    data = resp.json()

    result_text = data["result"]["alternatives"][0]["message"]["text"]
    token_usage = data["result"].get("usage", {})

    # Parse JSON from response (YandexGPT may wrap in markdown code blocks)
    json_text = result_text.strip()
    if json_text.startswith("```"):
        lines = json_text.split("\n")
        json_text = "\n".join(lines[1:-1])

    try:
        article = json.loads(json_text)
    except json.JSONDecodeError:
        logger.warning("YandexGPT response was not valid JSON — using raw text as body")
        article = {
            "title": topic,
            "body": result_text,
            "summary": "",
            "suggested_tags": [],
            "meta_description": "",
        }

    word_count = len(article.get("body", "").split())
    logger.info(f"YandexGPT 5: draft generated — {word_count} words, "
                f"tokens: {token_usage.get('totalTokens', 'unknown')}")

    return {
        "title_ru": article.get("title", topic),
        "body_ru": article.get("body", ""),
        "summary_ru": article.get("summary", ""),
        "suggested_tags": article.get("suggested_tags", []),
        "meta_description_ru": article.get("meta_description", ""),
        "word_count_ru": word_count,
        "yandex_gpt_tokens": int(token_usage.get("totalTokens", 0)),
        "model": YANDEX_GPT_MODEL,
    }


def generate_vk_excerpt(article_body: str, article_url: str) -> str:
    """Generate a short VK-format excerpt from article body."""
    logger.info("YandexGPT 5: generating VK excerpt")

    system_prompt = _load_prompt("vk_excerpt.txt")

    payload = {
        "modelUri": _model_uri(),
        "completionOptions": {
            "stream": False,
            "maxTokens": "500",
        },
        "messages": [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": f"Статья:\n\n{article_body[:3000]}\n\nURL: {article_url}"},
        ],
    }

    with httpx.Client(timeout=30) as client:
        resp = client.post(FOUNDATION_MODELS_URL, headers=_headers(), json=payload)

    resp.raise_for_status()
    data = resp.json()
    return data["result"]["alternatives"][0]["message"]["text"].strip()


def generate_telegram_teaser(article_body: str, article_url: str) -> str:
    """Generate Telegram channel teaser (with emoji, link at end)."""
    logger.info("YandexGPT 5: generating Telegram teaser")

    system_prompt = _load_prompt("telegram_teaser.txt")

    payload = {
        "modelUri": _model_uri(),
        "completionOptions": {
            "stream": False,
            "maxTokens": "400",
        },
        "messages": [
            {"role": "system", "text": system_prompt},
            {"role": "user", "text": f"Статья:\n\n{article_body[:2000]}\n\nURL: {article_url}"},
        ],
    }

    with httpx.Client(timeout=30) as client:
        resp = client.post(FOUNDATION_MODELS_URL, headers=_headers(), json=payload)

    resp.raise_for_status()
    data = resp.json()
    return data["result"]["alternatives"][0]["message"]["text"].strip()


def test_connection() -> bool:
    """Test YandexGPT API connection."""
    try:
        result = generate_article_draft(
            topic="Тестовый запрос",
            keywords=["тест"],
            target_words=50,
        )
        logger.info(f"YandexGPT 5 connection OK — model: {result['model']}")
        return True
    except Exception as e:
        logger.error(f"YandexGPT 5 connection failed: {e}")
        return False


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="YandexGPT 5 — Russian B2B article generation")
    parser.add_argument("--test", action="store_true", help="Test API connection")
    parser.add_argument("--topic", help="Article topic in Russian")
    parser.add_argument("--keywords", help="Comma-separated Russian keywords")
    parser.add_argument("--words", type=int, default=2000, help="Target word count")
    parser.add_argument("--output", default="-", help="Output file path (- for stdout)")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    if not args.topic:
        parser.error("--topic is required")

    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()]
    result = generate_article_draft(args.topic, keywords, args.words)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        logger.info(f"Output written to {args.output}")
