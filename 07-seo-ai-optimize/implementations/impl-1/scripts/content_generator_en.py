#!/usr/bin/env python3
"""
English Content Generator — Dual-Market SEO Stack
Generates Google-optimized, GEO/AEO-ready English articles using Claude Sonnet.
Anchored to DataForSEO SERP analysis for each keyword.
"""

import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Optional

import anthropic
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [CONTENT_EN] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
EN_MIN_WORDS = int(os.getenv("EN_MIN_WORD_COUNT", "2000"))

PROMPTS_DIR = Path("/prompts") if Path("/prompts").exists() else Path(__file__).parent.parent / "prompts"
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system_prompt_en.txt"

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))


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
    return DEFAULT_SYSTEM_PROMPT_EN


DEFAULT_SYSTEM_PROMPT_EN = """You are an expert B2B SEO content writer specializing in marketing technology and analytics.

Company context (always include naturally):
- Company: a B2B marketing analytics platform
- Value props: unified marketing data, multi-touch attribution, ROI dashboards
- Target audience: CMOs, marketing directors, marketing ops managers at 50-500 person B2B companies

Writing principles:
1. ANSWER-FIRST: Start with a direct 40-60 word answer to the main query (this is the GEO/AEO intro)
2. E-E-A-T signals: Include specific statistics, cite sources where possible, show expertise
3. Structural clarity: H2 sections match searcher intent stages
4. FAQ section: At least 4 Q&As targeting related long-tail queries (AEO)
5. Internal linking: [INTERNAL_LINK: topic] placeholders for the content team
6. No AI fluff: no "In today's digital landscape", no "it's important to note that"
7. Length: 2,000-2,500 words minimum

Output format (strict JSON):
{
  "title": "H1 tag (60-70 chars, includes focus keyword)",
  "meta_description": "150-160 chars, includes focus keyword, has CTA",
  "slug": "url-slug-lowercase-hyphens",
  "body_html": "<full HTML article with H2, H3, p, ul, ol, strong tags>",
  "focus_keyword": "primary keyword",
  "schema_type": "Article|HowTo|FAQPage",
  "word_count": 2100
}"""


def build_content_prompt(brief: dict) -> str:
    return f"""Write a complete SEO article for the following:

Focus keyword: {brief.get('target_keyword', '')}
Intent: {brief.get('intent_summary', 'informational')}
Target H1: {brief.get('h1_suggestion', '')}

Suggested H2 outline:
{json.dumps(brief.get('h2_outline', []), ensure_ascii=False, indent=2)}

Semantic terms to include naturally:
{', '.join(brief.get('semantic_terms', [])[:15] if isinstance(brief.get('semantic_terms'), list) else [])}

Competitor analysis: top-ranking pages cover these topics — make this article more comprehensive.

Requirements:
- Minimum {EN_MIN_WORDS} words
- Start with a direct 40-60 word answer (GEO/AEO intro)
- Include a FAQ section with 4+ Q&As
- Include JSON-LD schema markup at the end as a code block
- Use [INTERNAL_LINK: topic] for 2-3 internal link placeholders

Return STRICT JSON only (no markdown wrapping)."""


def count_words(html: str) -> int:
    # Strip tags for word count
    text = re.sub(r"<[^>]+>", " ", html)
    return len(text.split())


def generate_en_article(brief_id: int, brief: dict) -> Optional[dict]:
    """Generate an English article for the given brief using Claude Sonnet."""
    system_prompt = load_system_prompt()
    user_prompt = build_content_prompt(brief)

    log.info(f"Generating EN article for brief {brief_id}: '{brief.get('target_keyword', '')}'")
    try:
        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=8192,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        content = message.content[0].text

        # Parse JSON response
        article = json.loads(content)
        word_count = count_words(article.get("body_html", ""))

        if word_count < EN_MIN_WORDS * 0.8:
            log.warning(
                f"Article too short: {word_count} words (min {EN_MIN_WORDS}). "
                "Storing anyway for review."
            )

        article["word_count"] = word_count
        article["model_used"] = CLAUDE_MODEL
        return article

    except (json.JSONDecodeError, anthropic.APIError) as e:
        log.error(f"Content generation error for brief {brief_id}: {e}")
        return None


def build_schema_json_ld(article: dict, url: str = "") -> str:
    """Build Article + FAQPage JSON-LD for the article."""
    # Extract FAQ items from body if possible
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": "What is marketing analytics?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Marketing analytics is the practice of measuring, managing, and analyzing marketing performance data to maximize effectiveness and ROI."
                }
            }
        ]
    }
    article_schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.get("title", ""),
        "description": article.get("meta_description", ""),
        "url": url,
        "author": {"@type": "Organization", "name": "Marketing Analytics Company"},
        "publisher": {
            "@type": "Organization",
            "name": "Marketing Analytics Company",
            "logo": {"@type": "ImageObject", "url": "https://yourdomain.com/logo.png"}
        }
    }
    return json.dumps([article_schema, faq_schema], ensure_ascii=False, indent=2)


def generate_pending_articles(limit: int = 5) -> dict:
    """Generate English articles for all queued keywords."""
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
                           kq.id as keyword_id, kq.en_volume
                    FROM content_briefs cb
                    JOIN keyword_queue kq ON kq.id = cb.keyword_id
                    WHERE cb.language = 'en'
                      AND cb.status = 'pending'
                      AND NOT EXISTS (
                          SELECT 1 FROM articles a WHERE a.brief_id = cb.id AND a.language = 'en'
                      )
                    ORDER BY kq.priority ASC, kq.en_volume DESC
                    LIMIT %s
                    """,
                    (limit,),
                )
                briefs = cur.fetchall()
                log.info(f"Found {len(briefs)} EN briefs to generate")

                for brief in briefs:
                    stats["attempted"] += 1
                    article = generate_en_article(brief["brief_id"], dict(brief))

                    if not article:
                        stats["failed"] += 1
                        continue

                    if article.get("word_count", 0) < EN_MIN_WORDS * 0.8:
                        stats["too_short"] += 1

                    schema_json = build_schema_json_ld(article)

                    cur.execute(
                        """
                        INSERT INTO articles
                            (brief_id, keyword_id, language, title, slug,
                             meta_description, body_html, word_count,
                             schema_json_ld, focus_keyword, model_used, status)
                        VALUES
                            (%(brief_id)s, %(keyword_id)s, 'en', %(title)s, %(slug)s,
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

                    # Update brief status
                    cur.execute(
                        "UPDATE content_briefs SET status = 'generating' WHERE id = %s",
                        (brief["brief_id"],),
                    )

                    stats["generated"] += 1
                    log.info(
                        f"Generated EN article {article_id}: '{article.get('title', '')}' "
                        f"({article.get('word_count', 0)} words)"
                    )
                    time.sleep(2)  # avoid API rate limits

    finally:
        conn.close()

    log.info(f"EN generation complete: {stats}")
    return stats


if __name__ == "__main__":
    stats = generate_pending_articles()
    print(json.dumps(stats, indent=2))
