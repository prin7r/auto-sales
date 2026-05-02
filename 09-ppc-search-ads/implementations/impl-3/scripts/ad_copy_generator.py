#!/usr/bin/env python3
"""
ad_copy_generator.py — PPC Yandex-First
Monthly RSA Ad Copy Generation

Generates Yandex.Direct RSA headlines and descriptions
for 3 B2B personas using Claude, uploads as paused ads.
Human reviews and activates via Telegram approval flow.

Usage:
    python ad_copy_generator.py --ad-group-id 12345678
    python ad_copy_generator.py --ad-group-id 12345678 --dry-run
"""

import argparse
import json
import os
import sys

import anthropic
import psycopg2

sys.path.insert(0, os.path.dirname(__file__))
from yandex_direct_client import YandexDirectClient


PERSONAS = [
    {
        "name": "CMO / Marketing Director",
        "pain_points": ["ROI measurement", "budget justification", "attribution"],
        "language": "strategic, results-focused",
        "keywords_hint": ["маркетинговая аналитика", "ROI маркетинга", "эффективность рекламы"]
    },
    {
        "name": "Marketing Analyst",
        "pain_points": ["data integration", "automation", "reporting time"],
        "language": "technical, efficiency-focused",
        "keywords_hint": ["сквозная аналитика", "аналитика данных", "автоматизация отчётов"]
    },
    {
        "name": "Business Owner / CEO",
        "pain_points": ["revenue attribution", "sales-marketing alignment", "CAC/LTV"],
        "language": "business impact, growth-focused",
        "keywords_hint": ["аналитика продаж", "маркетинг ROI", "рост выручки"]
    }
]


def load_rsa_prompt() -> str:
    """Load RSA copy generation system prompt."""
    prompts_dir = os.path.join(os.path.dirname(__file__), "..", "prompts")
    prompt_file = os.path.join(prompts_dir, "rsa_copy_generator.txt")
    if os.path.exists(prompt_file):
        with open(prompt_file) as f:
            return f.read()

    return f"""You are a senior PPC copywriter specializing in B2B SaaS for the Russian market.
You write Yandex.Direct RSA (Responsive Search Ad) copy that:
- Passes Yandex editorial review (no superlatives like "лучший", "№1" without proof)
- Speaks directly to B2B buyer pain points
- Creates urgency without false claims
- Uses Russian language naturally (not translated English)
- Fits within character limits: headlines 35 chars max, descriptions 81 chars max

Company: {os.environ.get('COMPANY_NAME', 'Marketing Analytics Company')}
Product: {os.environ.get('PRODUCT_DESCRIPTION', 'B2B marketing analytics platform')}
Target deal value: {os.environ.get('AVERAGE_DEAL_VALUE', '500000')} rubles

Output: valid JSON only."""


def generate_rsa_copy_for_persona(
    client: anthropic.Anthropic,
    persona: dict,
    model: str
) -> dict:
    """Generate 15 headlines + 4 descriptions for a persona."""
    system_prompt = load_rsa_prompt()

    user_prompt = f"""Generate RSA copy for this persona:

PERSONA: {persona['name']}
PAIN POINTS: {', '.join(persona['pain_points'])}
TONE: {persona['language']}
KEYWORD CONTEXT: {', '.join(persona['keywords_hint'])}

Generate:
- 15 unique headlines (MUST be ≤35 chars each — count carefully)
- 4 descriptions (MUST be ≤81 chars each — count carefully)

Rules for Russian Yandex.Direct:
- No exclamation marks at the start
- No "бесплатно" unless actually free
- No unverifiable superlatives
- Include at least 2 headlines with numbers/stats
- Include at least 1 headline with a direct question
- Include at least 2 CTAs (Попробуйте, Узнайте, Получите, etc.)
- Descriptions must include the main benefit + a soft CTA

Return JSON:
{{
  "persona": "{persona['name']}",
  "headlines": [
    {{"text": "headline text ≤35 chars", "chars": 28}},
    ...
  ],
  "descriptions": [
    {{"text": "description text ≤81 chars", "chars": 65}},
    ...
  ]
}}"""

    msg = client.messages.create(
        model=model,
        max_tokens=2048,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}]
    )

    raw = msg.content[0].text.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

    result = json.loads(raw)

    # Validate lengths
    headlines = result.get("headlines", [])
    descriptions = result.get("descriptions", [])

    valid_headlines = [h for h in headlines if len(h.get("text", "")) <= 35]
    valid_descriptions = [d for d in descriptions if len(d.get("text", "")) <= 81]

    if len(valid_headlines) < len(headlines):
        print(f"[ad_copy][WARN] {len(headlines) - len(valid_headlines)} headlines exceeded 35 chars — filtered", file=sys.stderr)

    result["headlines"] = valid_headlines[:15]
    result["descriptions"] = valid_descriptions[:4]

    print(f"[ad_copy] Generated for '{persona['name']}': {len(result['headlines'])} headlines, {len(result['descriptions'])} descriptions", file=sys.stderr)
    return result


def save_draft_to_db(ad_group_id: int, persona_result: dict) -> int:
    """Save ad copy draft to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO ad_copy_drafts (campaign_id, persona, headlines, descriptions, status)
        VALUES (%s, %s, %s, %s, 'draft')
        RETURNING id
    """, (
        ad_group_id,
        persona_result["persona"],
        json.dumps(persona_result.get("headlines", []), ensure_ascii=False),
        json.dumps(persona_result.get("descriptions", []), ensure_ascii=False)
    ))
    draft_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return draft_id


def send_telegram_review_request(drafts: list[dict]) -> None:
    """Send review request to PPC manager via Telegram."""
    import requests as req
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.environ.get("TELEGRAM_PPC_CHAT_ID", "")

    if not bot_token or not chat_id:
        print("[ad_copy][WARN] Telegram not configured", file=sys.stderr)
        return

    message_parts = ["📝 *Monthly RSA Copy Review Required*\n"]
    for draft in drafts:
        message_parts.append(f"\n*Persona: {draft['persona']}*")
        message_parts.append(f"Draft ID: {draft['draft_id']}")
        message_parts.append("Sample headlines:")
        for h in draft.get("headlines", [])[:3]:
            message_parts.append(f"  • {h['text']}")
        message_parts.append("")

    message_parts.append("\nTo activate: /activate_draft_{draft_id}")
    message_parts.append("To reject: /reject_draft_{draft_id}")

    resp = req.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        json={"chat_id": chat_id, "text": "\n".join(message_parts), "parse_mode": "Markdown"},
        timeout=10
    )
    if resp.status_code != 200:
        print(f"[ad_copy][WARN] Telegram send failed: {resp.status_code}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Monthly RSA Ad Copy Generator")
    parser.add_argument("--ad-group-id", type=int, required=True)
    parser.add_argument("--dry-run", action="store_true", help="Generate and save to DB but don't upload to Yandex")
    args = parser.parse_args()

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    all_drafts = []
    for persona in PERSONAS:
        print(f"[ad_copy] Generating for persona: {persona['name']}", file=sys.stderr)
        result = generate_rsa_copy_for_persona(client, persona, model)

        # Save to DB
        draft_id = save_draft_to_db(args.ad_group_id, result)
        result["draft_id"] = draft_id
        all_drafts.append(result)

    # If not dry run, upload paused ads to Yandex.Direct
    if not args.dry_run:
        yd_client = YandexDirectClient()
        final_url = f"https://{os.environ.get('YANDEX_DIRECT_CLIENT_LOGIN', 'company')}.ru"

        for draft in all_drafts:
            headlines_text = [h["text"] for h in draft.get("headlines", [])[:15]]
            descriptions_text = [d["text"] for d in draft.get("descriptions", [])[:4]]

            if headlines_text and descriptions_text:
                result = yd_client.create_rsa_ad(
                    args.ad_group_id,
                    headlines_text,
                    descriptions_text,
                    final_url
                )
                # Update DB with Yandex ad IDs
                if result.get("ad_ids"):
                    conn = psycopg2.connect(
                        host=os.environ.get("POSTGRES_HOST", "localhost"),
                        port=int(os.environ.get("POSTGRES_PORT", "5432")),
                        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
                        user=os.environ.get("POSTGRES_USER", "ppc_user"),
                        password=os.environ.get("POSTGRES_PASSWORD", "")
                    )
                    cur = conn.cursor()
                    cur.execute("UPDATE ad_copy_drafts SET status='pending_review', yandex_ad_id=%s WHERE id=%s",
                               (result["ad_ids"][0], draft["draft_id"]))
                    conn.commit(); cur.close(); conn.close()
                    draft["yandex_ad_id"] = result["ad_ids"][0]

    # Send review request via Telegram
    send_telegram_review_request(all_drafts)

    print(json.dumps({
        "personas_processed": len(all_drafts),
        "total_headlines": sum(len(d.get("headlines", [])) for d in all_drafts),
        "total_descriptions": sum(len(d.get("descriptions", [])) for d in all_drafts),
        "status": "pending_review",
        "dry_run": args.dry_run,
        "draft_ids": [d["draft_id"] for d in all_drafts]
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
