"""Apollo.io lead enrichment — lookup company and contact data by phone/domain."""
from __future__ import annotations

import os
from typing import Optional
from uuid import UUID

import httpx
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Lead

DATABASE_URL = os.environ.get("DATABASE_URL", "")
engine = create_engine(DATABASE_URL, pool_pre_ping=True) if DATABASE_URL else None
Session = sessionmaker(bind=engine) if engine else None

APOLLO_BASE = "https://api.apollo.io/v1"


def enrich_lead(lead_id: UUID):
    """Enrich a lead with Apollo.io company and contact data."""
    if not Session:
        return
    with Session() as db:
        lead = db.query(Lead).filter(Lead.id == lead_id).first()
        if not lead or lead.apollo_enriched:
            return

        api_key = os.environ.get("APOLLO_API_KEY")
        if not api_key:
            logger.warning("[APOLLO] APOLLO_API_KEY not set — skipping enrichment")
            return

        try:
            enriched = _people_search(api_key, lead.phone, lead.name)
            if enriched:
                lead.company = enriched.get("organization_name") or lead.company
                lead.role = enriched.get("title") or lead.role
                lead.industry = enriched.get("organization_industry") or lead.industry
                lead.email = enriched.get("email") or lead.email
                org = enriched.get("organization", {})
                if org:
                    size = org.get("estimated_num_employees")
                    if size:
                        lead.company_size = _bucket_company_size(size)
                lead.apollo_enriched = True
                db.commit()
                logger.info(f"[APOLLO] Enriched lead {lead_id}: {lead.company} / {lead.role}")
            else:
                logger.info(f"[APOLLO] No match found for lead {lead_id}")
        except Exception as e:
            logger.error(f"[APOLLO] Enrichment failed for {lead_id}: {e}")


def _people_search(api_key: str, phone: str, name: Optional[str]) -> Optional[dict]:
    """Search Apollo for a person by phone number."""
    payload: dict = {
        "api_key": api_key,
        "q_keywords": name or "",
        "prospected_by_current_team": ["no"],
    }
    if phone:
        # Remove leading + for Apollo search
        payload["phone_numbers"] = [phone.lstrip("+")]

    try:
        resp = httpx.post(
            f"{APOLLO_BASE}/mixed_people/search",
            json=payload,
            timeout=15,
        )
        if resp.is_success:
            people = resp.json().get("people", [])
            return people[0] if people else None
    except Exception as e:
        logger.error(f"[APOLLO] People search error: {e}")
    return None


def _bucket_company_size(num_employees: int) -> str:
    """Convert raw employee count to a size label."""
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
