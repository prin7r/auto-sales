"""eLama API client — Telegram Ads placement via eLama."""
import httpx
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

ELAMA_API_BASE = "https://api.elama.ru/v1"


class ELamaClient:
    """
    Async client for eLama API.
    eLama is the official reseller for Telegram Ads in Russia.
    Commission: 15% on top of ad spend.
    API docs: https://api.elama.ru/docs
    """

    def __init__(self):
        self._headers = {
            "Authorization": f"Bearer {settings.elama_api_token}",
            "Content-Type": "application/json",
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=15))
    async def _get(self, path: str, params: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(f"{ELAMA_API_BASE}{path}", headers=self._headers, params=params)
            r.raise_for_status()
            return r.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=15))
    async def _post(self, path: str, data: dict) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{ELAMA_API_BASE}{path}", headers=self._headers, json=data)
            r.raise_for_status()
            return r.json()

    async def get_accounts(self) -> list[dict]:
        """List eLama advertising accounts."""
        data = await self._get("/accounts")
        return data.get("items", [])

    async def get_telegram_campaigns(self, account_id: str) -> list[dict]:
        """List Telegram Ads campaigns for an account."""
        data = await self._get(f"/accounts/{account_id}/campaigns", params={"platform": "telegram"})
        return data.get("items", [])

    async def get_campaign_stats(
        self,
        account_id: str,
        campaign_id: str,
        date_from: str,
        date_to: str,
    ) -> dict:
        """Get statistics for a Telegram campaign."""
        return await self._get(
            f"/accounts/{account_id}/campaigns/{campaign_id}/stats",
            params={"dateFrom": date_from, "dateTo": date_to},
        )

    async def update_campaign_budget(
        self,
        account_id: str,
        campaign_id: str,
        daily_budget: float,
    ) -> dict:
        """Update daily budget for a Telegram Ads campaign (in EUR)."""
        result = await self._post(
            f"/accounts/{account_id}/campaigns/{campaign_id}",
            data={"dailyBudget": daily_budget},
        )
        logger.info("elama.campaign.budget_updated",
                    campaign_id=campaign_id, daily_budget=daily_budget)
        return result

    async def pause_campaign(self, account_id: str, campaign_id: str) -> dict:
        return await self._post(
            f"/accounts/{account_id}/campaigns/{campaign_id}/pause", data={}
        )

    async def resume_campaign(self, account_id: str, campaign_id: str) -> dict:
        return await self._post(
            f"/accounts/{account_id}/campaigns/{campaign_id}/resume", data={}
        )
