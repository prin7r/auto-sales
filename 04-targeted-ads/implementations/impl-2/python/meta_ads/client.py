"""
Meta Marketing API Client
Uses facebook-business v22.0.0
"""

import os
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount


def init_api() -> None:
    """Initialize Meta Ads API from environment variables."""
    FacebookAdsApi.init(
        app_id=os.environ["META_APP_ID"],
        app_secret=os.environ["META_APP_SECRET"],
        access_token=os.environ["META_ACCESS_TOKEN"],
    )


def get_ad_account() -> AdAccount:
    """Get the configured ad account object."""
    init_api()
    account_id = os.environ["META_AD_ACCOUNT_ID"]
    return AdAccount(account_id)


def get_account_id() -> str:
    """Return raw account ID (act_XXXXXXXXXX format)."""
    return os.environ["META_AD_ACCOUNT_ID"]
