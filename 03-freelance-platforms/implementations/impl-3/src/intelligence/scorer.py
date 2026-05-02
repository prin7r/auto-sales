"""
Intelligence Scoring Engine
Fetches top-scoring jobs from PostgreSQL and updates intelligence_score
"""

import os
import logging
from typing import Any

import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

MIN_SCORE = float(os.getenv("MIN_INTELLIGENCE_SCORE", "1.5"))
MAX_DAILY_RESEARCH = int(os.getenv("MAX_DAILY_RESEARCH", "15"))


def get_top_opportunities(limit: int = 10, min_score: float = MIN_SCORE) -> list[dict]:
    """Fetch top opportunities from v_top_opportunities view."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT * FROM v_top_opportunities
                WHERE intelligence_score >= %s
                ORDER BY intelligence_score DESC, posted_at DESC
                LIMIT %s
            """, [min_score, limit])
            rows = cur.fetchall()
            return [dict(row) for row in rows]
    finally:
        conn.close()


def update_intelligence_scores() -> int:
    """Recalculate and store intelligence_score for all unseen jobs."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    updated = 0
    try:
        with conn.cursor() as cur:
            # Update scores using the scoring formula inline
            cur.execute("""
                UPDATE jobs SET intelligence_score = (
                    (CASE
                        WHEN client_total_spent > 10000 THEN 4.0
                        WHEN client_total_spent > 5000  THEN 3.0
                        WHEN client_total_spent > 1000  THEN 2.0
                        WHEN client_total_spent > 0     THEN 1.0
                        ELSE 0.5
                    END) * 0.40
                    +
                    (CASE
                        WHEN bid_count < 5  THEN 3.0
                        WHEN bid_count < 10 THEN 2.0
                        WHEN bid_count < 20 THEN 1.5
                        WHEN bid_count < 50 THEN 1.0
                        ELSE 0.5
                    END) * 0.30
                    +
                    (CASE
                        WHEN budget_hourly BETWEEN 30 AND 150 THEN 2.0
                        WHEN budget_hourly > 150              THEN 1.5
                        WHEN budget_hourly BETWEEN 20 AND 30  THEN 1.0
                        WHEN budget_hourly > 0                THEN 0.5
                        WHEN budget_fixed_min > 5000          THEN 2.0
                        WHEN budget_fixed_min > 1000          THEN 1.5
                        WHEN budget_fixed_min > 500           THEN 1.0
                        ELSE 0.5
                    END) * 0.20
                    +
                    (CASE
                        WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 1  THEN 1.0
                        WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 3  THEN 0.8
                        WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 6  THEN 0.6
                        WHEN EXTRACT(EPOCH FROM (NOW() - posted_at))/3600 < 24 THEN 0.4
                        ELSE 0.2
                    END) * 0.10
                )
                WHERE is_seen = FALSE
                  AND posted_at >= NOW() - INTERVAL '48 hours'
            """)
            updated = cur.rowcount
            conn.commit()
    finally:
        conn.close()

    logger.info(f"Updated intelligence scores for {updated} jobs")
    return updated


def mark_jobs_seen(job_ids: list[str]) -> None:
    """Mark jobs as seen (included in digest)."""
    if not job_ids:
        return
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE jobs SET is_seen = TRUE WHERE id = ANY(%s)",
                [job_ids],
            )
            conn.commit()
    finally:
        conn.close()


def get_platform_stats() -> list[dict]:
    """Get coverage stats per platform."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM v_platform_coverage")
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def get_blue_ocean_count() -> int:
    """Count Blue Ocean jobs available today."""
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT SUM(blue_ocean_jobs) FROM v_blue_ocean_today
            """)
            result = cur.fetchone()
            return int(result[0] or 0)
    finally:
        conn.close()
