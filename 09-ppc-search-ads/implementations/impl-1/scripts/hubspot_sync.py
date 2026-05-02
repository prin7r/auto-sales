"""
HubSpot → Google Ads Offline Conversion Sync
When a HubSpot deal reaches "Closed Won", upload the gclid as offline conversion.
This feeds Google's Smart Bidding with real revenue data.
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

HUBSPOT_ACCESS_TOKEN = os.environ["HUBSPOT_ACCESS_TOKEN"]
HUBSPOT_PORTAL_ID = os.getenv("HUBSPOT_PORTAL_ID", "")
HUBSPOT_GOOGLE_ADS_CONVERSION_ACTION_ID = os.getenv("HUBSPOT_GOOGLE_ADS_CONVERSION_ACTION_ID", "")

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


def get_deal_details(deal_id: str) -> dict:
    """Fetch deal details from HubSpot including gclid, amount, and close date."""
    headers = {
        "Authorization": f"Bearer {HUBSPOT_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    properties = [
        "dealname", "amount", "closedate", "dealstage", "hs_analytics_last_url",
        "hs_analytics_first_url", "hs_google_click_id", "hs_campaign",
    ]

    with httpx.Client(timeout=20) as client:
        resp = client.get(
            f"https://api.hubapi.com/crm/v3/objects/deals/{deal_id}",
            headers=headers,
            params={"properties": ",".join(properties)},
        )

    if resp.status_code != 200:
        logger.error(f"HubSpot deal fetch failed: {resp.status_code}")
        return {}

    data = resp.json()
    props = data.get("properties", {})

    # Extract gclid from various sources
    gclid = props.get("hs_google_click_id")
    if not gclid:
        # Try to extract from URL
        for url_key in ("hs_analytics_first_url", "hs_analytics_last_url"):
            url = props.get(url_key, "")
            if "gclid=" in url:
                gclid = url.split("gclid=")[1].split("&")[0]
                break

    return {
        "deal_id": deal_id,
        "deal_name": props.get("dealname", ""),
        "amount": float(props.get("amount") or 0),
        "close_date": props.get("closedate"),
        "stage": props.get("dealstage"),
        "gclid": gclid,
        "campaign": props.get("hs_campaign", ""),
    }


def process_closed_won_webhook(webhook_payload: dict) -> dict:
    """
    Process HubSpot "Closed Won" webhook event.
    webhook_payload: the JSON body from HubSpot webhook
    """
    logger.info("Processing HubSpot Closed Won webhook")

    # HubSpot webhook format: list of events
    events = webhook_payload if isinstance(webhook_payload, list) else [webhook_payload]
    results = {"processed": 0, "uploaded": 0, "skipped": 0, "errors": 0}

    for event in events:
        # Handle both direct and subscriptionType-based payloads
        object_id = str(event.get("objectId") or event.get("id", ""))
        if not object_id:
            continue

        results["processed"] += 1

        # Get full deal details
        deal = get_deal_details(object_id)
        if not deal:
            results["errors"] += 1
            continue

        gclid = deal.get("gclid")
        if not gclid:
            logger.info(f"Deal {object_id} has no gclid, skipping Google Ads upload")
            results["skipped"] += 1
            # Still log to DB for audit
            _save_conversion_record(
                deal, platform="google_ads", gclid=None, upload_status="skipped"
            )
            continue

        # Upload to Google Ads
        from scripts.google_ads_client import upload_offline_conversion

        close_time = datetime.now(timezone.utc)
        if deal.get("close_date"):
            try:
                close_time = datetime.fromisoformat(
                    deal["close_date"].replace("Z", "+00:00")
                )
            except ValueError:
                pass

        result = upload_offline_conversion(
            gclid=gclid,
            conversion_action_id=HUBSPOT_GOOGLE_ADS_CONVERSION_ACTION_ID,
            conversion_time=close_time,
            conversion_value=deal.get("amount", 0),
            currency_code="USD",
        )

        status = result.get("status", "failed")
        _save_conversion_record(deal, "google_ads", gclid, status, result.get("error"))

        if status == "success":
            results["uploaded"] += 1
            logger.info(f"Offline conversion uploaded for deal {object_id}: ${deal.get('amount', 0)}")
        else:
            results["errors"] += 1
            logger.error(f"Upload failed for deal {object_id}: {result.get('error')}")

    return results


def _save_conversion_record(
    deal: dict,
    platform: str,
    gclid: Optional[str],
    upload_status: str,
    error: Optional[str] = None,
):
    """Save conversion attempt to PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO crm_conversions
                   (platform, crm_source, crm_deal_id, crm_stage, conversion_action,
                    gclid, conversion_value, currency, conversion_time, upload_status, platform_response)
                   VALUES (%s, 'hubspot', %s, %s, %s, %s, %s, 'USD', NOW(), %s, %s)
                   ON CONFLICT (platform, crm_deal_id) DO UPDATE
                   SET upload_status = EXCLUDED.upload_status,
                       platform_response = EXCLUDED.platform_response,
                       uploaded_at = CASE WHEN EXCLUDED.upload_status = 'uploaded' THEN NOW() ELSE NULL END""",
                (
                    platform,
                    deal.get("deal_id", ""),
                    deal.get("stage", ""),
                    "google_ads_offline_conversion",
                    gclid,
                    deal.get("amount", 0),
                    upload_status,
                    error or "",
                ),
            )


def run_webhook_server():
    """
    Simple Flask webhook server to receive HubSpot webhooks.
    Use this or configure the n8n workflow as the webhook receiver.
    """
    try:
        from flask import Flask, request, jsonify
        app = Flask(__name__)

        @app.route("/hubspot-webhook", methods=["POST"])
        def hubspot_webhook():
            data = request.json
            result = process_closed_won_webhook(data)
            return jsonify(result), 200

        @app.route("/health", methods=["GET"])
        def health():
            return jsonify({"status": "ok"}), 200

        logger.info("HubSpot webhook server starting on port 8001")
        app.run(host="0.0.0.0", port=8001)

    except ImportError:
        logger.error("Flask not installed. Use n8n webhook instead: pip install flask")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="HubSpot → Google Ads offline conversion sync")
    parser.add_argument("--deal-id", help="Test with a specific deal ID")
    parser.add_argument("--serve", action="store_true", help="Start webhook server")
    parser.add_argument("--webhook-file", help="Test with a webhook JSON payload file")
    args = parser.parse_args()

    if args.deal_id:
        deal = get_deal_details(args.deal_id)
        print(json.dumps(deal, indent=2))

    elif args.webhook_file:
        with open(args.webhook_file) as f:
            payload = json.load(f)
        result = process_closed_won_webhook(payload)
        print(json.dumps(result, indent=2))

    elif args.serve:
        run_webhook_server()
