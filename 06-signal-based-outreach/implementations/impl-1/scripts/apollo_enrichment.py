#!/usr/bin/env python3
"""
Apollo.io Contact Enrichment — Hiring Signal Tracker
Enriches job postings with CMO/VP Marketing contact data via Apollo.io API.
Falls back to Hunter.io when Apollo returns no results.
"""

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
    format="%(asctime)s [APOLLO_ENRICH] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

APOLLO_API_KEY = os.getenv("APOLLO_API_KEY", "")
HUNTER_API_KEY = os.getenv("HUNTER_API_KEY", "")
MAX_PER_RUN = int(os.getenv("MAX_ENRICHMENT_PER_RUN", "50"))

# Target titles in priority order
TARGET_TITLES = [
    "Chief Marketing Officer",
    "CMO",
    "VP Marketing",
    "VP of Marketing",
    "Head of Marketing",
    "Director of Marketing",
    "Director of Marketing Analytics",
    "Head of Marketing Analytics",
    "Marketing Analytics Manager",
    "VP Growth",
    "Head of Growth",
]

SENIORITY_MAP = {
    "c_suite": 1,
    "vp": 2,
    "director": 3,
    "manager": 4,
    "senior": 5,
}


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "hiring_tracker"),
        user=os.getenv("POSTGRES_USER", "hiring_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


# ── Apollo.io ─────────────────────────────────────────────────

def apollo_people_search(company_name: str, domain: Optional[str] = None) -> list[dict]:
    """
    Search Apollo.io people endpoint.
    Returns list of person objects sorted by seniority.
    Docs: https://apolloio.github.io/apollo-api-docs/#people-search
    """
    headers = {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
        "X-Api-Key": APOLLO_API_KEY,
    }
    payload = {
        "q_organization_name": company_name,
        "person_titles": TARGET_TITLES,
        "per_page": 10,
        "page": 1,
    }
    if domain:
        payload["q_organization_domains"] = [domain]

    try:
        resp = requests.post(
            "https://api.apollo.io/v1/mixed_people/search",
            json=payload,
            headers=headers,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        people = data.get("people", [])
        log.debug(f"Apollo returned {len(people)} people for '{company_name}'")
        return people
    except requests.RequestException as e:
        log.warning(f"Apollo search error for '{company_name}': {e}")
        return []


def apollo_enrich_email(person_id: str) -> Optional[str]:
    """
    Use Apollo's person reveal endpoint to get verified email.
    Costs 1 Apollo credit per call.
    """
    headers = {
        "Content-Type": "application/json",
        "X-Api-Key": APOLLO_API_KEY,
    }
    try:
        resp = requests.post(
            "https://api.apollo.io/v1/people/match",
            json={"id": person_id, "reveal_personal_emails": False},
            headers=headers,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        person = data.get("person", {})
        email = person.get("email")
        confidence = person.get("email_status")
        if email and confidence not in ("invalid", "invalid_catch_all"):
            return email
    except requests.RequestException as e:
        log.warning(f"Apollo email reveal error for person {person_id}: {e}")
    return None


def pick_best_person(people: list[dict]) -> Optional[dict]:
    """Pick highest seniority person from Apollo results."""
    if not people:
        return None

    def seniority_rank(p: dict) -> int:
        sen = (p.get("seniority") or "").lower()
        return SENIORITY_MAP.get(sen, 99)

    return min(people, key=seniority_rank)


# ── Hunter.io fallback ────────────────────────────────────────

def hunter_find_email(domain: str, company_name: str) -> Optional[dict]:
    """
    Use Hunter.io domain search to find CMO-level emails.
    Returns dict with email + confidence or None.
    """
    try:
        resp = requests.get(
            "https://api.hunter.io/v2/domain-search",
            params={
                "domain": domain,
                "limit": 5,
                "seniority": "senior,executive",
                "department": "marketing",
                "api_key": HUNTER_API_KEY,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        emails = data.get("data", {}).get("emails", [])
        if not emails:
            return None
        # Pick highest confidence
        best = max(emails, key=lambda e: e.get("confidence", 0))
        return {
            "email": best.get("value"),
            "first_name": best.get("first_name"),
            "last_name": best.get("last_name"),
            "job_title": best.get("position"),
            "confidence": best.get("confidence", 0) / 100.0,
        }
    except requests.RequestException as e:
        log.warning(f"Hunter.io error for '{domain}': {e}")
        return None


# ── Main enrichment loop ──────────────────────────────────────

def enrich_pending_postings() -> dict:
    """
    Find job postings without enriched contacts and attempt enrichment.
    Respects MAX_PER_RUN limit.
    """
    stats = {"attempted": 0, "enriched_apollo": 0, "enriched_hunter": 0, "failed": 0}

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                # Get postings not yet enriched
                cur.execute(
                    """
                    SELECT jp.id, jp.company_name, jp.company_domain,
                           jp.job_title, jp.keyword_matched, jp.icp_score
                    FROM job_postings jp
                    LEFT JOIN contacts c ON c.job_posting_id = jp.id
                    WHERE c.id IS NULL
                      AND jp.company_name IS NOT NULL
                      AND jp.company_name != ''
                    ORDER BY jp.icp_score DESC, jp.created_at DESC
                    LIMIT %s
                    """,
                    (MAX_PER_RUN,),
                )
                postings = cur.fetchall()
                log.info(f"Found {len(postings)} postings to enrich")

                for posting in postings:
                    stats["attempted"] += 1
                    company_name = posting["company_name"]
                    domain = posting.get("company_domain")
                    posting_id = posting["id"]

                    log.info(f"Enriching: {company_name} (posting {posting_id})")

                    contact_data = None

                    # Try Apollo first
                    if APOLLO_API_KEY:
                        people = apollo_people_search(company_name, domain)
                        person = pick_best_person(people)
                        if person:
                            person_id = person.get("id")
                            email = person.get("email") or (
                                apollo_enrich_email(person_id) if person_id else None
                            )
                            if email:
                                contact_data = {
                                    "first_name": person.get("first_name", ""),
                                    "last_name": person.get("last_name", ""),
                                    "email": email,
                                    "email_confidence": 0.85,
                                    "linkedin_url": person.get("linkedin_url"),
                                    "job_title": person.get("title", ""),
                                    "seniority": person.get("seniority", ""),
                                    "enrichment_source": "apollo",
                                    "apollo_person_id": person_id,
                                }
                                stats["enriched_apollo"] += 1

                    # Fallback: Hunter.io
                    if not contact_data and HUNTER_API_KEY and domain:
                        hunter_result = hunter_find_email(domain, company_name)
                        if hunter_result and hunter_result.get("email"):
                            contact_data = {
                                "first_name": hunter_result.get("first_name", ""),
                                "last_name": hunter_result.get("last_name", ""),
                                "email": hunter_result["email"],
                                "email_confidence": hunter_result.get("confidence", 0.5),
                                "linkedin_url": None,
                                "job_title": hunter_result.get("job_title", ""),
                                "seniority": "unknown",
                                "enrichment_source": "hunter",
                                "apollo_person_id": None,
                            }
                            stats["enriched_hunter"] += 1

                    if not contact_data:
                        stats["failed"] += 1
                        log.info(f"  No contact found for {company_name}")
                        time.sleep(0.5)
                        continue

                    # Insert contact
                    try:
                        cur.execute(
                            """
                            INSERT INTO contacts
                                (job_posting_id, company_domain, first_name, last_name,
                                 email, email_confidence, linkedin_url, job_title,
                                 seniority, enrichment_source, apollo_person_id)
                            VALUES
                                (%(posting_id)s, %(domain)s, %(first_name)s, %(last_name)s,
                                 %(email)s, %(email_confidence)s, %(linkedin_url)s, %(job_title)s,
                                 %(seniority)s, %(enrichment_source)s, %(apollo_person_id)s)
                            ON CONFLICT (email) DO UPDATE
                                SET job_posting_id = EXCLUDED.job_posting_id,
                                    enriched_at = NOW()
                            """,
                            {**contact_data, "posting_id": posting_id, "domain": domain},
                        )
                        log.info(
                            f"  Saved: {contact_data['first_name']} {contact_data['last_name']} "
                            f"<{contact_data['email']}> [{contact_data['enrichment_source']}]"
                        )
                    except psycopg2.errors.UniqueViolation:
                        log.info(f"  Email {contact_data['email']} already exists, skipping")
                        conn.rollback()

                    time.sleep(0.4)  # Apollo rate limit: 100 req/min

    finally:
        conn.close()

    log.info(f"Enrichment complete: {stats}")
    return stats


if __name__ == "__main__":
    import sys
    stats = enrich_pending_postings()
    print(json.dumps(stats, indent=2))
