"""
amoCRM → Yandex.Metrica Goal Sync
When amoCRM deal moves to "Closed Won" stage, fire offline conversion goal in Yandex.Metrica.
This feeds Yandex.Direct Smart Bidding (auto-strategy) with quality CRM signals.
"""

import os
import json
import logging
from datetime import datetime, timezone
from typing import List, Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [AMOCRM_SYNC] %(message)s")
logger = logging.getLogger(__name__)

AMOCRM_DOMAIN = os.environ["AMOCRM_DOMAIN"]
AMOCRM_ACCESS_TOKEN = os.environ["AMOCRM_ACCESS_TOKEN"]
AMOCRM_CLOSED_STAGE_IDS = [
    s.strip() for s in os.getenv("AMOCRM_CLOSED_STAGE_IDS", "").split(",") if s.strip()
]
YANDEX_METRICA_TOKEN = os.environ.get("YANDEX_METRICA_TOKEN", "")
YANDEX_METRICA_COUNTER_ID = os.getenv("YANDEX_METRICA_COUNTER_ID", "")
YANDEX_METRICA_GOAL_ID = os.getenv("YANDEX_METRICA_GOAL_ID", "")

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


def get_amocrm_headers() -> dict:
    return {
        "Authorization": f"Bearer {AMOCRM_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }


def get_deal_details(deal_id: str) -> dict:
    """Fetch amoCRM deal details including yclid from custom fields."""
    url = f"https://{AMOCRM_DOMAIN}/api/v4/leads/{deal_id}"
    params = {"with": "contacts,source"}

    with httpx.Client(timeout=20) as client:
        resp = client.get(url, headers=get_amocrm_headers(), params=params)

    if resp.status_code != 200:
        logger.error(f"amoCRM deal fetch failed: {resp.status_code}")
        return {}

    deal = resp.json()

    # Extract yclid from custom fields
    yclid = None
    for field in deal.get("custom_fields_values", []) or []:
        field_name = (field.get("field_name") or "").lower()
        if "yclid" in field_name or "yandex" in field_name:
            values = field.get("values", [])
            if values:
                yclid = str(values[0].get("value", ""))
                break

    # Try pipeline/tags for yclid
    if not yclid:
        for tag in deal.get("_embedded", {}).get("tags", []):
            if tag.get("name", "").startswith("yclid:"):
                yclid = tag["name"].replace("yclid:", "")
                break

    return {
        "deal_id": str(deal.get("id")),
        "deal_name": deal.get("name", ""),
        "stage_id": str(deal.get("status_id", "")),
        "pipeline_id": str(deal.get("pipeline_id", "")),
        "price": float(deal.get("price") or 0),
        "yclid": yclid,
        "closed_at": deal.get("closed_at"),
    }


def process_webhook(webhook_payload: dict) -> dict:
    """
    Process amoCRM webhook when deal stage changes.
    amoCRM sends webhooks on deal update events.
    """
    logger.info("Processing amoCRM webhook")

    results = {"processed": 0, "metrica_goals_sent": 0, "skipped": 0, "errors": 0}

    # amoCRM webhook format varies by event type
    leads = (
        webhook_payload.get("leads", {}).get("status", [])
        or webhook_payload.get("leads", {}).get("update", [])
        or [webhook_payload]
    )

    for lead_event in leads:
        deal_id = str(lead_event.get("id", ""))
        new_stage = str(lead_event.get("status_id", ""))

        if not deal_id:
            continue

        results["processed"] += 1

        # Only process if moving to closed-won stage
        if AMOCRM_CLOSED_STAGE_IDS and new_stage not in AMOCRM_CLOSED_STAGE_IDS:
            logger.debug(f"Deal {deal_id} stage {new_stage} not in closed stages {AMOCRM_CLOSED_STAGE_IDS}")
            results["skipped"] += 1
            continue

        # Get full deal details
        deal = get_deal_details(deal_id)
        if not deal:
            results["errors"] += 1
            continue

        yclid = deal.get("yclid")
        if not yclid:
            logger.info(f"Deal {deal_id} has no yclid, skipping Metrica goal")
            results["skipped"] += 1
            _save_conversion_record(deal, yclid=None, upload_status="skipped")
            continue

        # Send Metrica offline conversion
        from scripts.yandex_direct_client import send_metrica_offline_goal

        success = send_metrica_offline_goal(
            counter_id=YANDEX_METRICA_COUNTER_ID,
            goal_id=YANDEX_METRICA_GOAL_ID,
            yclid=yclid,
            deal_id=deal_id,
            conversion_value=deal.get("price", 0),
        )

        _save_conversion_record(
            deal, yclid, "uploaded" if success else "failed"
        )

        if success:
            results["metrica_goals_sent"] += 1
            logger.info(f"Metrica goal sent for deal {deal_id}: {deal.get('price', 0)} RUB")
        else:
            results["errors"] += 1

    return results


def _save_conversion_record(deal: dict, yclid: Optional[str], upload_status: str):
    """Log conversion attempt to PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO crm_conversions
                   (platform, crm_source, crm_deal_id, crm_stage, conversion_action,
                    yclid, conversion_value, currency, conversion_time, upload_status)
                   VALUES ('yandex_direct', 'amocrm', %s, %s, 'metrica_goal',
                    %s, %s, 'RUB', NOW(), %s)
                   ON CONFLICT (platform, crm_deal_id) DO UPDATE
                   SET upload_status = EXCLUDED.upload_status,
                       uploaded_at = CASE WHEN EXCLUDED.upload_status = 'uploaded' THEN NOW() ELSE NULL END""",
                (
                    deal.get("deal_id", ""),
                    deal.get("stage_id", ""),
                    yclid,
                    deal.get("price", 0),
                    upload_status,
                ),
            )


def setup_metrica_goal() -> dict:
    """
    Create an offline conversion goal in Yandex.Metrica.
    Run once during setup to get YANDEX_METRICA_GOAL_ID.
    """
    if not YANDEX_METRICA_TOKEN or not YANDEX_METRICA_COUNTER_ID:
        return {"error": "YANDEX_METRICA_TOKEN or YANDEX_METRICA_COUNTER_ID not configured"}

    headers = {
        "Authorization": f"OAuth {YANDEX_METRICA_TOKEN}",
        "Content-Type": "application/json",
    }
    goal_data = {
        "goal": {
            "name": "CRM Closed Won (amoCRM)",
            "type": "action",
            "conditions": [{"type": "exact", "url": "goal_type:crm_closed_won"}],
        }
    }

    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"https://api-metrika.yandex.net/management/v1/counter/{YANDEX_METRICA_COUNTER_ID}/goals",
            headers=headers,
            json=goal_data,
        )

    if resp.status_code in (200, 201):
        goal = resp.json().get("goal", {})
        logger.info(f"Metrica goal created: ID={goal.get('id')}")
        return {"goal_id": goal.get("id"), "goal_name": goal.get("name")}
    else:
        logger.error(f"Metrica goal creation failed: {resp.status_code} {resp.text[:200]}")
        return {"error": resp.text[:200]}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="amoCRM → Yandex.Metrica sync")
    parser.add_argument("--deal-id", help="Test with a specific deal ID")
    parser.add_argument("--setup-goal", action="store_true", help="Create Metrica conversion goal")
    parser.add_argument("--webhook-file", help="Test with a webhook JSON file")
    args = parser.parse_args()

    if args.setup_goal:
        result = setup_metrica_goal()
        print(json.dumps(result, indent=2))
        print("\nAdd the goal_id to your .env as YANDEX_METRICA_GOAL_ID")

    elif args.deal_id:
        deal = get_deal_details(args.deal_id)
        print(json.dumps(deal, indent=2))

    elif args.webhook_file:
        with open(args.webhook_file) as f:
            payload = json.load(f)
        result = process_webhook(payload)
        print(json.dumps(result, indent=2))
