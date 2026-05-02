"""
se_ranking_reporter.py — SE Ranking API rank pull + Telegram weekly digest

Fetches Google and Yandex rank positions from SE Ranking API.
Calculates position deltas vs. previous week.
Sends Telegram digest to Russian team.
Logs to Google Sheets and PostgreSQL.

Usage:
  python se_ranking_reporter.py           # run weekly report
  python se_ranking_reporter.py --preview # show report without sending
"""

import os
import sys
import json
import argparse
import requests
import psycopg2
import gspread
from datetime import datetime, timezone, timedelta, date
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

SE_RANKING_API_KEY = os.environ["SE_RANKING_API_KEY"]
SE_RANKING_PROJECT_ID = os.environ["SE_RANKING_PROJECT_ID"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
SHEETS_ID = os.getenv("SHEETS_SPREADSHEET_ID", "")
SHEETS_SA = os.getenv("GOOGLE_SHEETS_SA_JSON", "config/sheets-service-account.json")
SHEETS_RANK_TAB = os.getenv("SHEETS_RANK_HISTORY_TAB", "rank_history")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'local_seo')} "
    f"user={os.getenv('POSTGRES_USER', 'local_seo')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)

SE_RANKING_BASE = "https://api.seranking.com"
SE_RANKING_HEADERS = {
    "Authorization": f"Token {SE_RANKING_API_KEY}",
    "Content-Type": "application/json",
}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def get_keyword_rankings() -> list[dict]:
    """Fetch current keyword positions from SE Ranking API."""
    resp = requests.get(
        f"{SE_RANKING_BASE}/v2/site/{SE_RANKING_PROJECT_ID}/positions/",
        headers=SE_RANKING_HEADERS,
        params={
            "date": date.today().isoformat(),
            "limit": 500,
        },
        timeout=30,
    )

    if resp.status_code == 401:
        print("[SE_REPORTER] Invalid SE Ranking API key")
        return []

    if resp.status_code != 200:
        print(f"[SE_REPORTER] SE Ranking API returned HTTP {resp.status_code}: {resp.text[:200]}")
        return []

    data = resp.json()
    rankings = []
    for item in data.get("keywords", data if isinstance(data, list) else []):
        keyword = item.get("keyword", item.get("name", ""))
        # SE Ranking returns separate positions for each search engine
        for engine_data in item.get("engines", [item]):
            engine = engine_data.get("engine", "google").lower()
            if engine not in ("google", "yandex"):
                continue
            pos = engine_data.get("position", engine_data.get("rank", 0))
            rankings.append({
                "keyword": keyword,
                "search_engine": engine,
                "position": pos if pos else 0,
                "url": engine_data.get("url", ""),
            })

    print(f"[SE_REPORTER] Fetched {len(rankings)} keyword positions from SE Ranking")
    return rankings


def get_previous_positions() -> dict[tuple, int]:
    """Get last week's positions from DB for delta calculation."""
    last_week = date.today() - timedelta(days=7)
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT keyword, search_engine, position
                FROM rank_snapshots
                WHERE snapshot_date = %s
                """,
                (last_week,),
            )
            return {(r[0], r[1]): r[2] for r in cur.fetchall()}
    finally:
        conn.close()


def save_rankings_to_db(rankings: list[dict], previous: dict[tuple, int]):
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            for r in rankings:
                prev_pos = previous.get((r["keyword"], r["search_engine"]), 0)
                delta = (prev_pos - r["position"]) if prev_pos and r["position"] else None
                cur.execute(
                    """
                    INSERT INTO rank_snapshots
                      (keyword, search_engine, position, position_delta, url, se_ranking_data)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (snapshot_date, keyword, search_engine)
                    DO UPDATE SET position=EXCLUDED.position, position_delta=EXCLUDED.position_delta
                    """,
                    (r["keyword"], r["search_engine"], r["position"], delta, r["url"], json.dumps(r)),
                )
            conn.commit()
    finally:
        conn.close()


def calculate_top_movers(rankings: list[dict], previous: dict[tuple, int]) -> dict:
    """Find biggest position improvements and losses."""
    movers = []
    for r in rankings:
        prev = previous.get((r["keyword"], r["search_engine"]), 0)
        if prev and r["position"]:
            delta = prev - r["position"]  # positive = moved up
            movers.append({**r, "delta": delta, "prev_position": prev})

    movers.sort(key=lambda x: x.get("delta", 0), reverse=True)
    return {
        "top_improvements": movers[:5],
        "top_losses": movers[-5:] if len(movers) >= 5 else [],
        "new_in_top20": [r for r in rankings if r.get("position", 0) <= 20 and not previous.get((r["keyword"], r["search_engine"]))],
    }


def build_telegram_digest(rankings: list[dict], movers: dict) -> str:
    """Build Telegram digest message in mixed EN/RU format."""
    today = date.today().strftime("%d.%m.%Y")
    total = len(rankings)
    in_top10 = len([r for r in rankings if 0 < r.get("position", 0) <= 10])
    in_top20 = len([r for r in rankings if 0 < r.get("position", 0) <= 20])

    google_rankings = [r for r in rankings if r["search_engine"] == "google"]
    yandex_rankings = [r for r in rankings if r["search_engine"] == "yandex"]

    lines = [
        f"📊 *Local SEO Week Report — {today}*",
        "",
        f"🔍 Google: {len(google_rankings)} keywords tracked | Top-10: {len([r for r in google_rankings if 0 < r.get('position',0) <= 10])}",
        f"🔍 Yandex: {len(yandex_rankings)} keywords tracked | Top-10: {len([r for r in yandex_rankings if 0 < r.get('position',0) <= 10])}",
        "",
    ]

    if movers["top_improvements"]:
        lines.append("📈 *Top movers (improved):*")
        for m in movers["top_improvements"][:3]:
            delta_str = f"+{m['delta']}" if m["delta"] > 0 else str(m["delta"])
            lines.append(f"• `{m['keyword'][:40]}` [{m['search_engine']}] #{m['prev_position']} → #{m['position']} ({delta_str})")
        lines.append("")

    if movers["top_losses"]:
        lines.append("📉 *Position losses:*")
        for m in movers["top_losses"][:3]:
            if m["delta"] < -2:  # Only significant losses
                lines.append(f"• `{m['keyword'][:40]}` [{m['search_engine']}] #{m['prev_position']} → #{m['position']} ({m['delta']})")
        lines.append("")

    if movers["new_in_top20"]:
        lines.append("🆕 *New in Top-20:*")
        for r in movers["new_in_top20"][:3]:
            lines.append(f"• `{r['keyword'][:40]}` [{r['search_engine']}] #{r['position']}")

    return "\n".join(lines)


def send_telegram_digest(message: str):
    resp = requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        json={"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "Markdown"},
        timeout=10,
    )
    if resp.status_code == 200:
        print("[SE_REPORTER] Telegram digest sent")
    else:
        print(f"[SE_REPORTER] Telegram error: {resp.status_code}")


def sync_to_sheets(rankings: list[dict]):
    if not SHEETS_ID or not os.path.exists(SHEETS_SA):
        return
    try:
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_file(SHEETS_SA, scopes=scopes)
        gc = gspread.authorize(creds)
        sh = gc.open_by_key(SHEETS_ID)
        ws = sh.worksheet(SHEETS_RANK_TAB)
        today = date.today().isoformat()
        rows = [[today, r["keyword"], r["search_engine"], r["position"], r["url"]] for r in rankings]
        ws.append_rows(rows, value_input_option="RAW")
        print(f"[SE_REPORTER] Synced {len(rows)} positions to Sheets")
    except Exception as e:
        print(f"[SE_REPORTER] Sheets sync error: {e}")


def main():
    parser = argparse.ArgumentParser(description="SE Ranking Weekly Reporter")
    parser.add_argument("--preview", action="store_true", help="Show report without sending")
    args = parser.parse_args()

    print(f"[SE_REPORTER] Running weekly rank report at {datetime.now(timezone.utc).isoformat()}")

    rankings = get_keyword_rankings()
    if not rankings:
        print("[SE_REPORTER] No ranking data available")
        return

    previous = get_previous_positions()
    movers = calculate_top_movers(rankings, previous)

    save_rankings_to_db(rankings, previous)
    sync_to_sheets(rankings)

    digest = build_telegram_digest(rankings, movers)
    print("\n" + digest + "\n")

    if not args.preview:
        send_telegram_digest(digest)

    print(json.dumps({
        "total_keywords": len(rankings),
        "top_improvements": len(movers["top_improvements"]),
        "new_in_top20": len(movers["new_in_top20"]),
    }))


if __name__ == "__main__":
    main()
