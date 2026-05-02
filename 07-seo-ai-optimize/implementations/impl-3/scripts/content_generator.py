#!/usr/bin/env python3
"""
content_generator.py — SEO Content Factory
Phase 3: AI Content Generation

Takes a content brief (from Airtable/PostgreSQL) and generates
a full SEO-optimized article using Claude Sonnet with:
- Answer-first intro (40-60 words for GEO)
- Q&A sections for AEO
- Statistics with citations
- Internal links from URL map
- JSON-LD schema (Article + FAQPage)

Usage:
    python content_generator.py --brief-id 42
    python content_generator.py --keyword "сквозная аналитика" --lang ru
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

import anthropic
import psycopg2


def load_system_prompt(lang: str) -> str:
    """Load the content generation system prompt."""
    prompts_dir = os.path.join(os.path.dirname(__file__), "..", "prompts")
    prompt_file = os.path.join(prompts_dir, "content_system.txt")
    if os.path.exists(prompt_file):
        with open(prompt_file) as f:
            return f.read()

    # Inline fallback system prompt
    if lang == "ru":
        return """Ты — эксперт по B2B маркетингу и аналитике данных с 10+ годами опыта.
Пишешь на русском языке для профессиональной аудитории (маркетологи, аналитики, директора по маркетингу).

ПРАВИЛА:
- Минимум 2000 слов
- Начни с answer-first параграфа (40-60 слов), который прямо отвечает на главный вопрос
- Используй конкретные данные, статистику, кейсы
- Структура: H1 → краткий ответ → оглавление → H2 секции → FAQ
- Каждая H2 секция: 300-500 слов с практическими примерами
- FAQ: 5 вопросов с ответами 100-150 слов каждый
- Тон: экспертный, но доступный; избегай воды и общих фраз
- Внутренние ссылки вставляй в формате [ANCHOR_TEXT](INTERNAL_URL)
- Выходной формат: только HTML без <!DOCTYPE> и <html> тегов"""
    else:
        return """You are a B2B marketing analytics expert with 10+ years of experience.
You write for a professional audience (marketers, data analysts, CMOs).

RULES:
- Minimum 2000 words
- Start with an answer-first paragraph (40-60 words) that directly answers the main question
- Use specific data, statistics, case studies
- Structure: H1 → brief answer → TOC → H2 sections → FAQ
- Each H2 section: 300-500 words with practical examples
- FAQ: 5 questions with 100-150 word answers each
- Tone: expert but accessible; avoid fluff and generic statements
- Internal links in format [ANCHOR_TEXT](INTERNAL_URL)
- Output format: HTML only, no <!DOCTYPE> or <html> tags"""


def load_internal_links(lang: str) -> dict[str, str]:
    """Load internal links URL map from file."""
    links_file = os.path.join(os.path.dirname(__file__), "..", f"internal_links_{lang}.json")
    if os.path.exists(links_file):
        with open(links_file) as f:
            return json.load(f)
    return {}


def get_brief_from_db(brief_id: int) -> dict:
    """Load content brief from PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        SELECT cb.keyword, cb.title_suggestion, cb.h2_outline, cb.semantic_terms,
               cb.word_count_target, cb.schema_type, cb.geo_hint, cb.meta_description
        FROM content_briefs cb
        WHERE cb.id = %s
    """, (brief_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise ValueError(f"Brief ID {brief_id} not found")

    return {
        "keyword": row[0],
        "title": row[1],
        "h2_outline": row[2] if isinstance(row[2], list) else json.loads(row[2] or "[]"),
        "semantic_terms": row[3] or [],
        "word_count_target": row[4] or 2500,
        "schema_type": row[5] or "Article",
        "geo_hint": row[6] or "",
        "meta_description": row[7] or ""
    }


def generate_article(brief: dict, lang: str = "ru") -> dict:
    """Generate full article using Claude."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    internal_links = load_internal_links(lang)
    links_context = "\n".join([f"- Topic: {k} → URL: {v}" for k, v in list(internal_links.items())[:20]])

    h2_outline = brief.get("h2_outline", [])
    outline_str = "\n".join([f"- {h}" for h in h2_outline]) if h2_outline else "Generate appropriate H2 structure"
    semantic_terms = ", ".join(brief.get("semantic_terms", [])[:20])

    user_prompt = f"""Write a comprehensive SEO article for the following brief:

KEYWORD: {brief['keyword']}
TITLE: {brief.get('title', brief['keyword'])}
TARGET WORD COUNT: {brief.get('word_count_target', 2500)}
GEO HINT (answer-first): {brief.get('geo_hint', 'Answer the main question in the first paragraph')}

H2 OUTLINE:
{outline_str}

SEMANTIC TERMS TO INCLUDE: {semantic_terms}

INTERNAL LINKS AVAILABLE (use 3-5 relevant ones):
{links_context}

REQUIREMENTS:
1. First paragraph: 40-60 words, direct answer for AI search (GEO/AEO optimization)
2. Include a FAQ section with 5 questions at the end
3. Integrate semantic terms naturally
4. Use 2-3 internal links where relevant
5. Add statistics and specific examples for B2B marketing analytics context
6. Generate JSON-LD schema for Article + FAQPage at the very end, wrapped in <script type="application/ld+json">

Output full HTML article."""

    msg = client.messages.create(
        model=model,
        max_tokens=8000,
        system=load_system_prompt(lang),
        messages=[{"role": "user", "content": user_prompt}]
    )

    content = msg.content[0].text

    # Extract JSON-LD schema if embedded
    schema_json = ""
    schema_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', content, re.DOTALL)
    if schema_match:
        schema_json = schema_match.group(1).strip()
        # Remove schema from main content (will be stored separately)
        content = content[:schema_match.start()] + content[schema_match.end():]

    # If no schema was embedded, generate one
    if not schema_json:
        schema_json = generate_schema(brief, lang)

    # Extract title from H1 if present
    title_match = re.search(r'<h1[^>]*>(.*?)</h1>', content, re.IGNORECASE | re.DOTALL)
    title = title_match.group(1) if title_match else brief.get("title", brief["keyword"])
    title = re.sub(r'<[^>]+>', '', title)

    # Count words (rough)
    word_count = len(re.sub(r'<[^>]+>', '', content).split())

    return {
        "keyword": brief["keyword"],
        "title": title,
        "content": content,
        "schema_json": schema_json,
        "meta_description": brief.get("meta_description", ""),
        "language": lang,
        "word_count": word_count,
        "generated_at": datetime.utcnow().isoformat()
    }


def generate_schema(brief: dict, lang: str) -> str:
    """Generate JSON-LD schema for Article + FAQPage."""
    wp_url = os.environ.get("WORDPRESS_URL", "https://yourdomain.com")
    if lang == "ru":
        wp_url = os.environ.get("WORDPRESS_RU_URL", wp_url)

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Article",
                "headline": brief.get("title", brief["keyword"]),
                "description": brief.get("meta_description", ""),
                "author": {
                    "@type": "Organization",
                    "name": "Marketing Analytics Team"
                },
                "publisher": {
                    "@type": "Organization",
                    "name": "Marketing Analytics Company",
                    "url": wp_url
                },
                "datePublished": datetime.utcnow().strftime("%Y-%m-%d"),
                "inLanguage": "ru-RU" if lang == "ru" else "en-US"
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f"Что такое {brief['keyword']}?" if lang == "ru" else f"What is {brief['keyword']}?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": brief.get("geo_hint", f"See our comprehensive guide on {brief['keyword']}")
                        }
                    }
                ]
            }
        ]
    }
    return json.dumps(schema, ensure_ascii=False, indent=2)


def save_article_to_db(article: dict, brief_id: int = None) -> int:
    """Save generated article to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "seo_factory"),
        user=os.environ.get("POSTGRES_USER", "seo_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO articles (keyword, title, content, schema_json, meta_description, language, word_count, brief_id, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'pending_review')
        RETURNING id
    """, (
        article["keyword"],
        article["title"],
        article["content"],
        article["schema_json"],
        article["meta_description"],
        article["language"],
        article["word_count"],
        brief_id
    ))
    article_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    print(f"[content_generator] Article saved with ID {article_id}", file=sys.stderr)
    return article_id


def main():
    parser = argparse.ArgumentParser(description="SEO Article Generator")
    parser.add_argument("--brief-id", type=int, help="Content brief ID from PostgreSQL")
    parser.add_argument("--keyword", help="Keyword to generate article for (if no brief-id)")
    parser.add_argument("--lang", default="ru", choices=["ru", "en"])
    parser.add_argument("--skip-db", action="store_true", help="Output JSON to stdout, don't save to DB")
    args = parser.parse_args()

    if args.brief_id:
        brief = get_brief_from_db(args.brief_id)
    elif args.keyword:
        brief = {
            "keyword": args.keyword,
            "title": args.keyword,
            "h2_outline": [],
            "semantic_terms": [],
            "word_count_target": 2500,
            "schema_type": "Article",
            "geo_hint": "",
            "meta_description": ""
        }
    else:
        print("[ERROR] Provide --brief-id or --keyword", file=sys.stderr)
        sys.exit(1)

    print(f"[content_generator] Generating article for: '{brief['keyword']}'", file=sys.stderr)

    article = generate_article(brief, lang=args.lang)

    if not args.skip_db:
        article_id = save_article_to_db(article, args.brief_id)
        article["db_id"] = article_id

    print(json.dumps({
        "keyword": article["keyword"],
        "title": article["title"],
        "word_count": article["word_count"],
        "language": article["language"],
        "db_id": article.get("db_id"),
        "status": "pending_review"
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
