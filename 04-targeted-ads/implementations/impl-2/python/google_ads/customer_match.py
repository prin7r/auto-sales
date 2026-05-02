"""
Google Ads Customer Match
Upload HubSpot contacts to Google Customer Match for retargeting.
Uses enhanced matching: email + phone + name.
"""

import hashlib
import os
from typing import Any
from google.ads.googleads.errors import GoogleAdsException
from .client import get_client, get_customer_id, handle_google_ads_exception


def _hash_value(value: str) -> str:
    """SHA-256 hash a string value (required by Google Customer Match)."""
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()


def _normalize_phone(phone: str) -> str:
    """Normalize phone to E.164 format."""
    digits = "".join(filter(str.isdigit, phone))
    if not digits.startswith("1") and len(digits) == 10:
        digits = "1" + digits
    return "+" + digits


def upload_contacts_to_customer_match(
    user_data_list: list[dict],
    user_list_name: str = "HubSpot Contacts - B2B Leads",
    create_list_if_missing: bool = True,
) -> dict[str, Any]:
    """
    Upload contacts from HubSpot to Google Customer Match.

    Args:
        user_data_list: List of dicts with keys: email, phone (optional),
                        first_name (optional), last_name (optional)
        user_list_name: Name of the Google Ads user list
        create_list_if_missing: Create the list if it doesn't exist

    Returns:
        Dict with status and match details
    """
    client = get_client()
    customer_id = get_customer_id()

    # Find or create user list
    user_list_id = _get_or_create_user_list(client, customer_id, user_list_name, create_list_if_missing)
    if not user_list_id:
        return {"status": "error", "error": "Could not find or create user list"}

    # Prepare user data
    offline_user_data_job_service = client.get_service("OfflineUserDataJobService")

    # Create offline user data job
    job = client.get_type("OfflineUserDataJob")
    job.type_ = client.get_type("OfflineUserDataJobTypeEnum").OfflineUserDataJobType.CUSTOMER_MATCH_USER_LIST
    job.customer_match_user_list_metadata.user_list = (
        f"customers/{customer_id}/userLists/{user_list_id}"
    )

    job_resource_name = offline_user_data_job_service.create_offline_user_data_job(
        customer_id=customer_id, job=job
    ).resource_name

    # Add user data in batches of 100
    batch_size = 100
    operations = []
    skipped = 0

    for contact in user_data_list:
        email = contact.get("email", "").strip()
        if not email or "@" not in email:
            skipped += 1
            continue

        op = client.get_type("OfflineUserDataJobOperation")
        user_data = op.create
        identifier = user_data.user_identifiers.add()

        # Required: email hash
        identifier.hashed_email = _hash_value(email)

        # Optional: phone
        phone = contact.get("phone", "")
        if phone:
            try:
                normalized = _normalize_phone(phone)
                phone_identifier = user_data.user_identifiers.add()
                phone_identifier.hashed_phone_number = _hash_value(normalized)
            except Exception:
                pass

        # Optional: name
        first_name = contact.get("first_name", "").strip()
        last_name = contact.get("last_name", "").strip()
        if first_name or last_name:
            address_identifier = user_data.user_identifiers.add()
            if first_name:
                address_identifier.address_info.hashed_first_name = _hash_value(first_name)
            if last_name:
                address_identifier.address_info.hashed_last_name = _hash_value(last_name)

        operations.append(op)

    # Upload in batches
    uploaded = 0
    for i in range(0, len(operations), batch_size):
        batch = operations[i : i + batch_size]
        try:
            offline_user_data_job_service.add_offline_user_data_job_operations(
                resource_name=job_resource_name,
                operations=batch,
            )
            uploaded += len(batch)
        except GoogleAdsException as ex:
            handle_google_ads_exception(ex)

    # Run the job
    offline_user_data_job_service.run_offline_user_data_job(
        resource_name=job_resource_name
    )

    return {
        "status": "success",
        "job_resource_name": job_resource_name,
        "user_list_id": user_list_id,
        "uploaded": uploaded,
        "skipped": skipped,
        "total_contacts": len(user_data_list),
        "note": "Job is running asynchronously. Match rate available in Google Ads UI after ~24h",
    }


def _get_or_create_user_list(
    client, customer_id: str, list_name: str, create_if_missing: bool
) -> str | None:
    """Find existing user list by name, or create a new one."""
    ga_service = client.get_service("GoogleAdsService")
    query = f"""
        SELECT user_list.id, user_list.name
        FROM user_list
        WHERE user_list.name = '{list_name}'
          AND user_list.type = CUSTOMER_MATCH_WITH_ATTRIBUTES
    """
    response = ga_service.search(customer_id=customer_id, query=query)
    for row in response:
        return str(row.user_list.id)

    if not create_if_missing:
        return None

    # Create new list
    user_list_service = client.get_service("UserListService")
    operation = client.get_type("UserListOperation")
    user_list = operation.create
    user_list.name = list_name
    user_list.description = "HubSpot contacts synced weekly for B2B retargeting"
    user_list.crm_based_user_list.upload_key_type = (
        client.get_type("CustomerMatchUploadKeyTypeEnum").CustomerMatchUploadKeyType.CONTACT_INFO
    )
    user_list.membership_life_span = 30  # 30-day membership

    response = user_list_service.mutate_user_lists(
        customer_id=customer_id, operations=[operation]
    )
    resource_name = response.results[0].resource_name
    # Extract ID from resource name: customers/X/userLists/Y
    return resource_name.split("/")[-1]
