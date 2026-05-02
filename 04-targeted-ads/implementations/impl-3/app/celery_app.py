"""Celery task definitions for AI Creative Factory."""
from __future__ import annotations

import os
from celery import Celery
from celery.schedules import crontab

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "creative_factory",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["app.celery_app"],
)

celery.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "app.celery_app.run_creative_pipeline": {"queue": "creative"},
        "app.celery_app.run_competitive_intel": {"queue": "creative"},
        "app.celery_app.deploy_approved_creatives": {"queue": "deploy"},
        "app.celery_app.run_ab_monitor": {"queue": "monitor"},
        "app.celery_app.pull_platform_metrics": {"queue": "monitor"},
    },
    beat_schedule={
        # Competitive intelligence: every Sunday at 08:00 UTC
        "competitive-intel-weekly": {
            "task": "app.celery_app.run_competitive_intel",
            "schedule": crontab(hour=8, minute=0, day_of_week=0),
        },
        # A/B monitor: daily at 06:00 UTC
        "ab-monitor-daily": {
            "task": "app.celery_app.run_ab_monitor",
            "schedule": crontab(hour=6, minute=0),
        },
        # Platform metrics pull: every 6 hours
        "metrics-pull-6h": {
            "task": "app.celery_app.pull_platform_metrics",
            "schedule": crontab(minute=0, hour="*/6"),
        },
    },
)


@celery.task(name="app.celery_app.run_creative_pipeline", bind=True, max_retries=2)
def run_creative_pipeline(self, brief_id: str):
    """
    Full creative pipeline:
    1. Load latest competitive intel
    2. Creative Director generates directions
    3. Copy + Image agents generate assets
    4. Upload to Google Drive staging folder
    5. Send approval notification to Telegram
    """
    from app.agents.creative_director import CreativeDirectorAgent
    from app.services.drive import DriveService

    try:
        director = CreativeDirectorAgent()
        director.run(brief_id)
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@celery.task(name="app.celery_app.run_competitive_intel")
def run_competitive_intel():
    """
    Weekly competitive intelligence run:
    1. Apify scrapes Facebook Ad Library for configured competitor brands
    2. GPT-4.1-mini analyzes results
    3. Stores structured report in DB
    4. Delivers summary to Telegram channel
    """
    from app.services.competitive_intel import CompetitiveIntelService

    service = CompetitiveIntelService()
    service.run()


@celery.task(name="app.celery_app.deploy_approved_creatives", bind=True, max_retries=3)
def deploy_approved_creatives(self, brief_id: str):
    """
    Multi-platform deployment of approved creatives.
    Runs after human approval gate.
    """
    from app.deploy.deployer import MultiPlatformDeployer

    deployer = MultiPlatformDeployer()
    deployer.deploy_brief(brief_id)


@celery.task(name="app.celery_app.run_ab_monitor")
def run_ab_monitor():
    """
    7-day A/B test evaluation:
    - Identify active creatives with 7+ days of data
    - Select winner per brief/platform (best CTR + lowest CPA)
    - Scale winner budget +50%, pause losers
    - Add winners to Creative Library
    """
    from app.monitor.ab_monitor import ABMonitor

    monitor = ABMonitor()
    monitor.run()


@celery.task(name="app.celery_app.pull_platform_metrics")
def pull_platform_metrics():
    """
    Pull fresh performance metrics from all platforms every 6h.
    Updates creative_metrics table.
    """
    from app.monitor.ab_monitor import ABMonitor

    monitor = ABMonitor()
    monitor.pull_all_metrics()
