"""
Content Enhancer — Claude Expert Analysis Layer
Adds analytical frameworks, statistical citations, and expert depth
to YandexGPT 5 Russian drafts that YandexGPT doesn't produce natively.
"""

import os
import json
import logging
from typing import Optional
import anthropic
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [CONTENT_ENHANCER] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "russian_stack")
POSTGRES_USER = os.getenv("POSTGRES_USER", "russia")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), "..", "prompts")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _load_prompt(filename: str) -> str:
    path = os.path.join(PROMPTS_DIR, filename)
    with open(path, encoding="utf-8") as f:
        return f.read()


def enhance_russian_draft(
    draft: dict,
    topic_context: Optional[str] = None,
    article_id: Optional[int] = None,
) -> dict:
    """
    Enhance YandexGPT draft with:
    - Analytical frameworks (specific models: MECE, BCG matrix, etc.)
    - Real statistical citations with sources
    - B2B analytics specific depth
    - Problem-solution-outcome structure validation
    - Expert conclusion with next steps
    """
    logger.info(f"Claude enhancing draft: {draft.get('title_ru', 'untitled')!r}")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    system_prompt = _load_prompt("claude_expert_layer.txt")

    user_message = f"""Доработай эту статью на русском языке, добавив:

1. **Аналитические фреймворки** — конкретные модели (MECE, JTBD, ROAS-matrix, атрибуция по воронке) с объяснением применения
2. **Статистические данные** — реальные цифры из исследований Forrester, Gartner, McKinsey, Data Insight (российский рынок) с указанием источника и года
3. **B2B-специфику** — кейсы из enterprise-сегмента, ROI-расчёты, интеграция с CRM/CDP
4. **Структура problem → investigation → solution → outcome** — убедись, что каждый раздел следует этой логике
5. **Экспертное заключение** — конкретные следующие шаги для читателя, ЧТО именно делать завтра

НЕ МЕНЯЙ:
- Общую структуру статьи
- Тон и стиль
- Примеры, уже присутствующие в тексте

ИСХОДНАЯ СТАТЬЯ:
Заголовок: {draft.get('title_ru', '')}

{draft.get('body_ru', '')}

{f"Контекст темы: {topic_context}" if topic_context else ""}

Верни улучшенную статью в формате JSON:
{{
  "title_ru": "заголовок (можно улучшить)",
  "body_ru": "полный улучшенный текст с markdown",
  "expert_additions": ["фреймворк 1", "статистика 1", ...],
  "citations": [{{"source": "...", "stat": "...", "year": 2024}}],
  "word_count_enhancement": "approximate words added"
}}"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=8000,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )

    response_text = message.content[0].text.strip()
    claude_tokens = message.usage.input_tokens + message.usage.output_tokens

    # Parse JSON
    json_text = response_text
    if json_text.startswith("```"):
        lines = json_text.split("\n")
        json_text = "\n".join(lines[1:-1])

    try:
        enhanced = json.loads(json_text)
    except json.JSONDecodeError:
        logger.warning("Claude response not valid JSON — using draft body with enhancement appended")
        enhanced = {
            "title_ru": draft.get("title_ru", ""),
            "body_ru": response_text,
            "expert_additions": [],
            "citations": [],
        }

    # Merge with original draft fields
    result = {**draft}
    result["title_ru"] = enhanced.get("title_ru", draft.get("title_ru", ""))
    result["body_ru"] = enhanced.get("body_ru", draft.get("body_ru", ""))
    result["word_count_ru"] = len(result["body_ru"].split())
    result["claude_tokens"] = claude_tokens
    result["expert_additions"] = enhanced.get("expert_additions", [])
    result["citations"] = enhanced.get("citations", [])

    logger.info(f"Claude enhanced: {result['word_count_ru']} words, "
                f"added {len(result['expert_additions'])} expert elements, "
                f"tokens used: {claude_tokens}")

    # Update DB if article_id provided
    if article_id:
        try:
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE articles
                           SET body_ru = %s, title_ru = %s, word_count_ru = %s,
                               claude_tokens = %s
                           WHERE id = %s""",
                        (result["body_ru"], result["title_ru"],
                         result["word_count_ru"], claude_tokens, article_id),
                    )
        except Exception as e:
            logger.warning(f"DB update failed (non-fatal): {e}")

    return result


def generate_english_adaptation(draft: dict, article_id: Optional[int] = None) -> dict:
    """
    Adapt Russian article to English for global audience.
    NOT a translation — a content-equivalent rewrite for EN readers.
    """
    logger.info(f"Claude EN adaptation: {draft.get('title_ru', 'untitled')!r}")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    system_prompt = _load_prompt("english_adaptation.txt")

    user_message = f"""Адаптируй эту русскую статью для глобальной англоязычной аудитории.

ВАЖНО: это не перевод. Это content-equivalent rewrite:
- Рос. специфику (Habr, VC.ru, Яндекс.Метрика, рублёвые цифры) замени на глобальные аналоги
- Российские кейсы адаптируй в универсальные кейсы (или удали, заменив глобальной статистикой)
- Тон: international B2B analytics publication (MIT Sloan Management Review level)
- Длина: 60–80% от исходной русской статьи
- Habr→Medium, VC.ru→LinkedIn Articles, Яндекс→Google/HubSpot

ИСХОДНАЯ СТАТЬЯ (Russian):
Заголовок: {draft.get('title_ru', '')}

{draft.get('body_ru', '')}

Верни JSON:
{{
  "title_en": "English title",
  "body_en": "Full English article in markdown",
  "meta_description_en": "SEO description under 160 chars",
  "slug_en": "url-friendly-slug",
  "tags_en": ["tag1", "tag2", "tag3"]
}}"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=6000,
        messages=[{"role": "user", "content": user_message}],
        system=system_prompt,
    )

    response_text = message.content[0].text.strip()
    json_text = response_text
    if json_text.startswith("```"):
        lines = json_text.split("\n")
        json_text = "\n".join(lines[1:-1])

    try:
        en_data = json.loads(json_text)
    except json.JSONDecodeError:
        en_data = {"title_en": draft.get("title_ru", ""), "body_en": response_text}

    result = {**draft}
    result["title_en"] = en_data.get("title_en", "")
    result["body_en"] = en_data.get("body_en", "")
    result["meta_description_en"] = en_data.get("meta_description_en", "")
    result["slug_en"] = en_data.get("slug_en", "")
    result["tags_en"] = en_data.get("tags_en", [])
    result["word_count_en"] = len(result["body_en"].split())

    logger.info(f"EN adaptation: {result['word_count_en']} words")

    if article_id:
        try:
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """UPDATE articles
                           SET body_en = %s, title_en = %s, word_count_en = %s,
                               meta_description_en = %s, slug_en = %s, tags_en = %s
                           WHERE id = %s""",
                        (result["body_en"], result["title_en"], result["word_count_en"],
                         result["meta_description_en"], result["slug_en"],
                         result["tags_en"], article_id),
                    )
        except Exception as e:
            logger.warning(f"DB update failed (non-fatal): {e}")

    return result


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Content Enhancer — Claude expert analysis layer")
    parser.add_argument("--draft-file", required=True, help="JSON file with YandexGPT draft")
    parser.add_argument("--mode", choices=["enhance", "adapt_en", "both"], default="both")
    parser.add_argument("--article-id", type=int)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    with open(args.draft_file, encoding="utf-8") as f:
        draft = json.load(f)

    if args.mode in ("enhance", "both"):
        draft = enhance_russian_draft(draft, article_id=args.article_id)

    if args.mode in ("adapt_en", "both"):
        draft = generate_english_adaptation(draft, article_id=args.article_id)

    output = json.dumps(draft, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
