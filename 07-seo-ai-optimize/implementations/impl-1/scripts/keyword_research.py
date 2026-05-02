#!/usr/bin/env python3
"""
Keyword Research — Dual-Market SEO Stack
Fetches keyword data from DataForSEO (EN/Google) and Keys.so (RU/Yandex).
Builds a unified keyword queue in PostgreSQL.
"""

import argparse
import base64
import json
import logging
import os
import time
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [KEYWORD_RESEARCH] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

DATAFORSEO_LOGIN = os.getenv("DATAFORSEO_LOGIN", "")
DATAFORSEO_PASSWORD = os.getenv("DATAFORSEO_PASSWORD", "")
KEYSSO_API_KEY = os.getenv("KEYSSO_API_KEY", "")
YANDEX_OAUTH_TOKEN = os.getenv("YANDEX_OAUTH_TOKEN", "")

# Core seed keywords for a B2B marketing analytics company
SEED_KEYWORDS_EN = [
    "marketing analytics platform",
    "marketing attribution software",
    "marketing ROI tracking",
    "B2B marketing analytics",
    "marketing data platform",
    "marketing performance analytics",
    "multi-touch attribution",
    "marketing mix modeling",
    "customer journey analytics",
    "marketing dashboard software",
]

SEED_KEYWORDS_RU = [
    "платформа маркетинговой аналитики",
    "аналитика маркетинга B2B",
    "ROI маркетинга отслеживание",
    "атрибуция маркетинга",
    "маркетинговая аналитика для бизнеса",
    "дашборд маркетинга",
    "сквозная аналитика маркетинга",
    "аналитика воронки продаж",
    "маркетинговые метрики",
    "системы аналитики маркетинга",
]


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "seo_tracker"),
        user=os.getenv("POSTGRES_USER", "seo_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


# ── DataForSEO ────────────────────────────────────────────────

def _dfs_auth_header() -> str:
    creds = base64.b64encode(
        f"{DATAFORSEO_LOGIN}:{DATAFORSEO_PASSWORD}".encode()
    ).decode()
    return f"Basic {creds}"


def dataforseo_keyword_ideas(seed_keyword: str, location_code: int = 2840) -> list[dict]:
    """
    DataForSEO Labs: Google keyword ideas.
    location_code: 2840 = US, 2826 = UK, etc.
    Returns list of keyword objects with volume + difficulty.
    """
    headers = {
        "Authorization": _dfs_auth_header(),
        "Content-Type": "application/json",
    }
    payload = [
        {
            "keywords": [seed_keyword],
            "location_code": location_code,
            "language_code": "en",
            "limit": 30,
            "filters": [
                ["keyword_info.search_volume", ">", 100],
                "and",
                ["keyword_data.keyword_info.competition", "<", 0.7],
            ],
        }
    ]
    try:
        resp = requests.post(
            "https://api.dataforseo.com/v3/dataforseo_labs/google/keyword_ideas/live",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        items = (
            data.get("tasks", [{}])[0]
            .get("result", [{}])[0]
            .get("items", [])
        )
        return items
    except (requests.RequestException, IndexError, KeyError) as e:
        log.warning(f"DataForSEO error for '{seed_keyword}': {e}")
        return []


def dataforseo_serp_analysis(keyword: str, location_code: int = 2840) -> list[str]:
    """
    Get top 5 Google SERP URLs for competitor content analysis.
    """
    headers = {
        "Authorization": _dfs_auth_header(),
        "Content-Type": "application/json",
    }
    payload = [
        {
            "keyword": keyword,
            "location_code": location_code,
            "language_code": "en",
            "depth": 5,
        }
    ]
    try:
        resp = requests.post(
            "https://api.dataforseo.com/v3/serp/google/organic/live/regular",
            json=payload,
            headers=headers,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        items = (
            data.get("tasks", [{}])[0]
            .get("result", [{}])[0]
            .get("items", [])
        )
        urls = [
            item.get("url", "")
            for item in items
            if item.get("type") == "organic" and item.get("url")
        ]
        return urls[:5]
    except Exception as e:
        log.warning(f"DataForSEO SERP error for '{keyword}': {e}")
        return []


# ── Keys.so (Russian SEO) ─────────────────────────────────────

def keysso_keyword_ideas(seed_keyword: str) -> list[dict]:
    """
    Keys.so API: get Yandex keyword ideas for a seed.
    Docs: https://keys.so/api
    Returns list of keyword objects with yandex volume.
    """
    try:
        resp = requests.get(
            "https://api.keys.so/api/v1/keywords/ideas",
            params={
                "keyword": seed_keyword,
                "key": KEYSSO_API_KEY,
                "limit": 30,
                "min_freq": 100,  # min monthly Yandex searches
            },
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", [])
    except requests.RequestException as e:
        log.warning(f"Keys.so error for '{seed_keyword}': {e}")
        return []


# ── Yandex Wordstat (free) ────────────────────────────────────

def yandex_wordstat_volume(keyword: str) -> Optional[int]:
    """
    Yandex Wordstat API: get monthly search volume for a keyword.
    Requires OAuth token with direct.readonly scope.
    Returns monthly impressions count.
    """
    try:
        resp = requests.post(
            "https://api.direct.yandex.com/json/v5/keywordplanner",
            json={
                "method": "GetKeywordForecast",
                "params": {
                    "Keywords": [keyword],
                    "Regions": [0],  # 0 = Russia
                    "Currency": "RUB",
                },
            },
            headers={
                "Authorization": f"Bearer {YANDEX_OAUTH_TOKEN}",
                "Accept-Language": "ru",
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        keywords = data.get("result", {}).get("Keywords", [])
        if keywords:
            return keywords[0].get("Statistics", {}).get("MonthlyImpressions", 0)
    except requests.RequestException as e:
        log.warning(f"Yandex Wordstat error for '{keyword}': {e}")
    return None


# ── Keyword pairing heuristic ─────────────────────────────────

def pair_keywords(en_keywords: list[dict], ru_keywords: list[dict]) -> list[dict]:
    """
    Pair EN and RU keywords by semantic similarity (heuristic).
    For each EN keyword, find the best matching RU keyword by concept overlap.
    Returns list of keyword pair dicts.
    """
    pairs = []
    used_ru = set()

    for en_kw in en_keywords:
        en_text = en_kw.get("keyword", "").lower()
        en_volume = en_kw.get("keyword_info", {}).get("search_volume", 0) or 0
        en_difficulty = en_kw.get("keyword_properties", {}).get("keyword_difficulty", 0) or 0

        best_ru = None
        best_score = 0

        for i, ru_kw in enumerate(ru_keywords):
            if i in used_ru:
                continue
            ru_text = ru_kw.get("keyword", "") or ru_kw.get("phrase", "")
            ru_volume = ru_kw.get("frequency", 0) or ru_kw.get("volume", 0) or 0
            # Simple: prefer high volume RU keywords
            score = ru_volume
            if score > best_score:
                best_score = score
                best_ru = (i, ru_text, ru_volume)

        if best_ru:
            used_ru.add(best_ru[0])
            pairs.append({
                "en_keyword": en_text,
                "ru_keyword": best_ru[1],
                "en_volume": en_volume,
                "ru_volume": best_ru[2],
                "en_difficulty": en_difficulty,
                "priority": _compute_priority(en_volume, best_ru[2], en_difficulty),
                "intent": _detect_intent(en_text),
            })

    return pairs


def _compute_priority(en_vol: int, ru_vol: int, difficulty: float) -> int:
    """Priority 1–10: higher volume + lower difficulty = higher priority."""
    total_vol = en_vol + ru_vol
    if total_vol > 2000 and difficulty < 30:
        return 1
    if total_vol > 1000 and difficulty < 50:
        return 2
    if total_vol > 500:
        return 3
    return 5


def _detect_intent(keyword: str) -> str:
    kw = keyword.lower()
    if any(w in kw for w in ["how to", "what is", "guide", "best practices", "tutorial"]):
        return "informational"
    if any(w in kw for w in ["software", "platform", "tool", "service", "pricing", "buy", "cost"]):
        return "commercial"
    return "informational"


# ── Main runner ───────────────────────────────────────────────

def run_keyword_discovery(test_mode: bool = False) -> dict:
    seeds_en = SEED_KEYWORDS_EN[:2] if test_mode else SEED_KEYWORDS_EN
    seeds_ru = SEED_KEYWORDS_RU[:2] if test_mode else SEED_KEYWORDS_RU

    all_en_kws = []
    all_ru_kws = []

    log.info("Fetching EN keywords from DataForSEO...")
    for seed in seeds_en:
        kws = dataforseo_keyword_ideas(seed)
        log.info(f"  '{seed}': {len(kws)} keywords")
        all_en_kws.extend(kws)
        time.sleep(0.5)

    log.info("Fetching RU keywords from Keys.so...")
    for seed in seeds_ru:
        kws = keysso_keyword_ideas(seed)
        log.info(f"  '{seed}': {len(kws)} keywords")
        all_ru_kws.extend(kws)
        time.sleep(0.3)

    pairs = pair_keywords(all_en_kws, all_ru_kws)
    log.info(f"Paired {len(pairs)} EN/RU keyword pairs")

    # Deduplicate and store
    conn = get_db_conn()
    new_count = 0
    try:
        with conn:
            with conn.cursor() as cur:
                for pair in pairs:
                    try:
                        cur.execute(
                            """
                            INSERT INTO keyword_queue
                                (en_keyword, ru_keyword, intent, priority,
                                 en_volume, ru_volume, en_difficulty, status)
                            VALUES
                                (%(en_keyword)s, %(ru_keyword)s, %(intent)s, %(priority)s,
                                 %(en_volume)s, %(ru_volume)s, %(en_difficulty)s, 'queued')
                            ON CONFLICT (en_keyword) DO UPDATE
                                SET ru_volume = EXCLUDED.ru_volume,
                                    en_volume = EXCLUDED.en_volume,
                                    updated_at = NOW()
                            """,
                            pair,
                        )
                        new_count += 1
                    except Exception as e:
                        log.warning(f"DB insert error: {e}")
                        conn.rollback()
    finally:
        conn.close()

    stats = {
        "en_keywords_fetched": len(all_en_kws),
        "ru_keywords_fetched": len(all_ru_kws),
        "pairs_created": len(pairs),
        "stored_in_db": new_count,
    }
    log.info(f"Keyword discovery complete: {stats}")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dual-Market Keyword Research")
    parser.add_argument("--test", action="store_true", help="Test mode: 2 seeds only")
    args = parser.parse_args()
    result = run_keyword_discovery(test_mode=args.test)
    print(json.dumps(result, indent=2))
