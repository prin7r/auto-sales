"""WhatsApp Flows response handler — processes qualification form submissions."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any, Dict

from loguru import logger
from sqlalchemy.orm import Session

from app.models import FlowResponse, Lead
from app.integrations.hubspot import create_hubspot_contact_and_deal


def handle_flow_response(event: Dict[str, Any], db: Session):
    """Process a completed WhatsApp Flow response."""
    try:
        # Extract nfm_reply (native flow message reply) from status update
        msg_id = event.get("id")
        phone = event.get("recipient_id", "")
        flow_data = (
            event.get("message", {})
            .get("interactive", {})
            .get("nfm_reply", {})
            .get("response_json", {})
        )

        if not flow_data:
            logger.warning(f"[FLOW] No flow data in event for message {msg_id}")
            return

        logger.info(f"[FLOW] Received flow response from {phone}: {list(flow_data.keys())}")

        # Find lead
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if not lead:
            logger.warning(f"[FLOW] Lead not found for phone {phone}")
            return

        # Parse flow response fields
        company_name = flow_data.get("company_name", "")
        company_size = flow_data.get("company_size", "")
        industry = flow_data.get("industry", "")
        current_tools = flow_data.get("current_tools", [])
        if isinstance(current_tools, str):
            current_tools = [current_tools]
        ad_budget_range = flow_data.get("ad_budget_range", "")
        goal = flow_data.get("goal", "")
        email = flow_data.get("email", "")
        preferred_call_time = flow_data.get("preferred_call_time", "")

        # Update lead with enriched data
        if company_name:
            lead.company = company_name
        if company_size:
            lead.company_size = company_size
        if industry:
            lead.industry = industry
        if email:
            lead.email = email
        lead.status = "flow_completed"

        # Store flow response
        resp = FlowResponse(
            lead_id=lead.id,
            flow_name="qualification_v1",
            company_name=company_name,
            company_size=company_size,
            industry=industry,
            current_tools=current_tools,
            ad_budget_range=ad_budget_range,
            goal=goal,
            email=email,
            preferred_call_time=preferred_call_time,
            raw_response=flow_data,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(resp)

        # Auto-qualify if strong ICP signals
        icp_score = _calculate_icp_score(company_size, ad_budget_range, industry)
        lead.icp_score = icp_score

        high_threshold = int(os.environ.get("ICP_SCORE_HIGH_THRESHOLD", "60"))
        if icp_score >= high_threshold:
            lead.status = "qualified"
            lead.qualified_at = datetime.now(timezone.utc)
            logger.info(f"[FLOW] Lead {lead.id} auto-qualified (score={icp_score})")

            # Push to HubSpot
            create_hubspot_contact_and_deal(lead)

            # Notify sales team
            _notify_sales_team(lead, icp_score, goal)

        db.commit()
        logger.info(f"[FLOW] Flow response processed for lead {lead.id} (score={icp_score})")

    except Exception as e:
        logger.error(f"[FLOW] Error handling flow response: {e}")
        db.rollback()


def _calculate_icp_score(company_size: str, ad_budget_range: str, industry: str) -> int:
    """Calculate ICP fit score from flow response fields (0–100)."""
    score = 0

    # Company size scoring (B2B analytics needs 50–500 employees)
    size_scores = {
        "1–10": 10,
        "11–50": 30,
        "51–200": 80,
        "201–500": 90,
        "501–1000": 70,
        "1000+": 50,
    }
    for size_key, s in size_scores.items():
        if size_key.lower() in (company_size or "").lower():
            score += s
            break
    else:
        score += 20  # Unknown size = neutral

    # Budget scoring
    budget_scores = {
        "< $1,000": 5,
        "$1,000–5,000": 20,
        "$5,000–20,000": 60,
        "$20,000–100,000": 85,
        "$100,000+": 90,
    }
    for budget_key, s in budget_scores.items():
        if budget_key.lower() in (ad_budget_range or "").lower():
            score += s
            break
    else:
        score += 10

    # Industry bonus
    high_fit_industries = ["ecommerce", "saas", "fintech", "retail", "marketing", "agency"]
    if any(ind in (industry or "").lower() for ind in high_fit_industries):
        score += 20

    # Normalize to 0–100
    return min(100, max(0, score // 2))


def _notify_sales_team(lead: Lead, icp_score: int, goal: str):
    """Send qualified lead notification to Slack or Telegram."""
    import httpx

    # Telegram notification
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    sales_channel = os.environ.get("TELEGRAM_REPORT_CHANNEL_ID")
    if bot_token and sales_channel:
        text = (
            f"🔥 *Qualified WhatsApp Lead*\n\n"
            f"Name: {lead.name or 'Unknown'}\n"
            f"Phone: {lead.phone}\n"
            f"Company: {lead.company or 'Unknown'}\n"
            f"Industry: {lead.industry or 'Unknown'}\n"
            f"ICP Score: {icp_score}/100\n"
            f"Goal: {goal}\n\n"
            f"HubSpot: {lead.hubspot_deal_id or 'Creating...'}"
        )
        try:
            httpx.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": sales_channel, "text": text, "parse_mode": "Markdown"},
                timeout=10,
            )
        except Exception as e:
            logger.warning(f"[FLOW] Telegram notification failed: {e}")

    # Slack notification
    slack_webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if slack_webhook:
        try:
            httpx.post(
                slack_webhook,
                json={
                    "text": f"🔥 Qualified WhatsApp Lead: {lead.name} ({lead.company}) | Score: {icp_score}/100"
                },
                timeout=10,
            )
        except Exception as e:
            logger.warning(f"[FLOW] Slack notification failed: {e}")
