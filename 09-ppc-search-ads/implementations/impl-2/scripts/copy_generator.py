"""
RSA Copy Generator
Generates Responsive Search Ad headlines + descriptions using Claude.
15 headlines × 4 descriptions × 3 personas for both Google Ads and Yandex.Direct.
Output: paused RSA ads ready for human review.
"""

import os
import json
import logging
from typing import Optional, List
import anthropic
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [COPY_GEN] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_CHANNEL_COPY = os.getenv("SLACK_CHANNEL_COPY", "#ppc-copy-review")
PRODUCT_DESCRIPTION = os.getenv(
    "COPY_PRODUCT_DESCRIPTION",
    "B2B marketing analytics platform that helps companies measure ROI of all marketing channels"
)
PERSONAS = [p.strip() for p in os.getenv("COPY_PERSONAS", "CMO,Head of Marketing,Marketing Analyst").split(",")]

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def generate_rsa_copy(
    product: str,
    personas: List[str],
    platform: str = "google",
    language: str = "en",
) -> List[dict]:
    """
    Generate RSA headlines and descriptions for each persona.
    platform: 'google' (30 char headline limit) or 'yandex' (35 char limit)
    Returns list of {persona, headlines: [...], descriptions: [...]}
    """
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    headline_limit = 30 if platform == "google" else 35
    description_limit = 90 if platform == "google" else 81

    lang_instruction = "Write in Russian." if language == "ru" else "Write in English."

    all_copy = []
    for persona in personas:
        logger.info(f"Generating copy for persona: {persona} ({platform})")

        prompt = f"""You are an expert PPC copywriter for B2B SaaS products.

Product: {product}
Target persona: {persona}
Platform: {"Google Ads RSA" if platform == "google" else "Yandex.Direct"}
{lang_instruction}

Generate RSA ad copy for this persona. Requirements:
- Headlines: exactly 5 headlines, max {headline_limit} characters each (INCLUDING spaces)
- Descriptions: exactly 4 descriptions, max {description_limit} characters each
- Headlines should focus on: key benefit, feature, proof point, CTA variation, problem statement
- Descriptions should focus on: value prop, social proof, specific features, differentiation
- Be specific and concrete — no generic SaaS marketing language
- Each headline and description should work independently (RSA rotates them)
- Include at least 1 headline with a number/stat (e.g., "Save 40% on Ad Spend")

Return JSON:
{{
  "persona": "{persona}",
  "platform": "{platform}",
  "language": "{language}",
  "headlines": [
    {{"text": "Headline 1", "char_count": 12}},
    {{"text": "Headline 2", "char_count": 15}},
    {{"text": "Headline 3", "char_count": 20}},
    {{"text": "Headline 4", "char_count": 18}},
    {{"text": "Headline 5", "char_count": 25}}
  ],
  "descriptions": [
    {{"text": "Description 1", "char_count": 85}},
    {{"text": "Description 2", "char_count": 90}},
    {{"text": "Description 3", "char_count": 78}},
    {{"text": "Description 4", "char_count": 82}}
  ]
}}"""

        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text.strip()
        json_text = response_text
        if json_text.startswith("```"):
            lines = json_text.split("\n")
            json_text = "\n".join(lines[1:-1])

        try:
            copy_data = json.loads(json_text)
            # Validate character limits
            headlines = copy_data.get("headlines", [])
            descriptions = copy_data.get("descriptions", [])

            validated_headlines = []
            for h in headlines:
                text = h.get("text", "")
                if len(text) > headline_limit:
                    logger.warning(f"Headline truncated: '{text}' ({len(text)} chars > {headline_limit})")
                    text = text[:headline_limit]
                validated_headlines.append({"text": text, "char_count": len(text)})

            validated_descriptions = []
            for d in descriptions:
                text = d.get("text", "")
                if len(text) > description_limit:
                    logger.warning(f"Description truncated: '{text[:40]}...' ({len(text)} chars > {description_limit})")
                    text = text[:description_limit]
                validated_descriptions.append({"text": text, "char_count": len(text)})

            copy_data["headlines"] = validated_headlines
            copy_data["descriptions"] = validated_descriptions
            all_copy.append(copy_data)

        except json.JSONDecodeError:
            logger.error(f"Failed to parse Claude copy response for persona {persona}")
            all_copy.append({
                "persona": persona,
                "platform": platform,
                "language": language,
                "error": "parse_failed",
                "raw_response": response_text[:500],
            })

    return all_copy


def save_copy_to_db(copy_variants: List[dict], platform: str) -> List[int]:
    """Save generated copy to PostgreSQL for review tracking."""
    record_ids = []
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for variant in copy_variants:
                if "error" in variant:
                    continue
                headlines = [h["text"] for h in variant.get("headlines", [])]
                descriptions = [d["text"] for d in variant.get("descriptions", [])]

                cur.execute(
                    """INSERT INTO rsa_copy
                       (platform, persona, headline_1, headline_2, headline_3, headline_4, headline_5,
                        description_1, description_2, description_3, description_4, generation_model, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending_review')
                       RETURNING id""",
                    (
                        platform, variant.get("persona"),
                        headlines[0] if len(headlines) > 0 else None,
                        headlines[1] if len(headlines) > 1 else None,
                        headlines[2] if len(headlines) > 2 else None,
                        headlines[3] if len(headlines) > 3 else None,
                        headlines[4] if len(headlines) > 4 else None,
                        descriptions[0] if len(descriptions) > 0 else None,
                        descriptions[1] if len(descriptions) > 1 else None,
                        descriptions[2] if len(descriptions) > 2 else None,
                        descriptions[3] if len(descriptions) > 3 else None,
                        CLAUDE_MODEL,
                    ),
                )
                record_id = cur.fetchone()[0]
                record_ids.append(record_id)

    logger.info(f"Saved {len(record_ids)} copy variants to PostgreSQL")
    return record_ids


def send_slack_copy_review(copy_variants: List[dict], platform: str, record_ids: List[int]) -> None:
    """Send Slack notification with copy for human review."""
    if not SLACK_WEBHOOK_URL:
        return

    lines = [
        f"*✍️ New RSA Copy Generated — {platform.upper()}*",
        f"Ready for review: {len(copy_variants)} persona variants",
        "",
    ]

    for i, variant in enumerate(copy_variants):
        if "error" in variant:
            continue
        persona = variant.get("persona", "")
        headlines = [h["text"] for h in variant.get("headlines", [])]
        descriptions = [d["text"] for d in variant.get("descriptions", [])]
        db_id = record_ids[i] if i < len(record_ids) else "?"

        lines += [
            f"*{persona}* (DB ID: {db_id}):",
            f"  Headlines: `{' | '.join(headlines[:3])}`",
            f"  Descriptions: `{descriptions[0][:60]}...`",
            "",
        ]

    lines += [
        "To upload as paused ads:",
        f"`python3 scripts/rsa_uploader.py --platform {platform} --approve-all`",
        "",
        "To review full copy in DB:",
        "`SELECT persona, headline_1, headline_2, headline_3, description_1 FROM rsa_copy WHERE status = 'pending_review';`",
    ]

    payload = {"text": "\n".join(lines), "channel": SLACK_CHANNEL_COPY}
    with httpx.Client(timeout=10) as client:
        client.post(SLACK_WEBHOOK_URL, json=payload)


def run_weekly_copy_generation() -> dict:
    """
    Full weekly copy generation run:
    1. Generate RSA copy for all personas × both platforms
    2. Save to DB
    3. Send Slack review notification
    """
    logger.info("=== Weekly RSA Copy Generation START ===")

    all_results = {}

    for platform, language in [("google", "en"), ("yandex", "ru")]:
        logger.info(f"Generating copy for {platform} in {language}...")
        variants = generate_rsa_copy(
            product=PRODUCT_DESCRIPTION,
            personas=PERSONAS,
            platform=platform,
            language=language,
        )
        record_ids = save_copy_to_db(variants, platform)
        send_slack_copy_review(variants, platform, record_ids)

        all_results[platform] = {
            "variants_generated": len(variants),
            "saved_to_db": len(record_ids),
        }

    logger.info(f"=== Weekly RSA Copy Generation COMPLETE: {all_results} ===")
    return all_results


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="RSA Copy Generator")
    parser.add_argument("--product", help="Product description override")
    parser.add_argument("--personas", help="Comma-separated personas override")
    parser.add_argument("--platform", choices=["google", "yandex", "both"], default="both")
    parser.add_argument("--language", choices=["en", "ru"], default="en")
    parser.add_argument("--run-weekly", action="store_true")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.product:
        PRODUCT_DESCRIPTION = args.product
    if args.personas:
        PERSONAS = [p.strip() for p in args.personas.split(",")]

    if args.run_weekly:
        result = run_weekly_copy_generation()
    else:
        platforms = ["google", "yandex"] if args.platform == "both" else [args.platform]
        all_variants = []
        for platform in platforms:
            variants = generate_rsa_copy(PRODUCT_DESCRIPTION, PERSONAS, platform, args.language)
            all_variants.extend(variants)
        result = {"variants": all_variants}

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
