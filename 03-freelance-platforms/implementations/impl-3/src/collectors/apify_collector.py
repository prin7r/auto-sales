#!/usr/bin/env python3
"""
Apify Collector
Runs Upwork, PeoplePerHour, and Freelancer.com Apify actors
and stores results in PostgreSQL data warehouse
"""

import os
import json
import logging
import argparse
from datetime import datetime, timezone
from typing import Any

import requests
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO")),
    format="%(asctime)s [APIFY_COLLECTOR] %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)

APIFY_API_URL = "https://api.apify.com/v2"
APIFY_TOKEN = os.environ["APIFY_API_TOKEN"]

# Actor IDs
ACTORS = {
    "upwork": os.getenv("APIFY_UPWORK_ACTOR_ID", "apify/upwork-scraper"),
    "pph": os.getenv("APIFY_PPH_ACTOR_ID", "trudax/peopleperhour-scraper"),
    "freelancer": os.getenv("APIFY_FREELANCER_ACTOR_ID", "apify/freelancer-jobs-scraper"),
    "upwork_client": os.getenv("APIFY_UPWORK_CLIENT_ACTOR_ID", "apify/upwork-client-profile-scraper"),
}

# Search configuration for marketing analytics niche
SEARCH_CONFIG = {
    "upwork": {
        "search_query": "marketing analytics attribution dashboard data BI",
        "category": "Data Science & Analytics",
        "skills": ["Data Analytics", "Marketing Analytics", "Business Intelligence", "Python", "SQL"],
        "budget_min": 25,
        "max_results": 100,
    },
    "pph": {
        "keywords": "marketing analytics data dashboard",
        "max_results": 50,
    },
    "freelancer": {
        "keywords": "marketing analytics BI dashboard attribution",
        "skills": ["Data Analytics", "Marketing", "Business Intelligence"],
        "max_results": 50,
    },
}


class ApifyCollector:
    """Collect jobs from multiple platforms via Apify actors."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {APIFY_TOKEN}",
            "Content-Type": "application/json",
        })
        self.db_url = os.environ["DATABASE_URL"]

    def _run_actor(self, actor_id: str, run_input: dict) -> list[dict]:
        """Run an Apify actor synchronously and return dataset items."""
        logger.info(f"Running actor: {actor_id}")

        # Start actor run
        start_url = f"{APIFY_API_URL}/acts/{actor_id}/runs"
        resp = self.session.post(
            start_url,
            json={"runInput": run_input},
            params={"waitForFinish": 120},  # Wait up to 2 minutes
            timeout=150,
        )
        resp.raise_for_status()

        run_data = resp.json()
        run_id = run_data.get("data", {}).get("id")
        if not run_id:
            raise RuntimeError(f"No run ID in response: {run_data}")

        logger.info(f"Actor run ID: {run_id}")

        # Fetch dataset items
        dataset_id = run_data.get("data", {}).get("defaultDatasetId")
        if not dataset_id:
            raise RuntimeError(f"No dataset ID in run: {run_data}")

        items_url = f"{APIFY_API_URL}/datasets/{dataset_id}/items"
        items_resp = self.session.get(
            items_url,
            params={"format": "json", "limit": 200},
            timeout=30,
        )
        items_resp.raise_for_status()

        items = items_resp.json()
        logger.info(f"Actor {actor_id}: collected {len(items)} items")
        return items

    def _normalize_upwork_job(self, raw: dict) -> dict:
        """Normalize Upwork job data to unified schema."""
        return {
            "platform": "upwork",
            "platform_job_id": raw.get("id", raw.get("url", "")[-20:]),
            "title": raw.get("title", "")[:500],
            "description": raw.get("description", "")[:5000],
            "skills": raw.get("skills", [])[:20],
            "platform_category": raw.get("category", ""),
            "budget_type": raw.get("jobType", "hourly"),
            "budget_hourly": raw.get("hourlyBudgetMin"),
            "budget_fixed_min": raw.get("fixedBudgetMin"),
            "budget_fixed_max": raw.get("fixedBudgetMax"),
            "currency": "USD",
            "bid_count": raw.get("totalApplicants", 0),
            "client_id": raw.get("clientId"),
            "client_country": raw.get("clientCountry"),
            "client_total_spent": raw.get("clientTotalSpent"),
            "client_rating": raw.get("clientRating"),
            "client_reviews_count": raw.get("clientReviewsCount", 0),
            "client_hire_rate": raw.get("clientHireRate"),
            "job_url": raw.get("url"),
            "posted_at": self._parse_date(raw.get("createdAt") or raw.get("publishedAt")),
        }

    def _normalize_pph_job(self, raw: dict) -> dict:
        """Normalize PeoplePerHour job data."""
        return {
            "platform": "pph",
            "platform_job_id": str(raw.get("id", raw.get("slug", ""))),
            "title": raw.get("title", "")[:500],
            "description": raw.get("description", "")[:5000],
            "skills": raw.get("skills", []),
            "platform_category": raw.get("category"),
            "budget_type": "fixed",
            "budget_fixed_min": raw.get("budget"),
            "currency": raw.get("currency", "GBP"),
            "bid_count": raw.get("bids_count", raw.get("proposalsCount", 0)),
            "job_url": raw.get("url") or f"https://www.peopleperhour.com/job/{raw.get('slug', '')}",
            "posted_at": self._parse_date(raw.get("created_at") or raw.get("postedAt")),
        }

    def _normalize_freelancer_job(self, raw: dict) -> dict:
        """Normalize Freelancer.com job data."""
        return {
            "platform": "freelancer",
            "platform_job_id": str(raw.get("id", "")),
            "title": raw.get("title", "")[:500],
            "description": raw.get("description", "")[:5000],
            "skills": [s.get("name", "") for s in raw.get("skills", []) if s.get("name")],
            "budget_type": raw.get("type", "fixed"),
            "budget_fixed_min": raw.get("budget", {}).get("minimum"),
            "budget_fixed_max": raw.get("budget", {}).get("maximum"),
            "currency": raw.get("currency", {}).get("code", "USD"),
            "bid_count": raw.get("bid_stats", {}).get("bid_count", 0),
            "job_url": raw.get("url") or f"https://www.freelancer.com/projects/{raw.get('seo_url', '')}",
            "posted_at": self._parse_date(raw.get("time_submitted")),
        }

    def _parse_date(self, value: Any) -> str | None:
        """Parse various date formats to ISO string."""
        if not value:
            return None
        if isinstance(value, (int, float)):
            # Unix timestamp
            return datetime.fromtimestamp(value, tz=timezone.utc).isoformat()
        if isinstance(value, str):
            # Already ISO string
            return value
        return None

    def _upsert_jobs(self, jobs: list[dict]) -> tuple[int, int]:
        """Upsert jobs into PostgreSQL, return (inserted, skipped)."""
        conn = psycopg2.connect(self.db_url)
        inserted = 0
        skipped = 0

        try:
            with conn.cursor() as cur:
                for job in jobs:
                    if not job.get("platform_job_id") or not job.get("title"):
                        skipped += 1
                        continue

                    cur.execute("""
                        INSERT INTO jobs (
                            platform, platform_job_id, title, description, skills,
                            platform_category, budget_type, budget_hourly,
                            budget_fixed_min, budget_fixed_max, currency,
                            bid_count, client_id, client_country, client_total_spent,
                            client_rating, client_reviews_count, client_hire_rate,
                            job_url, posted_at
                        ) VALUES (
                            %(platform)s, %(platform_job_id)s, %(title)s, %(description)s,
                            %(skills)s, %(platform_category)s, %(budget_type)s,
                            %(budget_hourly)s, %(budget_fixed_min)s, %(budget_fixed_max)s,
                            %(currency)s, %(bid_count)s, %(client_id)s, %(client_country)s,
                            %(client_total_spent)s, %(client_rating)s, %(client_reviews_count)s,
                            %(client_hire_rate)s, %(job_url)s, %(posted_at)s
                        )
                        ON CONFLICT (platform, platform_job_id) DO UPDATE SET
                            bid_count = EXCLUDED.bid_count,
                            client_total_spent = EXCLUDED.client_total_spent
                    """, {
                        "platform": job.get("platform", ""),
                        "platform_job_id": str(job.get("platform_job_id", "")),
                        "title": job.get("title", "")[:500],
                        "description": job.get("description"),
                        "skills": job.get("skills", []),
                        "platform_category": job.get("platform_category"),
                        "budget_type": job.get("budget_type", "fixed"),
                        "budget_hourly": job.get("budget_hourly"),
                        "budget_fixed_min": job.get("budget_fixed_min"),
                        "budget_fixed_max": job.get("budget_fixed_max"),
                        "currency": job.get("currency", "USD"),
                        "bid_count": job.get("bid_count", 0) or 0,
                        "client_id": job.get("client_id"),
                        "client_country": job.get("client_country"),
                        "client_total_spent": job.get("client_total_spent"),
                        "client_rating": job.get("client_rating"),
                        "client_reviews_count": job.get("client_reviews_count", 0) or 0,
                        "client_hire_rate": job.get("client_hire_rate"),
                        "job_url": job.get("job_url"),
                        "posted_at": job.get("posted_at"),
                    })
                    inserted += 1

            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"DB upsert failed: {e}")
            raise
        finally:
            conn.close()

        return inserted, skipped

    def collect_upwork(self) -> int:
        """Collect Upwork jobs via Apify actor."""
        config = SEARCH_CONFIG["upwork"]
        items = self._run_actor(
            ACTORS["upwork"],
            {
                "searchQuery": config["search_query"],
                "maxItems": config["max_results"],
                "minBudget": config["budget_min"],
            },
        )
        jobs = [self._normalize_upwork_job(item) for item in items]
        inserted, skipped = self._upsert_jobs(jobs)
        logger.info(f"Upwork: {inserted} inserted, {skipped} skipped")
        return inserted

    def collect_pph(self) -> int:
        """Collect PeoplePerHour jobs."""
        config = SEARCH_CONFIG["pph"]
        items = self._run_actor(
            ACTORS["pph"],
            {
                "keyword": config["keywords"],
                "maxItems": config["max_results"],
            },
        )
        jobs = [self._normalize_pph_job(item) for item in items]
        inserted, skipped = self._upsert_jobs(jobs)
        logger.info(f"PeoplePerHour: {inserted} inserted, {skipped} skipped")
        return inserted

    def collect_freelancer(self) -> int:
        """Collect Freelancer.com jobs."""
        config = SEARCH_CONFIG["freelancer"]
        items = self._run_actor(
            ACTORS["freelancer"],
            {
                "query": config["keywords"],
                "limit": config["max_results"],
            },
        )
        jobs = [self._normalize_freelancer_job(item) for item in items]
        inserted, skipped = self._upsert_jobs(jobs)
        logger.info(f"Freelancer: {inserted} inserted, {skipped} skipped")
        return inserted

    def collect_all(self) -> dict[str, int]:
        """Run all collectors and return results."""
        results = {}
        for platform in ["upwork", "pph", "freelancer"]:
            try:
                method = getattr(self, f"collect_{platform.replace('.', '_')}")
                results[platform] = method()
            except Exception as e:
                logger.error(f"Failed to collect {platform}: {e}")
                results[platform] = 0
        return results


def main():
    parser = argparse.ArgumentParser(description="Apify Job Collector")
    parser.add_argument("--test", action="store_true", help="Test actor connections")
    parser.add_argument("--platform", choices=["upwork", "pph", "freelancer", "all"], default="all")
    args = parser.parse_args()

    collector = ApifyCollector()

    if args.test:
        print("Testing Apify API connection...")
        resp = requests.get(
            f"{APIFY_API_URL}/users/me",
            headers={"Authorization": f"Bearer {APIFY_TOKEN}"},
        )
        if resp.ok:
            user = resp.json().get("data", {})
            print(f"  Apify: OK (user: {user.get('username')})")
            print(f"  Plan: {user.get('plan', {}).get('id', 'unknown')}")
        else:
            print(f"  Apify: FAILED ({resp.status_code})")
        return

    if args.platform == "all":
        results = collector.collect_all()
        for platform, count in results.items():
            print(f"  {platform}: {count} new jobs")
    else:
        method = getattr(collector, f"collect_{args.platform}")
        count = method()
        print(f"  {args.platform}: {count} new jobs")


if __name__ == "__main__":
    main()
