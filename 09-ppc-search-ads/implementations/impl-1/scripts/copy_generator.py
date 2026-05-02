"""
RSA Copy Generator
Claude generates 15 headlines × 4 descriptions × 3 B2B personas.
Uploads ads as PAUSED to Google Ads + Yandex.Direct for human approval.
"""

import os
import json
import logging
from typing import List, Optional
import anthropic
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [COPY_GENERATOR] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
PRODUCT_DESCRIPTION = os.getenv("PRODUCT_DESCRIPTION", "B2B marketing analytics platform")
BRAND_NAME = os.getenv("BRAND_NAME", "YourCompany")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_APPROVAL_CHAT_ID = os.getenv("TELEGRAM_APPROVAL_CHAT_ID", "")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

# Google Ads RSA constraints
HEADLINE_MAX_CHARS = 30
DESCRIPTION_MAX_CHARS = 90

# Yandex.Direct constraints (wider)
YD_TITLE_MAX_CHARS = 56
YD_TEXT_MAX_CHARS = 81


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def generate_rsa_copy(
    personas: Optional[List[str]] = None,
    language: str = "en",
    platform: str = "google_ads",
) -> dict:
    """
    Generate RSA copy for 1-3 B2B buyer personas.
    Returns structured copy ready for API upload.
    """
    if personas is None:
        personas = [
            "CMO at B2B SaaS company (50-500 employees)",
            "Head of Marketing at e-commerce company (growth stage)",
            "Marketing Director at fintech startup",
        ]

    logger.info(f"Generating RSA copy for {len(personas)} personas, platform={platform}, lang={language}")

    headline_limit = HEADLINE_MAX_CHARS if platform == "google_ads" else YD_TITLE_MAX_CHARS
    desc_limit = DESCRIPTION_MAX_CHARS if platform == "google_ads" else YD_TEXT_MAX_CHARS

    lang_note = "Russian language only. Natural B2B Russian — not translated English." if language == "ru" else "English language."

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""Generate PPC ad copy for a B2B marketing analytics platform.

PRODUCT: {PRODUCT_DESCRIPTION}
BRAND: {BRAND_NAME}
PLATFORM: {platform}
LANGUAGE: {lang_note}

CHARACTER LIMITS (STRICT — must not exceed):
- Headline/Title: {headline_limit} characters maximum (including spaces)
- Description: {desc_limit} characters maximum (including spaces)

PERSONAS (generate separate copy variants for each):
{json.dumps(personas, ensure_ascii=False, indent=2)}

COPY REQUIREMENTS:
- Headlines must be specific, not generic. "Measure Marketing ROI" > "Improve Your Marketing"
- Include at least 3 headlines with a number or specific metric (e.g., "Cut CAC by 30%")
- Include at least 2 headlines with a question format for one persona
- Descriptions: problem → solution → CTA structure
- Each persona gets unique angles based on their specific pain points
- For CMO: ROI, board-level reporting, attribution across channels
- For Head of Marketing: campaign performance, budget efficiency, team reporting
- For Marketing Director: growth metrics, investor reporting, LTV/CAC ratios
- Avoid: "best", "leading", "world-class", "revolutionary" (unverifiable superlatives)
- Include "{BRAND_NAME}" in 2-3 headlines

Generate JSON with this exact structure:
{{
  "platform": "{platform}",
  "language": "{language}",
  "personas": [
    {{
      "persona": "persona name",
      "headlines": [
        {{"text": "headline text (max {headline_limit} chars)", "char_count": 25, "note": "angle/strategy"}}
      ],
      "descriptions": [
        {{"text": "description text (max {desc_limit} chars)", "char_count": 80}}
      ]
    }}
  ],
  "shared_headlines": [
    {{"text": "headline suitable for all personas", "char_count": 20}}
  ],
  "shared_descriptions": [
    {{"text": "description suitable for all personas", "char_count": 75}}
  ]
}}

Generate 15 headlines and 4 descriptions per persona. Ensure all char_counts are accurate."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=6000,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = message.content[0].text
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()

    try:
        copy_data = json.loads(raw)
    except json.JSONDecodeError:
        logger.error("Failed to parse copy generation JSON")
        return {"error": "JSON parse failed", "raw": raw}

    # Validate character limits
    violations = []
    for persona_data in copy_data.get("personas", []):
        for hl in persona_data.get("headlines", []):
            if len(hl.get("text", "")) > headline_limit:
                violations.append(f"Headline too long ({len(hl['text'])} chars): {hl['text']}")
        for desc in persona_data.get("descriptions", []):
            if len(desc.get("text", "")) > desc_limit:
                violations.append(f"Description too long ({len(desc['text'])} chars): {desc['text'][:50]}")

    if violations:
        logger.warning(f"{len(violations)} character limit violations found:")
        for v in violations[:5]:
            logger.warning(f"  - {v}")
    else:
        logger.info("All copy within character limits")

    copy_data["_violations"] = violations
    copy_data["_is_valid"] = len(violations) == 0

    logger.info(f"Copy generated for {len(copy_data.get('personas', []))} personas")
    return copy_data


def save_copy_to_db(copy_data: dict, campaign_id: Optional[str] = None) -> List[str]:
    """Save generated copy to PostgreSQL. Returns list of created record IDs."""
    record_ids = []

    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for persona_data in copy_data.get("personas", []):
                cur.execute(
                    """INSERT INTO rsa_copy
                       (platform, campaign_id, persona, headlines, descriptions, status, generation_model)
                       VALUES (%s, %s, %s, %s, %s, 'pending_approval', %s)
                       RETURNING id::text""",
                    (
                        copy_data.get("platform", "google_ads"),
                        campaign_id,
                        persona_data.get("persona", ""),
                        json.dumps(persona_data.get("headlines", [])),
                        json.dumps(persona_data.get("descriptions", [])),
                        CLAUDE_MODEL,
                    ),
                )
                record_id = cur.fetchone()[0]
                record_ids.append(record_id)

    logger.info(f"Saved {len(record_ids)} RSA copy records to database")
    return record_ids


def send_approval_notification(copy_data: dict, record_ids: List[str]) -> bool:
    """Send copy to Slack/Telegram for human approval."""
    import httpx

    platform = copy_data.get("platform", "google_ads")
    persona_count = len(copy_data.get("personas", []))
    violations = copy_data.get("_violations", [])

    message_lines = [
        f"📣 Monthly RSA Copy Ready for Review",
        f"Platform: {platform} | Personas: {persona_count}",
        f"Record IDs: {', '.join(record_ids[:3])}{'...' if len(record_ids) > 3 else ''}",
        "",
    ]

    # Show first persona's headlines as preview
    first_persona = copy_data.get("personas", [{}])[0]
    if first_persona:
        message_lines.append(f"*{first_persona.get('persona', '')}* — Sample headlines:")
        for hl in first_persona.get("headlines", [])[:5]:
            message_lines.append(f"  • {hl.get('text', '')}")

    if violations:
        message_lines.append(f"\n⚠️ {len(violations)} character limit violations — fix before uploading")

    message_lines.append("\n→ Approve in DB: UPDATE rsa_copy SET status='approved' WHERE id=...")

    full_message = "\n".join(message_lines)

    success = False

    # Send to Slack
    if SLACK_WEBHOOK_URL:
        try:
            resp = httpx.post(SLACK_WEBHOOK_URL, json={"text": full_message}, timeout=10)
            if resp.status_code == 200:
                logger.info("Approval notification sent to Slack")
                success = True
        except Exception as e:
            logger.error(f"Slack notification failed: {e}")

    # Send to Telegram
    if TELEGRAM_BOT_TOKEN and TELEGRAM_APPROVAL_CHAT_ID:
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            resp = httpx.post(url, json={
                "chat_id": TELEGRAM_APPROVAL_CHAT_ID,
                "text": full_message,
                "parse_mode": "Markdown",
            }, timeout=10)
            if resp.json().get("ok"):
                logger.info("Approval notification sent to Telegram")
                success = True
        except Exception as e:
            logger.error(f"Telegram notification failed: {e}")

    return success


def run_monthly_copy_generation(
    platforms: Optional[List[str]] = None,
    languages: Optional[List[str]] = None,
    personas: Optional[List[str]] = None,
    campaign_id: Optional[str] = None,
) -> dict:
    """
    Full monthly copy generation pipeline.
    Generates copy for all specified platforms and languages.
    Saves to DB, sends approval notification.
    """
    if platforms is None:
        platforms = ["google_ads", "yandex_direct"]
    if languages is None:
        languages = ["en", "ru"]

    logger.info(f"Starting monthly copy generation: platforms={platforms}, languages={languages}")

    results = {}
    all_record_ids = []

    for platform in platforms:
        lang = "en" if platform == "google_ads" else "ru"
        if languages and lang not in languages:
            continue

        copy_data = generate_rsa_copy(personas, lang, platform)

        if "error" not in copy_data:
            record_ids = save_copy_to_db(copy_data, campaign_id)
            all_record_ids.extend(record_ids)

            results[platform] = {
                "personas_generated": len(copy_data.get("personas", [])),
                "record_ids": record_ids,
                "violations": len(copy_data.get("_violations", [])),
            }

    # Send combined approval notification
    if all_record_ids:
        notify_data = {"platform": "+".join(platforms), "personas": results.get(platforms[0], {}).get("personas_generated", 0), "_violations": []}
        send_approval_notification(notify_data, all_record_ids)

    logger.info(f"Monthly copy generation complete. {len(all_record_ids)} records created.")
    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="RSA Copy Generator")
    parser.add_argument("--product", help="Product description override")
    parser.add_argument("--personas", help="Comma-separated persona descriptions")
    parser.add_argument("--platform", default="google_ads", choices=["google_ads", "yandex_direct"])
    parser.add_argument("--language", default="en", choices=["en", "ru"])
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.product:
        os.environ["PRODUCT_DESCRIPTION"] = args.product

    personas = None
    if args.personas:
        personas = [p.strip() for p in args.personas.split(",")]

    result = generate_rsa_copy(personas, args.language, args.platform)

    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
