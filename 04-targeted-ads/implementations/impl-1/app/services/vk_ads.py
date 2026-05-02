"""VK Ads API client — campaigns, retargeting audiences."""
import vk_api
import httpx
import hashlib
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()


class VKAdsClient:
    """
    VK Ads API wrapper using vk_api v11.10.0.
    Access requires ads_api@vk.team approval (1–5 business days).
    """

    ADS_API_BASE = "https://api.vk.com/method"
    API_VERSION = "5.236"

    def __init__(self):
        self.token = settings.vk_ads_access_token
        self.account_id = int(settings.vk_ads_account_id)
        self._session = None

    def _get_session(self):
        if not self._session:
            vk_session = vk_api.VkApi(token=self.token)
            self._session = vk_session.get_api()
        return self._session

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _call_ads(self, method: str, **params) -> dict:
        api = self._get_session()
        params.update({
            "account_id": self.account_id,
            "v": self.API_VERSION,
        })
        result = getattr(api.ads, method)(**params)
        return result

    # --- Campaigns ---
    def get_campaigns(self, campaign_ids: list[int] | None = None) -> list[dict]:
        """List campaigns for the account."""
        params: dict = {}
        if campaign_ids:
            params["campaign_ids"] = str(campaign_ids).replace(" ", "")
        result = self._call_ads("getCampaigns", **params)
        return result if isinstance(result, list) else []

    def set_campaign_budget(self, campaign_id: int, daily_budget_rub: float) -> dict:
        """Update daily limit for a VK campaign."""
        result = self._call_ads(
            "updateCampaigns",
            data=str([{
                "id": campaign_id,
                "day_limit": int(daily_budget_rub * 100),  # VK uses kopecks
            }]).replace("'", '"'),
        )
        logger.info("vk.campaign.budget_updated",
                    campaign_id=campaign_id, budget_rub=daily_budget_rub)
        return result

    def pause_campaign(self, campaign_id: int) -> dict:
        return self._call_ads(
            "updateCampaigns",
            data=str([{"id": campaign_id, "status": 0}]).replace("'", '"'),
        )

    def resume_campaign(self, campaign_id: int) -> dict:
        return self._call_ads(
            "updateCampaigns",
            data=str([{"id": campaign_id, "status": 1}]).replace("'", '"'),
        )

    # --- Statistics ---
    def get_stats(self, campaign_ids: list[int], date_from: str, date_to: str) -> list[dict]:
        """
        Get stats for campaigns. Dates in YYYY-MM-DD format.
        Returns list of stat objects with spend, reach, clicks, leads.
        """
        result = self._call_ads(
            "getStatistics",
            ids_type="campaign",
            ids=",".join(str(i) for i in campaign_ids),
            period="day",
            date_from=date_from,
            date_to=date_to,
            stats_fields="",
        )
        return result if isinstance(result, list) else []

    # --- Audiences / Retargeting ---
    def get_retargeting_groups(self) -> list[dict]:
        """List retargeting groups."""
        result = self._call_ads("getRetargetingGroups")
        return result if isinstance(result, list) else []

    def create_retargeting_group(self, name: str) -> int:
        """Create a new retargeting group. Returns group ID."""
        result = self._call_ads(
            "createTargetGroup",
            name=name,
            lifetime=90,
        )
        group_id = result.get("id", 0)
        logger.info("vk.retargeting.group_created", name=name, group_id=group_id)
        return group_id

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=5, max=30))
    def upload_contacts_to_audience(self, group_id: int, contacts: list[str]) -> bool:
        """
        Upload hashed emails/phones to a VK retargeting audience.
        contacts: list of plain emails or +7XXXXXXXXXX phones.
        """
        # Hash each contact with MD5 (lowercase)
        hashed = [hashlib.md5(c.lower().encode()).hexdigest() for c in contacts]
        # VK accepts up to 1000 per batch
        batch_size = 1000
        for i in range(0, len(hashed), batch_size):
            batch = hashed[i:i + batch_size]
            self._call_ads(
                "importTargetContacts",
                target_group_id=group_id,
                contacts=",".join(batch),
            )
            logger.info("vk.audience.batch_uploaded",
                        group_id=group_id, batch_start=i, count=len(batch))
        return True
