"""
progressive_scaling.py — Auto-adjust publishing volume based on indexing success rate

Logic:
  indexed_rate < 70%  → PAUSE publishing + Slack alert
  70% ≤ rate < 85%   → maintain current batch size
  rate ≥ 85%         → double batch size (max MAX_DAILY_BATCH_SIZE)

Usage:
  python progressive_scaling.py   # check rates and adjust batch size
"""

import os
import json
import requests
import psycopg2
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build

load_dotenv()

YANDEX_OAUTH_TOKEN = os.environ["YANDEX_OAUTH_TOKEN"]
YANDEX_USER_ID = os.environ["YANDEX_USER_ID"]
YANDEX_HOST_ID = os.environ["YANDEX_HOST_ID"]
GSC_SA_FILE = os.getenv("GSC_SERVICE_ACCOUNT_JSON", "config/gsc-service-account.json")
GSC_PROPERTY_URL = os.environ["GSC_PROPERTY_URL"]
SLACK_WEBHOOK = os.environ["SLACK_WEBHOOK_URL"]
CURRENT_BATCH = int(os.getenv("DAILY_PUBLISH_BATCH_SIZE", "10"))
MAX_BATCH = int(os.getenv("MAX_DAILY_BATCH_SIZE", "50"))

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'pseo_stack')} "
    f"user={os.getenv('POSTGRES_USER', 'pseo_stack')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)


def get_submitted_count() -> int:
    """Count total URLs submitted (published) from our DB."""
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM published_pages")
            return cur.fetchone()[0]
    finally:
        conn.close()


def get_google_indexed_count() -> int:
    """Get indexed page count from Google Search Console."""
    try:
        creds = service_account.Credentials.from_service_account_file(
            GSC_SA_FILE,
            scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
        )
        service = build("webmasters", "v3", credentials=creds)
        # Get index coverage summary
        resp = service.searchanalytics().query(
            siteUrl=GSC_PROPERTY_URL,
            body={
                "startDate": (datetime.now(timezone.utc).date() - timedelta(days=7)).isoformat(),
                "endDate": datetime.now(timezone.utc).date().isoformat(),
                "dimensions": ["page"],
                "rowLimit": 5000,
            },
        ).execute()
        return len(resp.get("rows", []))
    except Exception as e:
        print(f"[SCALING] GSC error: {e}")
        return 0


def get_yandex_indexed_count() -> int:
    """Get indexed page count from Yandex Webmaster API."""
    try:
        resp = requests.get(
            f"https://api.webmaster.yandex.net/v4/user/{YANDEX_USER_ID}/hosts/{YANDEX_HOST_ID}/summary",
            headers={"Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}"},
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("searchable_pages_count", 0)
    except Exception as e:
        print(f"[SCALING] Yandex Webmaster error: {e}")
    return 0


def send_slack_alert(message: str, emoji: str = "📊"):
    try:
        requests.post(
            SLACK_WEBHOOK,
            json={"text": f"{emoji} *pSEO Scaling Monitor*\n{message}"},
            timeout=10,
        )
    except Exception as e:
        print(f"[SCALING] Slack error: {e}")


def adjust_batch_size(current_batch: int, action: str, new_batch: int):
    """Persist new batch size to environment / DB config."""
    # Record in DB
    conn = psycopg2.connect(DB_DSN)
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO indexing_snapshots
                  (total_submitted, google_indexed, yandex_indexed, batch_size, action_taken)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (0, 0, 0, new_batch, action),  # counts filled below
            )
            conn.commit()
    finally:
        conn.close()
    print(f"[SCALING] Batch size: {current_batch} → {new_batch} ({action})")


def main():
    print(f"[SCALING] Checking indexing rates at {datetime.now(timezone.utc).isoformat()}")

    submitted = get_submitted_count()
    if submitted == 0:
        print("[SCALING] No pages submitted yet. Skip.")
        return

    google_indexed = get_google_indexed_count()
    yandex_indexed = get_yandex_indexed_count()

    google_rate = google_indexed / submitted if submitted > 0 else 0
    yandex_rate = yandex_indexed / submitted if submitted > 0 else 0

    # Use lower of the two rates as the conservative signal
    effective_rate = min(google_rate, yandex_rate) if yandex_indexed > 0 else google_rate

    print(f"[SCALING] Submitted: {submitted} | Google: {google_indexed} ({google_rate:.1%}) | Yandex: {yandex_indexed} ({yandex_rate:.1%})")
    print(f"[SCALING] Effective indexing rate: {effective_rate:.1%} | Current batch: {CURRENT_BATCH}/day")

    # Progressive scaling decision
    if effective_rate < 0.70:
        action = "pause"
        new_batch = 0
        msg = (
            f"Indexing rate dropped to {effective_rate:.1%}!\n"
            f"Published: {submitted} pages | Indexed Google: {google_indexed} | Yandex: {yandex_indexed}\n"
            "PAUSING publishing until rate recovers above 70%.\n"
            "Check: Search Console manual actions, robots.txt, server errors."
        )
        send_slack_alert(msg, emoji="🚨")

    elif 0.70 <= effective_rate < 0.85:
        action = "maintain"
        new_batch = CURRENT_BATCH
        msg = (
            f"Indexing rate: {effective_rate:.1%} (maintaining batch size {CURRENT_BATCH}/day)\n"
            f"Published: {submitted} | Google: {google_indexed} | Yandex: {yandex_indexed}"
        )
        send_slack_alert(msg, emoji="📊")

    else:  # rate >= 0.85
        action = "scale_up"
        new_batch = min(CURRENT_BATCH * 2, MAX_BATCH)
        msg = (
            f"Indexing rate: {effective_rate:.1%} — scaling up!\n"
            f"Batch size: {CURRENT_BATCH} → {new_batch}/day\n"
            f"Published: {submitted} | Google: {google_indexed} | Yandex: {yandex_indexed}"
        )
        send_slack_alert(msg, emoji="✅")

    adjust_batch_size(CURRENT_BATCH, action, new_batch)

    # Persist new batch size to env file for next run
    if new_batch != CURRENT_BATCH:
        try:
            with open(".env", "r") as f:
                env_content = f.read()
            env_content = env_content.replace(
                f"DAILY_PUBLISH_BATCH_SIZE={CURRENT_BATCH}",
                f"DAILY_PUBLISH_BATCH_SIZE={new_batch}",
            )
            with open(".env", "w") as f:
                f.write(env_content)
            print(f"[SCALING] Updated .env: DAILY_PUBLISH_BATCH_SIZE={new_batch}")
        except Exception as e:
            print(f"[SCALING] Could not update .env: {e}")

    # Output JSON for n8n
    print(json.dumps({
        "submitted": submitted,
        "google_indexed": google_indexed,
        "yandex_indexed": yandex_indexed,
        "google_rate": round(google_rate, 4),
        "yandex_rate": round(yandex_rate, 4),
        "effective_rate": round(effective_rate, 4),
        "action": action,
        "new_batch_size": new_batch,
    }, indent=2))


if __name__ == "__main__":
    main()
