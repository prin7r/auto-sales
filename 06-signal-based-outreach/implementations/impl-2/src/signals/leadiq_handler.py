"""
LeadIQ webhook event handler.
Parses incoming job change events and kicks off the processing pipeline.
"""
import structlog
import asyncpg
from typing import Optional

from src.config import get_settings
from src.signals.models import JobChangeSignal
from src.enrichment.apollo import ApolloClient
from src.messaging.generator import MessageGenerator
from src.messaging.gmail import GmailSender
from src.messaging.telegram import TelegramSender
from src.crm.hubspot import HubSpotClient
from src.crm.kommo import KommoChampionClient

logger = structlog.get_logger(__name__)
settings = get_settings()


class LeadIQHandler:
    """
    Processes job change webhooks from LeadIQ.
    Pipeline: parse → DB lookup → ICP check → AI message → send → CRM.
    """

    def __init__(
        self,
        db_pool: asyncpg.Pool,
        apollo: ApolloClient,
        msg_gen: MessageGenerator,
        gmail: GmailSender,
        telegram: TelegramSender,
        hubspot: HubSpotClient,
        kommo: KommoChampionClient,
    ):
        self._pool = db_pool
        self._apollo = apollo
        self._msg_gen = msg_gen
        self._gmail = gmail
        self._telegram = telegram
        self._hubspot = hubspot
        self._kommo = kommo

    async def handle_webhook(self, payload: dict) -> dict:
        """
        Entry point for LeadIQ webhook.
        Returns processing result dict.
        """
        signal = self._parse_leadiq_payload(payload)
        if not signal:
            logger.warning("[CHAMPION_TRACKER] Could not parse LeadIQ payload", payload_keys=list(payload.keys()))
            return {"status": "parse_error"}

        logger.info(
            "[CHAMPION_TRACKER] Job change signal received",
            contact=signal.contact_full_name,
            new_company=signal.new_company_name,
            new_role=signal.new_role,
            event_id=signal.leadiq_event_id,
        )

        # Check for duplicate (idempotent)
        if await self._is_duplicate(signal.leadiq_event_id):
            logger.info("[CHAMPION_TRACKER] Duplicate signal, skipping", event_id=signal.leadiq_event_id)
            return {"status": "duplicate"}

        # Look up contact in DB to get tier and language
        contact_row = await self._lookup_contact(signal)
        if not contact_row:
            logger.info("[CHAMPION_TRACKER] Contact not in monitoring list, skipping", contact=signal.contact_full_name)
            return {"status": "not_monitored"}

        signal.relationship_tier = contact_row["relationship_tier"]
        signal.language = contact_row["language"]
        signal.db_contact_id = contact_row["id"]
        signal.contact_telegram_username = contact_row.get("telegram_username")

        # Apollo ICP enrichment
        enriched = await self._apollo.enrich_company(
            domain=signal.new_company_domain or "",
            company_name=signal.new_company_name,
        )
        if enriched:
            signal.new_company_size = enriched.employee_count
            signal.new_company_industry = enriched.industry
            signal.icp_score = enriched.icp_score
            signal.icp_fit = enriched.icp_fit

        # Save signal to DB
        signal_id = await self._save_signal(signal)

        # ICP gate
        if not signal.icp_fit:
            logger.info(
                "[CHAMPION_TRACKER] New company not ICP fit, skipping outreach",
                contact=signal.contact_full_name,
                company=signal.new_company_name,
                icp_score=signal.icp_score,
            )
            await self._update_signal_status(signal_id, "skipped", f"ICP score {signal.icp_score} < threshold")
            return {"status": "skipped_icp"}

        # Generate AI outreach messages
        messages = await self._msg_gen.generate(signal)

        # Send outreach
        sent_channels = []
        email_sent = False
        tg_sent = False

        if contact_row.get("email") and messages.get("email"):
            email_sent = await self._gmail.send(
                to=contact_row["email"],
                subject=messages["email"]["subject"],
                body=messages["email"]["body"],
            )
            if email_sent:
                sent_channels.append("email")
                await self._save_outreach(signal_id, contact_row["id"], "email",
                                          messages["email"]["subject"], messages["email"]["body"])

        if contact_row.get("telegram_username") and messages.get("telegram"):
            tg_sent = await self._telegram.send_dm(
                username=contact_row["telegram_username"],
                text=messages["telegram"]["body"],
            )
            if tg_sent:
                sent_channels.append("telegram")
                await self._save_outreach(signal_id, contact_row["id"], "telegram",
                                          None, messages["telegram"]["body"])

        # Create CRM deal
        deal_id = None
        if self._hubspot.is_configured():
            deal_id = await self._hubspot.create_champion_deal(signal, contact_row)
        elif self._kommo.is_configured():
            deal_id = await self._kommo.create_champion_deal(signal, contact_row)

        # Update signal status
        await self._update_signal_status(signal_id, "outreach_sent" if sent_channels else "error")

        # Notify rep channel
        await self._notify_team(signal, contact_row, sent_channels, deal_id)

        logger.info(
            "[CHAMPION_TRACKER] Signal processed successfully",
            contact=signal.contact_full_name,
            tier=signal.relationship_tier,
            channels=sent_channels,
            deal_id=deal_id,
        )
        return {"status": "processed", "channels": sent_channels, "deal_id": deal_id}

    def _parse_leadiq_payload(self, payload: dict) -> Optional[JobChangeSignal]:
        """Parse LeadIQ webhook payload into JobChangeSignal."""
        try:
            # LeadIQ job change event structure
            person = payload.get("person", payload)
            new_job = payload.get("new_job", {})
            previous_job = payload.get("previous_job", {})

            return JobChangeSignal(
                contact_full_name=person.get("full_name", person.get("name", "")),
                contact_email=person.get("email"),
                contact_linkedin_url=person.get("linkedin_url", payload.get("linkedin_url")),
                contact_telegram_username=None,
                previous_company=previous_job.get("company_name", person.get("previous_company")),
                previous_role=previous_job.get("title", person.get("previous_title")),
                new_company_name=new_job.get("company_name", payload.get("new_company_name", "")),
                new_company_domain=new_job.get("company_domain", payload.get("new_company_domain")),
                new_company_linkedin=new_job.get("company_linkedin_url"),
                new_role=new_job.get("title", payload.get("new_title", "")),
                leadiq_event_id=payload.get("event_id", payload.get("id", "")),
            )
        except Exception as exc:
            logger.error("[CHAMPION_TRACKER] Payload parse error", error=str(exc))
            return None

    async def _is_duplicate(self, event_id: str) -> bool:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id FROM job_change_signals WHERE leadiq_event_id = $1",
                event_id,
            )
            return row is not None

    async def _lookup_contact(self, signal: JobChangeSignal) -> Optional[dict]:
        """Find contact in monitored_contacts by email or LinkedIn URL."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT * FROM monitored_contacts
                WHERE is_active = TRUE
                AND (
                    ($1::varchar IS NOT NULL AND email = $1)
                    OR ($2::varchar IS NOT NULL AND linkedin_url = $2)
                )
                ORDER BY
                    CASE relationship_tier
                        WHEN 'past_customer' THEN 1
                        WHEN 'lost_deal' THEN 2
                        WHEN 'engaged_prospect' THEN 3
                        WHEN 'demo_attended' THEN 3
                        ELSE 4
                    END
                LIMIT 1
                """,
                signal.contact_email,
                signal.contact_linkedin_url,
            )
            return dict(row) if row else None

    async def _save_signal(self, signal: JobChangeSignal) -> int:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO job_change_signals (
                    contact_id, leadiq_event_id,
                    new_company_name, new_company_domain, new_company_linkedin,
                    new_role, new_company_size, icp_score, icp_fit, icp_industry,
                    status
                ) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,'new')
                RETURNING id
                """,
                signal.db_contact_id,
                signal.leadiq_event_id,
                signal.new_company_name,
                signal.new_company_domain,
                signal.new_company_linkedin,
                signal.new_role,
                signal.new_company_size,
                signal.icp_score,
                signal.icp_fit,
                signal.new_company_industry,
            )
            return row["id"]

    async def _update_signal_status(self, signal_id: int, status: str, reason: str = "") -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE job_change_signals SET status=$1, skip_reason=$2, processed_at=NOW() WHERE id=$3",
                status, reason or None, signal_id,
            )

    async def _save_outreach(
        self,
        signal_id: int,
        contact_id: int,
        channel: str,
        subject: Optional[str],
        body: str,
    ) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO outreach_messages (signal_id, contact_id, channel, subject, body, status, sent_at)
                VALUES ($1, $2, $3, $4, $5, 'sent', NOW())
                """,
                signal_id, contact_id, channel, subject, body,
            )

    async def _notify_team(
        self,
        signal: JobChangeSignal,
        contact: dict,
        sent_channels: list[str],
        deal_id: Optional[str],
    ) -> None:
        """Send alert to rep notification channel."""
        tier_emoji = {"past_customer": "🔴", "lost_deal": "🟠", "engaged_prospect": "🟡", "demo_attended": "🟡"}.get(
            signal.relationship_tier, "⚪"
        )
        text = (
            f"{tier_emoji} <b>[CHAMPION SIGNAL]</b>\n\n"
            f"👤 <b>{signal.contact_full_name}</b>\n"
            f"🏢 {signal.previous_company or '?'} → <b>{signal.new_company_name}</b>\n"
            f"💼 New role: {signal.new_role}\n"
            f"📊 ICP score: {signal.icp_score}/10\n"
            f"📱 Tier: {signal.relationship_tier}\n"
            f"📤 Outreach sent via: {', '.join(sent_channels) or 'none'}\n"
        )
        if deal_id:
            text += f"🔗 CRM deal: {deal_id}\n"
        await self._telegram.send_channel(text)
