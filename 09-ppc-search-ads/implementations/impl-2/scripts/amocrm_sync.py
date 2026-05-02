"""
amoCRM → Yandex.Metrica Offline Conversion Sync
When amoCRM deal reaches configured stage(s), upload offline conversion
to Yandex.Metrica using stored yclid from lead custom field.
"""

import os
import json
import logging
from datetime import datetime, timezone
from typing import Optional, List
import httpx
import psycopg2
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logging.basicConfig(level=logging.INFO, format="%(asctime)s [AMOCRM_SYNC] %(message)s")
logger = logging.getLogger(__name__)

AMOCRM_DOMAIN = os.environ["AMOCRM_DOMAIN"]
AMOCRM_CLIENT_ID = os.environ["AMOCRM_CLIENT_ID"]
AMOCRM_CLIENT_SECRET = os.environ["AMOCRM_CLIENT_SECRET"]
AMOCRM_REFRESH_TOKEN = os.environ["AMOCRM_REFRESH_TOKEN"]
AMOCRM_REDIRECT_URI = os.getenv("AMOCRM_REDIRECT_URI", "https://localhost/callback")
AMOCRM_YCLID_FIELD_ID = os.getenv("AMOCRM_YCLID_FIELD_ID", "")
AMOCRM_CONVERSION_STAGE_IDS = [
    s.strip() for s in os.getenv("AMOCRM_CONVERSION_STAGE_IDS", "").split(",") if s.strip()
]

METRICA_COUNTER_ID = os.environ.get("YANDEX_METRICA_COUNTER_ID", "")
METRICA_GOAL_ID = os.environ.get("YANDEX_METRICA_GOAL_ID", "")
METRICA_TOKEN = os.environ.get("YANDEX_METRICA_TOKEN", "")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

_amocrm_access_token: Optional[str] = None


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _refresh_amocrm_token() -> str:
    """Refresh amoCRM OAuth token using refresh token."""
    global _amocrm_access_token

    logger.info("amoCRM: refreshing OAuth token")
    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"https://{AMOCRM_DOMAIN}/oauth2/access_token",
            json={
                "client_id": AMOCRM_CLIENT_ID,
                "client_secret": AMOCRM_CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": AMOCRM_REFRESH_TOKEN,
                "redirect_uri": AMOCRM_REDIRECT_URI,
            },
        )

    if resp.status_code != 200:
        raise RuntimeError(f"amoCRM token refresh failed: {resp.status_code} {resp.text[:200]}")

    data = resp.json()
    _amocrm_access_token = data["access_token"]

    # Save new refresh token if rotated
    new_refresh_token = data.get("refresh_token")
    if new_refresh_token and new_refresh_token != AMOCRM_REFRESH_TOKEN:
        logger.info("amoCRM: refresh token rotated — update AMOCRM_REFRESH_TOKEN in .env")

    logger.info("amoCRM: token refreshed successfully")
    return _amocrm_access_token


def _amocrm_headers() -> dict:
    global _amocrm_access_token
    if not _amocrm_access_token:
        _refresh_amocrm_token()
    return {
        "Authorization": f"Bearer {_amocrm_access_token}",
        "Content-Type": "application/json",
    }


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=2, max=10),
       retry=retry_if_exception_type(httpx.HTTPError))
def get_lead(lead_id: str) -> dict:
    """Fetch lead/deal from amoCRM."""
    with httpx.Client(timeout=20) as client:
        resp = client.get(
            f"https://{AMOCRM_DOMAIN}/api/v4/leads/{lead_id}",
            headers=_amocrm_headers(),
            params={"with": "contacts,custom_fields_values"},
        )

    if resp.status_code == 401:
        _refresh_amocrm_token()
        with httpx.Client(timeout=20) as client:
            resp = client.get(
                f"https://{AMOCRM_DOMAIN}/api/v4/leads/{lead_id}",
                headers=_amocrm_headers(),
                params={"with": "contacts,custom_fields_values"},
            )

    resp.raise_for_status()
    return resp.json()


def get_yclid_from_lead(lead: dict) -> Optional[str]:
    """Extract yclid from amoCRM lead custom fields."""
    if not AMOCRM_YCLID_FIELD_ID:
        logger.warning("AMOCRM_YCLID_FIELD_ID not configured")
        return None

    custom_fields = lead.get("custom_fields_values", []) or []
    for field in custom_fields:
        if str(field.get("field_id")) == str(AMOCRM_YCLID_FIELD_ID):
            values = field.get("values", [])
            if values:
                return values[0].get("value")
    return None


def get_yclid_from_contacts(lead: dict) -> Optional[str]:
    """Try to find yclid in associated contacts."""
    contacts_links = lead.get("_embedded", {}).get("contacts", [])
    for contact_link in contacts_links[:3]:
        contact_id = contact_link.get("id")
        if not contact_id:
            continue

        try:
            with httpx.Client(timeout=15) as client:
                resp = client.get(
                    f"https://{AMOCRM_DOMAIN}/api/v4/contacts/{contact_id}",
                    headers=_amocrm_headers(),
                    params={"with": "custom_fields_values"},
                )
            contact = resp.json()
            custom_fields = contact.get("custom_fields_values", []) or []
            for field in custom_fields:
                if str(field.get("field_id")) == str(AMOCRM_YCLID_FIELD_ID):
                    values = field.get("values", [])
                    if values and values[0].get("value"):
                        return values[0]["value"]
        except Exception as e:
            logger.warning(f"Contact {contact_id} lookup failed: {e}")

    return None


def upload_metrica_conversion(
    yclid: str,
    lead_value: float,
    currency: str = "RUB",
) -> bool:
    """Upload offline conversion to Yandex.Metrica."""
    from scripts.yandex_direct_client import upload_metrica_offline_conversion
    return upload_metrica_offline_conversion(
        yclid=yclid,
        goal_id=METRICA_GOAL_ID,
        counter_id=METRICA_COUNTER_ID,
        conversion_value=lead_value,
        currency=currency,
    )


def process_lead_conversion(lead_id: str) -> dict:
    """
    Full flow for one amoCRM lead:
    1. Fetch lead + custom fields
    2. Extract yclid
    3. Upload offline conversion to Yandex.Metrica
    4. Log to PostgreSQL
    """
    logger.info(f"amoCRM: processing lead {lead_id}")

    lead = get_lead(lead_id)
    lead_value = float(lead.get("price", 0) or 0)
    status_id = str(lead.get("status_id", ""))
    pipeline_id = str(lead.get("pipeline_id", ""))

    # Try to get yclid from lead fields, then contacts
    yclid = get_yclid_from_lead(lead) or get_yclid_from_contacts(lead)

    if not yclid:
        logger.warning(f"No yclid for amoCRM lead {lead_id}")
        return {"lead_id": lead_id, "status": "no_yclid"}

    # Upload to Metrica
    upload_success = upload_metrica_conversion(yclid, lead_value)

    # Log to DB
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO offline_conversions
                   (platform, crm_source, crm_deal_id, crm_deal_value, crm_closed_at,
                    yclid, metrica_goal_id, metrica_upload_status, metrica_uploaded_at)
                   VALUES ('yandex_direct', 'amocrm', %s, %s, NOW(),
                           %s, %s, %s, %s)
                   ON CONFLICT (crm_source, crm_deal_id, platform) DO UPDATE
                   SET metrica_upload_status = EXCLUDED.metrica_upload_status,
                       metrica_uploaded_at = EXCLUDED.metrica_uploaded_at""",
                (
                    lead_id, lead_value,
                    yclid, METRICA_GOAL_ID,
                    "uploaded" if upload_success else "failed",
                    datetime.now(timezone.utc) if upload_success else None,
                ),
            )

    return {
        "lead_id": lead_id,
        "yclid": yclid[:20] + "..." if yclid else None,
        "amount": lead_value,
        "metrica_uploaded": upload_success,
        "status_id": status_id,
    }


def handle_webhook_payload(payload: dict) -> dict:
    """
    Handle amoCRM webhook payload.
    amoCRM sends event when lead status changes.
    """
    # amoCRM webhook format: {"leads": {"status": [{"id": 123, "status_id": 456}]}}
    leads_data = payload.get("leads", {})
    status_events = leads_data.get("status", [])

    if not status_events:
        return {"skipped": True, "reason": "no status events in payload"}

    results = []
    for event in status_events:
        lead_id = str(event.get("id", ""))
        status_id = str(event.get("status_id", ""))

        if status_id not in AMOCRM_CONVERSION_STAGE_IDS:
            logger.info(f"Lead {lead_id} status {status_id} not in conversion stages — skipping")
            continue

        result = process_lead_conversion(lead_id)
        results.append(result)

    return {"processed": results}


def sync_recent_conversions(days_back: int = 1) -> dict:
    """Batch sync leads that recently moved to conversion stages."""
    logger.info(f"amoCRM: batch sync last {days_back} day(s)")

    since_ts = int((datetime.now(timezone.utc).timestamp() - days_back * 86400))
    results = {"processed": 0, "uploaded": 0, "no_yclid": 0, "errors": 0}

    for stage_id in AMOCRM_CONVERSION_STAGE_IDS:
        try:
            with httpx.Client(timeout=20) as client:
                resp = client.get(
                    f"https://{AMOCRM_DOMAIN}/api/v4/leads",
                    headers=_amocrm_headers(),
                    params={
                        "filter[status_id]": stage_id,
                        "filter[updated_at][from]": since_ts,
                        "with": "custom_fields_values",
                        "limit": 200,
                    },
                )

            if resp.status_code != 200:
                continue

            data = resp.json()
            leads = data.get("_embedded", {}).get("leads", [])

            for lead in leads:
                lead_id = str(lead.get("id"))
                try:
                    result = process_lead_conversion(lead_id)
                    results["processed"] += 1
                    if result.get("metrica_uploaded"):
                        results["uploaded"] += 1
                    elif result.get("status") == "no_yclid":
                        results["no_yclid"] += 1
                except Exception as e:
                    logger.error(f"Lead {lead_id} sync failed: {e}")
                    results["errors"] += 1

        except Exception as e:
            logger.error(f"amoCRM stage {stage_id} sync failed: {e}")

    logger.info(f"amoCRM sync complete: {results}")
    return results


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="amoCRM → Yandex.Metrica Offline Conversion Sync")
    parser.add_argument("--sync-daily", action="store_true")
    parser.add_argument("--lead-id", help="Process specific lead by ID")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.lead_id:
        result = process_lead_conversion(args.lead_id)
    elif args.sync_daily:
        result = sync_recent_conversions()
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(result, default=str, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
