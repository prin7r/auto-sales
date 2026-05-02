"""
Data models for job change signals.
"""
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class JobChangeSignal:
    """Represents a single job change event from LeadIQ."""
    # Contact identification
    contact_full_name: str
    contact_email: Optional[str]
    contact_linkedin_url: Optional[str]
    contact_telegram_username: Optional[str]
    # Previous position
    previous_company: Optional[str]
    previous_role: Optional[str]
    # New position
    new_company_name: str
    new_company_domain: Optional[str]
    new_company_linkedin: Optional[str]
    new_role: str
    # LeadIQ metadata
    leadiq_event_id: str
    detected_at: datetime = field(default_factory=datetime.utcnow)
    # Set by enrichment pipeline
    new_company_size: Optional[int] = None
    new_company_industry: Optional[str] = None
    icp_score: int = 0
    icp_fit: bool = False
    # Contact relationship tier (set from DB lookup)
    relationship_tier: str = "cold_contact"
    language: str = "ru"
    db_contact_id: Optional[int] = None


@dataclass
class EnrichedCompany:
    """Apollo.io company enrichment result."""
    name: str
    domain: str
    industry: Optional[str]
    employee_count: Optional[int]
    country: Optional[str]
    linkedin_url: Optional[str]
    description: Optional[str]
    icp_score: int = 0
    icp_fit: bool = False


TIER_PRIORITY = {
    "past_customer": 1,
    "lost_deal": 2,
    "engaged_prospect": 3,
    "demo_attended": 3,
    "cold_contact": 4,
}


def get_tier_label(tier: str) -> str:
    labels = {
        "past_customer": "URGENT — Past Customer",
        "lost_deal": "HIGH — Lost Deal",
        "engaged_prospect": "MEDIUM — Engaged Prospect",
        "demo_attended": "MEDIUM — Demo Attended",
        "cold_contact": "LOW — Cold Contact",
    }
    return labels.get(tier, "UNKNOWN")
