"""
Audience Sync API Routes
Syncs HubSpot contacts to Google Customer Match and Meta Custom Audiences.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any

router = APIRouter()


class Contact(BaseModel):
    email: str
    phone: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class AudienceSyncRequest(BaseModel):
    contacts: list[Contact]
    audience_name: str = "HubSpot Leads - B2B Analytics"
    platforms: list[str] = ["google", "meta"]


@router.post("/sync")
async def sync_audiences(req: AudienceSyncRequest) -> dict[str, Any]:
    """
    Sync HubSpot contacts to Google Customer Match and/or Meta Custom Audiences.
    Called weekly by n8n workflow 03-customer-match-sync.json
    """
    contacts_dicts = [c.dict() for c in req.contacts]
    results = {}

    if "google" in req.platforms:
        from google_ads.customer_match import upload_contacts_to_customer_match
        try:
            results["google"] = upload_contacts_to_customer_match(
                user_data_list=contacts_dicts,
                user_list_name=req.audience_name,
            )
        except Exception as e:
            results["google"] = {"status": "error", "error": str(e)}

    if "meta" in req.platforms:
        from meta_ads.custom_audiences import sync_hubspot_contacts_to_audience
        try:
            results["meta"] = sync_hubspot_contacts_to_audience(
                contacts=contacts_dicts,
                audience_name=req.audience_name,
            )
        except Exception as e:
            results["meta"] = {"status": "error", "error": str(e)}

    return {
        "status": "completed",
        "total_contacts": len(contacts_dicts),
        "platforms": results,
    }
