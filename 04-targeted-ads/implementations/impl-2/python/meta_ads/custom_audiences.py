"""
Meta Custom Audiences — HubSpot Contact Sync
Upload HubSpot contacts as Custom Audiences for retargeting.
Uses hashed email + phone matching.
"""

import hashlib
import os
from typing import Any
from facebook_business.adobjects.customaudience import CustomAudience
from facebook_business.adobjects.adaccount import AdAccount
from .client import init_api, get_account_id


def _hash(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()


def get_or_create_audience(
    name: str,
    description: str = "",
) -> str:
    """Find existing audience by name or create a new one. Returns audience ID."""
    init_api()
    account = AdAccount(get_account_id())

    # Search existing audiences
    audiences = account.get_custom_audiences(
        fields=[CustomAudience.Field.id, CustomAudience.Field.name]
    )
    for aud in audiences:
        if aud.get("name") == name:
            return aud["id"]

    # Create new
    audience = account.create_custom_audience(
        fields=[CustomAudience.Field.id],
        params={
            "name": name,
            "description": description,
            "subtype": "CUSTOM",
            "customer_file_source": "USER_PROVIDED_ONLY",
        },
    )
    return audience["id"]


def upload_contacts(
    audience_id: str,
    contacts: list[dict],
    replace: bool = False,
) -> dict[str, Any]:
    """
    Upload contacts to a Meta Custom Audience.

    Args:
        audience_id: Meta Custom Audience ID
        contacts: List of dicts with: email, phone (optional), first_name, last_name
        replace: If True, replace existing members (use for weekly refresh)

    Returns:
        Dict with upload status and match info
    """
    init_api()

    audience = CustomAudience(audience_id)

    # Prepare user data (hashed)
    schema = ["EMAIL", "PHONE", "FN", "LN"]
    data = []

    valid = 0
    skipped = 0

    for contact in contacts:
        email = contact.get("email", "").strip()
        if not email or "@" not in email:
            skipped += 1
            continue

        phone = contact.get("phone", "").strip()
        first_name = contact.get("first_name", "").strip()
        last_name = contact.get("last_name", "").strip()

        row = [
            _hash(email),
            _hash(_normalize_phone(phone)) if phone else "",
            _hash(first_name) if first_name else "",
            _hash(last_name) if last_name else "",
        ]
        data.append(row)
        valid += 1

    if not data:
        return {"status": "skipped", "message": "No valid contacts to upload"}

    payload = {
        "schema": schema,
        "data": data,
    }

    if replace:
        # Replace all members
        audience.api_update(
            params={
                "payload": payload,
                "is_raw": True,
            }
        )
    else:
        # Add to existing
        audience.add_users(
            schema=schema,
            users=data,
            is_raw=True,
        )

    return {
        "status": "success",
        "audience_id": audience_id,
        "uploaded": valid,
        "skipped": skipped,
        "total": len(contacts),
        "replace_mode": replace,
        "note": "Match rate visible in Meta Audience Manager after processing (up to 24h)",
    }


def sync_hubspot_contacts_to_audience(
    contacts: list[dict],
    audience_name: str = "HubSpot Leads - B2B Analytics",
) -> dict[str, Any]:
    """
    Full weekly sync: get or create audience, upload all HubSpot contacts.

    Args:
        contacts: List from HubSpot API with email, phone, first_name, last_name
        audience_name: Name for the Custom Audience in Meta

    Returns:
        Upload result dict
    """
    audience_id = get_or_create_audience(
        name=audience_name,
        description="Weekly sync from HubSpot CRM — B2B marketing analytics leads",
    )

    result = upload_contacts(
        audience_id=audience_id,
        contacts=contacts,
        replace=True,  # Weekly replace to keep list fresh
    )
    result["audience_name"] = audience_name
    return result


def _normalize_phone(phone: str) -> str:
    digits = "".join(filter(str.isdigit, phone))
    if not digits.startswith("1") and len(digits) == 10:
        digits = "1" + digits
    return "+" + digits
