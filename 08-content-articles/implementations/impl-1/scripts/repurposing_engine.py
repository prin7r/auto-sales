"""
Repurposing Engine — Tier 3
Triggered by WordPress webhook on article publish.
Extracts structured intelligence from any article and generates 6+ derivative assets.
Works on both new articles and existing content library (retroactive repurposing).
"""

import os
import json
import logging
from typing import Optional
import anthropic
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [REPURPOSING_ENGINE] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def load_prompt(name: str) -> str:
    p = PROMPTS_DIR / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


def extract_content_intelligence(article_body: str, article_title: str, language: str = "en") -> dict:
    """
    Extract structured intelligence from any article using Claude.
    Returns a rich dict with arguments, statistics, frameworks, Q&As, contrarian insight.
    """
    logger.info(f"Extracting intelligence from article: {article_title!r}")

    extractor_prompt = load_prompt("repurposing_extractor.txt")
    brand_voice = load_prompt("brand_voice.txt")

    user_content = f"""Extract structured intelligence from this article for multi-format repurposing.

ARTICLE TITLE: {article_title}
LANGUAGE: {language}

ARTICLE BODY:
{article_body[:8000]}

{extractor_prompt}

Return JSON with exactly these keys:
{{
  "main_arguments": ["argument 1 (1-2 sentences)", "argument 2", "argument 3"],
  "statistics": [
    {{"stat": "X% of companies...", "source": "source name/year", "impact": "why this matters"}}
  ],
  "frameworks": [
    {{"name": "Framework Name", "steps": ["step 1", "step 2", "step 3"], "description": "one-liner"}}
  ],
  "qa_pairs": [
    {{"question": "How do you...", "answer": "concise answer 2-3 sentences"}}
  ],
  "contrarian_insight": "One surprising or counterintuitive finding from the article",
  "pull_quotes": ["quote 1 suitable for image overlay", "quote 2"],
  "action_items": ["specific action 1", "specific action 2", "specific action 3", "specific action 4", "specific action 5"]
}}"""

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=3000,
        system=brand_voice,
        messages=[{"role": "user", "content": user_content}],
    )

    raw = message.content[0].text
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        intel = json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse intelligence JSON")
        intel = {"raw": raw}

    logger.info(f"Extracted: {len(intel.get('statistics', []))} stats, "
                f"{len(intel.get('frameworks', []))} frameworks, "
                f"{len(intel.get('qa_pairs', []))} Q&As")
    return intel


def generate_repurposed_assets(
    article_title: str,
    article_url: str,
    intel: dict,
    language: str = "en",
) -> dict:
    """
    Generate all 6 repurposed format variants from extracted intelligence.
    Single Claude call for efficiency.
    """
    logger.info(f"Generating repurposed assets for: {article_title!r}")

    brand_voice = load_prompt("brand_voice.txt")

    # Format intelligence for prompt
    stats_text = "\n".join([
        f"- {s['stat']} ({s.get('source', 'source')})"
        for s in intel.get("statistics", [])[:6]
    ])
    args_text = "\n".join([f"- {a}" for a in intel.get("main_arguments", [])[:3]])
    framework = intel.get("frameworks", [{}])[0]
    contrarian = intel.get("contrarian_insight", "")
    pull_quotes = intel.get("pull_quotes", [])
    action_items = intel.get("action_items", [])

    lang_note = "Write in Russian." if language == "ru" else "Write in English."

    user_content = f"""Create 6 repurposed content assets from this article's intelligence.

ARTICLE: {article_title}
URL: {article_url}
LANGUAGE: {lang_note}

KEY ARGUMENTS:
{args_text}

TOP STATISTICS:
{stats_text}

BEST FRAMEWORK: {framework.get('name', '')} — {framework.get('description', '')}
Steps: {', '.join(framework.get('steps', []))}

CONTRARIAN INSIGHT: {contrarian}

PULL QUOTES:
{chr(10).join(['- ' + q for q in pull_quotes[:2]])}

ACTION ITEMS:
{chr(10).join(['- ' + a for a in action_items[:5]])}

Generate these 6 assets. Return JSON:
{{
  "linkedin_post": "B2B LinkedIn post. Hook with the most surprising stat. 3 insights from arguments. End with a question. 1,000-1,200 chars. 2-3 hashtags only.",

  "twitter_thread": [
    "Thread intro tweet with biggest stat (hook)",
    "Tweet 2: argument 1",
    "Tweet 3: argument 2",
    "Tweet 4: argument 3",
    "Tweet 5: the framework name and 3-step summary",
    "Tweet 6: contrarian insight",
    "Tweet 7: stat + implication",
    "Tweet 8: action item 1-2",
    "Tweet 9: action item 3-5",
    "Tweet 10: summary + full article link placeholder [ARTICLE_URL]"
  ],

  "newsletter_digest": {{
    "subject": "email subject line (50 chars max)",
    "preview": "preview text (90 chars max)",
    "body_html": "Full newsletter digest HTML: intro paragraph + key insights as bullet list + one framework + 5 action items + link to full article"
  }},

  "telegram_quote_card": "Best pull quote for Telegram. 120-200 chars. No hashtags. Ends with source attribution.",

  "telegram_stat_card": "Top statistic formatted for Telegram. Stat + brief why it matters. Link: [ARTICLE_URL]. 150-220 chars.",

  "habr_vcru_brief": {{
    "recommended_section": "Habr section or VC.ru column (e.g. 'Маркетинг' on VC.ru or 'Блог' on Habr)",
    "suggested_tags": ["tag1", "tag2", "tag3"],
    "habr_intro": "First 200 words of article adapted for Habr technical audience — more technical, precise language",
    "vcru_intro": "First 150 words adapted for VC.ru business audience — more business/growth framing"
  }}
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
        assets = json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse repurposed assets JSON")
        assets = {"raw": raw}

    # Replace article URL placeholder
    def replace_url(obj):
        if isinstance(obj, str):
            return obj.replace("[ARTICLE_URL]", article_url)
        elif isinstance(obj, list):
            return [replace_url(i) for i in obj]
        elif isinstance(obj, dict):
            return {k: replace_url(v) for k, v in obj.items()}
        return obj

    assets = replace_url(assets)
    logger.info(f"Generated {len(assets)} repurposed asset types")
    return assets


def run_repurposing(
    article_body: str,
    article_title: str,
    article_url: str,
    language: str = "en",
    article_id: Optional[str] = None,
) -> dict:
    """
    Full repurposing pipeline for one article.
    Step 1: Extract intelligence
    Step 2: Generate 6 asset formats
    Returns complete result dict ready for distribution.
    """
    logger.info(f"Starting repurposing pipeline: {article_title!r}")

    intel = extract_content_intelligence(article_body, article_title, language)
    assets = generate_repurposed_assets(article_title, article_url, intel, language)

    return {
        "article_id": article_id,
        "article_title": article_title,
        "article_url": article_url,
        "language": language,
        "intelligence": intel,
        "assets": assets,
    }


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Repurposing Engine — Tier 3")
    parser.add_argument("--title", required=True, help="Article title")
    parser.add_argument("--url", required=True, help="Published article URL")
    parser.add_argument("--body-file", help="File containing article body (stdin if omitted)")
    parser.add_argument("--language", default="en", choices=["en", "ru"])
    parser.add_argument("--article-id", help="PostgreSQL article UUID")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.body_file:
        with open(args.body_file, encoding="utf-8") as f:
            body = f.read()
    else:
        body = sys.stdin.read()

    result = run_repurposing(body, args.title, args.url, args.language, args.article_id)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
