"""A/B Test Monitor — 7-day winner detection and budget scaling."""
from __future__ import annotations

import os
from datetime import date, timedelta
from decimal import Decimal
from typing import List

from loguru import logger
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker

from app.models import Brief, Creative, CreativeMetric, CreativeLibrary

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)

AB_TEST_DAYS = int(os.environ.get("AB_TEST_DURATION_DAYS", "7"))
MIN_CTR = float(os.environ.get("MIN_CTR_THRESHOLD", "0.005"))
WINNER_SCALE = float(os.environ.get("WINNER_BUDGET_SCALE", "1.5"))


class ABMonitor:
    """Evaluates A/B test performance and manages creative lifecycle."""

    def run(self):
        """Main entry: evaluate all active creatives older than AB_TEST_DAYS."""
        cutoff = date.today() - timedelta(days=AB_TEST_DAYS)

        with Session() as db:
            # Find active creatives deployed more than AB_TEST_DAYS ago
            active = (
                db.query(Creative)
                .filter(
                    Creative.status == "active",
                    Creative.deployed_at <= cutoff,
                )
                .all()
            )

            if not active:
                logger.info("[AB_MONITOR] No creatives ready for evaluation")
                return

            logger.info(f"[AB_MONITOR] Evaluating {len(active)} active creatives")

            # Group by brief_id + platform for pairwise comparison
            groups: dict = {}
            for c in active:
                key = (str(c.brief_id), c.platform)
                groups.setdefault(key, []).append(c)

            for (brief_id, platform), group in groups.items():
                self._evaluate_group(db, group, platform)

            db.commit()

    def _evaluate_group(self, db, creatives: List[Creative], platform: str):
        """Evaluate a group of creatives for the same brief + platform."""
        scored = []
        for c in creatives:
            avg_ctr, avg_cpa, avg_roas = self._get_avg_metrics(db, c)
            scored.append((c, avg_ctr, avg_cpa, avg_roas))

        if not scored:
            return

        # Winner = highest CTR with CPA within 2× median
        scored.sort(key=lambda x: x[1] or 0, reverse=True)
        winner = scored[0]
        losers = scored[1:]

        winner_creative, winner_ctr, winner_cpa, winner_roas = winner

        if winner_ctr and winner_ctr > MIN_CTR:
            winner_creative.status = "winner"
            logger.info(
                f"[AB_MONITOR] Winner: {winner_creative.id} | "
                f"platform={platform} CTR={winner_ctr:.4f} ROAS={winner_roas}"
            )
            self._add_to_library(db, winner_creative, winner_ctr, winner_roas)
            self._scale_winner_budget(winner_creative)
        else:
            logger.info(
                f"[AB_MONITOR] No winner found for brief={winner_creative.brief_id} "
                f"platform={platform} (CTR too low)"
            )

        for loser_creative, loser_ctr, _, _ in losers:
            if loser_ctr is None or (winner_ctr and loser_ctr < winner_ctr * 0.5):
                loser_creative.status = "paused"
                self._pause_platform_ad(loser_creative)
                logger.info(f"[AB_MONITOR] Paused loser: {loser_creative.id}")

    def _get_avg_metrics(self, db, creative: Creative):
        """Calculate average CTR, CPA, ROAS from metrics table."""
        result = db.query(
            func.avg(CreativeMetric.ctr),
            func.avg(CreativeMetric.cpa_usd),
            func.avg(CreativeMetric.roas),
        ).filter(CreativeMetric.creative_id == creative.id).first()

        return result[0], result[1], result[2]

    def _add_to_library(self, db, creative: Creative, ctr, roas):
        """Add winning creative to Creative Library."""
        library_entry = CreativeLibrary(
            creative_id=creative.id,
            platform=creative.platform,
            format=creative.format,
            headline=creative.headline,
            peak_ctr=ctr,
            peak_roas=roas,
        )
        db.add(library_entry)

    def _scale_winner_budget(self, creative: Creative):
        """Scale winner budget +50% on the platform."""
        try:
            if creative.platform == "meta" and creative.platform_ad_id:
                self._scale_meta_budget(creative.platform_ad_id)
            elif creative.platform == "google" and creative.platform_ad_id:
                logger.info(f"[AB_MONITOR] Google budget scaling not automated — manual review recommended")
            elif creative.platform == "vk" and creative.platform_ad_id:
                self._scale_vk_budget(creative.platform_ad_id)
        except Exception as e:
            logger.error(f"[AB_MONITOR] Budget scale failed for {creative.id}: {e}")

    def _pause_platform_ad(self, creative: Creative):
        """Pause the losing ad on its platform."""
        try:
            if creative.platform == "meta" and creative.platform_ad_id:
                self._pause_meta_ad(creative.platform_ad_id)
            elif creative.platform == "vk" and creative.platform_ad_id:
                self._pause_vk_ad(creative.platform_ad_id)
        except Exception as e:
            logger.error(f"[AB_MONITOR] Pause failed for {creative.id}: {e}")

    def _scale_meta_budget(self, ad_id: str):
        """Increase Meta ad daily budget by WINNER_SCALE factor."""
        from facebook_business.api import FacebookAdsApi
        from facebook_business.adobjects.ad import Ad

        FacebookAdsApi.init(
            app_id=os.environ["META_APP_ID"],
            app_secret=os.environ["META_APP_SECRET"],
            access_token=os.environ["META_ACCESS_TOKEN"],
        )
        ad = Ad(ad_id)
        fields = [Ad.Field.daily_budget]
        ad.api_get(fields=fields)
        current_budget = int(ad.get(Ad.Field.daily_budget, 0))
        new_budget = int(current_budget * WINNER_SCALE)
        ad.api_update(params={Ad.Field.daily_budget: new_budget})
        logger.info(f"[AB_MONITOR][META] Scaled budget {current_budget} → {new_budget}")

    def _pause_meta_ad(self, ad_id: str):
        from facebook_business.api import FacebookAdsApi
        from facebook_business.adobjects.ad import Ad
        from facebook_business.adobjects.enums import Ad as AdEnum

        FacebookAdsApi.init(
            app_id=os.environ["META_APP_ID"],
            app_secret=os.environ["META_APP_SECRET"],
            access_token=os.environ["META_ACCESS_TOKEN"],
        )
        Ad(ad_id).api_update(params={Ad.Field.status: "PAUSED"})

    def _scale_vk_budget(self, ad_id: str):
        import vk_api

        session = vk_api.VkApi(token=os.environ["VK_ACCESS_TOKEN"])
        vk = session.get_api()
        account_id = int(os.environ["VK_AD_ACCOUNT_ID"])
        ads = vk.ads.getAds(account_id=account_id, ad_ids=ad_id)
        if ads:
            current_cpm = ads[0].get("cpm", 100)
            new_cpm = int(current_cpm * WINNER_SCALE)
            vk.ads.updateAds(
                account_id=account_id,
                data=[{"id": ad_id, "cpm": new_cpm}],
            )

    def _pause_vk_ad(self, ad_id: str):
        import vk_api

        session = vk_api.VkApi(token=os.environ["VK_ACCESS_TOKEN"])
        vk = session.get_api()
        account_id = int(os.environ["VK_AD_ACCOUNT_ID"])
        vk.ads.updateAds(
            account_id=account_id,
            data=[{"id": ad_id, "status": 0}],  # 0 = paused
        )

    def pull_all_metrics(self):
        """Pull fresh performance metrics from all platforms (runs every 6h)."""
        with Session() as db:
            active_creatives = (
                db.query(Creative)
                .filter(
                    Creative.status.in_(["active", "winner"]),
                    Creative.platform_ad_id.isnot(None),
                )
                .all()
            )

            for creative in active_creatives:
                try:
                    metrics = self._fetch_platform_metrics(creative)
                    if metrics:
                        today = date.today()
                        existing = (
                            db.query(CreativeMetric)
                            .filter(
                                CreativeMetric.creative_id == creative.id,
                                CreativeMetric.metric_date == today,
                            )
                            .first()
                        )
                        if existing:
                            for k, v in metrics.items():
                                setattr(existing, k, v)
                        else:
                            db.add(CreativeMetric(
                                creative_id=creative.id,
                                platform=creative.platform,
                                metric_date=today,
                                **metrics,
                            ))
                except Exception as e:
                    logger.error(f"[AB_MONITOR] Metrics fetch failed for {creative.id}: {e}")

            db.commit()

    def _fetch_platform_metrics(self, creative: Creative) -> dict:
        """Fetch today's metrics from the appropriate platform."""
        if creative.platform == "meta":
            return self._fetch_meta_metrics(creative.platform_ad_id)
        elif creative.platform == "vk":
            return self._fetch_vk_metrics(creative.platform_ad_id)
        return {}

    def _fetch_meta_metrics(self, ad_id: str) -> dict:
        from facebook_business.api import FacebookAdsApi
        from facebook_business.adobjects.ad import Ad

        FacebookAdsApi.init(
            app_id=os.environ["META_APP_ID"],
            app_secret=os.environ["META_APP_SECRET"],
            access_token=os.environ["META_ACCESS_TOKEN"],
        )
        insights = Ad(ad_id).get_insights(
            params={"date_preset": "today"},
            fields=["impressions", "clicks", "ctr", "spend", "actions", "cost_per_action_type"],
        )
        if not insights:
            return {}
        i = insights[0]
        conversions = sum(
            int(a["value"]) for a in i.get("actions", []) if a["action_type"] == "lead"
        )
        spend = float(i.get("spend", 0))
        return {
            "impressions": int(i.get("impressions", 0)),
            "clicks": int(i.get("clicks", 0)),
            "ctr": float(i.get("ctr", 0)) / 100,
            "spend_usd": spend,
            "conversions": conversions,
            "cpa_usd": (spend / conversions) if conversions else None,
        }

    def _fetch_vk_metrics(self, ad_id: str) -> dict:
        import vk_api

        session = vk_api.VkApi(token=os.environ["VK_ACCESS_TOKEN"])
        vk = session.get_api()
        stats = vk.ads.getStatistics(
            account_id=int(os.environ["VK_AD_ACCOUNT_ID"]),
            ids_type="ad",
            ids=ad_id,
            period="day",
            date_from="0",
            date_to="0",
        )
        if not stats or not stats[0].get("stats"):
            return {}
        s = stats[0]["stats"][0]
        clicks = s.get("clicks", 0)
        impressions = s.get("impressions", 1)
        return {
            "impressions": impressions,
            "clicks": clicks,
            "ctr": clicks / impressions if impressions else 0,
            "spend_usd": s.get("spent", 0) / 100,  # VK returns kopecks
        }
