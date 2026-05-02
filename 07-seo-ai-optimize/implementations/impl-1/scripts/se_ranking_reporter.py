#!/usr/bin/env python3
"""
SE Ranking Reporter — Dual-Market SEO Stack
Fetches keyword rankings from SE Ranking (Yandex + Google) and stores snapshots.
Sends weekly progress report to Telegram.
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
    format="%(asctime)s [SE_RANKING] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

SE_RANKING_API_KEY = os.getenv("SE_RANKING_API_KEY", "")
SE_RANKING_PROJECT_EN = os.getenv("SE_RANKING_PROJECT_ID_EN", "")
SE_RANKING_PROJECT_RU = os.getenv("SE_RANKING_PROJECT_ID_RU", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
SE_RANKING_BASE = "https://api4.seranking.com"


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "seo_tracker"),
        user=os.getenv("POSTGRES_USER", "seo_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def _se_headers() -> dict:
    return {
        "Authorization": f"Token {SE_RANKING_API_KEY}",
        "Content-Type": "application/json",
    }


def fetch_project_rankings(project_id: str, search_engine: str) -> list[dict]:
    """
    Fetch current keyword rankings for a project from SE Ranking.
    Docs: https://seranking.com/api.html
    Returns list of keyword ranking objects.
    """
    try:
        resp = requests.get(
            f"{SE_RANKING_BASE}/stat/keywords",
            params={
                "siteId": project_id,
                "dateFrom": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "dateTo": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            },
            headers=_se_headers(),
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else data.get("keywords", [])
    except requests.RequestException as e:
        log.warning(f"SE Ranking API error for project {project_id}: {e}")
        return []


def store_ranking_snapshot(rankings: list[dict], search_engine: str) -> int:
    """Store ranking snapshots in PostgreSQL. Returns number of rows stored."""
    if not rankings:
        return 0

    conn = get_db_conn()
    stored = 0
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                # Get keyword IDs by text for lookup
                cur.execute("SELECT id, en_keyword, ru_keyword FROM keyword_queue")
                kw_rows = cur.fetchall()
                kw_map = {}
                for row in kw_rows:
                    if row["en_keyword"]:
                        kw_map[row["en_keyword"].lower()] = row["id"]
                    if row["ru_keyword"]:
                        kw_map[row["ru_keyword"].lower()] = row["id"]

                today = datetime.now(timezone.utc).date()

                for r in rankings:
                    keyword_text = r.get("keyword", "") or r.get("name", "")
                    position = r.get("position") or r.get("pos")
                    url_ranked = r.get("url", "")

                    if not keyword_text or position is None:
                        continue

                    keyword_id = kw_map.get(keyword_text.lower())

                    try:
                        cur.execute(
                            """
                            INSERT INTO rank_snapshots
                                (keyword_id, keyword_text, search_engine, position, url_ranked, snapshot_date)
                            VALUES (%s, %s, %s, %s, %s, %s)
                            ON CONFLICT (keyword_id, search_engine, snapshot_date)
                            DO UPDATE SET position = EXCLUDED.position, url_ranked = EXCLUDED.url_ranked
                            """,
                            (keyword_id, keyword_text, search_engine, position, url_ranked, today),
                        )
                        stored += 1
                    except Exception as e:
                        log.warning(f"Rank snapshot insert error: {e}")
                        conn.rollback()
    finally:
        conn.close()

    return stored


def send_telegram_message(text: str) -> bool:
    try:
        resp = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
            timeout=10,
        )
        return resp.status_code == 200
    except requests.RequestException:
        return False


def generate_weekly_report() -> str:
    """Generate a formatted weekly ranking report."""
    conn = get_db_conn()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            # Latest rankings
            cur.execute(
                """
                SELECT v.*
                FROM v_latest_rankings v
                ORDER BY search_engine, COALESCE(position, 999) ASC
                LIMIT 20
                """
            )
            rankings = cur.fetchall()

            # Content funnel
            cur.execute("SELECT * FROM v_content_funnel")
            funnel = {row["language"]: row for row in cur.fetchall()}

            # Keywords in top 20
            cur.execute(
                """
                SELECT search_engine,
                    COUNT(*) FILTER (WHERE position <= 10) as top10,
                    COUNT(*) FILTER (WHERE position <= 20) as top20,
                    COUNT(*) FILTER (WHERE position <= 50) as top50
                FROM (
                    SELECT DISTINCT ON (keyword_id, search_engine)
                        search_engine, position
                    FROM rank_snapshots
                    ORDER BY keyword_id, search_engine, snapshot_date DESC
                ) latest
                GROUP BY search_engine
                """
            )
            rank_summary = {row["search_engine"]: row for row in cur.fetchall()}

    finally:
        conn.close()

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [f"📊 <b>Weekly SEO Report — {today}</b>\n"]

    # Ranking summary
    for engine in ["google", "yandex"]:
        rs = rank_summary.get(engine, {})
        flag = "🇬🇧" if engine == "google" else "🇷🇺"
        lines.append(
            f"{flag} <b>{engine.capitalize()}</b>: "
            f"Top 10: {rs.get('top10', 0)} | "
            f"Top 20: {rs.get('top20', 0)} | "
            f"Top 50: {rs.get('top50', 0)}"
        )

    lines.append("")

    # Content pipeline
    for lang in ["en", "ru"]:
        f = funnel.get(lang, {})
        flag = "🇬🇧" if lang == "en" else "🇷🇺"
        lines.append(
            f"{flag} Content ({lang.upper()}): "
            f"Published: {f.get('published', 0)} | "
            f"In review: {f.get('pending_review', 0)} | "
            f"Drafts: {f.get('drafts', 0)}"
        )

    lines.append("")

    # Top rankings
    if rankings:
        lines.append("🏆 <b>Top Rankings:</b>")
        for r in rankings[:10]:
            engine = "G" if r["search_engine"] == "google" else "Y"
            pos = r.get("position", "?")
            kw = (r.get("en_keyword") or r.get("ru_keyword") or "")[:40]
            lines.append(f"  [{engine}] #{pos} — {kw}")

    return "\n".join(lines)


def run_weekly_report() -> None:
    """Fetch rankings and send Telegram report."""
    log.info("Fetching SE Ranking data...")

    # Fetch EN/Google rankings
    if SE_RANKING_PROJECT_EN:
        google_rankings = fetch_project_rankings(SE_RANKING_PROJECT_EN, "google")
        stored = store_ranking_snapshot(google_rankings, "google")
        log.info(f"Google rankings stored: {stored}")

    # Fetch RU/Yandex rankings
    if SE_RANKING_PROJECT_RU:
        yandex_rankings = fetch_project_rankings(SE_RANKING_PROJECT_RU, "yandex")
        stored = store_ranking_snapshot(yandex_rankings, "yandex")
        log.info(f"Yandex rankings stored: {stored}")

    # Generate and send report
    report = generate_weekly_report()
    sent = send_telegram_message(report)
    log.info(f"Telegram report sent: {sent}")
    print(report)


if __name__ == "__main__":
    run_weekly_report()
