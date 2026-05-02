"""
Campaign Monitor — Hourly Health Check
Pulls stats from Google Ads + Yandex.Direct, calculates CPA deviation,
budget pacing, and sends Slack alerts when thresholds are exceeded.
"""

import os
import json
import logging
from datetime import date, timedelta
from typing import Optional, List
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [CAMPAIGN_MONITOR] %(message)s")
logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_CHANNEL_ALERTS = os.getenv("SLACK_CHANNEL_ALERTS", "#ppc-alerts")
CPA_DEVIATION_THRESHOLD = float(os.getenv("CPA_DEVIATION_ALERT_THRESHOLD", "25"))  # percentage
BUDGET_PACING_ALERT_PCT = float(os.getenv("BUDGET_PACING_ALERT_PCT", "80"))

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


def _slack(text: str) -> None:
    if not SLACK_WEBHOOK_URL:
        logger.info(f"[SLACK WOULD SEND]: {text[:100]}")
        return
    try:
        with httpx.Client(timeout=10) as client:
            client.post(SLACK_WEBHOOK_URL, json={"text": text, "channel": SLACK_CHANNEL_ALERTS})
    except Exception as e:
        logger.warning(f"Slack alert failed: {e}")


def get_baseline_cpa(platform: str, campaign_id: str, days: int = 14) -> Optional[float]:
    """Get average CPA over last N days as baseline."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT AVG(cpa)
                   FROM campaign_stats
                   WHERE platform = %s
                     AND platform_campaign_id = %s
                     AND stat_date >= CURRENT_DATE - %s
                     AND cpa IS NOT NULL
                     AND cpa > 0""",
                (platform, campaign_id, days),
            )
            row = cur.fetchone()
    return float(row[0]) if row and row[0] else None


def check_cpa_deviation(stats: List[dict]) -> List[dict]:
    """
    Check if current CPA deviates from 14-day baseline by more than threshold.
    Returns list of alerts.
    """
    alerts = []

    for stat in stats:
        current_cpa = stat.get("cpa")
        if not current_cpa or current_cpa <= 0:
            continue

        baseline = get_baseline_cpa(stat["platform"], stat["platform_campaign_id"])
        if not baseline:
            continue

        deviation_pct = ((current_cpa - baseline) / baseline) * 100

        if abs(deviation_pct) >= CPA_DEVIATION_THRESHOLD:
            direction = "increased" if deviation_pct > 0 else "decreased"
            alert = {
                "type": "cpa_deviation",
                "platform": stat["platform"],
                "campaign_id": stat["platform_campaign_id"],
                "campaign_name": stat.get("campaign_name", ""),
                "current_cpa": current_cpa,
                "baseline_cpa": baseline,
                "deviation_pct": deviation_pct,
                "direction": direction,
            }
            alerts.append(alert)
            logger.warning(f"CPA alert: {stat.get('campaign_name')} "
                           f"CPA {direction} by {abs(deviation_pct):.1f}%")

    return alerts


def check_zero_conversions(stats: List[dict]) -> List[dict]:
    """Flag campaigns with spend but zero conversions today."""
    alerts = []
    for stat in stats:
        if stat.get("cost", 0) > 100 and stat.get("conversions", 0) == 0:
            alerts.append({
                "type": "zero_conversions",
                "platform": stat["platform"],
                "campaign_id": stat["platform_campaign_id"],
                "campaign_name": stat.get("campaign_name", ""),
                "cost": stat.get("cost"),
                "clicks": stat.get("clicks"),
            })
    return alerts


def save_alerts(alerts: List[dict]) -> None:
    """Save alerts to PostgreSQL for history tracking."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for alert in alerts:
                cur.execute(
                    """INSERT INTO cpa_alerts
                       (platform, platform_campaign_id, campaign_name, alert_type,
                        baseline_cpa, current_cpa, deviation_pct, slack_message_sent)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)""",
                    (
                        alert.get("platform"), alert.get("campaign_id"),
                        alert.get("campaign_name"), alert.get("type"),
                        alert.get("baseline_cpa"), alert.get("current_cpa"),
                        alert.get("deviation_pct"),
                    ),
                )


def format_slack_alert(alerts: List[dict]) -> str:
    """Format multiple alerts into a single Slack message."""
    if not alerts:
        return ""

    cpa_alerts = [a for a in alerts if a["type"] == "cpa_deviation"]
    zero_conv = [a for a in alerts if a["type"] == "zero_conversions"]

    lines = ["*🚨 PPC Campaign Alerts*", ""]

    if cpa_alerts:
        lines.append("*CPA Deviation:*")
        for a in cpa_alerts:
            icon = "🔴" if a["deviation_pct"] > 0 else "🟡"
            lines.append(
                f"  {icon} *{a['campaign_name']}* ({a['platform']}): "
                f"CPA {a['direction']} by {abs(a['deviation_pct']):.1f}% "
                f"({a['baseline_cpa']:.0f} → {a['current_cpa']:.0f})"
            )
        lines.append("")

    if zero_conv:
        lines.append("*Zero Conversions with Spend:*")
        for a in zero_conv:
            lines.append(
                f"  ⚠️ *{a['campaign_name']}* ({a['platform']}): "
                f"{a['clicks']} clicks, {a['cost']:.0f} spend, 0 conversions"
            )
        lines.append("")

    lines += [
        "Action: review campaigns in Google Ads / Yandex.Direct",
        f"Full history: `SELECT * FROM cpa_alerts WHERE alert_date = CURRENT_DATE;`",
    ]

    return "\n".join(lines)


def run_hourly_check() -> dict:
    """
    Hourly campaign health check:
    1. Pull today's stats from both platforms
    2. Check CPA deviation vs 14-day baseline
    3. Check for zero conversions with spend
    4. Send Slack alerts if thresholds exceeded
    """
    logger.info("=== Hourly Campaign Health Check START ===")

    from scripts.google_ads_client import get_campaign_stats as google_stats
    from scripts.yandex_direct_client import get_campaign_stats as yandex_stats

    today = date.today()
    all_stats = []

    # Pull Google Ads
    customer_ids = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]
    for customer_id in customer_ids:
        try:
            stats = google_stats(customer_id, date_from=today, date_to=today)
            all_stats.extend(stats)
        except Exception as e:
            logger.error(f"Google Ads stats failed for {customer_id}: {e}")

    # Pull Yandex.Direct
    try:
        stats = yandex_stats(date_from=today, date_to=today)
        all_stats.extend(stats)
    except Exception as e:
        logger.error(f"Yandex.Direct stats failed: {e}")

    logger.info(f"Total campaigns: {len(all_stats)}")

    # Run checks
    all_alerts = []
    all_alerts.extend(check_cpa_deviation(all_stats))
    all_alerts.extend(check_zero_conversions(all_stats))

    if all_alerts:
        save_alerts(all_alerts)
        message = format_slack_alert(all_alerts)
        _slack(message)
        logger.warning(f"Sent {len(all_alerts)} alerts to Slack")
    else:
        logger.info("All campaigns healthy — no alerts")

    summary = {
        "campaigns_checked": len(all_stats),
        "alerts_sent": len(all_alerts),
        "cpa_alerts": len([a for a in all_alerts if a["type"] == "cpa_deviation"]),
        "zero_conv_alerts": len([a for a in all_alerts if a["type"] == "zero_conversions"]),
    }

    logger.info(f"=== Hourly Check COMPLETE: {summary} ===")
    return summary


def run_weekly_report() -> dict:
    """Generate weekly cross-platform performance summary for Slack."""
    logger.info("Generating weekly performance report")

    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT platform, SUM(clicks), SUM(cost), SUM(conversions),
                          CASE WHEN SUM(conversions) > 0 THEN SUM(cost)/SUM(conversions) ELSE NULL END as cpa,
                          COUNT(DISTINCT platform_campaign_id) as campaigns
                   FROM campaign_stats
                   WHERE stat_date >= CURRENT_DATE - 7
                   GROUP BY platform""",
            )
            rows = cur.fetchall()

    lines = ["*📊 Weekly PPC Performance Report*", ""]
    total_cost = 0
    total_conversions = 0

    for row in rows:
        platform, clicks, cost, conversions, cpa, campaigns = row
        cost = float(cost or 0)
        conversions = float(conversions or 0)
        total_cost += cost
        total_conversions += conversions

        lines += [
            f"*{platform.replace('_', ' ').title()}* ({campaigns} campaigns):",
            f"  Clicks: {int(clicks or 0):,} | Cost: {cost:,.0f} | Conversions: {conversions:.0f} | CPA: {cpa:.0f if cpa else 'N/A'}",
            "",
        ]

    if total_conversions > 0:
        lines.append(f"*Combined CPA: {total_cost/total_conversions:.0f}*")

    # Also get negative keyword summary
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT COUNT(*) FROM negative_keywords
                   WHERE added_at >= CURRENT_DATE - 7 AND added_by = 'auto_claude'"""
            )
            neg_added = cur.fetchone()[0]

    lines += ["", f"*Automation this week:* {neg_added} negatives auto-added by Claude"]

    message = "\n".join(lines)
    _slack(message)
    logger.info("Weekly report sent to Slack")
    return {"report_sent": True, "platforms": len(rows)}


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Campaign Monitor — hourly health check")
    parser.add_argument("--hourly-check", action="store_true")
    parser.add_argument("--weekly-report", action="store_true")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.hourly_check:
        result = run_hourly_check()
    elif args.weekly_report:
        result = run_weekly_report()
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(result, default=str, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
