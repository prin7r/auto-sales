"""Apollo.io enrichment for signal contacts."""
from __future__ import annotations

import os
from typing import Optional
from uuid import UUID

import httpx
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Signal

DATABASE_URL = os.environ.get("DATABASE_URL", "")
engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None
Session = sessionmaker(bind=engine) if engine else None

APOLLO_BASE = "https://api.apollo.io/v1"


def enrich_signal(signal_id: str):
    """Enrich a signal with Apollo.io contact lookup."""
    if not Session:
        return

    with Session() as db:
        signal = db.query(Signal).filter(Signal.id == signal_id).first()
        if not signal or signal.apollo_enriched:
            return

        api_key = os.environ.get("APOLLO_API_KEY")
        if not api_key:
            logger.warning("[APOLLO] No APOLLO_API_KEY — skipping enrichment")
            return

        try:
            person = _find_contact(api_key, signal)
            if person:
                signal.contact_name = signal.contact_name or person.get("name")
                signal.contact_title = signal.contact_title or person.get("title")
                signal.contact_email = signal.contact_email or person.get("email")
                signal.contact_linkedin = signal.contact_linkedin or person.get("linkedin_url")
                org = person.get("organization", {})
                signal.industry = signal.industry or org.get("industry")
                signal.company_size = signal.company_size or _bucket_size(
                    org.get("estimated_num_employees", 0)
                )
                signal.apollo_enriched = True
                db.commit()
                logger.info(f"[APOLLO] Enriched signal {signal_id}: {signal.contact_name} @ {signal.company_name}")
        except Exception as e:
            logger.error(f"[APOLLO] Enrichment failed for signal {signal_id}: {e}")


def _find_contact(api_key: str, signal: Signal) -> Optional[dict]:
    """Search Apollo for a marketing decision-maker at the company."""
    titles = [
        "Head of Marketing", "CMO", "VP Marketing", "Marketing Director",
        "Chief Marketing Officer", "Director of Marketing",
        "Руководитель маркетинга", "Директор по маркетингу",
    ]

    payload = {
        "api_key": api_key,
        "q_organization_domains": [signal.company_domain] if signal.company_domain else [],
        "page": 1,
        "per_page": 5,
        "person_titles": titles,
    }

    if signal.contact_name:
        payload["q_keywords"] = signal.contact_name

    try:
        resp = httpx.post(
            f"{APOLLO_BASE}/mixed_people/search",
            json=payload,
            timeout=15,
        )
        if resp.is_success:
            people = resp.json().get("people", [])
            # Prefer contacts with email
            for p in people:
                if p.get("email"):
                    return p
            return people[0] if people else None
    except Exception as e:
        logger.error(f"[APOLLO] Search error: {e}")
    return None


def _bucket_size(num_employees: int) -> str:
    if num_employees < 11:
        return "1–10"
    elif num_employees < 51:
        return "11–50"
    elif num_employees < 201:
        return "51–200"
    elif num_employees < 501:
        return "201–500"
    elif num_employees < 1001:
        return "501–1000"
    return "1000+"
