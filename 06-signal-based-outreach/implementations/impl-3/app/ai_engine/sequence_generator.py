"""AI Sequence Generator — claude-4.5-haiku generates bilingual 5-touch sequences."""
from __future__ import annotations

import json
import os
import random
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import anthropic
from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Signal, Sequence, Touchpoint, PromptVersion
from app.ai_engine.prompts import get_prompt

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Session = sessionmaker(bind=engine)

TOUCH_DELAYS_H = [
    int(os.environ.get("TOUCH_T0_DELAY_H", "0")),
    int(os.environ.get("TOUCH_T1_DELAY_H", "96")),
    int(os.environ.get("TOUCH_T2_DELAY_H", "168")),
    int(os.environ.get("TOUCH_T3_DELAY_H", "240")),
    int(os.environ.get("TOUCH_T4_DELAY_H", "336")),
]

TOUCH_CHANNELS = ["email", "email", "telegram", "email", "linkedin"]

AB_SPLIT = float(os.environ.get("AB_SPLIT_RATIO", "0.5"))


class SequenceGenerator:
    """Generates AI-personalized 5-touch outreach sequences from a signal event."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model = os.environ.get("AI_MODEL", "claude-haiku-4-5-20251001")

    def generate_for_signal(self, signal_id: str):
        """Full pipeline: signal → enrich → AI generate → save → deploy."""
        with Session() as db:
            signal = db.query(Signal).filter(Signal.id == signal_id).first()
            if not signal:
                logger.error(f"[AI_ENGINE] Signal {signal_id} not found")
                return

            if not signal.contact_email:
                logger.warning(f"[AI_ENGINE] Signal {signal_id} has no contact email — attempting enrichment")
                from app.enrichment.apollo import enrich_signal
                enrich_signal(signal_id)
                db.refresh(signal)

            if not signal.contact_email:
                logger.error(f"[AI_ENGINE] Cannot generate sequence without contact email for signal {signal_id}")
                return

            # Detect language if "auto"
            language = self._detect_language(signal)

            # A/B variant assignment
            variant = "A" if random.random() >= AB_SPLIT else "B"

            # Get active prompt version
            prompt_version = self._get_active_prompt_version(db, signal.signal_type, language, variant)

            # Generate sequence content
            logger.info(f"[AI_ENGINE] Generating {language} sequence for {signal.company_name} ({signal.signal_type})")
            touches = self._generate_touches(signal, language, prompt_version)

            if not touches:
                logger.error(f"[AI_ENGINE] Failed to generate touches for signal {signal_id}")
                return

            # Save sequence to DB
            now = datetime.now(timezone.utc)
            sequence = Sequence(
                signal_id=signal.id,
                contact_email=signal.contact_email,
                contact_name=signal.contact_name,
                company_name=signal.company_name,
                language=language,
                signal_type=signal.signal_type,
                relationship_tier=signal.relationship_tier,
                prompt_variant=variant,
                prompt_version=prompt_version,
                status="active",
                started_at=now,
            )
            db.add(sequence)
            db.flush()

            # Update signal with sequence link
            signal.sequence_id = sequence.id

            for i, touch in enumerate(touches):
                delay_h = sum(TOUCH_DELAYS_H[:i + 1])
                tp = Touchpoint(
                    sequence_id=sequence.id,
                    touch_index=i,
                    channel=TOUCH_CHANNELS[i],
                    subject=touch.get("subject"),
                    body=touch.get("body", ""),
                    scheduled_at=now + timedelta(hours=delay_h),
                    status="pending",
                )
                db.add(tp)

            db.commit()
            logger.info(f"[AI_ENGINE] Sequence {sequence.id} generated with {len(touches)} touches")

            # Deploy T0 immediately to Instantly.ai (email)
            from app.outreach.instantly import deploy_sequence
            deploy_sequence(str(sequence.id))

    def _generate_touches(self, signal: Signal, language: str, prompt_version: int) -> List[Dict]:
        """Call claude-4.5-haiku to generate full 5-touch sequence."""
        system_prompt = get_prompt(signal.signal_type, language)

        user_message = f"""Generate a complete 5-touch outreach sequence for this lead.

SIGNAL DATA:
- Signal type: {signal.signal_type}
- Company: {signal.company_name}
- Industry: {signal.industry or 'Unknown'}
- Company size: {signal.company_size or 'Unknown'}
- Contact name: {signal.contact_name or 'Unknown'}
- Contact title: {signal.contact_title or 'Unknown'}
- Signal detail: {signal.signal_detail or 'N/A'}
- Relationship tier: {signal.relationship_tier}
- Language: {language}

Return a JSON array with exactly 5 objects:
[
  {{
    "touch_index": 0,
    "channel": "email",
    "subject": "email subject line",
    "body": "full email body (plain text, no HTML)"
  }},
  ...
]

CRITICAL: Write ALL text (subject AND body) in {language.upper()}. Return only valid JSON.
"""

        resp = self.client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        raw = resp.content[0].text.strip()
        # Strip markdown code blocks if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]

        touches = json.loads(raw)
        if not isinstance(touches, list):
            touches = touches.get("touches", touches.get("sequence", []))

        return touches[:5]

    def _detect_language(self, signal: Signal) -> str:
        """Auto-detect language from signal fields."""
        if signal.language and signal.language != "auto":
            return signal.language

        # Phone prefix check
        if signal.contact_phone:
            phone = signal.contact_phone.strip().lstrip("+")
            if phone.startswith("7") and len(phone) == 11:
                return "ru"

        # Domain check
        if signal.company_domain and signal.company_domain.endswith(".ru"):
            return "ru"

        # Country check
        if signal.country and signal.country.upper() in ("RU", "BY", "KZ", "UA"):
            return "ru"

        return "en"

    def _get_active_prompt_version(
        self, db, signal_type: str, language: str, variant: str
    ) -> int:
        """Get the active prompt version number (for tracking)."""
        prompt = (
            db.query(PromptVersion)
            .filter(
                PromptVersion.is_active == True,
                PromptVersion.variant == variant,
            )
            .order_by(PromptVersion.version.desc())
            .first()
        )
        return prompt.version if prompt else 1
