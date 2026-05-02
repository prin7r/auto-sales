"""
PostgreSQL database layer for the AI Sales Agent.
Uses asyncpg directly for performance.
"""
import structlog
import asyncpg
from typing import Optional
from datetime import datetime

from src.config import get_settings
from src.agent.bant import BANTScores

logger = structlog.get_logger(__name__)
settings = get_settings()


class Database:
    """Manages PostgreSQL connection pool and all DB operations."""

    def __init__(self):
        self._pool: Optional[asyncpg.Pool] = None

    async def connect(self) -> None:
        self._pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=2,
            max_size=10,
        )
        logger.info("[AI_SALES_AGENT_DB] Connected to PostgreSQL")

    async def close(self) -> None:
        if self._pool:
            await self._pool.close()

    async def upsert_conversation(
        self,
        user_id: str,
        channel: str,
        language: str,
        prompt_variant: str,
    ) -> int:
        """
        Insert or return existing conversation ID.
        Returns conversation.id
        """
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO conversations (user_id, channel, language, prompt_variant)
                VALUES ($1, $2, $3, $4)
                ON CONFLICT (user_id, channel)
                DO UPDATE SET updated_at = NOW()
                RETURNING id
                """,
                user_id, channel, language, prompt_variant,
            )
            return row["id"]

    async def update_conversation_status(self, conv_id: int, status: str) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE conversations SET status = $1, updated_at = NOW() WHERE id = $2",
                status, conv_id,
            )

    async def save_message(
        self,
        conv_id: int,
        role: str,
        content: str,
        turn_number: int,
    ) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO messages (conversation_id, role, content, turn_number)
                VALUES ($1, $2, $3, $4)
                """,
                conv_id, role, content, turn_number,
            )

    async def save_bant_scores(self, conv_id: int, scores: BANTScores) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO bant_scores (
                    conversation_id, budget_score, budget_raw, budget_usd,
                    authority_score, authority_raw, is_decision_maker,
                    need_score, need_raw, pain_points,
                    timeline_score, timeline_raw, timeline_months,
                    is_qualified
                ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14)
                ON CONFLICT (conversation_id)
                DO UPDATE SET
                    budget_score=EXCLUDED.budget_score,
                    budget_raw=EXCLUDED.budget_raw,
                    budget_usd=EXCLUDED.budget_usd,
                    authority_score=EXCLUDED.authority_score,
                    authority_raw=EXCLUDED.authority_raw,
                    is_decision_maker=EXCLUDED.is_decision_maker,
                    need_score=EXCLUDED.need_score,
                    need_raw=EXCLUDED.need_raw,
                    pain_points=EXCLUDED.pain_points,
                    timeline_score=EXCLUDED.timeline_score,
                    timeline_raw=EXCLUDED.timeline_raw,
                    timeline_months=EXCLUDED.timeline_months,
                    is_qualified=EXCLUDED.is_qualified,
                    updated_at=NOW()
                """,
                conv_id,
                scores.budget_score, scores.budget_raw, scores.budget_usd,
                scores.authority_score, scores.authority_raw, scores.is_decision_maker,
                scores.need_score, scores.need_raw, scores.pain_points,
                scores.timeline_score, scores.timeline_raw, scores.timeline_months,
                scores.is_qualified,
            )

    async def save_lead_info(
        self,
        conv_id: int,
        *,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        telegram_username: Optional[str] = None,
        company_name: Optional[str] = None,
        company_website: Optional[str] = None,
        role: Optional[str] = None,
    ) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO leads (
                    conversation_id, first_name, last_name, phone, email,
                    telegram_username, company_name, company_website, role
                ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)
                ON CONFLICT (conversation_id)
                DO UPDATE SET
                    first_name=COALESCE(EXCLUDED.first_name, leads.first_name),
                    last_name=COALESCE(EXCLUDED.last_name, leads.last_name),
                    phone=COALESCE(EXCLUDED.phone, leads.phone),
                    email=COALESCE(EXCLUDED.email, leads.email),
                    telegram_username=COALESCE(EXCLUDED.telegram_username, leads.telegram_username),
                    company_name=COALESCE(EXCLUDED.company_name, leads.company_name),
                    company_website=COALESCE(EXCLUDED.company_website, leads.company_website),
                    role=COALESCE(EXCLUDED.role, leads.role),
                    updated_at=NOW()
                """,
                conv_id, first_name, last_name, phone, email,
                telegram_username, company_name, company_website, role,
            )

    async def mark_booking(self, conv_id: int, booking_uid: str, scheduled_at: datetime) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE leads SET calcom_booking_uid=$1, demo_scheduled_at=$2, updated_at=NOW()
                WHERE conversation_id=$3
                """,
                booking_uid, scheduled_at, conv_id,
            )
            await conn.execute(
                "UPDATE conversations SET status='booked', updated_at=NOW() WHERE id=$1",
                conv_id,
            )

    async def ping(self) -> bool:
        try:
            async with self._pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            return True
        except Exception:
            return False
