"""
HubSpot → Google Ads Offline Conversion Sync
When a HubSpot deal moves to "Closed Won", extract gclid from contact properties
and upload as offline conversion to Google Ads.
Can be triggered by webhook (n8n/Flask) or run as daily batch.
"""

import os
import json
import logging
from datetime import datetime, timezone
from typing import Optional
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [HUBSPOT_SYNC] %(message)s")
logger = logging.getLogger(__name__)

HUBSPOT_API_KEY = os.environ["HUBSPOT_API_KEY"]
HUBSPOT_PORTAL_ID = os.getenv("HUBSPOT_PORTAL_ID", "")
HUBSPOT_GCLID_PROPERTY = os.getenv("HUBSPOT_GCLID_PROPERTY", "google_click_id")
GOOGLE_ADS_CONVERSION_ACTION_ID = os.getenv("GOOGLE_ADS_CONVERSION_ACTION_ID", "")
GOOGLE_ADS_CUSTOMER_IDS = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

HUBSPOT_API_BASE = "https://api.hubapi.com"


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _hubspot_headers() -> dict:
    return {
        "Authorization": f"Bearer {HUBSPOT_API_KEY}",
        "Content-Type": "application/json",
    }


def get_deal(deal_id: str) -> dict:
    """Fetch deal data from HubSpot CRM API."""
    with httpx.Client(timeout=20) as client:
        resp = client.get(
            f"{HUBSPOT_API_BASE}/crm/v3/objects/deals/{deal_id}",
            headers=_hubspot_headers(),
            params={
                "properties": "dealname,amount,closedate,pipeline,dealstage,hubspot_owner_id",
            },
        )
    resp.raise_for_status()
    return resp.json()


def get_deal_contact(deal_id: str) -> Optional[dict]:
    """Get associated contact for a deal."""
    with httpx.Client(timeout=20) as client:
        resp = client.get(
            f"{HUBSPOT_API_BASE}/crm/v3/objects/deals/{deal_id}/associations/contacts",
            headers=_hubspot_headers(),
        )

    if resp.status_code != 200:
        return None

    associations = resp.json().get("results", [])
    if not associations:
        return None

    contact_id = associations[0]["id"]

    with httpx.Client(timeout=20) as client:
        contact_resp = client.get(
            f"{HUBSPOT_API_BASE}/crm/v3/objects/contacts/{contact_id}",
            headers=_hubspot_headers(),
            params={"properties": f"{HUBSPOT_GCLID_PROPERTY},email,utm_source,utm_campaign"},
        )

    if contact_resp.status_code != 200:
        return None

    return contact_resp.json()


def get_closed_won_deals(days_back: int = 1) -> list:
    """Fetch deals that moved to Closed Won in the last N days."""
    logger.info(f"HubSpot: fetching Closed Won deals (last {days_back} day(s))")

    # Get pipeline stages to find Closed Won IDs
    # In practice: configure HUBSPOT_CLOSED_WON_STAGE_ID in env
    closed_won_stage = os.getenv("HUBSPOT_CLOSED_WON_STAGE_ID", "closedwon")

    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"{HUBSPOT_API_BASE}/crm/v3/objects/deals/search",
            headers=_hubspot_headers(),
            json={
                "filterGroups": [{
                    "filters": [
                        {"propertyName": "dealstage", "operator": "EQ", "value": closed_won_stage},
                        {"propertyName": "closedate", "operator": "GTE",
                         "value": str(int((datetime.now(timezone.utc).timestamp() - days_back * 86400) * 1000))},
                    ]
                }],
                "properties": ["dealname", "amount", "closedate", "dealstage"],
                "limit": 100,
            },
        )

    if resp.status_code != 200:
        logger.error(f"HubSpot deal search failed: {resp.status_code}")
        return []

    deals = resp.json().get("results", [])
    logger.info(f"HubSpot: found {len(deals)} Closed Won deals")
    return deals


def process_deal_conversion(deal_id: str, deal_amount: float, closed_at: str) -> dict:
    """
    Full flow for one deal:
    1. Get contact with gclid
    2. Upload offline conversion to Google Ads
    3. Log to PostgreSQL
    """
    logger.info(f"HubSpot: processing deal {deal_id}, amount={deal_amount}")

    contact = get_deal_contact(deal_id)
    if not contact:
        logger.warning(f"No contact found for deal {deal_id}")
        return {"deal_id": deal_id, "status": "no_contact"}

    contact_props = contact.get("properties", {})
    gclid = contact_props.get(HUBSPOT_GCLID_PROPERTY, "")

    if not gclid:
        logger.warning(f"No gclid for deal {deal_id} contact {contact.get('id')}")
        return {"deal_id": deal_id, "status": "no_gclid"}

    # Format conversion datetime
    try:
        close_dt = datetime.fromisoformat(closed_at.replace("Z", "+00:00"))
        conversion_dt = close_dt.strftime("%Y-%m-%d %H:%M:%S+00:00")
    except (ValueError, AttributeError):
        conversion_dt = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00:00")

    # Upload to Google Ads
    upload_success = False
    if GOOGLE_ADS_CONVERSION_ACTION_ID and GOOGLE_ADS_CUSTOMER_IDS:
        from scripts.google_ads_client import upload_offline_conversion
        for customer_id in GOOGLE_ADS_CUSTOMER_IDS:
            try:
                upload_success = upload_offline_conversion(
                    customer_id=customer_id,
                    gclid=gclid,
                    conversion_action_id=GOOGLE_ADS_CONVERSION_ACTION_ID,
                    conversion_value=deal_amount,
                    conversion_date_time=conversion_dt,
                )
                if upload_success:
                    break
            except Exception as e:
                logger.error(f"Google Ads offline conversion failed: {e}")

    # Log to DB
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO offline_conversions
                   (platform, crm_source, crm_deal_id, crm_deal_value, crm_closed_at,
                    gclid, google_conversion_action, google_upload_status, google_uploaded_at)
                   VALUES ('google_ads', 'hubspot', %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT (crm_source, crm_deal_id, platform) DO UPDATE
                   SET google_upload_status = EXCLUDED.google_upload_status,
                       google_uploaded_at = EXCLUDED.google_uploaded_at""",
                (
                    deal_id, deal_amount, closed_at,
                    gclid, GOOGLE_ADS_CONVERSION_ACTION_ID,
                    "uploaded" if upload_success else "failed",
                    datetime.now(timezone.utc) if upload_success else None,
                ),
            )

    return {
        "deal_id": deal_id,
        "gclid": gclid[:20] + "..." if gclid else None,
        "amount": deal_amount,
        "google_uploaded": upload_success,
    }


def sync_closed_won_deals(days_back: int = 1) -> dict:
    """Batch sync all recently closed deals."""
    logger.info("HubSpot sync: starting batch sync")

    deals = get_closed_won_deals(days_back)
    results = {"processed": 0, "uploaded": 0, "no_gclid": 0, "errors": 0}

    for deal in deals:
        props = deal.get("properties", {})
        deal_id = str(deal.get("id", ""))
        amount = float(props.get("amount", 0) or 0)
        closedate = props.get("closedate", "")

        try:
            result = process_deal_conversion(deal_id, amount, closedate)
            results["processed"] += 1
            if result.get("google_uploaded"):
                results["uploaded"] += 1
            elif result.get("status") in ("no_gclid", "no_contact"):
                results["no_gclid"] += 1
        except Exception as e:
            logger.error(f"Deal {deal_id} processing failed: {e}")
            results["errors"] += 1

    logger.info(f"HubSpot sync complete: {results}")
    return results


def handle_webhook_payload(payload: dict) -> dict:
    """
    Handle HubSpot webhook payload (deal stage change event).
    Called from n8n or a Flask endpoint.
    """
    object_id = str(payload.get("objectId", ""))
    new_stage = payload.get("propertyValue", "")
    closed_won_stage = os.getenv("HUBSPOT_CLOSED_WON_STAGE_ID", "closedwon")

    if new_stage != closed_won_stage:
        return {"skipped": True, "reason": f"stage {new_stage} is not Closed Won"}

    logger.info(f"HubSpot webhook: deal {object_id} moved to Closed Won")

    deal = get_deal(object_id)
    props = deal.get("properties", {})
    amount = float(props.get("amount", 0) or 0)
    closedate = props.get("closedate", "")

    return process_deal_conversion(object_id, amount, closedate)


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="HubSpot → Google Ads Offline Conversion Sync")
    parser.add_argument("--sync-daily", action="store_true", help="Sync last 24h closed deals")
    parser.add_argument("--days-back", type=int, default=1)
    parser.add_argument("--deal-id", help="Process specific deal by ID")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.deal_id:
        deal = get_deal(args.deal_id)
        props = deal.get("properties", {})
        result = process_deal_conversion(
            args.deal_id,
            float(props.get("amount", 0) or 0),
            props.get("closedate", ""),
        )
    elif args.sync_daily:
        result = sync_closed_won_deals(args.days_back)
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(result, default=str, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
