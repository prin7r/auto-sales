"""
APScheduler — All PPC microservice jobs
Runs all automated PPC management tasks on cron schedules.
Main entrypoint for the Docker container.
"""

import os
import json
import logging
import signal
import sys
from datetime import datetime, timezone
from typing import Optional
import psycopg2
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [SCHEDULER] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

SCHEDULER_TIMEZONE = os.getenv("SCHEDULER_TIMEZONE", "Europe/Moscow")
ENABLE_HOURLY_MONITORING = os.getenv("ENABLE_HOURLY_MONITORING", "true").lower() == "true"
ENABLE_DAILY_NEGATIVES = os.getenv("ENABLE_DAILY_NEGATIVES", "true").lower() == "true"
ENABLE_DAILY_CRM_SYNC = os.getenv("ENABLE_DAILY_CRM_SYNC", "true").lower() == "true"
ENABLE_WEEKLY_COPY_GEN = os.getenv("ENABLE_WEEKLY_COPY_GEN", "true").lower() == "true"
ENABLE_WEEKLY_REPORT = os.getenv("ENABLE_WEEKLY_REPORT", "true").lower() == "true"

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _log_job_run(job_name: str, status: str, duration_ms: int = 0,
                 records: int = 0, error: str = None, metadata: dict = None) -> None:
    try:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO scheduler_runs
                       (job_name, status, completed_at, duration_ms, records_processed, error_message, metadata)
                       VALUES (%s, %s, NOW(), %s, %s, %s, %s)""",
                    (job_name, status, duration_ms, records, error, json.dumps(metadata or {})),
                )
    except Exception as e:
        logger.warning(f"Job log failed (non-fatal): {e}")


def job_hourly_monitoring():
    """Hourly: pull campaign stats + send CPA deviation alerts."""
    import time
    logger.info("JOB START: hourly_monitoring")
    t0 = time.time()
    try:
        from scripts.campaign_monitor import run_hourly_check
        result = run_hourly_check()
        duration_ms = int((time.time() - t0) * 1000)
        _log_job_run("hourly_monitoring", "success", duration_ms,
                     records=result.get("campaigns_checked", 0), metadata=result)
        logger.info(f"JOB DONE: hourly_monitoring ({duration_ms}ms)")
    except Exception as e:
        logger.error(f"JOB FAILED: hourly_monitoring — {e}")
        _log_job_run("hourly_monitoring", "failed", error=str(e))


def job_daily_negatives():
    """Daily 8am: SQR pull → Claude classification → auto-add negatives."""
    import time
    logger.info("JOB START: daily_negatives")
    t0 = time.time()
    try:
        from scripts.negative_kw import run_daily_pipeline
        result = run_daily_pipeline()
        duration_ms = int((time.time() - t0) * 1000)
        _log_job_run("daily_negatives", "success", duration_ms,
                     records=result.get("classified", 0), metadata=result)
        logger.info(f"JOB DONE: daily_negatives ({duration_ms}ms)")
    except Exception as e:
        logger.error(f"JOB FAILED: daily_negatives — {e}")
        _log_job_run("daily_negatives", "failed", error=str(e))


def job_daily_crm_sync():
    """Daily 9am: sync HubSpot + amoCRM closed deals → offline conversions."""
    import time
    logger.info("JOB START: daily_crm_sync")
    t0 = time.time()
    try:
        from scripts.hubspot_sync import sync_closed_won_deals
        hubspot_result = sync_closed_won_deals(days_back=1)
    except Exception as e:
        logger.error(f"HubSpot sync failed: {e}")
        hubspot_result = {"error": str(e)}

    try:
        from scripts.amocrm_sync import sync_recent_conversions
        amocrm_result = sync_recent_conversions(days_back=1)
    except Exception as e:
        logger.error(f"amoCRM sync failed: {e}")
        amocrm_result = {"error": str(e)}

    duration_ms = int((time.time() - t0) * 1000)
    combined = {
        "hubspot": hubspot_result,
        "amocrm": amocrm_result,
    }
    _log_job_run("daily_crm_sync", "success", duration_ms, metadata=combined)
    logger.info(f"JOB DONE: daily_crm_sync ({duration_ms}ms)")


def job_weekly_copy_generation():
    """Monday 10am: generate RSA copy variants for review."""
    import time
    logger.info("JOB START: weekly_copy_generation")
    t0 = time.time()
    try:
        from scripts.copy_generator import run_weekly_copy_generation
        result = run_weekly_copy_generation()
        duration_ms = int((time.time() - t0) * 1000)
        _log_job_run("weekly_copy_generation", "success", duration_ms, metadata=result)
        logger.info(f"JOB DONE: weekly_copy_generation ({duration_ms}ms)")
    except Exception as e:
        logger.error(f"JOB FAILED: weekly_copy_generation — {e}")
        _log_job_run("weekly_copy_generation", "failed", error=str(e))


def job_weekly_report():
    """Friday 5pm: send weekly performance summary to Slack."""
    import time
    logger.info("JOB START: weekly_report")
    t0 = time.time()
    try:
        from scripts.campaign_monitor import run_weekly_report
        result = run_weekly_report()
        duration_ms = int((time.time() - t0) * 1000)
        _log_job_run("weekly_report", "success", duration_ms, metadata=result)
        logger.info(f"JOB DONE: weekly_report ({duration_ms}ms)")
    except Exception as e:
        logger.error(f"JOB FAILED: weekly_report — {e}")
        _log_job_run("weekly_report", "failed", error=str(e))


def on_job_error(event):
    logger.error(f"Job {event.job_id} error: {event.exception}")


def on_job_executed(event):
    logger.info(f"Job {event.job_id} completed in {event.scheduled_run_time}")


def create_scheduler() -> BlockingScheduler:
    scheduler = BlockingScheduler(timezone=SCHEDULER_TIMEZONE)
    scheduler.add_listener(on_job_error, EVENT_JOB_ERROR)
    scheduler.add_listener(on_job_executed, EVENT_JOB_EXECUTED)

    if ENABLE_HOURLY_MONITORING:
        scheduler.add_job(
            job_hourly_monitoring,
            "cron",
            minute=0,  # Every hour on the hour
            id="hourly_monitoring",
            name="Hourly Campaign Health Check",
            misfire_grace_time=300,
        )
        logger.info("Registered: hourly_monitoring (every hour)")

    if ENABLE_DAILY_NEGATIVES:
        scheduler.add_job(
            job_daily_negatives,
            "cron",
            hour=8,
            minute=0,
            id="daily_negatives",
            name="Daily Negative Keyword Pipeline",
            misfire_grace_time=1800,
        )
        logger.info("Registered: daily_negatives (daily 08:00)")

    if ENABLE_DAILY_CRM_SYNC:
        scheduler.add_job(
            job_daily_crm_sync,
            "cron",
            hour=9,
            minute=0,
            id="daily_crm_sync",
            name="Daily CRM → Offline Conversion Sync",
            misfire_grace_time=1800,
        )
        logger.info("Registered: daily_crm_sync (daily 09:00)")

    if ENABLE_WEEKLY_COPY_GEN:
        scheduler.add_job(
            job_weekly_copy_generation,
            "cron",
            day_of_week="mon",
            hour=10,
            minute=0,
            id="weekly_copy_generation",
            name="Weekly RSA Copy Generation",
            misfire_grace_time=3600,
        )
        logger.info("Registered: weekly_copy_generation (Monday 10:00)")

    if ENABLE_WEEKLY_REPORT:
        scheduler.add_job(
            job_weekly_report,
            "cron",
            day_of_week="fri",
            hour=17,
            minute=0,
            id="weekly_report",
            name="Weekly Performance Report",
            misfire_grace_time=3600,
        )
        logger.info("Registered: weekly_report (Friday 17:00)")

    return scheduler


def signal_handler(signum, frame):
    logger.info("Received shutdown signal — stopping scheduler")
    sys.exit(0)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="PPC Microservice Scheduler")
    parser.add_argument("--run-now", choices=[
        "hourly_monitoring", "daily_negatives", "daily_crm_sync",
        "weekly_copy_generation", "weekly_report"
    ], help="Run a specific job immediately and exit")
    parser.add_argument("--list-jobs", action="store_true")
    args = parser.parse_args()

    if args.run_now:
        job_map = {
            "hourly_monitoring": job_hourly_monitoring,
            "daily_negatives": job_daily_negatives,
            "daily_crm_sync": job_daily_crm_sync,
            "weekly_copy_generation": job_weekly_copy_generation,
            "weekly_report": job_weekly_report,
        }
        logger.info(f"Running {args.run_now} immediately")
        job_map[args.run_now]()
        sys.exit(0)

    if args.list_jobs:
        scheduler = create_scheduler()
        for job in scheduler.get_jobs():
            logger.info(f"  {job.id}: {job.name} — next run: {job.next_run_time}")
        sys.exit(0)

    # Default: start scheduler (blocking)
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)

    logger.info("=== PPC Microservice Scheduler Starting ===")
    logger.info(f"Timezone: {SCHEDULER_TIMEZONE}")

    scheduler = create_scheduler()

    logger.info(f"Scheduler started. {len(scheduler.get_jobs())} jobs registered.")
    logger.info("Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")
