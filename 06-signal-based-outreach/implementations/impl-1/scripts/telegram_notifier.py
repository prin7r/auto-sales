#!/usr/bin/env python3
"""
Telegram Notifier — Hiring Signal Tracker
Sends Tier 1 ICP alerts to a Telegram chat when a high-score company is found.
Also sends daily summary.
"""

import json
import logging
import os
from datetime import datetime, timezone

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [TG_NOTIFIER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
TIER1_THRESHOLD = int(os.getenv("TIER1_SCORE_THRESHOLD", "8"))
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send_message(text: str, parse_mode: str = "HTML") -> bool:
    """Send a message to the configured Telegram chat."""
    try:
        resp = requests.post(
            f"{TELEGRAM_API}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text, "parse_mode": parse_mode},
            timeout=10,
        )
        resp.raise_for_status()
        return True
    except requests.RequestException as e:
        log.warning(f"Telegram send error: {e}")
        return False


def alert_tier1_company(
    company_name: str,
    job_title: str,
    job_url: str,
    icp_score: float,
    keyword_matched: str,
    contact_name: str,
    contact_email: str,
    contact_role: str,
) -> bool:
    text = (
        f"🎯 <b>TIER 1 HIRING SIGNAL</b>\n\n"
        f"<b>Company:</b> {company_name}\n"
        f"<b>Posting:</b> {job_title}\n"
        f"<b>ICP Score:</b> {icp_score}/10\n"
        f"<b>Keyword:</b> {keyword_matched}\n\n"
        f"<b>Contact found:</b> {contact_name} — {contact_role}\n"
        f"<b>Email:</b> <code>{contact_email}</code>\n\n"
        f"<b>Job URL:</b> {job_url}\n\n"
        f"Sequence queued in Instantly.ai ✅"
    )
    return send_message(text)


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "hiring_tracker"),
        user=os.getenv("POSTGRES_USER", "hiring_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def send_daily_summary() -> None:
    """Pull today's stats and send a summary to Telegram."""
    conn = get_db_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    COUNT(DISTINCT jp.id) as jobs_today,
                    COUNT(DISTINCT c.id) as contacts_enriched,
                    COUNT(DISTINCT os.id) as sequences_started,
                    COUNT(DISTINCT CASE WHEN jp.icp_score >= %s THEN jp.id END) as tier1_found
                FROM job_postings jp
                LEFT JOIN contacts c ON c.job_posting_id = jp.id
                LEFT JOIN outreach_sequences os ON os.contact_id = c.id
                WHERE DATE(jp.created_at) = CURRENT_DATE
                """,
                (TIER1_THRESHOLD,),
            )
            stats = cur.fetchone()
    finally:
        conn.close()

    if not stats:
        return

    text = (
        f"📊 <b>Daily Hiring Signal Report</b>\n"
        f"{datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n\n"
        f"🔎 Jobs scanned today: <b>{stats['jobs_today']}</b>\n"
        f"👤 Contacts enriched: <b>{stats['contacts_enriched']}</b>\n"
        f"📧 Sequences started: <b>{stats['sequences_started']}</b>\n"
        f"🎯 Tier 1 companies: <b>{stats['tier1_found']}</b>\n"
    )
    send_message(text)
    log.info("Daily summary sent to Telegram")


def send_tier1_alerts_for_unsent() -> None:
    """Find Tier 1 sequences started today and send alerts if not yet notified."""
    conn = get_db_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    jp.company_name, jp.job_title, jp.job_url,
                    jp.icp_score, jp.keyword_matched,
                    c.first_name, c.last_name, c.email, c.job_title as contact_title
                FROM outreach_sequences os
                JOIN contacts c ON c.id = os.contact_id
                JOIN job_postings jp ON jp.id = os.job_posting_id
                WHERE jp.icp_score >= %s
                  AND DATE(os.created_at) = CURRENT_DATE
                  AND os.sequence_status = 'active'
                ORDER BY jp.icp_score DESC
                LIMIT 10
                """,
                (TIER1_THRESHOLD,),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    for row in rows:
        contact_name = f"{row['first_name'] or ''} {row['last_name'] or ''}".strip()
        alert_tier1_company(
            company_name=row["company_name"] or "Unknown",
            job_title=row["job_title"] or "",
            job_url=row["job_url"] or "",
            icp_score=float(row["icp_score"] or 0),
            keyword_matched=row["keyword_matched"] or "",
            contact_name=contact_name or "Unknown",
            contact_email=row["email"] or "",
            contact_role=row["contact_title"] or "",
        )


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "summary"
    if cmd == "summary":
        send_daily_summary()
    elif cmd == "alerts":
        send_tier1_alerts_for_unsent()
    elif cmd == "test":
        ok = send_message("✅ Telegram notifier test — Hiring Signal Tracker is connected!")
        print("OK" if ok else "FAILED")
