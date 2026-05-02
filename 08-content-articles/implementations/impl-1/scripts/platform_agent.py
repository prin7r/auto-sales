"""
Platform Agent — Tier 2 pipeline, Step 3
Takes a written article and generates platform-specific format variants:
- LinkedIn post (1,300 chars)
- Twitter/X thread (10 tweets)
- Beehiiv newsletter intro
- Telegram teaser
- Medium canonical intro
- Habr/VC.ru adaptation brief (for manual queue)
"""

import os
import json
import logging
from pathlib import Path
import anthropic

logging.basicConfig(level=logging.INFO, format="%(asctime)s [PLATFORM_AGENT] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt(name: str) -> str:
    path = PROMPTS_DIR / name
    return path.read_text(encoding="utf-8") if path.exists() else ""


def generate_all_formats(article: dict, language: str = "en") -> dict:
    """
    Generate all 6 platform formats from an article in a single Claude call.
    Returns a dict with each format keyed by asset_type.
    """
    logger.info(f"Generating platform formats for: {article.get('title', 'untitled')} (lang={language})")

    brand_voice = load_prompt("brand_voice.txt")
    formatter_prompt = load_prompt("platform_formatter.txt")

    body = article.get("body_en") or article.get("body_ru") or article.get("body", "")
    title = article.get("title", "")

    if language == "ru":
        body = article.get("body_ru") or body

    # Truncate body if very long
    body_preview = body[:6000]

    user_content = f"""Generate 6 platform-specific content assets from this B2B article.

ARTICLE TITLE: {title}
LANGUAGE: {language}
ARTICLE BODY (first 6,000 chars):
{body_preview}

KEY ARGUMENTS:
{json.dumps(article.get('key_arguments', []), ensure_ascii=False, indent=2)}

KEY STATISTICS:
{json.dumps(article.get('statistics_used', []), ensure_ascii=False, indent=2)}

{formatter_prompt}

Generate ALL of the following formats. Return as JSON:
{{
  "linkedin_post": "Professional post, 1,100-1,300 chars. Hook in line 1. 3-5 insights. Call to action. No hashtag spam (max 3 relevant hashtags).",
  "twitter_thread": ["Tweet 1 (hook)", "Tweet 2", "Tweet 3", "Tweet 4", "Tweet 5", "Tweet 6", "Tweet 7", "Tweet 8", "Tweet 9", "Tweet 10 (CTA + link)"],
  "newsletter_digest": "Email digest version: subject line + 200-word summary with key takeaways. Conversational tone.",
  "telegram_teaser": "Short teaser for Telegram channel, 150-280 chars. Key stat or insight + link placeholder [LINK].",
  "medium_intro": "First 200 words for Medium canonical post. Same hook as LinkedIn but adapted for long-form reading.",
  "habr_vcru_brief": "Brief for manual Habr/VC.ru post: suggested section/category, 3 relevant tags, key technical angle to emphasize for Russian tech audience."
}}"""

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        system=brand_voice,
        messages=[{"role": "user", "content": user_content}],
    )

    raw = message.content[0].text

    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        formats = json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse platform formats JSON")
        formats = {"raw_response": raw}

    # Convert twitter_thread list to single string if needed
    if isinstance(formats.get("twitter_thread"), list):
        formats["twitter_thread_raw"] = formats["twitter_thread"]
        formats["twitter_thread"] = "\n\n".join(
            [f"{i+1}/{len(formats['twitter_thread_raw'])} {t}"
             for i, t in enumerate(formats["twitter_thread_raw"])]
        )

    logger.info(f"Generated {len(formats)} platform formats")
    return formats


def validate_formats(formats: dict) -> dict:
    """Check character limits and flag issues."""
    issues = []

    linkedin = formats.get("linkedin_post", "")
    if len(linkedin) > 1300:
        issues.append(f"LinkedIn post too long: {len(linkedin)} chars (max 1300)")
    elif len(linkedin) < 300:
        issues.append(f"LinkedIn post too short: {len(linkedin)} chars (min 300)")

    telegram = formats.get("telegram_teaser", "")
    if len(telegram) > 280:
        issues.append(f"Telegram teaser too long: {len(telegram)} chars (max 280)")

    if issues:
        logger.warning(f"Format validation issues: {issues}")

    formats["_validation_issues"] = issues
    formats["_is_valid"] = len(issues) == 0
    return formats


def run_platform(article: dict, language: str = "en") -> dict:
    """Full platform formatting pipeline."""
    formats = generate_all_formats(article, language)
    formats = validate_formats(formats)
    formats["article_title"] = article.get("title", "")
    formats["language"] = language
    return formats


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Platform Agent — format article for all channels")
    parser.add_argument("--article-file", help="JSON from writing_agent.py (stdin if omitted)")
    parser.add_argument("--language", default="en", choices=["en", "ru"])
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.article_file:
        with open(args.article_file, encoding="utf-8") as f:
            article = json.load(f)
    else:
        article = json.loads(sys.stdin.read())

    result = run_platform(article, args.language)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
