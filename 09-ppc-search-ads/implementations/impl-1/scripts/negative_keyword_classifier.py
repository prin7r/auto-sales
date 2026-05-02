"""
Negative Keyword Classifier
Claude-powered search term classification for B2B PPC.
Classifies terms as: relevant | irrelevant | competitor
Auto-adds irrelevant terms to negative lists in both platforms.
Logs everything to PostgreSQL with full audit trail.
"""

import os
import json
import logging
from typing import List, Optional
import anthropic
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [NEG_KW_CLASSIFIER] %(message)s")
logger = logging.getLogger(__name__)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")
NEGATIVE_CONFIDENCE_THRESHOLD = float(os.getenv("NEGATIVE_CONFIDENCE_THRESHOLD", "85")) / 100
ICP_KEYWORDS = os.getenv("ICP_KEYWORDS", "marketing analytics,attribution,ROI,B2B analytics")
PRODUCT_DESCRIPTION = os.getenv("PRODUCT_DESCRIPTION", "B2B marketing analytics platform")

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


def classify_search_terms(
    terms: List[dict],
    batch_size: int = 50,
) -> List[dict]:
    """
    Classify a list of search terms using Claude.
    Each term dict must have: term, platform, clicks, cost, conversions.
    Returns same list with added: classification, confidence, reason.
    """
    logger.info(f"Classifying {len(terms)} search terms (confidence threshold: {NEGATIVE_CONFIDENCE_THRESHOLD:.0%})")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    all_results = []

    # Process in batches
    for batch_start in range(0, len(terms), batch_size):
        batch = terms[batch_start:batch_start + batch_size]
        logger.info(f"Processing batch {batch_start//batch_size + 1}/{(len(terms)-1)//batch_size + 1}: {len(batch)} terms")

        terms_for_prompt = [
            {
                "id": i,
                "term": t["term"],
                "clicks": t.get("clicks", 0),
                "cost": round(float(t.get("cost", 0)), 2),
                "conversions": float(t.get("conversions", 0)),
            }
            for i, t in enumerate(batch)
        ]

        prompt = f"""You are a PPC expert classifying search terms for a {PRODUCT_DESCRIPTION}.

PRODUCT: {PRODUCT_DESCRIPTION}
IDEAL CUSTOMER: B2B marketing leaders (CMOs, Heads of Marketing) at companies with 10-500 employees

CONTEXT KEYWORDS (terms that indicate relevant ICP intent):
{ICP_KEYWORDS}

Classify each search term as exactly one of:
- "relevant": Shows intent from our ICP (marketing analytics buyers, B2B marketers)
- "irrelevant": Not our ICP (consumer searches, wrong job function, wrong company size, wrong topic entirely)
- "competitor": References a named competitor product or brand

RULES:
- Be conservative with "irrelevant" — only mark as irrelevant if you're highly confident it wastes budget
- "buy shoes" → irrelevant (obvious)
- "marketing analytics" → relevant
- "free marketing tools" → irrelevant (signals budget constraint, not our buyer)
- "HubSpot alternative" → competitor (named competitor)
- "marketing analytics for small business" → borderline: could be relevant if SMB is ICP, could be irrelevant if enterprise-only; classify based on PRODUCT context
- Confidence: 0-100, where 85+ means you're highly confident
- Only auto-add as negative if confidence >= {int(NEGATIVE_CONFIDENCE_THRESHOLD*100)}%

Return JSON array with one object per term:
[
  {{
    "id": 0,
    "term": "exact term",
    "classification": "relevant" | "irrelevant" | "competitor",
    "confidence": 0-100,
    "reason": "1-sentence explanation",
    "auto_add_negative": true/false
  }}
]

SEARCH TERMS TO CLASSIFY:
{json.dumps(terms_for_prompt, ensure_ascii=False, indent=2)}"""

        message = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = message.content[0].text
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()

        try:
            classifications = json.loads(raw)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse classification JSON for batch starting at {batch_start}")
            classifications = [
                {"id": i, "classification": "unclassified", "confidence": 0, "reason": "parse error"}
                for i in range(len(batch))
            ]

        # Merge classifications back with original data
        class_map = {item["id"]: item for item in classifications}
        for i, term in enumerate(batch):
            cls = class_map.get(i, {})
            confidence = cls.get("confidence", 0) / 100  # Normalize to 0-1
            result = {
                **term,
                "classification": cls.get("classification", "unclassified"),
                "confidence": confidence,
                "confidence_score": confidence,
                "reason": cls.get("reason", ""),
                "auto_add_negative": (
                    cls.get("classification") == "irrelevant"
                    and confidence >= NEGATIVE_CONFIDENCE_THRESHOLD
                ),
            }
            all_results.append(result)

    # Count results
    by_class = {}
    for r in all_results:
        cls = r["classification"]
        by_class[cls] = by_class.get(cls, 0) + 1

    auto_negative_count = sum(1 for r in all_results if r["auto_add_negative"])

    logger.info(f"Classification complete: {by_class}")
    logger.info(f"Terms to auto-add as negatives: {auto_negative_count}")

    return all_results


def save_classifications_to_db(classified_terms: List[dict]) -> int:
    """Save classified search terms to PostgreSQL."""
    saved = 0
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for term in classified_terms:
                try:
                    cur.execute(
                        """INSERT INTO search_terms
                           (platform, term, impressions, clicks, cost, conversions,
                            classification, confidence_score, report_date)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_DATE)
                           ON CONFLICT DO NOTHING""",
                        (
                            term.get("platform", "google_ads"),
                            term["term"],
                            int(term.get("impressions", 0)),
                            int(term.get("clicks", 0)),
                            float(term.get("cost", 0)),
                            float(term.get("conversions", 0)),
                            term.get("classification", "unclassified"),
                            term.get("confidence_score", 0),
                        ),
                    )
                    saved += 1
                except Exception as e:
                    logger.warning(f"DB save error for term {term['term']!r}: {e}")

    logger.info(f"Saved {saved} classified terms to database")
    return saved


def run_weekly_negative_pipeline(
    google_terms: List[dict],
    yandex_terms: List[dict],
    google_campaign_ids: Optional[List[str]] = None,
    yandex_campaign_ids: Optional[List[str]] = None,
) -> dict:
    """
    Full weekly negative keyword pipeline:
    1. Classify all search terms from both platforms
    2. Save to PostgreSQL
    3. Auto-add irrelevant terms to negative lists (>threshold confidence)
    4. Return summary report
    """
    from scripts.google_ads_client import add_campaign_negative_keywords
    from scripts.yandex_direct_client import add_negative_keywords

    logger.info(f"Starting weekly negative keyword pipeline: "
                f"{len(google_terms)} Google terms, {len(yandex_terms)} Yandex terms")

    results = {
        "google_ads": {"classified": 0, "auto_negated": 0, "competitors_flagged": 0},
        "yandex_direct": {"classified": 0, "auto_negated": 0, "competitors_flagged": 0},
    }

    # Classify Google Ads terms
    if google_terms:
        for t in google_terms:
            t["platform"] = "google_ads"
        g_classified = classify_search_terms(google_terms)
        save_classifications_to_db(g_classified)

        to_negate_google = [t["term"] for t in g_classified if t["auto_add_negative"]]
        competitors_google = [t for t in g_classified if t["classification"] == "competitor"]

        results["google_ads"]["classified"] = len(g_classified)
        results["google_ads"]["auto_negated"] = len(to_negate_google)
        results["google_ads"]["competitors_flagged"] = len(competitors_google)

        if to_negate_google and google_campaign_ids:
            for campaign_id in google_campaign_ids:
                add_campaign_negative_keywords(campaign_id, to_negate_google)

    # Classify Yandex.Direct terms
    if yandex_terms:
        for t in yandex_terms:
            t["platform"] = "yandex_direct"
        y_classified = classify_search_terms(yandex_terms)
        save_classifications_to_db(y_classified)

        to_negate_yandex = [t["term"] for t in y_classified if t["auto_add_negative"]]
        competitors_yandex = [t for t in y_classified if t["classification"] == "competitor"]

        results["yandex_direct"]["classified"] = len(y_classified)
        results["yandex_direct"]["auto_negated"] = len(to_negate_yandex)
        results["yandex_direct"]["competitors_flagged"] = len(competitors_yandex)

        if to_negate_yandex and yandex_campaign_ids:
            add_negative_keywords(yandex_campaign_ids, to_negate_yandex)

    # Estimate waste reduction
    total_auto_negated = results["google_ads"]["auto_negated"] + results["yandex_direct"]["auto_negated"]
    total_irrelevant_cost = sum(
        float(t.get("cost", 0)) for t in (google_terms + yandex_terms)
        if t.get("auto_add_negative")
    )

    results["summary"] = {
        "total_terms_evaluated": len(google_terms) + len(yandex_terms),
        "total_auto_negated": total_auto_negated,
        "estimated_waste_removed_usd": round(total_irrelevant_cost, 2),
        "confidence_threshold_used": NEGATIVE_CONFIDENCE_THRESHOLD,
    }

    logger.info(f"Weekly pipeline complete: {results['summary']}")
    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Negative Keyword Classifier")
    parser.add_argument("--terms", help="Comma-separated search terms to classify")
    parser.add_argument("--context", help="Product context override")
    parser.add_argument("--terms-file", help="JSON file with terms list")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.terms:
        terms_list = [{"term": t.strip(), "clicks": 10, "cost": 1.0, "conversions": 0}
                      for t in args.terms.split(",")]
    elif args.terms_file:
        with open(args.terms_file, encoding="utf-8") as f:
            terms_list = json.load(f)
    else:
        print("Provide --terms or --terms-file")
        exit(1)

    if args.context:
        os.environ["PRODUCT_DESCRIPTION"] = args.context

    classified = classify_search_terms(terms_list)
    output = json.dumps(classified, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
