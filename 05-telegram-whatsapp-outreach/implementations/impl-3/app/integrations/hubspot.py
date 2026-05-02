"""HubSpot CRM integration — contact creation and deal pipeline management."""
from __future__ import annotations

import os
from typing import Optional

import httpx
from loguru import logger

HUBSPOT_BASE = "https://api.hubapi.com"


def _headers() -> dict:
    return {
        "Authorization": f"Bearer {os.environ['HUBSPOT_PRIVATE_APP_TOKEN']}",
        "Content-Type": "application/json",
    }


def create_hubspot_contact_and_deal(lead) -> dict:
    """
    Create (or update) a HubSpot contact + deal for a qualified WhatsApp lead.
    Updates lead.hubspot_contact_id and lead.hubspot_deal_id in the calling session.
    """
    try:
        contact_id = _upsert_contact(lead)
        lead.hubspot_contact_id = contact_id

        deal_id = _create_deal(lead, contact_id)
        lead.hubspot_deal_id = deal_id

        logger.info(f"[HUBSPOT] Contact={contact_id}, Deal={deal_id} created for lead {lead.phone}")
        return {"contact_id": contact_id, "deal_id": deal_id}
    except Exception as e:
        logger.error(f"[HUBSPOT] Failed to create contact/deal for {lead.phone}: {e}")
        return {}


def _upsert_contact(lead) -> str:
    """Create or update HubSpot contact. Returns contact ID."""
    props = {
        "phone": lead.phone,
        "firstname": (lead.name or "").split()[0] if lead.name else "",
        "lastname": " ".join((lead.name or "").split()[1:]) if lead.name else "",
        "email": lead.email or "",
        "company": lead.company or "",
        "jobtitle": lead.role or "",
        "hs_lead_status": "NEW",
        "whatsapp_lead_source": lead.source or "whatsapp",
        "icp_score": str(lead.icp_score or 0),
        "industry": lead.industry or "",
    }

    # Try to find existing contact by phone
    search_resp = httpx.post(
        f"{HUBSPOT_BASE}/crm/v3/objects/contacts/search",
        headers=_headers(),
        json={
            "filterGroups": [{
                "filters": [{
                    "propertyName": "phone",
                    "operator": "EQ",
                    "value": lead.phone,
                }]
            }],
            "limit": 1,
        },
        timeout=15,
    )

    results = search_resp.json().get("results", [])
    if results:
        contact_id = results[0]["id"]
        httpx.patch(
            f"{HUBSPOT_BASE}/crm/v3/objects/contacts/{contact_id}",
            headers=_headers(),
            json={"properties": props},
            timeout=15,
        )
        return contact_id

    # Create new contact
    resp = httpx.post(
        f"{HUBSPOT_BASE}/crm/v3/objects/contacts",
        headers=_headers(),
        json={"properties": props},
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["id"]


def _create_deal(lead, contact_id: str) -> str:
    """Create a HubSpot deal and associate with contact."""
    pipeline_id = os.environ.get("HUBSPOT_PIPELINE_ID", "")
    stage_id = os.environ.get("HUBSPOT_STAGE_NEW", "")

    deal_props = {
        "dealname": f"WhatsApp Lead — {lead.company or lead.phone}",
        "pipeline": pipeline_id,
        "dealstage": stage_id,
        "lead_source": f"WhatsApp — {lead.source or 'organic'}",
        "amount": "",
    }

    resp = httpx.post(
        f"{HUBSPOT_BASE}/crm/v3/objects/deals",
        headers=_headers(),
        json={"properties": deal_props},
        timeout=15,
    )
    resp.raise_for_status()
    deal_id = resp.json()["id"]

    # Associate deal with contact
    httpx.put(
        f"{HUBSPOT_BASE}/crm/v3/objects/deals/{deal_id}/associations/contacts/{contact_id}/deal_to_contact",
        headers=_headers(),
        timeout=15,
    )

    return deal_id
