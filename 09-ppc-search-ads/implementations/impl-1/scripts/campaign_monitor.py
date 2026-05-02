"""
Campaign Monitor — Daily Health Check
Pulls stats from Adalysis (Google) + tapi-yandex-direct (Yandex).
Sends alerts to Slack (EN team) + Telegram (RU team) when thresholds breached.
Stores daily metrics in PostgreSQL.
"""

import os
import json
import logging
from datetime import date, timedelta, datetime, timezone
from typing import List, Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [CAMPAIGN_MONITOR] %(message)s")
logger = logging.getLogger(__name__)

ADALYSIS_API_KEY = os.getenv("ADALYSIS_API_KEY", "")
ADALYSIS_ACCOUNT_ID = os.getenv("ADALYSIS_ACCOUNT_ID", "")
SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ALERT_CHAT_ID = os.getenv("TELEGRAM_ALERT_CHAT_ID", "")
CPA_ALERT_THRESHOLD_PCT = float(os.getenv("CPA_ALERT_THRESHOLD_PCT", "25")) / 100
BUDGET_ALERT_THRESHOLD_PCT = float(os.getenv("BUDGET_ALERT_THRESHOLD_PCT", "80")) / 100
TARGET_CPA_GOOGLE = float(os.getenv("TARGET_CPA_GOOGLE", "150"))
TARGET_CPA_YANDEX = float(os.getenv("TARGET_CPA_YANDEX", "9000"))

GOOGLE_ADS_CAMPAIGN_IDS = [c.strip() for c in os.getenv("GOOGLE_ADS_CAMPAIGN_IDS", "").split(",") if c.strip()]
YANDEX_DIRECT_CAMPAIGN_IDS = [c.strip() for c in os.getenv("YANDEX_DIRECT_CAMPAIGN_IDS", "").split(",") if c.strip()]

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


def get_adalysis_health(account_id: str) -> dict:
    """Pull Google Ads health score from Adalysis API."""
    if not ADALYSIS_API_KEY:
        logger.warning("Adalysis API key not configured")
        return {}

    logger.info(f"Pulling Adalysis health for account {account_id}")
    headers = {
        "Authorization": f"Bearer {ADALYSIS_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=30) as client:
            resp = client.get(
                f"https://app.adalysis.com/api/v2/accounts/{account_id}/health",
                headers=headers,
            )
        if resp.status_code == 200:
            return resp.json()
        else:
            logger.warning(f"Adalysis health API: {resp.status_code}")
            return {}
    except Exception as e:
        logger.error(f"Adalysis API error: {e}")
        return {}


def check_cpa_deviation(metrics: List[dict], target_cpa: float, platform: str) -> List[dict]:
    """Identify campaigns where CPA deviates more than threshold from target."""
    alerts = []
    for m in metrics:
        if not m.get("cpa") or m.get("conversions", 0) < 1:
            continue
        deviation = (m["cpa"] - target_cpa) / target_cpa
        if abs(deviation) > CPA_ALERT_THRESHOLD_PCT:
            direction = "above" if deviation > 0 else "below"
            alerts.append({
                "platform": platform,
                "campaign_name": m.get("name", m.get("campaign_name", "Unknown")),
                "campaign_id": m.get("platform_campaign_id", m.get("campaign_id", "")),
                "alert_type": "cpa_deviation",
                "severity": "critical" if abs(deviation) > 0.5 else "warning",
                "message": (
                    f"CPA {direction} target by {abs(deviation):.0%}: "
                    f"${m['cpa']:.2f} vs target ${target_cpa:.2f} "
                    f"({m.get('conversions', 0):.0f} conversions, ${m.get('cost', 0):.2f} spend)"
                ),
                "metric_value": m["cpa"],
                "threshold_value": target_cpa,
            })
    return alerts


def check_budget_pacing(metrics: List[dict], platform: str) -> List[dict]:
    """Alert when daily budget consumption is too high relative to time of day."""
    import datetime as dt
    current_hour = dt.datetime.now().hour
    expected_pct = current_hour / 24  # Linear pacing assumption

    alerts = []
    for m in metrics:
        if not m.get("daily_budget") or m.get("daily_budget", 0) == 0:
            continue
        spend = m.get("cost", 0)
        pct = spend / m["daily_budget"]

        if pct > BUDGET_ALERT_THRESHOLD_PCT and pct > expected_pct + 0.15:
            alerts.append({
                "platform": platform,
                "campaign_name": m.get("name", "Unknown"),
                "campaign_id": m.get("platform_campaign_id", ""),
                "alert_type": "budget_pacing",
                "severity": "warning",
                "message": f"Budget {pct:.0%} consumed at {current_hour}:00 UTC ({expected_pct:.0%} expected) — ${spend:.2f}/${m['daily_budget']:.2f}",
                "metric_value": pct,
                "threshold_value": BUDGET_ALERT_THRESHOLD_PCT,
            })
    return alerts


def save_alerts_to_db(alerts: List[dict]):
    """Save alerts to PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for alert in alerts:
                cur.execute(
                    """INSERT INTO alerts
                       (platform, alert_type, severity, message, metric_value, threshold_value)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (
                        alert["platform"],
                        alert["alert_type"],
                        alert["severity"],
                        alert["message"],
                        alert.get("metric_value"),
                        alert.get("threshold_value"),
                    ),
                )


def send_slack_alert(alerts: List[dict], platform_stats: dict):
    """Send alert summary to Slack."""
    if not SLACK_WEBHOOK_URL:
        return

    if not alerts:
        # Daily OK summary
        message = {
            "text": f"✅ Daily PPC Health Check — {date.today()} — No critical issues",
            "blocks": [
                {"type": "section", "text": {"type": "mrkdwn", "text": f"*Daily PPC Health* — {date.today()}"}},
                {"type": "section", "fields": [
                    {"type": "mrkdwn", "text": f"*Google Ads:*\n{platform_stats.get('google_ads', {}).get('summary', 'No data')}"},
                    {"type": "mrkdwn", "text": f"*Yandex.Direct:*\n{platform_stats.get('yandex_direct', {}).get('summary', 'No data')}"},
                ]}
            ]
        }
    else:
        critical = [a for a in alerts if a["severity"] == "critical"]
        warnings = [a for a in alerts if a["severity"] == "warning"]

        alert_text = []
        for a in alerts[:5]:
            emoji = "🔴" if a["severity"] == "critical" else "🟡"
            alert_text.append(f"{emoji} *{a['campaign_name']}* ({a['platform']}): {a['message']}")

        message = {
            "text": f"🚨 PPC Alerts: {len(critical)} critical, {len(warnings)} warnings",
            "blocks": [
                {"type": "section", "text": {"type": "mrkdwn", "text": "\n".join(alert_text[:5])}},
            ]
        }

    try:
        httpx.post(SLACK_WEBHOOK_URL, json=message, timeout=10)
        logger.info(f"Slack alert sent: {len(alerts)} issues")
    except Exception as e:
        logger.error(f"Slack alert failed: {e}")


def send_telegram_alert(alerts: List[dict]):
    """Send alert to Telegram (Russian team)."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_ALERT_CHAT_ID:
        return

    if not alerts:
        text = f"✅ Ежедневная проверка кампаний — {date.today()} — Всё в норме"
    else:
        critical = [a for a in alerts if a["severity"] == "critical"]
        text_lines = [f"⚠️ PPC Alert — {date.today()} — {len(alerts)} проблем:"]
        for a in alerts[:3]:
            emoji = "🔴" if a["severity"] == "critical" else "🟡"
            text_lines.append(f"{emoji} {a.get('campaign_name', '')}: {a['message']}")
        text = "\n".join(text_lines)

    try:
        httpx.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_ALERT_CHAT_ID, "text": text, "parse_mode": "Markdown"},
            timeout=10,
        )
        logger.info("Telegram alert sent")
    except Exception as e:
        logger.error(f"Telegram alert failed: {e}")


def run_daily_health_check() -> dict:
    """
    Full daily health check pipeline:
    1. Pull Google Ads stats via Adalysis + direct API
    2. Pull Yandex.Direct stats
    3. Check CPA deviation + budget pacing
    4. Send Slack + Telegram alerts
    5. Return summary
    """
    from scripts.google_ads_client import get_campaign_stats as google_stats
    from scripts.yandex_direct_client import get_campaign_stats as yandex_stats

    logger.info(f"Starting daily health check: {date.today()}")

    all_alerts = []
    platform_stats = {}

    # --- Google Ads ---
    try:
        g_stats = google_stats(GOOGLE_ADS_CAMPAIGN_IDS if GOOGLE_ADS_CAMPAIGN_IDS else None)
        if g_stats:
            g_total_cost = sum(s.get("cost", 0) for s in g_stats)
            g_total_conv = sum(s.get("conversions", 0) for s in g_stats)
            g_avg_cpa = g_total_cost / g_total_conv if g_total_conv > 0 else None

            platform_stats["google_ads"] = {
                "campaigns": len(g_stats),
                "total_cost": round(g_total_cost, 2),
                "total_conversions": round(g_total_conv, 2),
                "avg_cpa": round(g_avg_cpa, 2) if g_avg_cpa else None,
                "summary": f"{len(g_stats)} campaigns | ${g_total_cost:.0f} spend | {g_total_conv:.0f} conv",
            }

            cpa_alerts = check_cpa_deviation(g_stats, TARGET_CPA_GOOGLE, "google_ads")
            budget_alerts = check_budget_pacing(g_stats, "google_ads")
            all_alerts.extend(cpa_alerts + budget_alerts)

    except Exception as e:
        logger.error(f"Google Ads monitoring error: {e}")
        platform_stats["google_ads"] = {"error": str(e)}

    # --- Yandex.Direct ---
    try:
        y_stats = yandex_stats(YANDEX_DIRECT_CAMPAIGN_IDS if YANDEX_DIRECT_CAMPAIGN_IDS else [])
        if y_stats:
            y_total_cost = sum(float(s.get("Cost", 0) or 0) for s in y_stats)
            y_total_conv = sum(float(s.get("Conversions", 0) or 0) for s in y_stats)

            platform_stats["yandex_direct"] = {
                "campaigns": len(y_stats),
                "total_cost": round(y_total_cost, 2),
                "total_conversions": round(y_total_conv, 2),
                "summary": f"{len(y_stats)} campaigns | {y_total_cost:.0f} RUB spend | {y_total_conv:.0f} conv",
            }

    except Exception as e:
        logger.error(f"Yandex.Direct monitoring error: {e}")
        platform_stats["yandex_direct"] = {"error": str(e)}

    # --- Adalysis health check ---
    if ADALYSIS_API_KEY and ADALYSIS_ACCOUNT_ID:
        adalysis_data = get_adalysis_health(ADALYSIS_ACCOUNT_ID)
        platform_stats["adalysis"] = adalysis_data

    # --- Save + notify ---
    if all_alerts:
        save_alerts_to_db(all_alerts)

    send_slack_alert(all_alerts, platform_stats)
    send_telegram_alert(all_alerts)

    summary = {
        "date": str(date.today()),
        "platforms": platform_stats,
        "alerts": {
            "total": len(all_alerts),
            "critical": len([a for a in all_alerts if a["severity"] == "critical"]),
            "warnings": len([a for a in all_alerts if a["severity"] == "warning"]),
        },
    }

    logger.info(f"Health check complete: {summary['alerts']}")
    return summary


if __name__ == "__main__":
    result = run_daily_health_check()
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
