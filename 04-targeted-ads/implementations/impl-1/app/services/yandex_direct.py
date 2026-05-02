"""Yandex Direct API v5 client — campaigns, audiences, offline conversions."""
import httpx
import hashlib
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

YANDEX_DIRECT_API_URL = "https://api.direct.yandex.com/json/v5"


class YandexDirectClient:
    """Async client for Yandex Direct API v5."""

    def __init__(self):
        self.token = settings.yandex_direct_token
        self.client_login = settings.yandex_direct_client_login
        self._headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept-Language": "ru",
            "Content-Type": "application/json; charset=utf-8",
        }
        if self.client_login:
            self._headers["Client-Login"] = self.client_login

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=15))
    async def _call(self, service: str, method: str, params: dict) -> dict:
        payload = {
            "method": method,
            "params": params,
        }
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(
                f"{YANDEX_DIRECT_API_URL}/{service}",
                headers=self._headers,
                json=payload,
            )
            r.raise_for_status()
            result = r.json()
            if "error" in result:
                logger.error("yandex.direct.api_error", service=service, method=method, error=result["error"])
                raise RuntimeError(f"Yandex Direct error: {result['error']}")
            return result.get("result", {})

    # --- Campaigns ---
    async def get_campaigns(self, statuses: list[str] | None = None) -> list[dict]:
        """List campaigns with optional status filter."""
        field_names = ["Id", "Name", "Status", "State", "DailyBudget", "Statistics"]
        selection_criteria: dict = {}
        if statuses:
            selection_criteria["Statuses"] = statuses

        result = await self._call("campaigns", "get", {
            "SelectionCriteria": selection_criteria,
            "FieldNames": field_names,
        })
        return result.get("Campaigns", [])

    async def set_campaign_budget(self, campaign_id: int, daily_budget_rub: float) -> dict:
        """Update daily budget for a campaign (in rubles)."""
        # Yandex Direct uses microcurrency (1 RUB = 1,000,000 microcurrency units)
        budget_micros = int(daily_budget_rub * 1_000_000)
        result = await self._call("campaigns", "update", {
            "Campaigns": [{
                "Id": campaign_id,
                "DailyBudget": {
                    "Amount": budget_micros,
                    "Mode": "STANDARD",
                },
            }]
        })
        logger.info("yandex.campaign.budget_updated",
                    campaign_id=campaign_id, budget_rub=daily_budget_rub)
        return result

    async def pause_campaign(self, campaign_id: int) -> dict:
        return await self._call("campaigns", "suspend", {
            "SelectionCriteria": {"Ids": [campaign_id]}
        })

    async def resume_campaign(self, campaign_id: int) -> dict:
        return await self._call("campaigns", "resume", {
            "SelectionCriteria": {"Ids": [campaign_id]}
        })

    # --- Statistics ---
    async def get_campaign_stats(self, campaign_ids: list[int], date_from: str, date_to: str) -> list[dict]:
        """
        Get statistics report. date_from/date_to in YYYY-MM-DD format.
        Returns list of rows with Clicks, Impressions, Cost, etc.
        """
        result = await self._call("reports", "get", {
            "params": {
                "SelectionCriteria": {
                    "Filter": [{"Field": "CampaignId", "Operator": "IN", "Values": [str(i) for i in campaign_ids]}],
                    "DateFrom": date_from,
                    "DateTo": date_to,
                },
                "FieldNames": ["CampaignId", "Impressions", "Clicks", "Cost", "Ctr", "AvgCpc"],
                "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
                "DateRangeType": "CUSTOM_DATE",
                "Format": "TSV",
                "IncludeVAT": "YES",
                "IncludeDiscount": "NO",
            }
        })
        return result

    # --- Audiences ---
    async def upload_audience(self, segment_name: str, phones: list[str], emails: list[str]) -> str:
        """
        Upload CRM audience to Yandex Audience.
        Returns external segment ID.
        Note: Yandex Audience has a separate API endpoint.
        """
        # Yandex Audience API (separate from Direct)
        audience_api_url = "https://api-audience.yandex.ru/v1/management"
        headers = {
            "Authorization": f"OAuth {self.token}",
            "Content-Type": "application/json",
        }

        # Hash phones and emails (MD5 lowercase)
        hashed_phones = [hashlib.md5(p.lower().encode()).hexdigest() for p in phones]
        hashed_emails = [hashlib.md5(e.lower().encode()).hexdigest() for e in emails]

        async with httpx.AsyncClient(timeout=120) as client:
            # Create segment
            payload = {
                "segment": {
                    "name": segment_name,
                    "hashed_u_login": False,
                    "content_type": "crm_data",
                    "grant": {"action": "grant"},
                }
            }
            r = await client.post(f"{audience_api_url}/segments", headers=headers, json=payload)
            r.raise_for_status()
            segment_id = r.json()["segment"]["id"]

            # Upload data
            upload_rows = []
            for h in hashed_phones:
                upload_rows.append({"phone_hash": h})
            for h in hashed_emails:
                upload_rows.append({"email_hash": h})

            r2 = await client.post(
                f"{audience_api_url}/segments/{segment_id}/upload",
                headers=headers,
                json={"content": upload_rows},
            )
            r2.raise_for_status()

        logger.info("yandex.audience.uploaded",
                    segment_id=segment_id, phones=len(phones), emails=len(emails))
        return str(segment_id)

    # --- Offline conversions ---
    async def upload_offline_conversions(self, conversions: list[dict]) -> dict:
        """
        Upload offline conversions from CRM to train Yandex autostrategy.
        Each conversion: {"yclid": str, "goal_id": int, "datetime": "YYYY-MM-DD HH:MM:SS", "revenue": float}
        """
        result = await self._call("offlineconversionimports", "add", {
            "Goals": [
                {
                    "CampaignId": c.get("campaign_id"),
                    "DateTime": c["datetime"],
                    "Yclid": c["yclid"],
                    "GoalId": c["goal_id"],
                    "Revenue": c.get("revenue", 0),
                }
                for c in conversions
            ]
        })
        logger.info("yandex.conversions.uploaded", count=len(conversions))
        return result
