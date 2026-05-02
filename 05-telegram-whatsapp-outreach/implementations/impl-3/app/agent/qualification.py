"""AI Qualification Agent — claude-4.5-haiku BANT qualifier for WhatsApp leads."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Optional

import anthropic
from loguru import logger
from sqlalchemy.orm import Session

from app.models import Lead, QualificationScore


SYSTEM_PROMPT = """You are an AI sales assistant for a B2B marketing analytics company.
Your role is to qualify inbound WhatsApp leads using the BANT framework.

COMPANY CONTEXT:
- We sell marketing analytics software + strategic consulting
- Target customers: companies with $5,000+/month ad spend
- ICP: Head of Marketing / CMO at companies with 50–500 employees
- Key pain: fragmented ad attribution, no ROMI visibility

YOUR TASK:
Conduct a natural, professional conversation to qualify leads by gathering:
1. Budget: Monthly ad spend / marketing budget
2. Authority: Are they the decision-maker for marketing tools?
3. Need: What specific analytics/attribution problems do they face?
4. Timeline: When are they looking to implement a solution?

RULES:
- Respond in the SAME LANGUAGE as the user (detect from message)
- Keep responses SHORT (2–3 sentences max)
- Ask ONE question at a time
- Be warm and professional, never robotic
- If budget is clearly too low (<$1,000/month) or they have no decision authority, politely redirect
- When all 4 BANT elements collected, output: [QUALIFIED: B=X A=X N=X T=X]
- Never invent information. Never discuss pricing specifics.
- If directly asked "Are you human?", say "I'm an AI assistant helping coordinate your conversation with our team"

QUALIFICATION THRESHOLDS:
- QUALIFIED: Budget ≥ $5K/mo AND Authority ≥ "recommender" AND Need is active/urgent
- REDIRECT: Budget < $1K/mo OR explicitly not decision maker
"""


class QualificationAgent:
    """Handles BANT qualification conversations via claude-4.5-haiku."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.model = os.environ.get("AI_QUALIFICATION_MODEL", "claude-haiku-4-5-20251001")

    def respond(self, lead: Lead, user_message: str, db: Session) -> Optional[str]:
        """
        Generate an AI response to an inbound WhatsApp message.
        Returns None if the conversation should be handed off to a human.
        """
        # Load conversation history
        history = self._build_history(lead, db)

        # Check if this is the start or continuation
        messages = list(history)
        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.messages.create(
                model=self.model,
                system=SYSTEM_PROMPT,
                messages=messages,
                max_tokens=300,
            )
            reply_text = response.content[0].text

            # Check for qualification signal
            if "[QUALIFIED:" in reply_text:
                self._handle_qualification(lead, reply_text, len(messages), db)
                # Remove the internal tag from the message sent to user
                clean_reply = reply_text.split("[QUALIFIED:")[0].strip()
                return clean_reply or "Thank you! Let me connect you with our team right away."

            # Check for redirect signal
            if "[REDIRECT]" in reply_text:
                return reply_text.replace("[REDIRECT]", "").strip()

            return reply_text

        except Exception as e:
            logger.error(f"[AI_AGENT] Qualification error for lead {lead.id}: {e}")
            return None

    def _build_history(self, lead: Lead, db: Session) -> list:
        """Build conversation history from DB for context."""
        messages = []
        convs = sorted(lead.conversations, key=lambda c: c.sent_at)

        for conv in convs[-20:]:  # Last 20 messages to avoid context overflow
            text = conv.content.get("text", "")
            if not text:
                continue
            role = "user" if conv.direction == "inbound" else "assistant"
            messages.append({"role": role, "content": text})

        return messages

    def _handle_qualification(self, lead: Lead, reply_text: str, turn_count: int, db: Session):
        """Process a BANT qualification signal."""
        # Parse: [QUALIFIED: B=2 A=3 N=2 T=1]
        import re
        match = re.search(r"\[QUALIFIED: B=(\d) A=(\d) N=(\d) T=(\d)\]", reply_text)
        if not match:
            return

        b, a, n, t = [int(x) for x in match.groups()]
        total = b + a + n + t

        score = QualificationScore(
            lead_id=lead.id,
            budget_score=b,
            authority_score=a,
            need_score=n,
            timeline_score=t,
            total_bant=total,
            ai_assessment=f"AI-qualified via conversation. BANT: B={b} A={a} N={n} T={t}",
            conversation_turns=turn_count,
        )
        db.add(score)

        lead.status = "qualified"
        lead.qualified_at = datetime.now(timezone.utc)
        lead.icp_score = min(100, int(total / 12 * 100))

        db.commit()
        logger.info(f"[AI_AGENT] Lead {lead.id} qualified via BANT: total={total}/12")

        # Push to CRM
        from app.integrations.hubspot import create_hubspot_contact_and_deal
        create_hubspot_contact_and_deal(lead)
