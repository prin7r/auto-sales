#!/usr/bin/env python3
"""
Instantly.ai Sequence Publisher — Hiring Signal Tracker
Reads pending outreach sequences from PostgreSQL and pushes them to Instantly.ai.
Creates leads and activates 3-touch email sequences.
"""

import json
import logging
import os
import time
from typing import Optional

import psycopg2
import psycopg2.extras
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [INSTANTLY_SENDER] %(levelname)s %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

INSTANTLY_API_KEY = os.getenv("INSTANTLY_API_KEY", "")
INSTANTLY_CAMPAIGN_ID = os.getenv("INSTANTLY_CAMPAIGN_ID", "")
INSTANTLY_BASE = "https://api.instantly.ai/api/v2"

HEADERS = {
    "Authorization": f"Bearer {INSTANTLY_API_KEY}",
    "Content-Type": "application/json",
}


def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "hiring_tracker"),
        user=os.getenv("POSTGRES_USER", "hiring_tracker"),
        password=os.getenv("POSTGRES_PASSWORD", "change_me"),
    )


def add_lead_to_campaign(
    email: str,
    first_name: str,
    last_name: str,
    company_name: str,
    custom_vars: dict,
) -> Optional[str]:
    """
    Add a lead to Instantly.ai campaign.
    Returns lead ID on success, None on failure.
    Docs: https://developer.instantly.ai/
    """
    payload = {
        "campaign": INSTANTLY_CAMPAIGN_ID,
        "leads": [
            {
                "email": email,
                "first_name": first_name,
                "last_name": last_name,
                "company_name": company_name,
                # Custom variables for personalization in Instantly templates
                "custom_variables": custom_vars,
            }
        ],
        "skip_if_in_workspace": True,  # Don't re-add if already in workspace
    }
    try:
        resp = requests.post(
            f"{INSTANTLY_BASE}/leads",
            json=payload,
            headers=HEADERS,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()
        # Instantly returns lead IDs in the response
        leads = data.get("leads", [])
        if leads:
            lead_id = leads[0].get("id")
            log.info(f"Added lead {email} to Instantly, lead_id={lead_id}")
            return lead_id
    except requests.RequestException as e:
        log.warning(f"Instantly add_lead error for {email}: {e}")
        if hasattr(e, 'response') and e.response is not None:
            log.warning(f"  Response: {e.response.text[:500]}")
    return None


def send_pending_sequences() -> dict:
    """
    Pull pending outreach sequences from DB and push to Instantly.ai.
    """
    stats = {"attempted": 0, "sent": 0, "failed": 0, "skipped": 0}

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(
                    """
                    SELECT
                        os.id as seq_id,
                        os.contact_id,
                        os.job_posting_id,
                        os.ai_generated_subject,
                        os.ai_generated_body_t1,
                        os.ai_generated_body_t2,
                        os.ai_generated_body_t3,
                        c.email, c.first_name, c.last_name, c.job_title as contact_title,
                        jp.company_name, jp.job_title as posting_title,
                        jp.keyword_matched, jp.icp_score, jp.job_url
                    FROM outreach_sequences os
                    JOIN contacts c ON c.id = os.contact_id
                    JOIN job_postings jp ON jp.id = os.job_posting_id
                    WHERE os.sequence_status = 'pending'
                      AND os.ai_generated_subject IS NOT NULL
                    ORDER BY jp.icp_score DESC
                    LIMIT 50
                    """
                )
                rows = cur.fetchall()
                log.info(f"Found {len(rows)} sequences to send")

                for row in rows:
                    stats["attempted"] += 1

                    email = row["email"]
                    first_name = row["first_name"] or ""
                    last_name = row["last_name"] or ""
                    company_name = row["company_name"] or ""

                    # Custom variables for Instantly template substitution
                    custom_vars = {
                        "job_title": row["posting_title"] or "",
                        "keyword_matched": row["keyword_matched"] or "",
                        "icp_score": str(row["icp_score"] or 0),
                        "job_url": row["job_url"] or "",
                        # Pre-generated email bodies (can be used in template)
                        "ai_body_t1": row["ai_generated_body_t1"] or "",
                        "ai_body_t2": row["ai_generated_body_t2"] or "",
                        "ai_body_t3": row["ai_generated_body_t3"] or "",
                    }

                    lead_id = add_lead_to_campaign(
                        email=email,
                        first_name=first_name,
                        last_name=last_name,
                        company_name=company_name,
                        custom_vars=custom_vars,
                    )

                    if lead_id:
                        cur.execute(
                            """
                            UPDATE outreach_sequences
                            SET sequence_status = 'active',
                                instantly_lead_id = %s,
                                instantly_campaign_id = %s,
                                touch_count = 1,
                                last_touch_at = NOW(),
                                updated_at = NOW()
                            WHERE id = %s
                            """,
                            (lead_id, INSTANTLY_CAMPAIGN_ID, row["seq_id"]),
                        )
                        stats["sent"] += 1
                    else:
                        stats["failed"] += 1

                    time.sleep(0.3)  # Instantly rate limit

    finally:
        conn.close()

    log.info(f"Send complete: {stats}")
    return stats


def update_sequence_status_from_webhook(payload: dict) -> None:
    """
    Handle Instantly.ai webhook events (call from n8n webhook node).
    Update local DB with open/reply/bounce events.

    Webhook events: lead.replied, lead.opened, lead.unsubscribed, lead.bounced
    """
    event_type = payload.get("event_type", "")
    lead_id = payload.get("lead_id") or payload.get("data", {}).get("lead_id")
    if not lead_id:
        log.warning(f"Webhook missing lead_id: {payload}")
        return

    conn = get_db_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                if event_type == "lead.replied":
                    cur.execute(
                        """
                        UPDATE outreach_sequences
                        SET sequence_status = 'replied',
                            first_reply_at = COALESCE(first_reply_at, NOW()),
                            updated_at = NOW()
                        WHERE instantly_lead_id = %s
                        """,
                        (lead_id,),
                    )
                    log.info(f"Marked lead {lead_id} as replied")

                elif event_type == "lead.opened":
                    cur.execute(
                        """
                        UPDATE outreach_sequences
                        SET first_open_at = COALESCE(first_open_at, NOW()),
                            updated_at = NOW()
                        WHERE instantly_lead_id = %s
                        """,
                        (lead_id,),
                    )
                    log.info(f"Marked lead {lead_id} as opened")

                elif event_type in ("lead.unsubscribed", "lead.bounced"):
                    cur.execute(
                        """
                        UPDATE outreach_sequences
                        SET sequence_status = %s,
                            updated_at = NOW()
                        WHERE instantly_lead_id = %s
                        """,
                        (event_type.split(".")[1], lead_id),
                    )
                    log.info(f"Marked lead {lead_id} as {event_type}")
    finally:
        conn.close()


if __name__ == "__main__":
    stats = send_pending_sequences()
    print(json.dumps(stats, indent=2))
