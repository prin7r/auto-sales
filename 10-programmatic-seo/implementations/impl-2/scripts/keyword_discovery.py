"""
keyword_discovery.py — DataForSEO keyword research for pSEO

Discovers long-tail keywords for pSEO pages using DataForSEO API.
Covers both Google and Yandex search volumes.
Filters by KD ≤40, volume ≥100, and keyword pattern matching.
Writes results to PostgreSQL queue + Google Sheets.

Usage:
  python keyword_discovery.py              # run full discovery
  python keyword_discovery.py --test       # test API connection
  python keyword_discovery.py --limit=50   # discover 50 keywords only
  python keyword_discovery.py --dry-run    # preview without saving
"""

import os
import sys
import json
import argparse
import base64
import requests
import psycopg2
import gspread
from datetime import datetime, timezone
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

DFS_LOGIN = os.environ["DATAFORSEO_LOGIN"]
DFS_PASSWORD = os.environ["DATAFORSEO_PASSWORD"]
DFS_BASE = "https://api.dataforseo.com/v3"
DFS_AUTH = (DFS_LOGIN, DFS_PASSWORD)

KD_MAX = int(os.getenv("KD_MAX", "40"))
VOLUME_MIN = int(os.getenv("VOLUME_MIN", "100"))
KEYWORD_PATTERN = os.getenv("KEYWORD_PATTERN", "marketing")
MODIFIERS = [m.strip() for m in os.getenv("KEYWORD_MODIFIERS", "analytics,ROI,benchmark").split(",")]

SHEETS_ID = os.getenv("SHEETS_SPREADSHEET_ID", "")
SHEETS_SA = os.getenv("GOOGLE_SHEETS_SA_JSON", "config/sheets-service-account.json")
KW_QUEUE_TAB = os.getenv("SHEETS_KEYWORD_QUEUE_TAB", "keyword_queue")

DB_DSN = (
    f"host=localhost port={os.getenv('POSTGRES_PORT', '5432')} "
    f"dbname={os.getenv('POSTGRES_DB', 'pseo_stack')} "
    f"user={os.getenv('POSTGRES_USER', 'pseo_stack')} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)


# ---- DataForSEO: keyword suggestions ----
@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def get_keyword_suggestions_google(seed_keyword: str) -> list[dict]:
    """Get keyword suggestions from DataForSEO for Google."""
    resp = requests.post(
        f"{DFS_BASE}/keywords_data/google_ads/search_volume/live",
        auth=DFS_AUTH,
        json=[{
            "keywords": [seed_keyword],
            "location_code": 2840,   # United States
            "language_code": "en",
        }],
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()

    results = []
    for task in data.get("tasks", []):
        for item in task.get("result", []):
            kw = item.get("keyword", "")
            vol = item.get("search_volume", 0) or 0
            kd = item.get("keyword_difficulty", 100) or 100
            if vol >= VOLUME_MIN and kd <= KD_MAX:
                results.append({
                    "keyword": kw,
                    "volume_google": vol,
                    "kd_score": kd,
                    "intent": classify_intent(kw),
                    "page_type": classify_page_type(kw),
                })
    return results


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
def get_keyword_suggestions_yandex(seed_keyword: str) -> list[dict]:
    """Get keyword volumes from DataForSEO for Yandex (Russian market)."""
    # Russian variants of seed keyword
    russian_seed = translate_to_russian_approximation(seed_keyword)

    resp = requests.post(
        f"{DFS_BASE}/keywords_data/yandex/search_volume/live",
        auth=DFS_AUTH,
        json=[{
            "keywords": [russian_seed],
            "location_code": 2643,   # Russia
            "language_code": "ru",
        }],
        timeout=30,
    )
    if resp.status_code != 200:
        return []

    data = resp.json()
    results = []
    for task in data.get("tasks", []):
        for item in task.get("result", []):
            kw = item.get("keyword", "")
            vol = item.get("search_volume", 0) or 0
            if vol >= VOLUME_MIN // 2:  # Lower threshold for Yandex (smaller Russian market)
                results.append({
                    "keyword": kw,
                    "volume_yandex": vol,
                    "intent": classify_intent(kw),
                    "page_type": classify_page_type(kw),
                })
    return results


def translate_to_russian_approximation(keyword: str) -> str:
    """Simple English→Russian keyword approximation for seeding."""
    translations = {
        "marketing analytics": "маркетинговая аналитика",
        "ROI": "ROI маркетинг",
        "benchmark": "бенчмарк",
        "attribution": "атрибуция",
        "funnel": "воронка продаж",
        "metrics": "метрики маркетинга",
        "software": "программное обеспечение",
        "tools": "инструменты",
    }
    for eng, ru in translations.items():
        if eng.lower() in keyword.lower():
            return keyword.lower().replace(eng.lower(), ru)
    return keyword + " маркетинг"


def classify_intent(keyword: str) -> str:
    """Classify search intent from keyword."""
    kw = keyword.lower()
    if any(w in kw for w in ["best", "top", "review", "vs", "compare", "лучший", "сравнение"]):
        return "commercial"
    if any(w in kw for w in ["buy", "price", "cost", "купить", "цена", "стоимость"]):
        return "transactional"
    if any(w in kw for w in ["what is", "how to", "что такое", "как", "definition"]):
        return "informational"
    return "informational"


def classify_page_type(keyword: str) -> str:
    """Classify pSEO page type from keyword."""
    kw = keyword.lower()
    if any(w in kw for w in ["benchmark", "average", "typical", "бенчмарк", "среднее"]):
        return "benchmark"
    if any(w in kw for w in ["vs", "compare", "comparison", "versus", "сравнение"]):
        return "comparison"
    if any(w in kw for w in ["what is", "definition", "что такое", "определение"]):
        return "definition"
    if any(w in kw for w in ["how to", "guide", "tutorial", "как", "руководство"]):
        return "guide"
    return "informational"


# ---- Generate seed keywords from modifiers ----
def generate_seed_keywords() -> list[str]:
    seeds = []
    for mod in MODIFIERS:
        seeds.append(f"{KEYWORD_PATTERN} {mod}")
        seeds.append(f"{mod} {KEYWORD_PATTERN}")
    return list(set(seeds))


# ---- Save to DB ----
def save_keywords_to_db(keywords: list[dict]) -> int:
    conn = psycopg2.connect(DB_DSN)
    saved = 0
    try:
        with conn.cursor() as cur:
            for kw_data in keywords:
                cur.execute(
                    """
                    INSERT INTO keyword_queue
                      (keyword, volume_google, volume_yandex, kd_score, intent, page_type, status)
                    VALUES (%s, %s, %s, %s, %s, %s, 'pending')
                    ON CONFLICT (keyword) DO UPDATE SET
                      volume_google = GREATEST(keyword_queue.volume_google, EXCLUDED.volume_google),
                      volume_yandex = GREATEST(keyword_queue.volume_yandex, EXCLUDED.volume_yandex),
                      kd_score = EXCLUDED.kd_score
                    """,
                    (
                        kw_data["keyword"],
                        kw_data.get("volume_google", 0),
                        kw_data.get("volume_yandex", 0),
                        kw_data.get("kd_score", 0),
                        kw_data.get("intent", "informational"),
                        kw_data.get("page_type", "informational"),
                    ),
                )
                if cur.rowcount > 0:
                    saved += 1
            conn.commit()
    finally:
        conn.close()
    return saved


# ---- Sync to Google Sheets ----
def sync_to_sheets(keywords: list[dict]):
    if not SHEETS_ID or not os.path.exists(SHEETS_SA):
        print("[KW_DISCOVERY] Google Sheets not configured, skipping sync")
        return

    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(SHEETS_SA, scopes=scopes)
    gc = gspread.authorize(creds)

    try:
        sh = gc.open_by_key(SHEETS_ID)
        ws = sh.worksheet(KW_QUEUE_TAB)
    except Exception as e:
        print(f"[KW_DISCOVERY] Sheets error: {e}")
        return

    # Append rows
    rows = []
    for kw in keywords:
        rows.append([
            kw["keyword"],
            kw.get("volume_google", 0),
            kw.get("volume_yandex", 0),
            kw.get("kd_score", 0),
            kw.get("intent", ""),
            kw.get("page_type", ""),
            "pending",
            datetime.now(timezone.utc).isoformat(),
        ])

    if rows:
        ws.append_rows(rows, value_input_option="RAW")
        print(f"[KW_DISCOVERY] Synced {len(rows)} keywords to Sheets")


def test_connection() -> bool:
    """Test DataForSEO API connectivity."""
    resp = requests.get(f"{DFS_BASE}/appendix/user_data", auth=DFS_AUTH, timeout=10)
    if resp.status_code == 200:
        data = resp.json()
        balance = data.get("tasks", [{}])[0].get("result", [{}])[0].get("money", {})
        print(f"[KW_DISCOVERY] DataForSEO connected. Balance: {balance}")
        return True
    print(f"[KW_DISCOVERY] API returned HTTP {resp.status_code}")
    return False


def main():
    parser = argparse.ArgumentParser(description="DataForSEO Keyword Discovery")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="Max keywords to discover")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    seeds = generate_seed_keywords()
    print(f"[KW_DISCOVERY] Generated {len(seeds)} seed keywords")

    all_keywords: dict[str, dict] = {}

    for seed in seeds:
        print(f"[KW_DISCOVERY] Researching: {seed}")
        try:
            google_kws = get_keyword_suggestions_google(seed)
            for kw in google_kws:
                if kw["keyword"] not in all_keywords:
                    all_keywords[kw["keyword"]] = kw

            yandex_kws = get_keyword_suggestions_yandex(seed)
            for kw in yandex_kws:
                existing = all_keywords.get(kw["keyword"], {})
                existing.update({"volume_yandex": kw.get("volume_yandex", 0)})
                if kw["keyword"] not in all_keywords:
                    all_keywords[kw["keyword"]] = kw
                else:
                    all_keywords[kw["keyword"]].update(existing)

        except Exception as e:
            print(f"[KW_DISCOVERY] Error for seed '{seed}': {e}")

        if args.limit and len(all_keywords) >= args.limit:
            break

    keyword_list = list(all_keywords.values())
    if args.limit:
        keyword_list = keyword_list[:args.limit]

    print(f"[KW_DISCOVERY] Found {len(keyword_list)} qualifying keywords")

    if args.dry_run:
        for kw in keyword_list[:10]:
            print(f"  {kw['keyword']!r}: vol_g={kw.get('volume_google',0)}, vol_y={kw.get('volume_yandex',0)}, kd={kw.get('kd_score',0):.1f}")
        print("  [DRY RUN] No data saved")
        return

    saved = save_keywords_to_db(keyword_list)
    print(f"[KW_DISCOVERY] Saved {saved} new keywords to database")

    sync_to_sheets(keyword_list)
    print(f"[KW_DISCOVERY] Done")


if __name__ == "__main__":
    main()
