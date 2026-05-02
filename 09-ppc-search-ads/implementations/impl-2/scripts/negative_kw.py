"""
Negative Keyword Pipeline
Daily: SQR pull from Google Ads + Yandex.Direct → Claude classification → auto-add negatives.
Confidence >85%: auto-add. <85%: flag in Slack for human review.
Full PostgreSQL audit trail for every decision.
"""

import os
import json
import logging
from datetime import date, timedelta
from typing import Optional, List
import anthropic
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [NEG_KW] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_CHANNEL_NEGATIVES = os.getenv("SLACK_CHANNEL_NEGATIVES", "#ppc-negatives")
BUSINESS_CONTEXT = os.getenv(
    "NEG_KW_BUSINESS_CONTEXT",
    "B2B marketing analytics platform for enterprise companies. ICP: CMO, Head of Marketing at companies with 100+ employees."
)
AUTO_CONFIDENCE_THRESHOLD = float(os.getenv("NEG_KW_AUTO_CONFIDENCE_THRESHOLD", "0.85"))
BATCH_SIZE = int(os.getenv("NEG_KW_BATCH_SIZE", "50"))
MIN_CLICKS = int(os.getenv("NEG_KW_MIN_CLICKS", "1"))
LOOKBACK_DAYS = int(os.getenv("NEG_KW_LOOKBACK_DAYS", "7"))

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


def _slack(text: str, channel: str = None) -> None:
    if not SLACK_WEBHOOK_URL:
        return
    try:
        payload = {"text": text, "channel": channel or SLACK_CHANNEL_NEGATIVES}
        with httpx.Client(timeout=10) as client:
            client.post(SLACK_WEBHOOK_URL, json=payload)
    except Exception as e:
        logger.warning(f"Slack notification failed: {e}")


def get_existing_negatives(platform: str, campaign_id: str) -> set:
    """Get already-added negative keywords to avoid re-adding."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT LOWER(keyword) FROM negative_keywords
                   WHERE platform IN (%s, 'both')
                     AND (platform_campaign_id = %s OR platform_campaign_id IS NULL)""",
                (platform, campaign_id),
            )
            return {row[0] for row in cur.fetchall()}


def classify_search_terms(terms: List[dict]) -> List[dict]:
    """
    Classify search terms using Claude.
    Returns same list with added: classification, confidence fields.
    Batches terms to avoid token limits.
    """
    if not terms:
        return []

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    all_classified = []

    # Process in batches
    for i in range(0, len(terms), BATCH_SIZE):
        batch = terms[i:i + BATCH_SIZE]
        term_list = [t["term"] for t in batch]

        logger.info(f"Claude: classifying batch {i//BATCH_SIZE + 1} ({len(term_list)} terms)")

        prompt = f"""You are a PPC specialist for a {BUSINESS_CONTEXT}

Classify each search term as one of:
- RELEVANT: shows clear intent to find a B2B marketing analytics platform (keep it)
- IRRELEVANT: no match to B2B analytics software (add as negative keyword)
- COMPETITOR: competitor brand name or product (flag for human review)
- UNCERTAIN: ambiguous — could be relevant or not

Return a JSON array where each element has:
{{
  "term": "original search term",
  "classification": "RELEVANT|IRRELEVANT|COMPETITOR|UNCERTAIN",
  "confidence": 0.0-1.0,
  "reason": "brief 1-line reason"
}}

Search terms to classify:
{json.dumps(term_list, ensure_ascii=False)}

Return ONLY the JSON array, no other text."""

        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text.strip()
        json_text = response_text
        if json_text.startswith("```"):
            lines = json_text.split("\n")
            json_text = "\n".join(lines[1:-1])

        try:
            classifications = json.loads(json_text)
            # Merge classifications back to batch
            class_map = {c["term"]: c for c in classifications}
            for term_data in batch:
                cls = class_map.get(term_data["term"], {})
                term_data["classification"] = cls.get("classification", "UNCERTAIN")
                term_data["confidence"] = cls.get("confidence", 0.5)
                term_data["reason"] = cls.get("reason", "")
            all_classified.extend(batch)

        except json.JSONDecodeError:
            logger.error(f"Claude returned invalid JSON for batch {i//BATCH_SIZE + 1}")
            # Mark all as uncertain
            for term_data in batch:
                term_data["classification"] = "UNCERTAIN"
                term_data["confidence"] = 0.0
                term_data["reason"] = "classification_error"
            all_classified.extend(batch)

    logger.info(f"Classification complete: {len(all_classified)} terms")
    return all_classified


def _save_sqr_terms(terms: List[dict]) -> None:
    """Save classified SQR terms to PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for term in terms:
                cur.execute(
                    """INSERT INTO sqr_terms
                       (platform, platform_campaign_id, term, impressions, clicks, cost, conversions,
                        classification, confidence, date_from, date_to)
                       VALUES (%(platform)s, %(platform_campaign_id)s, %(term)s, %(impressions)s,
                               %(clicks)s, %(cost)s, %(conversions)s, %(classification)s,
                               %(confidence)s, %(date_from)s, %(date_to)s)
                       ON CONFLICT DO NOTHING""",
                    {
                        **term,
                        "classification": term.get("classification"),
                        "confidence": term.get("confidence"),
                    },
                )


def process_classifications(classified_terms: List[dict]) -> dict:
    """
    Apply decisions based on classification + confidence:
    - IRRELEVANT + confidence > threshold → auto-add negative
    - COMPETITOR → flag in Slack
    - UNCERTAIN or low confidence → flag in Slack
    """
    auto_add_google = {}
    auto_add_yandex = {}
    flagged_for_review = []

    for term in classified_terms:
        classification = term.get("classification", "UNCERTAIN")
        confidence = term.get("confidence", 0.0)
        platform = term.get("platform", "")
        campaign_id = term.get("platform_campaign_id", "")
        kw = term["term"]

        if classification == "IRRELEVANT" and confidence >= AUTO_CONFIDENCE_THRESHOLD:
            # Auto-add to negatives
            if platform == "google_ads":
                auto_add_google.setdefault(campaign_id, []).append(kw)
            elif platform == "yandex_direct":
                auto_add_yandex.setdefault(campaign_id, []).append(kw)
            term["action_taken"] = "added_negative"

        elif classification in ("COMPETITOR", "UNCERTAIN"):
            flagged_for_review.append(term)
            term["action_taken"] = "flagged"

        elif classification == "IRRELEVANT" and confidence < AUTO_CONFIDENCE_THRESHOLD:
            flagged_for_review.append(term)
            term["action_taken"] = "flagged"
            term["flag_reason"] = f"Low confidence {confidence:.0%}"

        else:
            term["action_taken"] = "kept"

    return {
        "auto_add_google": auto_add_google,
        "auto_add_yandex": auto_add_yandex,
        "flagged": flagged_for_review,
    }


def apply_negatives(decisions: dict) -> dict:
    """Actually call the APIs to add negatives."""
    from scripts.google_ads_client import add_negative_keywords as google_add_negatives
    from scripts.yandex_direct_client import add_negative_keywords as yandex_add_negatives

    results = {"google_added": 0, "yandex_added": 0, "errors": []}

    for campaign_id, keywords in decisions.get("auto_add_google", {}).items():
        if not keywords:
            continue
        # Get all customer IDs from env
        customer_ids = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]
        for customer_id in customer_ids:
            try:
                result = google_add_negatives(customer_id, campaign_id, keywords)
                results["google_added"] += result.get("success", 0)
            except Exception as e:
                logger.error(f"Google negatives failed: {e}")
                results["errors"].append(str(e))

    for campaign_id, keywords in decisions.get("auto_add_yandex", {}).items():
        if not keywords:
            continue
        try:
            result = yandex_add_negatives([campaign_id], keywords)
            results["yandex_added"] += result.get("success", 0)
        except Exception as e:
            logger.error(f"Yandex negatives failed: {e}")
            results["errors"].append(str(e))

    # Update DB action_taken
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE sqr_terms SET action_taken = 'added_negative', processed_at = NOW()
                   WHERE classification = 'IRRELEVANT' AND confidence >= %s
                     AND action_taken = 'pending'""",
                (AUTO_CONFIDENCE_THRESHOLD,),
            )

    return results


def send_flagged_report(flagged_terms: List[dict], add_results: dict) -> None:
    """Send Slack report with flagged terms requiring human review."""
    if not SLACK_WEBHOOK_URL:
        return

    lines = [
        f"*🔍 Daily Negative Keyword Report*",
        "",
        f"*Auto-added:* {add_results['google_added']} Google Ads | {add_results['yandex_added']} Yandex.Direct",
        f"*Flagged for review:* {len(flagged_terms)} terms",
        "",
    ]

    if flagged_terms:
        lines.append("*Review required (top 10):*")
        competitor_terms = [t for t in flagged_terms if t.get("classification") == "COMPETITOR"]
        uncertain_terms = [t for t in flagged_terms if t.get("classification") != "COMPETITOR"]

        if competitor_terms:
            lines.append(f"\n🏁 *Competitor terms* ({len(competitor_terms)}):")
            for t in competitor_terms[:5]:
                lines.append(f"  • `{t['term']}` — {t.get('reason', '')} ({t['clicks']} clicks)")

        if uncertain_terms:
            lines.append(f"\n❓ *Uncertain/low confidence* ({len(uncertain_terms)}):")
            for t in uncertain_terms[:5]:
                lines.append(f"  • `{t['term']}` — conf: {t.get('confidence', 0):.0%} ({t['clicks']} clicks)")

        lines += [
            "",
            "Review in PostgreSQL: `SELECT * FROM sqr_terms WHERE action_taken = 'flagged' ORDER BY clicks DESC LIMIT 20;`",
            "To manually add as negative: `python3 scripts/negative_kw.py --add-term 'keyword' --platform both`",
        ]

    if add_results.get("errors"):
        lines += ["", f"⚠️ API errors: {len(add_results['errors'])}. Check logs."]

    message = "\n".join(lines)
    _slack(message)


def run_daily_pipeline() -> dict:
    """
    Full daily negative keyword pipeline:
    1. Pull SQR from both platforms
    2. Filter out already-added negatives
    3. Classify with Claude
    4. Auto-add high-confidence irrelevant terms
    5. Flag uncertain/competitor for human review
    6. Send Slack report
    """
    logger.info("=== Daily Negative Keyword Pipeline START ===")

    from scripts.google_ads_client import get_search_query_report as google_sqr
    from scripts.yandex_direct_client import get_search_query_report as yandex_sqr

    date_from = date.today() - timedelta(days=LOOKBACK_DAYS)
    all_terms = []

    # 1. Pull SQR both platforms
    customer_ids = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]
    for customer_id in customer_ids:
        try:
            google_terms = google_sqr(customer_id, date_from=date_from, min_clicks=MIN_CLICKS)
            all_terms.extend(google_terms)
        except Exception as e:
            logger.error(f"Google SQR failed for customer {customer_id}: {e}")

    try:
        yandex_terms = yandex_sqr(date_from=date_from, min_clicks=MIN_CLICKS)
        all_terms.extend(yandex_terms)
    except Exception as e:
        logger.error(f"Yandex SQR failed: {e}")

    logger.info(f"Total SQR terms: {len(all_terms)}")

    # 2. Filter already-added negatives
    filtered = []
    for term in all_terms:
        existing = get_existing_negatives(term["platform"], term.get("platform_campaign_id", ""))
        if term["term"].lower() not in existing:
            filtered.append(term)

    logger.info(f"After filtering existing negatives: {len(filtered)} new terms")

    if not filtered:
        logger.info("No new terms to classify — pipeline complete")
        return {"status": "ok", "terms_processed": 0}

    # 3. Classify with Claude
    classified = classify_search_terms(filtered)

    # 4. Save to DB
    _save_sqr_terms(classified)

    # 5. Apply decisions
    decisions = process_classifications(classified)
    add_results = apply_negatives(decisions)

    # 6. Send Slack report
    send_flagged_report(decisions.get("flagged", []), add_results)

    summary = {
        "status": "ok",
        "total_terms": len(all_terms),
        "classified": len(classified),
        "auto_added_google": add_results["google_added"],
        "auto_added_yandex": add_results["yandex_added"],
        "flagged_for_review": len(decisions.get("flagged", [])),
        "errors": len(add_results.get("errors", [])),
    }

    logger.info(f"=== Daily Negative Keyword Pipeline COMPLETE: {summary} ===")
    return summary


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Negative Keyword Pipeline")
    parser.add_argument("--run-daily", action="store_true", help="Run full daily pipeline")
    parser.add_argument("--classify-only", action="store_true", help="Classify without API writes")
    parser.add_argument("--terms", help="Comma-separated terms to classify (test mode)")
    parser.add_argument("--context", help="Business context override")
    parser.add_argument("--platform", choices=["google", "yandex", "both"], default="both")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.terms:
        # Test classification
        if args.context:
            BUSINESS_CONTEXT = args.context

        test_terms = [{"term": t.strip(), "platform": "test", "platform_campaign_id": "0",
                       "clicks": 1, "impressions": 10, "cost": 1.0, "conversions": 0,
                       "date_from": date.today().isoformat(), "date_to": date.today().isoformat()}
                      for t in args.terms.split(",") if t.strip()]
        classified = classify_search_terms(test_terms)
        output = json.dumps(classified, ensure_ascii=False, indent=2)

    elif args.run_daily:
        result = run_daily_pipeline()
        output = json.dumps(result, ensure_ascii=False, indent=2)

    else:
        parser.print_help()
        sys.exit(1)

    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
