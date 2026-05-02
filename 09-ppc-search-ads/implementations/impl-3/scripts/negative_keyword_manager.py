#!/usr/bin/env python3
"""
negative_keyword_manager.py — PPC Yandex-First
Weekly Negative Keyword Management Pipeline

1. Pull Search Query Report from Yandex.Direct for the past 7 days
2. Filter: queries with 0 conversions and cost > threshold
3. Classify each query with Claude (relevant/irrelevant/competitor)
4. Auto-add irrelevant terms as negatives via Yandex.Direct API
5. Flag competitor terms for human review in Google Sheets
6. Log all changes to PostgreSQL

Usage:
    python negative_keyword_manager.py --campaign-id 12345678
    python negative_keyword_manager.py --all-campaigns
    python negative_keyword_manager.py --dry-run --campaign-id 12345678
"""

import argparse
import json
import os
import sys
from datetime import date, timedelta
from typing import Any

import anthropic
import psycopg2

# Import local client
sys.path.insert(0, os.path.dirname(__file__))
from yandex_direct_client import YandexDirectClient, save_stats_to_db


def get_campaign_ids(client: YandexDirectClient, specified_ids: list[int] = None) -> list[int]:
    """Get campaign IDs — either specified ones or all active."""
    if specified_ids:
        return specified_ids

    campaigns = client.get_campaigns(statuses=["ACCEPTED", "ON"])
    return [c["Id"] for c in campaigns if c.get("Id")]


def load_negative_classifier_prompt() -> str:
    """Load system prompt for negative keyword classification."""
    prompts_dir = os.path.join(os.path.dirname(__file__), "..", "prompts")
    prompt_file = os.path.join(prompts_dir, "negative_kw_classifier.txt")
    if os.path.exists(prompt_file):
        with open(prompt_file) as f:
            return f.read()

    # Inline fallback
    return f"""You are a PPC negative keyword expert for a B2B marketing analytics company.

Company: {os.environ.get('COMPANY_NAME', 'B2B Company')}
Product: {os.environ.get('PRODUCT_DESCRIPTION', 'B2B marketing analytics platform')}
Target audience: {os.environ.get('TARGET_AUDIENCE', 'Marketing directors, analysts')}

Classify each search query into one of three categories:
- "irrelevant": queries from wrong audience, wrong intent, or completely unrelated — these should be negative keywords
- "competitor": competitor brand names or competitor product queries — flag for human review, do NOT auto-add
- "relevant": legitimate queries from our target audience — keep running

Key signals for "irrelevant" in B2B marketing analytics context:
- Job seeker queries (работа, вакансия, зарплата, обучение бесплатно, курсы)
- B2C or SMB queries (малый бизнес, для физических лиц, частные лица)
- Academic queries (курсовая, диплом, реферат, для студентов)
- Wrong product category (не для analytics)

Respond with a JSON array. One object per query."""


def classify_queries_with_claude(
    queries: list[dict],
    confidence_threshold: float = 0.85
) -> list[dict]:
    """Use Claude to classify search queries for negative keyword decisions."""
    if not queries:
        return []

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-6")

    system_prompt = load_negative_classifier_prompt()

    # Process in batches of 50 to stay within token limits
    classified = []
    batch_size = 50

    for i in range(0, len(queries), batch_size):
        batch = queries[i:i+batch_size]

        query_list = "\n".join([
            f'{j+1}. "{q["query"]}" (cost: {q.get("cost", 0):.0f}₽, clicks: {q.get("clicks", 0)}, conversions: {q.get("conversions", 0)})'
            for j, q in enumerate(batch)
        ])

        user_prompt = f"""Classify these {len(batch)} search queries for a B2B marketing analytics company's Yandex.Direct campaigns.

QUERIES:
{query_list}

Return a JSON array with one object per query in EXACT order:
[
  {{
    "query": "exact query text",
    "classification": "irrelevant|competitor|relevant",
    "confidence": 0.95,
    "reason": "brief explanation (max 20 words)"
  }}
]

Rules:
- confidence: 0.0-1.0 (only auto-add as negatives if > {confidence_threshold})
- DO NOT include queries with confidence < {confidence_threshold} in "irrelevant" — they need human review
- Output ONLY valid JSON. No markdown."""

        msg = client.messages.create(
            model=model,
            max_tokens=4096,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}]
        )

        raw = msg.content[0].text.strip()
        if raw.startswith("```"):
            lines = raw.split("\n")
            raw = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        batch_results = json.loads(raw)

        # Merge classification with original query data
        for j, result in enumerate(batch_results):
            if j < len(batch):
                merged = {**batch[j], **result}
                classified.append(merged)

        print(f"[neg_kw] Classified batch {i//batch_size + 1}: {len(batch_results)} queries", file=sys.stderr)

    return classified


def save_classified_queries(classified: list[dict], week_start: str) -> None:
    """Save classified queries to PostgreSQL."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()

    for q in classified:
        cur.execute("""
            INSERT INTO negative_keywords
                (keyword, campaign_id, campaign_name, search_query,
                 query_impressions, query_clicks, query_cost, query_conversions,
                 classification, confidence, classification_reason, week_start)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING
        """, (
            q.get("query", ""),
            q.get("campaign_id", 0),
            q.get("campaign_name", ""),
            q.get("query", ""),
            q.get("impressions", 0),
            q.get("clicks", 0),
            q.get("cost", 0),
            q.get("conversions", 0),
            q.get("classification", "relevant"),
            q.get("confidence", 0),
            q.get("reason", ""),
            week_start
        ))

    conn.commit()
    cur.close()
    conn.close()


def add_negatives_to_yandex(
    client: YandexDirectClient,
    classified: list[dict],
    confidence_threshold: float,
    dry_run: bool = False
) -> dict:
    """Add irrelevant queries as negatives via Yandex.Direct API."""
    # Group by campaign
    by_campaign: dict[int, list[str]] = {}
    for q in classified:
        if (q.get("classification") == "irrelevant"
                and q.get("confidence", 0) >= confidence_threshold):
            campaign_id = q.get("campaign_id", 0)
            if campaign_id not in by_campaign:
                by_campaign[campaign_id] = []
            by_campaign[campaign_id].append(f"-{q['query']}")

    total_added = 0
    results = {}

    for campaign_id, negatives in by_campaign.items():
        if not negatives:
            continue

        if dry_run:
            print(f"[neg_kw][DRY RUN] Would add {len(negatives)} negatives to campaign {campaign_id}:", file=sys.stderr)
            for n in negatives[:5]:
                print(f"  {n}", file=sys.stderr)
        else:
            result = client.add_campaign_negative_keywords(campaign_id, negatives)
            total_added += result.get("added", 0)
            results[campaign_id] = result

            # Update DB action status
            conn = psycopg2.connect(
                host=os.environ.get("POSTGRES_HOST", "localhost"),
                port=int(os.environ.get("POSTGRES_PORT", "5432")),
                dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
                user=os.environ.get("POSTGRES_USER", "ppc_user"),
                password=os.environ.get("POSTGRES_PASSWORD", "")
            )
            cur = conn.cursor()
            for neg_phrase in negatives:
                query_text = neg_phrase.lstrip("-")
                cur.execute("""
                    UPDATE negative_keywords
                    SET action = 'added'
                    WHERE search_query = %s AND campaign_id = %s
                """, (query_text, campaign_id))
            conn.commit()
            cur.close()
            conn.close()

    return {"total_added": total_added, "campaigns": list(by_campaign.keys()), "results": results}


def get_competitors_for_review(classified: list[dict]) -> list[dict]:
    """Extract competitor queries that need human review."""
    return [q for q in classified if q.get("classification") == "competitor"]


def main():
    parser = argparse.ArgumentParser(description="Negative Keyword Manager")
    parser.add_argument("--campaign-id", type=int, nargs="+")
    parser.add_argument("--all-campaigns", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Classify but don't add to Yandex.Direct")
    parser.add_argument("--days", type=int, default=7, help="SQR lookback period in days")
    args = parser.parse_args()

    client = YandexDirectClient()
    confidence_threshold = float(os.environ.get("NEGATIVE_KW_CONFIDENCE_THRESHOLD", "0.85"))
    target_cpa = float(os.environ.get("YANDEX_DIRECT_TARGET_CPA", "5000"))

    # Date range for SQR
    date_to = (date.today() - timedelta(days=1)).isoformat()
    date_from = (date.today() - timedelta(days=args.days)).isoformat()
    week_start = date_from

    # Get campaign IDs
    campaign_ids = get_campaign_ids(client, args.campaign_id)
    if not campaign_ids:
        print("[neg_kw][ERROR] No campaigns found", file=sys.stderr)
        sys.exit(1)

    print(f"[neg_kw] Processing {len(campaign_ids)} campaigns, {args.days} days: {date_from} → {date_to}", file=sys.stderr)

    # Pull SQR
    all_queries = client.get_search_query_report(campaign_ids, date_from, date_to)

    # Filter: zero conversions + cost > 50% of target CPA
    cost_threshold = target_cpa * 0.5
    candidate_queries = [
        q for q in all_queries
        if q.get("conversions", 0) == 0 and q.get("cost", 0) >= cost_threshold
    ]

    print(f"[neg_kw] {len(all_queries)} total queries → {len(candidate_queries)} candidates for classification", file=sys.stderr)

    if not candidate_queries:
        print(json.dumps({"status": "no_candidates", "total_queries": len(all_queries), "added": 0}))
        return

    # Classify with Claude
    classified = classify_queries_with_claude(candidate_queries, confidence_threshold)

    # Save to DB
    save_classified_queries(classified, week_start)

    # Add negatives to Yandex.Direct
    add_result = add_negatives_to_yandex(client, classified, confidence_threshold, args.dry_run)

    # Get competitor queries for review
    competitors = get_competitors_for_review(classified)

    # Summary
    irrelevant_count = sum(1 for q in classified if q.get("classification") == "irrelevant")
    competitor_count = len(competitors)
    relevant_count = sum(1 for q in classified if q.get("classification") == "relevant")

    summary = {
        "period": f"{date_from} to {date_to}",
        "total_queries_analyzed": len(classified),
        "irrelevant": irrelevant_count,
        "competitors": competitor_count,
        "relevant": relevant_count,
        "negatives_added": add_result["total_added"],
        "dry_run": args.dry_run,
        "competitor_queries_for_review": [{"query": q["query"], "reason": q.get("reason", "")} for q in competitors[:10]]
    }

    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
