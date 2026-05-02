"""Competitive Intelligence Service — Apify + GPT analysis of Facebook Ad Library."""
from __future__ import annotations

import json
import os
from datetime import date
from typing import Any, Dict, List

from apify_client import ApifyClient
from loguru import logger
from openai import OpenAI
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import CompetitiveIntel

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)


class CompetitiveIntelService:
    """
    Runs weekly scraping of Facebook Ad Library via Apify,
    then uses GPT-4.1-mini to extract top hooks, CTAs, and winning patterns.
    """

    def __init__(self):
        self.apify = ApifyClient(os.environ["APIFY_API_TOKEN"])
        self.openai = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.actor_id = os.environ.get(
            "APIFY_AD_LIBRARY_ACTOR", "apify/facebook-ads-library-scraper"
        )
        self.competitor_brands = [
            b.strip()
            for b in os.environ.get("COMPETITOR_BRANDS", "").split(",")
            if b.strip()
        ]
        self.countries = [
            c.strip()
            for c in os.environ.get("AD_LIBRARY_COUNTRIES", "RU,US").split(",")
            if c.strip()
        ]

    def run(self):
        """Full weekly competitive intelligence cycle."""
        if not self.competitor_brands:
            logger.warning("[COMPETITIVE_INTEL] No competitor brands configured — skipping")
            return

        logger.info(f"[COMPETITIVE_INTEL] Starting analysis for: {self.competitor_brands}")

        # 1. Scrape Facebook Ad Library
        ads = self._scrape_ad_library()
        if not ads:
            logger.warning("[COMPETITIVE_INTEL] No ads found from Apify")
            return

        # 2. Analyze with GPT
        analysis = self._analyze_ads(ads)

        # 3. Store in DB
        self._store_result(ads, analysis)

        # 4. Send to Telegram
        self._notify_telegram(analysis)

        logger.info(f"[COMPETITIVE_INTEL] Completed — analyzed {len(ads)} ads")

    def _scrape_ad_library(self) -> List[Dict[str, Any]]:
        """Run Apify actor to scrape Facebook Ad Library."""
        run_input = {
            "searchTerms": self.competitor_brands,
            "adType": "all",
            "adActiveStatus": "active",
            "countries": self.countries,
            "maxResults": 200,
        }

        try:
            run = self.apify.actor(self.actor_id).call(run_input=run_input)
            items = list(
                self.apify.dataset(run["defaultDatasetId"]).iterate_items()
            )
            return items
        except Exception as e:
            logger.error(f"[COMPETITIVE_INTEL] Apify scraping failed: {e}")
            return []

    def _analyze_ads(self, ads: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use GPT-4.1-mini to extract patterns from scraped ads."""
        # Prepare simplified ad data for analysis
        simplified = []
        for ad in ads[:100]:  # Analyze top 100 to control costs
            simplified.append({
                "brand": ad.get("pageName", ""),
                "headline": ad.get("adcreativeLinkTitle", ad.get("headline", "")),
                "body": ad.get("adCreativeBodies", [""])[0][:300] if ad.get("adCreativeBodies") else "",
                "cta": ad.get("adCreativeLinkCaptions", [ad.get("callToActionType", "")])[0],
                "format": ad.get("adCreativeType", "image"),
                "start_date": ad.get("adDeliveryStartTime", ""),
            })

        prompt = f"""You are a B2B advertising intelligence analyst.

Analyze these {len(simplified)} competitor ads scraped from Facebook Ad Library.

ADS DATA (JSON):
{json.dumps(simplified[:50], ensure_ascii=False, indent=2)}

Extract and return a JSON with this structure:
{{
  "top_hooks": [
    {{"hook": "hook pattern description", "count": N, "example": "actual headline text", "effectiveness": "high|medium"}}
  ],
  "top_ctas": [
    {{"cta": "CTA text", "count": N, "platform_fit": "meta|all"}}
  ],
  "winning_formats": [
    {{"format": "format name", "frequency": "percentage", "notes": "why it works"}}
  ],
  "emotional_angles": [
    {{"angle": "angle name", "examples": ["...", "..."], "recommended": true/false}}
  ],
  "summary": "2-3 sentence executive summary of competitive landscape and key insights for our positioning"
}}

Focus on patterns relevant to B2B marketing analytics software.
Return only valid JSON.
"""

        resp = self.openai.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )

        return json.loads(resp.choices[0].message.content)

    def _store_result(self, ads: List[Dict], analysis: Dict):
        """Store intelligence report in DB."""
        with Session() as db:
            record = CompetitiveIntel(
                run_date=date.today(),
                brands_analyzed=self.competitor_brands,
                countries=self.countries,
                total_ads_found=len(ads),
                top_hooks=analysis.get("top_hooks"),
                top_ctas=analysis.get("top_ctas"),
                winning_formats=analysis.get("winning_formats"),
                emotional_angles=analysis.get("emotional_angles"),
                analysis_json=analysis,
                summary_text=analysis.get("summary", ""),
            )
            db.add(record)
            db.commit()
            logger.info(f"[COMPETITIVE_INTEL] Stored report ID: {record.id}")

    def _notify_telegram(self, analysis: Dict):
        """Send summary to Telegram report channel."""
        try:
            import httpx

            bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
            channel_id = os.environ.get("TELEGRAM_REPORT_CHANNEL_ID")
            if not bot_token or not channel_id:
                return

            top_hooks = analysis.get("top_hooks", [])[:3]
            hooks_text = "\n".join(
                f"  • {h['hook']} (×{h.get('count', '?')})" for h in top_hooks
            )

            text = (
                f"📊 *Weekly Competitive Intelligence Report*\n"
                f"Date: {date.today()}\n"
                f"Brands: {', '.join(self.competitor_brands)}\n\n"
                f"*Top Hooks Detected:*\n{hooks_text}\n\n"
                f"*Summary:* {analysis.get('summary', 'See DB for details.')}"
            )

            httpx.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": channel_id, "text": text, "parse_mode": "Markdown"},
                timeout=10,
            )
        except Exception as e:
            logger.warning(f"[COMPETITIVE_INTEL] Telegram notify failed: {e}")
