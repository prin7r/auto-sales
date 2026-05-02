#!/usr/bin/env python3
"""
HH.ru Job Scraper — Hiring Signal Tracker
Fetches job postings from HH.ru API matching analytics/marketing keywords.
Stores results in PostgreSQL for dedup and enrichment.
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [HH_SCRAPER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────────────
HH_API_BASE = "https://api.hh.ru"
HH_USER_AGENT = os.getenv("HH_USER_AGENT", "HiringTracker/1.0 (contact@yourdomain.com)")
HH_MAX_PAGES = 20            # max 20 pages × 100 items = 2,000 results per keyword
HH_PER_PAGE = 100
HH_AREA_RUSSIA = 113         # area code for Russia
ICP_MAX_AGE_DAYS = int(os.getenv("ICP_MAX_JOB_AGE_DAYS", "7"))
ICP_MIN_SIZE = int(os.getenv("ICP_MIN_COMPANY_SIZE", "50"))
ICP_MAX_SIZE = int(os.getenv("ICP_MAX_COMPANY_SIZE", "500"))
TIER1_THRESHOLD = int(os.getenv("TIER1_SCORE_THRESHOLD", "8"))

KEYWORDS_FILE = Path(__file__).parent.parent / "keywords" / "ru_keywords.txt"


def load_keywords() -> list[dict]:
    """Load Russian keywords with tier assignments."""
    keywords = []
    current_tier = 2
    with open(KEYWORDS_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                # Detect tier from comment
                if "Tier 1" in line:
                    current_tier = 1
                elif "Tier 2" in line:
                    current_tier = 2
                elif "Tier 3" in line:
                    current_tier = 3
                continue
            keywords.append({"phrase": line, "tier": current_tier})
    log.info(f"Loaded {len(keywords)} Russian keywords")
    return keywords


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "hiring_tracker"),
        user=os.getenv("POSTGRES_USER", "hiring_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def fetch_hh_vacancies(keyword: str, area: int = HH_AREA_RUSSIA) -> list[dict]:
    """Fetch all matching vacancies for a keyword from HH.ru API."""
    headers = {"User-Agent": HH_USER_AGENT}
    vacancies = []

    for page in range(HH_MAX_PAGES):
        params = {
            "text": keyword,
            "area": area,
            "per_page": HH_PER_PAGE,
            "page": page,
            "date_from": (datetime.now(timezone.utc) - timedelta(days=ICP_MAX_AGE_DAYS)).strftime("%Y-%m-%d"),
            "only_with_salary": False,
        }
        try:
            resp = requests.get(
                f"{HH_API_BASE}/vacancies",
                params=params,
                headers=headers,
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()
            items = data.get("items", [])
            vacancies.extend(items)
            log.debug(f"  Keyword '{keyword}' page {page}: got {len(items)} items")
            if page >= data.get("pages", 1) - 1:
                break
            time.sleep(0.3)  # HH.ru rate limit: gentle
        except requests.RequestException as e:
            log.warning(f"HH.ru fetch error for '{keyword}' page {page}: {e}")
            break

    return vacancies


def extract_company_info(vacancy: dict) -> dict:
    """Extract normalized company info from HH.ru vacancy."""
    employer = vacancy.get("employer") or {}
    return {
        "company_name": employer.get("name", ""),
        "company_domain": _infer_domain(employer),
        "company_size_min": None,  # HH.ru doesn't expose exact size in list endpoint
        "company_size_max": None,
    }


def _infer_domain(employer: dict) -> Optional[str]:
    """Try to get a domain from the employer object."""
    # HH.ru sometimes gives alternate_url of company page
    url = employer.get("alternate_url", "")
    if url:
        # e.g. https://hh.ru/employer/12345 — not useful for enrichment
        # Return None and let Apollo handle it via company name
        return None
    return None


def score_icp(vacancy: dict, keyword_tier: int) -> float:
    """
    Score a job posting on ICP fit.
    Returns 0–10 float.
    """
    score = 5.0  # baseline

    # Tier weight
    tier_bonus = {1: 3.0, 2: 1.5, 3: 0.5}
    score += tier_bonus.get(keyword_tier, 0)

    # Employer type bonus
    employer = vacancy.get("employer") or {}
    emp_type = employer.get("employer_type", "")
    if emp_type == "company":
        score += 0.5

    # Salary presence = stable company
    if vacancy.get("salary"):
        score += 0.5

    # Cap at 10
    return min(round(score, 2), 10.0)


def is_already_seen(cursor, source: str, external_id: str) -> bool:
    cursor.execute(
        "SELECT 1 FROM job_postings WHERE source = %s AND external_id = %s",
        (source, external_id),
    )
    return cursor.fetchone() is not None


def upsert_job_posting(cursor, row: dict) -> Optional[int]:
    """Insert job posting. Returns new row ID or None if duplicate."""
    if is_already_seen(cursor, row["source"], row["external_id"]):
        return None

    cursor.execute(
        """
        INSERT INTO job_postings
            (source, external_id, company_name, company_domain,
             company_size_min, company_size_max, job_title, job_url,
             published_at, keyword_matched, keyword_tier, icp_score, raw_data)
        VALUES
            (%(source)s, %(external_id)s, %(company_name)s, %(company_domain)s,
             %(company_size_min)s, %(company_size_max)s, %(job_title)s, %(job_url)s,
             %(published_at)s, %(keyword_matched)s, %(keyword_tier)s, %(icp_score)s, %(raw_data)s)
        RETURNING id
        """,
        row,
    )
    result = cursor.fetchone()
    return result[0] if result else None


def run_scraper(test_mode: bool = False) -> dict:
    """Main scraper run. Returns stats dict."""
    keywords = load_keywords()
    if test_mode:
        keywords = keywords[:2]  # only first 2 in test mode
        log.info("TEST MODE: limiting to 2 keywords")

    stats = {
        "jobs_fetched": 0,
        "jobs_new": 0,
        "jobs_filtered_out": 0,
        "tier1_alerts": 0,
    }

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                for kw in keywords:
                    phrase = kw["phrase"]
                    tier = kw["tier"]
                    log.info(f"Fetching HH.ru: '{phrase}' (Tier {tier})")
                    vacancies = fetch_hh_vacancies(phrase)
                    log.info(f"  Got {len(vacancies)} vacancies")
                    stats["jobs_fetched"] += len(vacancies)

                    for v in vacancies:
                        vac_id = str(v.get("id", ""))
                        if not vac_id:
                            continue

                        company = extract_company_info(v)
                        icp_score = score_icp(v, tier)

                        # Published date
                        published_at = v.get("published_at")
                        if published_at:
                            try:
                                published_at = datetime.fromisoformat(
                                    published_at.replace("Z", "+00:00")
                                )
                            except ValueError:
                                published_at = None

                        row = {
                            "source": "hh",
                            "external_id": vac_id,
                            "company_name": company["company_name"],
                            "company_domain": company["company_domain"],
                            "company_size_min": company["company_size_min"],
                            "company_size_max": company["company_size_max"],
                            "job_title": v.get("name", ""),
                            "job_url": v.get("alternate_url", ""),
                            "published_at": published_at,
                            "keyword_matched": phrase,
                            "keyword_tier": tier,
                            "icp_score": icp_score,
                            "raw_data": json.dumps(v, ensure_ascii=False),
                        }

                        new_id = upsert_job_posting(cur, row)
                        if new_id is None:
                            stats["jobs_filtered_out"] += 1
                        else:
                            stats["jobs_new"] += 1
                            if icp_score >= TIER1_THRESHOLD:
                                stats["tier1_alerts"] += 1
                                log.info(
                                    f"  TIER 1 ALERT: {company['company_name']} "
                                    f"(score={icp_score}) — {row['job_title']}"
                                )

    finally:
        conn.close()

    log.info(f"Run complete: {stats}")
    return stats


def main():
    parser = argparse.ArgumentParser(description="HH.ru Hiring Signal Scraper")
    parser.add_argument("--test", action="store_true", help="Test mode: 2 keywords only")
    args = parser.parse_args()
    stats = run_scraper(test_mode=args.test)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
