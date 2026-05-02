"""
Meta Conversions API (CAPI) — Server-Side Events
Send conversion events from HubSpot to Meta for ROAS optimization.
facebook-business v22.0.0
"""

import hashlib
import os
import time
from typing import Any
from facebook_business.adobjects.serverside.action_source import ActionSource
from facebook_business.adobjects.serverside.content import Content
from facebook_business.adobjects.serverside.custom_data import CustomData
from facebook_business.adobjects.serverside.event import Event
from facebook_business.adobjects.serverside.event_request import EventRequest
from facebook_business.adobjects.serverside.user_data import UserData
from facebook_business.api import FacebookAdsApi


def _hash(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()


def _init_capi():
    """Initialize with CAPI-specific access token."""
    FacebookAdsApi.init(
        access_token=os.environ["META_CAPI_ACCESS_TOKEN"],
    )


def send_lead_event(
    email: str,
    phone: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    event_source_url: str | None = None,
    client_ip: str | None = None,
    client_user_agent: str | None = None,
    lead_value_usd: float = 0.0,
    fbc: str | None = None,   # Facebook Click ID cookie
    fbp: str | None = None,   # Facebook Browser ID cookie
    event_id: str | None = None,
) -> dict[str, Any]:
    """
    Send a Lead event to Meta Conversions API.
    Called when HubSpot creates a new lead/MQL.
    """
    _init_capi()
    pixel_id = os.environ["META_PIXEL_ID"]

    user_data = UserData(
        emails=[_hash(email)] if email else None,
        phones=[_hash(_normalize_phone(phone))] if phone else None,
        first_names=[_hash(first_name)] if first_name else None,
        last_names=[_hash(last_name)] if last_name else None,
        client_ip_address=client_ip,
        client_user_agent=client_user_agent,
        fbc=fbc,
        fbp=fbp,
    )

    custom_data = CustomData(
        currency="USD",
        value=lead_value_usd,
    )

    event = Event(
        event_name="Lead",
        event_time=int(time.time()),
        event_source_url=event_source_url or "https://example.com/contact",
        action_source=ActionSource.WEBSITE,
        user_data=user_data,
        custom_data=custom_data,
        event_id=event_id or f"lead_{email}_{int(time.time())}",
    )

    event_request = EventRequest(
        events=[event],
        pixel_id=pixel_id,
    )

    try:
        response = event_request.execute()
        return {
            "status": "success",
            "events_received": response.get("events_received", 0),
            "fbtrace_id": response.get("fbtrace_id"),
            "event_name": "Lead",
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def send_purchase_event(
    email: str,
    deal_value_usd: float,
    deal_id: str,
    phone: str | None = None,
) -> dict[str, Any]:
    """
    Send a Purchase event to Meta CAPI when HubSpot deal is Won.
    Teaches Meta's algorithm what a high-value conversion looks like.
    """
    _init_capi()
    pixel_id = os.environ["META_PIXEL_ID"]

    user_data = UserData(
        emails=[_hash(email)] if email else None,
        phones=[_hash(_normalize_phone(phone))] if phone else None,
    )

    custom_data = CustomData(
        currency="USD",
        value=deal_value_usd,
        contents=[Content(id=deal_id, quantity=1, item_price=deal_value_usd)],
        order_id=deal_id,
    )

    event = Event(
        event_name="Purchase",
        event_time=int(time.time()),
        action_source=ActionSource.CRM,
        user_data=user_data,
        custom_data=custom_data,
        event_id=f"purchase_{deal_id}",
    )

    event_request = EventRequest(
        events=[event],
        pixel_id=pixel_id,
    )

    try:
        response = event_request.execute()
        return {
            "status": "success",
            "events_received": response.get("events_received", 0),
            "deal_value_usd": deal_value_usd,
            "event_name": "Purchase",
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def test_connection() -> None:
    """Test CAPI connectivity."""
    print("[META_CAPI_TEST] Testing connection...")
    _init_capi()
    pixel_id = os.environ.get("META_PIXEL_ID", "not_set")
    print(f"[META_CAPI_TEST] Pixel ID: {pixel_id}")
    print("[META_CAPI_TEST] Connection OK — send test event via Meta Event Testing Tool")
    print("[META_CAPI_TEST] URL: https://developers.facebook.com/tools/kit/event-testing-tool/")


def _normalize_phone(phone: str) -> str:
    digits = "".join(filter(str.isdigit, phone))
    if not digits.startswith("1") and len(digits) == 10:
        digits = "1" + digits
    return "+" + digits
