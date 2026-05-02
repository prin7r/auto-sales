"""
Weekly Measurement Report
Pulls analytics from GA4, Yandex Metrica, HubSpot, LinkedIn, and Semrush.
Sends consolidated Slack report with key metrics.
"""

import os
import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [MEASUREMENT_REPORT] %(message)s")
logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.environ["SLACK_WEBHOOK_URL"]
HUBSPOT_ACCESS_TOKEN = os.getenv("HUBSPOT_ACCESS_TOKEN", "")
SEMRUSH_API_KEY = os.getenv("SEMRUSH_API_KEY", "")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "content_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "cosmos")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def get_pipeline_stats() -> dict:
    """Pull internal pipeline stats from PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            # Article counts by status and tier
            cur.execute("""
                SELECT tier, status, COUNT(*) as count
                FROM articles
                WHERE created_at >= NOW() - INTERVAL '30 days'
                GROUP BY tier, status
                ORDER BY tier, status
            """)
            article_stats = cur.fetchall()

            # Assets generated this week
            cur.execute("""
                SELECT asset_type, COUNT(*) as count,
                       SUM(CASE WHEN status = 'published' THEN 1 ELSE 0 END) as published
                FROM content_assets
                WHERE created_at >= NOW() - INTERVAL '7 days'
                GROUP BY asset_type
            """)
            asset_stats = cur.fetchall()

            # Distribution success rate
            cur.execute("""
                SELECT channel,
                       COUNT(*) as total,
                       SUM(CASE WHEN success THEN 1 ELSE 0 END) as success_count
                FROM distribution_log
                WHERE created_at >= NOW() - INTERVAL '7 days'
                GROUP BY channel
            """)
            dist_stats = cur.fetchall()

            # Pending approvals
            cur.execute("""
                SELECT COUNT(*) FROM approval_gates WHERE decision IS NULL
            """)
            pending_approvals = cur.fetchone()[0]

    return {
        "article_stats": article_stats,
        "asset_stats": asset_stats,
        "distribution_stats": dist_stats,
        "pending_approvals": pending_approvals,
    }


def get_hubspot_content_pipeline() -> dict:
    """Pull content-influenced deals from HubSpot."""
    if not HUBSPOT_ACCESS_TOKEN:
        return {"error": "HubSpot not configured"}

    logger.info("Pulling HubSpot content attribution data")
    headers = {
        "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    # Get deals with content UTM attribution in last 30 days
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=30)

    payload = {
        "filterGroups": [{
            "filters": [
                {
                    "propertyName": "hs_analytics_first_url",
                    "operator": "CONTAINS_TOKEN",
                    "value": "utm_medium=content",
                },
                {
                    "propertyName": "createdate",
                    "operator": "GTE",
                    "value": str(int(start_date.timestamp() * 1000)),
                },
            ]
        }],
        "properties": ["dealname", "amount", "dealstage", "hs_analytics_first_url"],
        "limit": 100,
    }

    try:
        with httpx.Client(timeout=20) as client:
            resp = client.post(
                "https://api.hubapi.com/crm/v3/objects/deals/search",
                headers=headers,
                json=payload,
            )
        data = resp.json()
        deals = data.get("results", [])
        total_value = sum(
            float(d.get("properties", {}).get("amount") or 0) for d in deals
        )
        return {
            "deals_influenced": len(deals),
            "total_pipeline_value": total_value,
            "deals": [
                {
                    "name": d["properties"].get("dealname"),
                    "stage": d["properties"].get("dealstage"),
                    "amount": d["properties"].get("amount"),
                }
                for d in deals[:5]
            ],
        }
    except Exception as e:
        logger.error(f"HubSpot error: {e}")
        return {"error": str(e)}


def build_slack_report(pipeline_stats: dict, hubspot_data: dict) -> dict:
    """Build Slack message payload."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Summarize article production
    tier1_published = sum(
        row[2] for row in pipeline_stats["article_stats"]
        if row[0] == 1 and row[1] == "published"
    )
    tier2_published = sum(
        row[2] for row in pipeline_stats["article_stats"]
        if row[0] == 2 and row[1] == "published"
    )
    tier2_pending = sum(
        row[2] for row in pipeline_stats["article_stats"]
        if row[0] == 2 and row[1] == "pending_approval"
    )

    # Assets this week
    total_assets = sum(row[1] for row in pipeline_stats["asset_stats"])
    published_assets = sum(row[2] for row in pipeline_stats["asset_stats"])

    # HubSpot
    deals_influenced = hubspot_data.get("deals_influenced", 0)
    pipeline_value = hubspot_data.get("total_pipeline_value", 0)

    pending_approvals = pipeline_stats["pending_approvals"]

    blocks = [
        {
            "type": "header",
            "text": {"type": "plain_text", "text": f"📊 Content Pipeline Weekly Report — {now}"}
        },
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Tier 1 Published (30d):*\n{tier1_published} pillar articles"},
                {"type": "mrkdwn", "text": f"*Tier 2 Published (30d):*\n{tier2_published} cluster articles"},
                {"type": "mrkdwn", "text": f"*Pending Approval:*\n{tier2_pending} articles"},
                {"type": "mrkdwn", "text": f"*Assets This Week:*\n{published_assets}/{total_assets} published"},
            ]
        },
        {"type": "divider"},
        {
            "type": "section",
            "fields": [
                {"type": "mrkdwn", "text": f"*Deals Influenced (30d):*\n{deals_influenced} deals"},
                {"type": "mrkdwn", "text": f"*Pipeline Value:*\n${pipeline_value:,.0f}"},
            ]
        },
    ]

    if pending_approvals > 0:
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"⚠️ *{pending_approvals} article(s) pending human approval* in Telegram review queue."}
        })

    # Distribution health
    dist_issues = [
        row for row in pipeline_stats["distribution_stats"]
        if row[1] > 0 and row[2] / row[1] < 0.8
    ]
    if dist_issues:
        issue_text = "\n".join([f"• {row[0]}: {row[2]}/{row[1]} success" for row in dist_issues])
        blocks.append({
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"⚠️ *Distribution Issues:*\n{issue_text}"}
        })

    return {"blocks": blocks, "text": f"Content Pipeline Report {now}"}


def send_slack_report(payload: dict) -> bool:
    """Send report to Slack."""
    with httpx.Client(timeout=15) as client:
        resp = client.post(SLACK_WEBHOOK_URL, json=payload)
    success = resp.status_code == 200
    if success:
        logger.info("Slack report sent successfully")
    else:
        logger.error(f"Slack report failed: {resp.status_code} {resp.text}")
    return success


def run_weekly_report():
    """Full weekly measurement report pipeline."""
    logger.info("Starting weekly measurement report")

    pipeline_stats = get_pipeline_stats()
    hubspot_data = get_hubspot_content_pipeline()

    slack_payload = build_slack_report(pipeline_stats, hubspot_data)
    send_slack_report(slack_payload)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "pipeline_stats": {
            "tier1_articles": [r for r in pipeline_stats["article_stats"] if r[0] == 1],
            "tier2_articles": [r for r in pipeline_stats["article_stats"] if r[0] == 2],
            "pending_approvals": pipeline_stats["pending_approvals"],
        },
        "hubspot": hubspot_data,
    }

    logger.info("Weekly report complete")
    return report


if __name__ == "__main__":
    result = run_weekly_report()
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
