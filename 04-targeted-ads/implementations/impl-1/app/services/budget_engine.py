"""
ROMI-based budget rebalancing engine.

Logic:
  1. Pull ROMI per channel from Roistat (last 7 days rolling)
  2. Identify over-performers (ROMI > target + 50%) and under-performers (ROMI < target - 30%)
  3. Shift up to MAX_BUDGET_SHIFT_PCT of budget from under to over performers
  4. Apply changes via platform APIs
  5. Log every decision to database for audit
"""
from datetime import datetime, timedelta
import structlog
from app.core.config import get_settings
from app.services.roistat import RoistatClient
from app.services.yandex_direct import YandexDirectClient
from app.services.vk_ads import VKAdsClient
from app.services.elama import ELamaClient

logger = structlog.get_logger(__name__)
settings = get_settings()


class BudgetRebalanceEngine:
    """ROMI-driven budget rebalancer across Yandex, VK and Telegram Ads."""

    def __init__(self):
        self.roistat = RoistatClient()
        self.yandex = YandexDirectClient()
        self.vk = VKAdsClient()
        self.elama = ELamaClient()

    async def run(self) -> dict:
        """
        Execute one rebalance cycle. Called every 4 hours by Celery beat.
        Returns a summary dict for reporting.
        """
        date_to = datetime.utcnow().strftime("%Y-%m-%d")
        date_from = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")

        logger.info("budget_engine.run.start", date_from=date_from, date_to=date_to)

        # Step 1: Pull ROMI per channel
        romi_by_channel = await self.roistat.get_channel_romi(date_from, date_to)
        logger.info("budget_engine.romi_fetched", data=romi_by_channel)

        target = settings.target_romi
        max_shift = settings.max_budget_shift_pct / 100.0

        actions = []

        # Step 2: Evaluate each channel
        for channel, romi in romi_by_channel.items():
            if romi == 0:
                continue
            delta_pct = (romi - target) / target

            if delta_pct > 0.5:
                # Over-performer: increase budget by up to max_shift
                shift = min(max_shift, delta_pct - 0.5)
                actions.append({"channel": channel, "action": "increase", "shift_pct": shift, "romi": romi})
                logger.info("budget_engine.channel_overperforming",
                            channel=channel, romi=romi, shift_pct=round(shift * 100, 1))

            elif delta_pct < -0.3:
                # Under-performer: decrease budget
                shift = min(max_shift, abs(delta_pct) - 0.3)
                actions.append({"channel": channel, "action": "decrease", "shift_pct": shift, "romi": romi})
                logger.info("budget_engine.channel_underperforming",
                            channel=channel, romi=romi, shift_pct=round(shift * 100, 1))

        # Step 3: Apply adjustments
        applied = []
        for action in actions:
            result = await self._apply_budget_action(action)
            applied.append({**action, "result": result})

        summary = {
            "timestamp": datetime.utcnow().isoformat(),
            "romi_snapshot": romi_by_channel,
            "actions": applied,
            "target_romi": target,
        }
        logger.info("budget_engine.run.complete", actions_count=len(applied))
        return summary

    async def _apply_budget_action(self, action: dict) -> str:
        """Apply budget change to the appropriate platform API."""
        channel = action["channel"].lower()
        shift_pct = action["shift_pct"]
        direction = action["action"]  # "increase" | "decrease"

        try:
            if "yandex" in channel or "direct" in channel:
                campaigns = await self.yandex.get_campaigns(statuses=["SERVING"])
                for camp in campaigns:
                    current = camp.get("DailyBudget", {}).get("Amount", 0) / 1_000_000
                    if current == 0:
                        continue
                    multiplier = (1 + shift_pct) if direction == "increase" else (1 - shift_pct)
                    new_budget = round(current * multiplier, 2)
                    await self.yandex.set_campaign_budget(camp["Id"], new_budget)

            elif "vk" in channel:
                campaigns = self.vk.get_campaigns()
                for camp in campaigns:
                    current = camp.get("day_limit", 0) / 100  # kopecks to rubles
                    if current == 0:
                        continue
                    multiplier = (1 + shift_pct) if direction == "increase" else (1 - shift_pct)
                    new_budget = round(current * multiplier, 2)
                    self.vk.set_campaign_budget(camp["id"], new_budget)

            elif "telegram" in channel or "tg" in channel:
                accounts = await self.elama.get_accounts()
                for acc in accounts:
                    campaigns = await self.elama.get_telegram_campaigns(acc["id"])
                    for camp in campaigns:
                        current = camp.get("dailyBudget", 0)
                        if current == 0:
                            continue
                        multiplier = (1 + shift_pct) if direction == "increase" else (1 - shift_pct)
                        new_budget = round(current * multiplier, 2)
                        await self.elama.update_campaign_budget(acc["id"], camp["id"], new_budget)

            return "ok"
        except Exception as e:
            logger.error("budget_engine.apply_action.error", channel=channel, error=str(e))
            return f"error: {e}"
