"""
Google Ads Enhanced Conversions (Offline)
Upload deal closed/MQL events from HubSpot to train Smart Bidding.
"""

import os
import hashlib
from datetime import datetime
from typing import Any
from google.ads.googleads.errors import GoogleAdsException
from .client import get_client, get_customer_id, handle_google_ads_exception


def _hash(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()


def upload_conversion_events(
    conversions: list[dict],
    conversion_action_id: str | None = None,
) -> dict[str, Any]:
    """
    Upload offline conversion events to Google Ads.

    Args:
        conversions: List of dicts with:
            - gclid: Google Click ID (from HubSpot deal)
            - email: Lead email (hashed server-side)
            - conversion_time: ISO datetime string
            - conversion_value: USD value
            - conversion_name: e.g., 'MQL', 'Deal Won'
        conversion_action_id: Google Ads conversion action ID

    Returns:
        Dict with upload status
    """
    client = get_client()
    customer_id = get_customer_id()

    action_id = conversion_action_id or os.environ.get("GOOGLE_ADS_CONVERSION_ACTION_ID")
    if not action_id:
        return {"status": "error", "error": "GOOGLE_ADS_CONVERSION_ACTION_ID not configured"}

    conversion_action_resource = (
        f"customers/{customer_id}/conversionActions/{action_id}"
    )

    conversion_upload_service = client.get_service("ConversionUploadService")
    operations = []

    for conv in conversions:
        gclid = conv.get("gclid")
        email = conv.get("email", "")

        if not gclid and not email:
            continue  # Need at least one identifier

        click_conversion = client.get_type("ClickConversion")
        click_conversion.conversion_action = conversion_action_resource

        # Parse and format conversion time (Google requires: "yyyy-mm-dd hh:mm:ss+00:00")
        conv_time = conv.get("conversion_time", datetime.utcnow().isoformat())
        if isinstance(conv_time, str):
            try:
                dt = datetime.fromisoformat(conv_time.replace("Z", "+00:00"))
                formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S+00:00")
            except ValueError:
                formatted_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S+00:00")
        else:
            formatted_time = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S+00:00")

        click_conversion.conversion_date_time = formatted_time
        click_conversion.conversion_value = float(conv.get("conversion_value", 0))
        click_conversion.currency_code = "USD"

        # GCLID (preferred)
        if gclid:
            click_conversion.gclid = gclid

        # Email (Enhanced Conversions — hashed)
        if email:
            user_identifier = client.get_type("UserIdentifier")
            user_identifier.user_identifier_source = (
                client.get_type("UserIdentifierSourceEnum").UserIdentifierSource.FIRST_PARTY
            )
            user_identifier.hashed_email = _hash(email)
            click_conversion.user_identifiers.append(user_identifier)

        operations.append(click_conversion)

    if not operations:
        return {"status": "skipped", "message": "No valid conversions to upload"}

    try:
        response = conversion_upload_service.upload_click_conversions(
            customer_id=customer_id,
            conversions=operations,
            partial_failure=True,
        )

        uploaded = len(operations)
        errors = []
        if response.partial_failure_error:
            errors.append(str(response.partial_failure_error))

        return {
            "status": "success",
            "uploaded": uploaded,
            "conversion_action_id": action_id,
            "partial_errors": errors,
        }

    except GoogleAdsException as ex:
        handle_google_ads_exception(ex)


def test_upload() -> None:
    """Quick test of the conversion upload flow."""
    print("[GOOGLE_CONV_TEST] Testing connection...")
    client = get_client()
    print(f"[GOOGLE_CONV_TEST] Client initialized for customer: {get_customer_id()}")
    print("[GOOGLE_CONV_TEST] Connection OK")
