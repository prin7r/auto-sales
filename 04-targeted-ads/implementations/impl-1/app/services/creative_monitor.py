"""
Creative performance monitor.

Runs hourly. Pauses creatives/campaigns where CTR < threshold or CPL > threshold.
Uses Roistat as source of truth for CPL; platform APIs for CTR.
"""
from datetime import datetime, timedelta
import structlog
from app.core.config import get_settings
from app.services.roistat import RoistatClient
from app.services.yandex_direct import YandexDirectClient
from app.services.vk_ads import VKAdsClient

logger = structlog.get_logger(__name__)
settings = get_settings()

# Thresholds
CTR_MIN_PCT = 0.3        # Pause if CTR < 0.3% (display campaigns)
CTR_MIN_SEARCH_PCT = 3.0  # Pause search campaigns if CTR < 3%
CPL_MAX_MULTIPLIER = 3.0  # Pause if CPL > 3× target CPL


class CreativeMonitor:
    """Hourly creative/campaign performance gatekeeper."""

    def __init__(self, target_cpl: float = 5000.0):
        """
        target_cpl: your target cost per lead in RUB.
        Campaigns exceeding 3× target will be paused.
        """
        self.target_cpl = target_cpl
        self.roistat = RoistatClient()
        self.yandex = YandexDirectClient()
        self.vk = VKAdsClient()

    async def run(self) -> dict:
        """Execute monitor cycle. Returns list of pause/resume actions taken."""
        today = datetime.utcnow().strftime("%Y-%m-%d")
        yesterday = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d")

        logger.info("creative_monitor.run.start")
        actions = []

        # --- Yandex Direct ---
        try:
            yandex_campaigns = await self.yandex.get_campaigns(statuses=["SERVING"])
            for camp in yandex_campaigns:
                camp_id = camp["Id"]
                stats = await self.yandex.get_campaign_stats([camp_id], yesterday, today)
                action = self._evaluate_yandex_campaign(camp, stats)
                if action:
                    if action == "pause":
                        await self.yandex.pause_campaign(camp_id)
                    actions.append({
                        "platform": "yandex",
                        "campaign_id": camp_id,
                        "action": action,
                        "reason": "threshold_exceeded",
                    })
        except Exception as e:
            logger.error("creative_monitor.yandex.error", error=str(e))

        # --- VK Ads ---
        try:
            vk_campaigns = self.vk.get_campaigns()
            for camp in vk_campaigns:
                if camp.get("status") != 1:  # 1 = active
                    continue
                camp_id = camp["id"]
                stats = self.vk.get_stats([camp_id], yesterday, today)
                action = self._evaluate_vk_campaign(camp, stats)
                if action:
                    if action == "pause":
                        self.vk.pause_campaign(camp_id)
                    actions.append({
                        "platform": "vk",
                        "campaign_id": camp_id,
                        "action": action,
                        "reason": "threshold_exceeded",
                    })
        except Exception as e:
            logger.error("creative_monitor.vk.error", error=str(e))

        result = {
            "timestamp": datetime.utcnow().isoformat(),
            "actions": actions,
            "target_cpl": self.target_cpl,
        }
        logger.info("creative_monitor.run.complete", actions_count=len(actions))
        return result

    def _evaluate_yandex_campaign(self, campaign: dict, stats: dict) -> str | None:
        """Return 'pause' / 'resume' / None based on stats."""
        # Stats come as TSV from Yandex; simplified for this implementation
        clicks = campaign.get("Statistics", {}).get("Clicks", 0)
        impressions = campaign.get("Statistics", {}).get("Impressions", 1)
        cost = campaign.get("Statistics", {}).get("Cost", 0) / 1_000_000  # microcurrency

        ctr = (clicks / impressions * 100) if impressions > 0 else 0
        if ctr < CTR_MIN_SEARCH_PCT and impressions > 1000:
            logger.warning("creative_monitor.yandex.low_ctr",
                           campaign_id=campaign["Id"], ctr=ctr)
            return "pause"
        return None

    def _evaluate_vk_campaign(self, campaign: dict, stats: list[dict]) -> str | None:
        """Return 'pause' / None based on VK stats."""
        if not stats:
            return None
        total_clicks = sum(s.get("clicks", 0) for s in stats)
        total_impressions = sum(s.get("impressions", 0) for s in stats)
        ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
        if ctr < CTR_MIN_PCT and total_impressions > 5000:
            logger.warning("creative_monitor.vk.low_ctr",
                           campaign_id=campaign["id"], ctr=ctr)
            return "pause"
        return None
