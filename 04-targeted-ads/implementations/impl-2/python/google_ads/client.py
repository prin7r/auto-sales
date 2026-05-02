"""
Google Ads API Client
Uses google-ads-python v30.0.0
"""

import os
from typing import Optional
from google.ads.googleads.client import GoogleAdsClient as _GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException


def get_client(customer_id: Optional[str] = None) -> _GoogleAdsClient:
    """Initialize Google Ads client from environment variables."""
    config = {
        "developer_token": os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"],
        "client_id": os.environ["GOOGLE_ADS_CLIENT_ID"],
        "client_secret": os.environ["GOOGLE_ADS_CLIENT_SECRET"],
        "refresh_token": os.environ["GOOGLE_ADS_REFRESH_TOKEN"],
        "use_proto_plus": True,
    }

    manager_id = os.environ.get("GOOGLE_ADS_MANAGER_CUSTOMER_ID")
    if manager_id:
        config["login_customer_id"] = manager_id.replace("-", "")

    return _GoogleAdsClient.load_from_dict(config)


def get_customer_id() -> str:
    """Get the primary customer ID (digits only)."""
    raw = os.environ["GOOGLE_ADS_CUSTOMER_ID"]
    return raw.replace("-", "")


def handle_google_ads_exception(exc: GoogleAdsException) -> None:
    """Log Google Ads API errors in a structured way."""
    for error in exc.failure.errors:
        print(f"[GOOGLE_ADS_ERROR] Code: {error.error_code}")
        print(f"[GOOGLE_ADS_ERROR] Message: {error.message}")
        if error.location:
            for field_error in error.location.field_path_elements:
                print(f"[GOOGLE_ADS_ERROR] Field: {field_error.field_name}")
    raise exc
