"""
Conversion Upload API Routes
Sends HubSpot deal events to Google Enhanced Conversions and Meta CAPI.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any

router = APIRouter()


class GoogleConversionEvent(BaseModel):
    gclid: str | None = None
    email: str | None = None
    conversion_time: str  # ISO datetime string
    conversion_value: float = 0.0
    conversion_name: str = "Lead"


class GoogleConversionRequest(BaseModel):
    conversions: list[GoogleConversionEvent]
    conversion_action_id: str | None = None


class MetaConversionEvent(BaseModel):
    email: str
    phone: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    event_name: str  # "Lead" or "Purchase"
    event_value_usd: float = 0.0
    deal_id: str | None = None
    fbc: str | None = None
    fbp: str | None = None


class MetaConversionRequest(BaseModel):
    events: list[MetaConversionEvent]


@router.post("/google")
async def upload_google_conversions(req: GoogleConversionRequest) -> dict[str, Any]:
    """
    Upload offline conversion events to Google Ads.
    Called by n8n workflow 05-offline-conversions.json when HubSpot deals change stage.
    """
    from google_ads.offline_conversions import upload_conversion_events

    conversions_list = [e.dict() for e in req.conversions]
    result = upload_conversion_events(
        conversions=conversions_list,
        conversion_action_id=req.conversion_action_id,
    )
    return result


@router.post("/meta")
async def send_meta_events(req: MetaConversionRequest) -> dict[str, Any]:
    """
    Send conversion events to Meta Conversions API.
    Called by n8n workflow 05-offline-conversions.json.
    """
    from meta_ads.capi import send_lead_event, send_purchase_event

    results = []
    for event in req.events:
        if event.event_name == "Lead":
            result = send_lead_event(
                email=event.email,
                phone=event.phone,
                first_name=event.first_name,
                last_name=event.last_name,
                lead_value_usd=event.event_value_usd,
                fbc=event.fbc,
                fbp=event.fbp,
            )
        elif event.event_name == "Purchase":
            result = send_purchase_event(
                email=event.email,
                deal_value_usd=event.event_value_usd,
                deal_id=event.deal_id or "unknown",
                phone=event.phone,
            )
        else:
            result = {"status": "skipped", "reason": f"Unknown event: {event.event_name}"}

        results.append({
            "email": event.email[:5] + "***",  # Mask for logging
            "event_name": event.event_name,
            **result,
        })

    return {
        "status": "completed",
        "total_events": len(req.events),
        "results": results,
    }
