"""
Writing Agent — Tier 2 pipeline, Step 2
Takes a research brief and generates a full article using Claude Sonnet.
Supports EN and RU (via YandexGPT 5 + Claude expert layer).
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional
import anthropic
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO, format="%(asctime)s [WRITING_AGENT] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
YANDEX_GPT_API_KEY = os.getenv("YANDEX_GPT_API_KEY", "")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID", "")
YANDEX_GPT_MODEL = os.getenv("YANDEX_GPT_MODEL", "yandexgpt/latest")

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt(name: str) -> str:
    path = PROMPTS_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=15))
def generate_article_claude(
    topic: str,
    research_brief: dict,
    tier: int = 2,
    language: str = "en",
    word_count_target: int = 2000,
) -> dict:
    """Generate a full article using Claude Sonnet with brand voice."""
    logger.info(f"Generating {language} article with Claude: {topic!r} (tier={tier})")

    brand_voice = load_prompt("brand_voice.txt")
    writing_prompt = load_prompt("tier2_writing.txt" if language == "en" else "tier2_writing_ru.txt")

    stats = research_brief.get("perplexity", {}).get("statistics", [])
    case_studies = research_brief.get("perplexity", {}).get("case_studies", [])
    unique_angles = research_brief.get("perplexity", {}).get("unique_angles", [])
    top_competitor = research_brief.get("competitive_landscape", {}).get("top_articles", [{}])[0]

    user_content = f"""Write a {word_count_target}-word expert article for a B2B marketing analytics company blog.

TOPIC: {topic}
LANGUAGE: {language}
TIER: {tier} ({'pillar — comprehensive, 3,000-5,000 words' if tier == 1 else 'cluster — focused, 1,500-2,500 words'})

RESEARCH BRIEF:
Key Statistics (use at least 4):
{json.dumps(stats[:8], ensure_ascii=False, indent=2)}

Case Studies:
{json.dumps(case_studies[:4], ensure_ascii=False, indent=2)}

Unique Angles to Cover:
{json.dumps(unique_angles[:5], ensure_ascii=False, indent=2)}

Top Competing Article:
Title: {top_competitor.get('title', 'N/A')}
Shares: {top_competitor.get('total_shares', 0):,}
(Write something more valuable — deeper analysis, more actionable)

{writing_prompt}

OUTPUT FORMAT (JSON):
{{
  "title": "SEO-optimized title",
  "meta_description": "155 char max",
  "body": "Full article in markdown with H2/H3 headers",
  "key_arguments": ["argument 1", "argument 2", "argument 3"],
  "statistics_used": ["stat 1", "stat 2"],
  "word_count": 2000,
  "seo_keywords": ["primary kw", "secondary kw 1", "secondary kw 2"]
}}"""

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=8192,
        system=brand_voice,
        messages=[{"role": "user", "content": user_content}],
    )

    raw = message.content[0].text

    # Parse JSON from response
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        article = json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("Could not parse JSON response, returning raw")
        article = {"title": topic, "body": raw, "word_count": len(raw.split())}

    logger.info(f"Claude article generated: {article.get('word_count', '?')} words")
    return article


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=15))
def generate_russian_draft_yandexgpt(topic: str, research_brief: dict) -> str:
    """Generate primary Russian draft using YandexGPT 5."""
    if not YANDEX_GPT_API_KEY:
        logger.warning("YANDEX_GPT_API_KEY not set, skipping YandexGPT generation")
        return ""

    logger.info(f"Generating Russian draft with YandexGPT 5: {topic!r}")

    ru_prompt = load_prompt("tier2_writing_ru.txt")
    stats = research_brief.get("perplexity", {}).get("statistics", [])

    prompt_text = f"""Напишите экспертную статью для блога B2B-компании в сфере маркетинговой аналитики.

ТЕМА: {topic}
ОБЪЕМ: 1500-2500 слов

Используйте эти данные и статистику:
{json.dumps(stats[:6], ensure_ascii=False, indent=2)}

{ru_prompt}

Пишите профессионально, конкретно, с практическими примерами.
Структура: введение → 3-5 основных раздела с подзаголовками → выводы с конкретными действиями.
Избегайте общих фраз — каждый тезис должен быть подкреплен данными или примером."""

    headers = {
        "Authorization": f"Api-Key {YANDEX_GPT_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "modelUri": f"gpt://{YANDEX_FOLDER_ID}/{YANDEX_GPT_MODEL}",
        "completionOptions": {"stream": False},
        "messages": [
            {"role": "system", "text": "Вы эксперт по B2B маркетингу и маркетинговой аналитике."},
            {"role": "user", "text": prompt_text},
        ],
    }

    with httpx.Client(timeout=120) as client:
        resp = client.post(
            "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()

    data = resp.json()
    text = data["result"]["alternatives"][0]["message"]["text"]
    logger.info(f"YandexGPT 5 generated {len(text.split())} words in Russian")
    return text


def add_expert_layer_claude(
    yandexgpt_draft: str, topic: str, research_brief: dict
) -> str:
    """
    Add analytical depth, frameworks and expert citations to YandexGPT draft.
    This is the Claude 'expert layer' that elevates Russian content quality.
    """
    logger.info("Adding expert analysis layer with Claude to YandexGPT draft")

    brand_voice = load_prompt("brand_voice.txt")
    case_studies = research_brief.get("perplexity", {}).get("case_studies", [])
    unique_angles = research_brief.get("perplexity", {}).get("unique_angles", [])

    user_content = f"""You are enhancing a Russian B2B article draft with expert analytical depth.

TOPIC: {topic}

EXISTING DRAFT (from YandexGPT):
{yandexgpt_draft[:4000]}

YOUR TASK:
1. Strengthen with 2-3 analytical frameworks (give them Russian names)
2. Add 3-5 specific case studies or examples (from research below)
3. Add 2-3 contrarian or nuanced insights not in the draft
4. Improve the conclusion with 5 specific action steps
5. Preserve the Russian voice and natural prose — do NOT translate to English then back

Case studies to incorporate:
{json.dumps(case_studies[:3], ensure_ascii=False, indent=2)}

Unique angles:
{json.dumps(unique_angles[:3], ensure_ascii=False, indent=2)}

Return the IMPROVED RUSSIAN article (full text, not instructions). Keep markdown formatting."""

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=6144,
        system=brand_voice,
        messages=[{"role": "user", "content": user_content}],
    )

    enhanced = message.content[0].text
    logger.info(f"Expert layer added: {len(enhanced.split())} words total")
    return enhanced


def run_writing(
    topic: str,
    research_brief: dict,
    tier: int = 2,
    language: str = "en",
) -> dict:
    """
    Full writing pipeline for one article.
    Returns article dict with title, body, meta, and language-specific content.
    """
    logger.info(f"Starting writing pipeline: tier={tier}, language={language}, topic={topic!r}")

    result = {"topic": topic, "tier": tier, "language": language}

    if language == "en":
        word_target = 4000 if tier == 1 else 2000
        article = generate_article_claude(topic, research_brief, tier, "en", word_target)
        result.update(article)
        result["body_en"] = article.get("body", "")

    elif language == "ru":
        # Russian: YandexGPT 5 primary draft + Claude expert layer
        ru_draft = generate_russian_draft_yandexgpt(topic, research_brief)
        if ru_draft:
            enhanced_ru = add_expert_layer_claude(ru_draft, topic, research_brief)
            result["body_ru"] = enhanced_ru
            result["yandexgpt_raw"] = ru_draft
        else:
            # Fallback: Claude writes Russian directly
            logger.warning("YandexGPT unavailable, falling back to Claude for Russian")
            article = generate_article_claude(topic, research_brief, tier, "ru", 2000)
            result.update(article)
            result["body_ru"] = article.get("body", "")

    elif language == "both":
        # Generate both
        en_article = generate_article_claude(topic, research_brief, tier, "en", 2000)
        result["body_en"] = en_article.get("body", "")
        result["title"] = en_article.get("title", topic)
        result["meta_description"] = en_article.get("meta_description", "")
        result["seo_keywords"] = en_article.get("seo_keywords", [])

        ru_draft = generate_russian_draft_yandexgpt(topic, research_brief)
        if ru_draft:
            result["body_ru"] = add_expert_layer_claude(ru_draft, topic, research_brief)
        else:
            ru_article = generate_article_claude(topic, research_brief, tier, "ru", 2000)
            result["body_ru"] = ru_article.get("body", "")

    logger.info(f"Writing complete for: {topic!r}")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Writing Agent — Tier 2 pipeline")
    parser.add_argument("--topic", required=True)
    parser.add_argument("--research-file", help="JSON file from research_agent.py (stdin if omitted)")
    parser.add_argument("--tier", type=int, default=2, choices=[1, 2])
    parser.add_argument("--language", default="en", choices=["en", "ru", "both"])
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.research_file:
        with open(args.research_file, encoding="utf-8") as f:
            research_brief = json.load(f)
    else:
        import sys
        research_brief = json.loads(sys.stdin.read())

    result = run_writing(args.topic, research_brief, args.tier, args.language)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        logger.info(f"Article saved to: {args.output}")
