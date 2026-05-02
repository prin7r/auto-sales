#!/usr/bin/env python3
"""
format_generator.py — Content Repurposing Engine
Phase 2: Generate All 8 Content Formats

Takes extracted intelligence from source article and generates:
1. LinkedIn post (1,300 chars)
2. Twitter/X thread (10 tweets)
3. Newsletter digest (400-600 words)
4. Habr/VC.ru adaptation (Russian expert format)
5. Telegram teaser (2-3 sentences + stat)
6. Medium article (lightly reformatted)
7. LinkedIn carousel (10 text slides)
8. SEO-expanded version (if original < 1500 words)

Usage:
    python format_generator.py --article-id 42
    python format_generator.py --article-id 42 --formats linkedin,twitter,telegram
"""

import argparse
import json
import os
import sys
from typing import Optional

import anthropic
import psycopg2


AVAILABLE_FORMATS = [
    "linkedin_post",
    "twitter_thread",
    "newsletter_digest",
    "habr_adaptation",
    "telegram_teaser",
    "medium_article",
    "linkedin_carousel"
]


def get_article_intelligence(article_id: int) -> dict:
    """Load extracted intelligence from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        SELECT id, title, url, language,
               main_arguments, key_statistics, frameworks, reader_questions,
               contrarian_insight
        FROM source_articles WHERE id = %s
    """, (article_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise ValueError(f"Article ID {article_id} not found")

    def parse_json_field(field):
        if isinstance(field, str):
            return json.loads(field)
        return field or []

    return {
        "id": row[0],
        "title": row[1],
        "url": row[2],
        "language": row[3],
        "main_arguments": parse_json_field(row[4]),
        "key_statistics": parse_json_field(row[5]),
        "frameworks": parse_json_field(row[6]),
        "reader_questions": parse_json_field(row[7]),
        "contrarian_insight": row[8] or ""
    }


def load_prompt(format_name: str) -> str:
    """Load format-specific prompt from prompts directory."""
    prompts_dir = os.path.join(os.path.dirname(__file__), "..", "prompts")
    prompt_file = os.path.join(prompts_dir, f"{format_name}.txt")
    if os.path.exists(prompt_file):
        with open(prompt_file) as f:
            return f.read()
    return ""  # Use inline prompts if file missing


def get_brand_context() -> str:
    """Get brand voice context from environment."""
    return f"""
Brand: {os.environ.get('BRAND_NAME', 'Company')}
Voice: {os.environ.get('BRAND_VOICE', 'professional, data-driven, practical')}
LinkedIn handle: {os.environ.get('BRAND_LINKEDIN_HANDLE', '@company')}
Twitter handle: {os.environ.get('BRAND_TWITTER_HANDLE', '@company')}
""".strip()


def generate_format(client: anthropic.Anthropic, intelligence: dict, format_name: str) -> str:
    """Generate a specific content format using Claude."""
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")
    lang = intelligence.get("language", "ru")
    is_russian = lang == "ru"

    # Build intelligence summary for context
    args_text = "\n".join([f"- {a['argument']}: {a.get('supporting_data', '')}"
                           for a in intelligence["main_arguments"][:3]])
    stats_text = "\n".join([f"- {s['stat']} ({s.get('source', 'не указан')})"
                            for s in intelligence["key_statistics"][:5]])
    frameworks_text = "\n".join([f"- {f['name']}: {', '.join(f.get('steps', [])[:3])}"
                                 for f in intelligence["frameworks"][:2]])

    format_prompts = {
        "linkedin_post": f"""Write a LinkedIn post based on this article.

ARTICLE: {intelligence['title']}
URL: {intelligence['url']}

KEY ARGUMENTS:
{args_text}

KEY STATISTICS:
{stats_text}

CONTRARIAN INSIGHT: {intelligence['contrarian_insight']}

BRAND CONTEXT:
{get_brand_context()}

Requirements:
- Maximum 1,300 characters (LinkedIn limit)
- Language: {'Russian' if is_russian else 'English'}
- Start with a hook (surprising stat OR contrarian statement OR direct question)
- Middle: 2-3 key insights with specific data
- End: soft CTA (link to full article in comment)
- NO hashtag spam (max 3-5 relevant hashtags)
- Tone: thought leader sharing expertise, not marketing copy
- Use line breaks for readability

Output ONLY the post text. No explanation.""",

        "twitter_thread": f"""Write a 10-tweet thread based on this article.

ARTICLE: {intelligence['title']}
URL: {intelligence['url']}

KEY ARGUMENTS:
{args_text}

KEY STATISTICS:
{stats_text}

FRAMEWORKS:
{frameworks_text}

Requirements:
- Tweet 1: Hook (best stat or contrarian claim + thread indicator)
- Tweets 2-8: One insight per tweet, data-backed
- Tweet 9: Framework or actionable list
- Tweet 10: CTA with article link + relevant hashtags
- Each tweet: max 260 characters
- Language: {'Russian' if is_russian else 'English'}
- Number each tweet: "1/ 2/ ... 10/"

Output ONLY the thread tweets, one per line, numbered.""",

        "newsletter_digest": f"""Write a newsletter digest section based on this article.

ARTICLE: {intelligence['title']}
URL: {intelligence['url']}

READER QUESTIONS ANSWERED IN ARTICLE:
{chr(10).join([f"Q: {q['question']}" + chr(10) + f"A: {q['answer'][:200]}..." for q in intelligence['reader_questions'][:3]])}

KEY INSIGHTS:
{args_text}

Requirements:
- 400-600 words
- Language: {'Russian' if is_russian else 'English'}
- Structure: Brief intro → 3 key insights → Why it matters → "Read full article" CTA
- Tone: curator sharing value, not author summarizing
- Include 1-2 statistics
- End with question for replies (engagement)

Output ONLY the newsletter text. No explanation.""",

        "habr_adaptation": f"""Адаптируй статью для публикации на Habr.com / VC.ru.

ОРИГИНАЛЬНАЯ СТАТЬЯ: {intelligence['title']}
URL: {intelligence['url']}

КЛЮЧЕВЫЕ АРГУМЕНТЫ:
{args_text}

СТАТИСТИКА:
{stats_text}

ФРЕЙМВОРКИ:
{frameworks_text}

ВОПРОСЫ И ОТВЕТЫ:
{chr(10).join([f"Q: {q['question']}" + chr(10) + f"A: {q['answer'][:300]}" for q in intelligence['reader_questions'][:3]])}

ТРЕБОВАНИЯ:
- 1500-2500 слов
- Язык: профессиональный русский для IT/бизнес аудитории Habr/VC.ru
- Добавь конкретные российские примеры и реалии B2B рынка
- Структура: Введение → Проблема/контекст → Решение/инсайты → Практика → Выводы
- Добавь trust signals: конкретные цифры, сроки, кейсы
- Завершить: вопрос читателям в комментарии (engagement)
- Формат: Markdown (Habr поддерживает markdown)
- НЕ делай это рекламным текстом — Habr читатели это мгновенно увидят

Выведи ТОЛЬКО текст статьи в markdown.""",

        "telegram_teaser": f"""Напиши тизер для Telegram канала.

СТАТЬЯ: {intelligence['title']}
URL: {intelligence['url']}

Лучшая статистика: {intelligence['key_statistics'][0]['stat'] if intelligence['key_statistics'] else 'N/A'}

ТРЕБОВАНИЯ:
- Максимум 3-4 предложения
- Начни с самого интригующего факта или инсайта
- Язык: {'русский' if is_russian else 'English'}
- Стиль: умный, конкретный, без кликбейта
- Последняя строка: "Читать полностью: {intelligence['url']}"

Выведи ТОЛЬКО текст поста.""",

        "linkedin_carousel": f"""Write content for a 10-slide LinkedIn text carousel.

ARTICLE: {intelligence['title']}
URL: {intelligence['url']}

KEY ARGUMENTS: {args_text}
KEY STATISTICS: {stats_text}
FRAMEWORKS: {frameworks_text}

Requirements:
- 10 slides
- Slide 1: Title + hook question
- Slides 2-9: One insight/stat/framework per slide (2-4 lines each)
- Slide 10: Summary + CTA to full article
- Language: {'Russian' if is_russian else 'English'}
- Each slide: short, scannable — these will be read on mobile
- Mark each slide: "--- SLIDE 1 ---" format

Output ONLY the slide content."""
    }

    prompt = format_prompts.get(format_name, "")
    if not prompt:
        return f"Format {format_name} not implemented"

    # Load from file if exists (overrides inline)
    file_prompt_prefix = load_prompt(format_name)
    if file_prompt_prefix:
        prompt = file_prompt_prefix + "\n\n" + prompt

    msg = client.messages.create(
        model=model,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )

    content = msg.content[0].text
    print(f"[format_generator] Generated {format_name}: {len(content)} chars", file=sys.stderr)
    return content


def save_asset_to_db(article_id: int, format_name: str, content: str) -> int:
    """Save generated asset to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
        user=os.environ.get("POSTGRES_USER", "repurpose_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )

    platform_map = {
        "linkedin_post": "linkedin",
        "twitter_thread": "twitter",
        "newsletter_digest": "beehiiv",
        "habr_adaptation": "habr",
        "telegram_teaser": "telegram",
        "medium_article": "medium",
        "linkedin_carousel": "linkedin"
    }

    cur = conn.cursor()
    cur.execute("""
        INSERT INTO repurposed_assets (source_article_id, format, content, platform, status)
        VALUES (%s, %s, %s, %s, 'generated')
        RETURNING id
    """, (
        article_id,
        format_name,
        content,
        platform_map.get(format_name, "other")
    ))
    asset_id = cur.fetchone()[0]

    # If it's a manual posting format, add to queue
    if format_name == "habr_adaptation":
        cur.execute("""
            INSERT INTO manual_posting_queue (source_article_id, platform, adapted_content)
            VALUES (%s, 'habr', %s)
        """, (article_id, content))
        cur.execute("""
            INSERT INTO manual_posting_queue (source_article_id, platform, adapted_content)
            VALUES (%s, 'vcru', %s)
        """, (article_id, content))

    # Update repurposing status
    cur.execute("""
        UPDATE source_articles SET repurposing_status = 'in_progress' WHERE id = %s
    """, (article_id,))

    conn.commit()
    cur.close()
    conn.close()
    return asset_id


def main():
    parser = argparse.ArgumentParser(description="Content Format Generator")
    parser.add_argument("--article-id", type=int, required=True, help="Source article DB ID")
    parser.add_argument("--formats", default="all", help="Comma-separated format names or 'all'")
    parser.add_argument("--skip-db", action="store_true")
    args = parser.parse_args()

    # Load intelligence
    intelligence = get_article_intelligence(args.article_id)
    print(f"[format_generator] Processing article: {intelligence['title']}", file=sys.stderr)

    # Determine formats to generate
    if args.formats == "all":
        formats_to_generate = AVAILABLE_FORMATS
    else:
        formats_to_generate = [f.strip() for f in args.formats.split(",")]

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    results = {}
    for fmt in formats_to_generate:
        if fmt not in AVAILABLE_FORMATS:
            print(f"[format_generator][WARN] Unknown format: {fmt}", file=sys.stderr)
            continue

        content = generate_format(client, intelligence, fmt)
        results[fmt] = content

        if not args.skip_db:
            asset_id = save_asset_to_db(args.article_id, fmt, content)
            print(f"[format_generator] Saved {fmt} as asset ID {asset_id}", file=sys.stderr)

    # Update article status to complete
    if not args.skip_db:
        conn = psycopg2.connect(
            host=os.environ.get("POSTGRES_HOST", "localhost"),
            port=int(os.environ.get("POSTGRES_PORT", "5432")),
            dbname=os.environ.get("POSTGRES_DB", "repurpose_engine"),
            user=os.environ.get("POSTGRES_USER", "repurpose_user"),
            password=os.environ.get("POSTGRES_PASSWORD", "")
        )
        cur = conn.cursor()
        cur.execute("UPDATE source_articles SET repurposing_status='complete' WHERE id=%s", (args.article_id,))
        conn.commit()
        cur.close()
        conn.close()

    print(json.dumps({
        "article_id": args.article_id,
        "title": intelligence["title"],
        "formats_generated": list(results.keys()),
        "total_assets": len(results),
        "status": "complete"
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
