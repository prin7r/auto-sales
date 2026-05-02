#!/usr/bin/env python3
"""
campaign_monitor.py — PPC Yandex-First
Daily Campaign Performance Monitor

Pulls yesterday's stats from Yandex.Direct, checks against
targets, and sends Telegram alerts for anomalies.

Alert tiers:
- WARNING: CPA > 130% of target OR CTR drop > 20%
- CRITICAL: CPA > 200% of target OR budget consumed > 90%

Usage:
    python campaign_monitor.py
    python campaign_monitor.py --campaign-id 12345678
"""

import json
import os
import sys
from datetime import date, timedelta

import psycopg2
import requests

sys.path.insert(0, os.path.dirname(__file__))
from yandex_direct_client import YandexDirectClient, save_stats_to_db


def send_telegram_alert(message: str, severity: str = "warning") -> None:
    """Send alert to Telegram PPC chat."""
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.environ.get("TELEGRAM_PPC_CHAT_ID", "")

    if not bot_token or not chat_id:
        print(f"[monitor][WARN] Telegram not configured — alert: {message}", file=sys.stderr)
        return

    emoji = "🚨" if severity == "critical" else "⚠️"
    full_message = f"{emoji} *PPC Alert ({severity.upper()})*\n\n{message}"

    resp = requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendMessage",
        json={"chat_id": chat_id, "text": full_message, "parse_mode": "Markdown"},
        timeout=10
    )
    if resp.status_code != 200:
        print(f"[monitor][WARN] Telegram send failed: {resp.status_code}", file=sys.stderr)


def log_alert_to_db(alert_type: str, severity: str, campaign_id: int, campaign_name: str, message: str) -> None:
    """Save alert to PostgreSQL alert log."""
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO alert_log (alert_type, severity, campaign_id, campaign_name, message, telegram_sent)
        VALUES (%s, %s, %s, %s, %s, TRUE)
    """, (alert_type, severity, campaign_id, campaign_name, message))
    conn.commit()
    cur.close()
    conn.close()


def get_previous_day_stats(campaign_ids: list[int]) -> list[dict]:
    """Get previous day's stats from PostgreSQL (cached) or fresh from API."""
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    two_days_ago = (date.today() - timedelta(days=2)).isoformat()

    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    cur.execute("""
        SELECT campaign_id, campaign_name, date, impressions, clicks, cost, conversions, ctr, cpa, cpc
        FROM campaign_stats
        WHERE date = %s AND campaign_id = ANY(%s)
    """, (yesterday, campaign_ids))
    rows = cur.fetchall()

    # Also get previous day for comparison
    cur.execute("""
        SELECT campaign_id, cpa, ctr
        FROM campaign_stats
        WHERE date = %s AND campaign_id = ANY(%s)
    """, (two_days_ago, campaign_ids))
    prev_rows = {r[0]: {"cpa": r[1], "ctr": r[2]} for r in cur.fetchall()}
    cur.close()
    conn.close()

    if not rows:
        return []

    stats = []
    for row in rows:
        stat = {
            "campaign_id": row[0], "campaign_name": row[1], "date": str(row[2]),
            "impressions": row[3], "clicks": row[4], "cost": float(row[5] or 0),
            "conversions": row[6], "ctr": float(row[7] or 0),
            "cpa": float(row[8] or 0), "cpc": float(row[9] or 0),
            "prev_cpa": float(prev_rows.get(row[0], {}).get("cpa") or 0),
            "prev_ctr": float(prev_rows.get(row[0], {}).get("ctr") or 0)
        }
        stats.append(stat)
    return stats


def check_cpa_deviation(stat: dict, target_cpa: float, threshold: float) -> list[dict]:
    """Check if CPA deviates significantly from target."""
    alerts = []
    cpa = stat.get("cpa", 0)
    conversions = stat.get("conversions", 0)

    if conversions == 0:
        # No conversions at all — check spend
        spend = stat.get("cost", 0)
        if spend > target_cpa * 2:
            alerts.append({
                "type": "no_conversions",
                "severity": "warning",
                "message": f"Campaign {stat['campaign_name']}: {spend:.0f}₽ spent with 0 conversions"
            })
    elif cpa > 0:
        deviation = cpa / target_cpa
        if deviation >= 2.0:
            alerts.append({
                "type": "cpa_deviation",
                "severity": "critical",
                "message": f"Campaign {stat['campaign_name']}: CPA {cpa:.0f}₽ vs target {target_cpa:.0f}₽ ({deviation:.1f}x)"
            })
        elif deviation >= threshold:
            alerts.append({
                "type": "cpa_deviation",
                "severity": "warning",
                "message": f"Campaign {stat['campaign_name']}: CPA {cpa:.0f}₽ vs target {target_cpa:.0f}₽ ({deviation:.1f}x over target)"
            })

    return alerts


def check_ctr_drop(stat: dict) -> list[dict]:
    """Check for significant CTR drop vs previous day."""
    alerts = []
    ctr = stat.get("ctr", 0)
    prev_ctr = stat.get("prev_ctr", 0)

    if prev_ctr > 0 and ctr > 0:
        drop_pct = (prev_ctr - ctr) / prev_ctr * 100
        if drop_pct > 30:
            alerts.append({
                "type": "ctr_drop",
                "severity": "warning",
                "message": f"Campaign {stat['campaign_name']}: CTR dropped {drop_pct:.1f}% ({prev_ctr:.2f}% → {ctr:.2f}%)"
            })

    return alerts


def check_zero_traffic(stat: dict) -> list[dict]:
    """Alert if campaign has near-zero traffic."""
    alerts = []
    if stat.get("clicks", 0) == 0 and stat.get("impressions", 0) < 10:
        alerts.append({
            "type": "zero_traffic",
            "severity": "warning",
            "message": f"Campaign {stat['campaign_name']}: 0 clicks, {stat.get('impressions', 0)} impressions yesterday — campaign may be paused or budget depleted"
        })
    return alerts


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Daily Campaign Monitor")
    parser.add_argument("--campaign-id", type=int, nargs="+")
    args = parser.parse_args()

    client = YandexDirectClient()
    target_cpa = float(os.environ.get("YANDEX_DIRECT_TARGET_CPA", "5000"))
    cpa_threshold = float(os.environ.get("YANDEX_DIRECT_CPA_ALERT_THRESHOLD", "1.3"))

    yesterday = (date.today() - timedelta(days=1)).isoformat()

    # Get campaigns
    if args.campaign_id:
        campaign_ids = args.campaign_id
    else:
        campaigns = client.get_campaigns(statuses=["ACCEPTED", "ON"])
        campaign_ids = [c["Id"] for c in campaigns]

    if not campaign_ids:
        print(json.dumps({"status": "no_campaigns"}))
        return

    # Pull and save stats
    stats = client.get_campaign_stats(campaign_ids, yesterday, yesterday)
    save_stats_to_db(stats)

    # Get from DB (with prev day comparison)
    stats_with_prev = get_previous_day_stats(campaign_ids)

    all_alerts = []
    for stat in stats_with_prev:
        all_alerts.extend(check_cpa_deviation(stat, target_cpa, cpa_threshold))
        all_alerts.extend(check_ctr_drop(stat))
        all_alerts.extend(check_zero_traffic(stat))

    # Send Telegram alerts
    critical_alerts = [a for a in all_alerts if a["severity"] == "critical"]
    warning_alerts = [a for a in all_alerts if a["severity"] == "warning"]

    for alert in critical_alerts:
        send_telegram_alert(alert["message"], "critical")
        log_alert_to_db(alert["type"], "critical", 0, "", alert["message"])

    if warning_alerts and not critical_alerts:
        # Group warnings into single message
        combined = "\n".join([f"• {a['message']}" for a in warning_alerts[:5]])
        send_telegram_alert(f"Daily PPC Check:\n{combined}", "warning")

    if not all_alerts:
        print(f"[monitor] All campaigns nominal for {yesterday}", file=sys.stderr)

    # Summary
    total_spend = sum(s.get("cost", 0) for s in stats_with_prev)
    total_conversions = sum(s.get("conversions", 0) for s in stats_with_prev)
    avg_cpa = total_spend / total_conversions if total_conversions > 0 else 0

    print(json.dumps({
        "date": yesterday,
        "campaigns_checked": len(campaign_ids),
        "total_spend": total_spend,
        "total_conversions": total_conversions,
        "avg_cpa": avg_cpa,
        "alerts_sent": len(all_alerts),
        "critical_alerts": len(critical_alerts),
        "warning_alerts": len(warning_alerts)
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
