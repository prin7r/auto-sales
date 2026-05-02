"""Roistat API client — ROMI data, Smart Bidder, analytics."""
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

ROISTAT_API_BASE = "https://cloud.roistat.com/api/v1"


class RoistatClient:
    """Async client for Roistat Analytics API."""

    def __init__(self):
        self.api_key = settings.roistat_api_key
        self.project_id = settings.roistat_project_id
        self._headers = {
            "Api-Key": self.api_key,
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=15))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(
                f"{ROISTAT_API_BASE}{path}",
                headers=self._headers,
                params={"projectId": self.project_id, **(params or {})},
            )
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=15))
    async def _post(self, path: str, data: dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(
                f"{ROISTAT_API_BASE}{path}",
                headers=self._headers,
                json={"projectId": self.project_id, **data},
            )
            r.raise_for_status()
            return r.json()

    async def get_analytics(
        self,
        date_from: str,
        date_to: str,
        dimensions: list[str] | None = None,
        metrics: list[str] | None = None,
    ) -> dict:
        """
        Fetch analytics data.
        date_from/date_to: YYYY-MM-DD
        dimensions: e.g. ["marker_level_1"] (channel level)
        metrics: e.g. ["visitCount", "leadCount", "revenue", "romi"]
        """
        default_dims = ["marker_level_1", "marker_level_2"]
        default_metrics = [
            "visitCount", "leadCount", "saleCount",
            "revenue", "romi", "cost",
            "cpl", "cpa", "ctr",
        ]
        params = {
            "dateFrom": date_from,
            "dateTo": date_to,
            "dimensions": ",".join(dimensions or default_dims),
            "metrics": ",".join(metrics or default_metrics),
            "period": "day",
        }
        return await self._get("/project/analytics", params=params)

    async def get_channel_romi(self, date_from: str, date_to: str) -> dict[str, float]:
        """
        Returns {channel_name: romi_pct} mapping for budget rebalancing.
        Channel names match Roistat marker convention: yandex, vk, telegram.
        """
        data = await self.get_analytics(date_from=date_from, date_to=date_to)
        romi_by_channel: dict[str, float] = {}
        for row in data.get("data", {}).get("items", []):
            channel = row.get("dimensions", {}).get("marker_level_1", {}).get("value", "unknown")
            romi = float(row.get("metrics", {}).get("romi", {}).get("value", 0))
            romi_by_channel[channel] = romi
        return romi_by_channel

    async def get_smart_bidder_status(self) -> list[dict]:
        """Fetch Roistat Smart Bidder configuration for Yandex campaigns."""
        return await self._get("/smart-bidder/campaigns")

    async def update_smart_bidder(self, campaign_id: str, target_romi: float) -> dict:
        """Update Smart Bidder ROMI target for a Yandex campaign."""
        return await self._post("/smart-bidder/campaigns/update", {
            "campaignId": campaign_id,
            "targetRomi": target_romi,
        })

    async def get_leads(self, date_from: str, date_to: str, status: str | None = None) -> list[dict]:
        """Fetch leads with UTM attribution."""
        params: dict = {"dateFrom": date_from, "dateTo": date_to}
        if status:
            params["status"] = status
        data = await self._get("/project/leads", params=params)
        return data.get("data", {}).get("items", [])

    async def get_calls(self, date_from: str, date_to: str) -> list[dict]:
        """Fetch call tracking data (Calltouch integration via Roistat)."""
        params = {"dateFrom": date_from, "dateTo": date_to, "type": "call"}
        data = await self._get("/project/visits", params=params)
        return data.get("data", {}).get("items", [])
