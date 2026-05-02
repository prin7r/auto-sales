"""
Yandex.Direct API Client
Wraps tapi-yandex-direct for stats pulls, SQR, negative keyword management.
"""

import os
import json
import logging
from datetime import datetime, timedelta, date
from typing import Optional, List
import httpx
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [YANDEX_DIRECT] %(message)s")
logger = logging.getLogger(__name__)

YANDEX_DIRECT_TOKEN = os.environ["YANDEX_DIRECT_TOKEN"]
YANDEX_DIRECT_LOGIN = os.environ["YANDEX_DIRECT_LOGIN"]

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

YD_API_URL = "https://api.direct.yandex.com/json/v5"


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def _yd_headers() -> dict:
    return {
        "Authorization": f"Bearer {YANDEX_DIRECT_TOKEN}",
        "Client-Login": YANDEX_DIRECT_LOGIN,
        "Content-Type": "application/json; charset=utf-8",
        "Accept-Language": "ru",
    }


def _yd_request(service: str, method: str, params: dict) -> dict:
    """Generic Yandex.Direct API request."""
    payload = {
        "method": method,
        "params": params,
    }
    with httpx.Client(timeout=60) as client:
        resp = client.post(
            f"{YD_API_URL}/{service}",
            headers=_yd_headers(),
            json=payload,
        )
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        raise RuntimeError(f"Yandex.Direct API error: {data['error']}")

    return data.get("result", data)


def get_campaign_stats(
    campaign_ids: List[str],
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[dict]:
    """Pull campaign statistics via Reports API."""
    if date_from is None:
        date_from = date.today() - timedelta(days=1)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Pulling Yandex.Direct stats for {len(campaign_ids)} campaigns: {date_from} → {date_to}")

    body = {
        "params": {
            "SelectionCriteria": {
                "DateFrom": date_from.strftime("%Y-%m-%d"),
                "DateTo": date_to.strftime("%Y-%m-%d"),
                "Filter": [{"Field": "CampaignId", "Operator": "IN", "Values": campaign_ids}],
            },
            "FieldNames": [
                "Date", "CampaignId", "CampaignName", "Impressions",
                "Clicks", "Cost", "Conversions", "CostPerConversion",
                "Ctr", "AvgCpc",
            ],
            "ReportName": f"DailyStats_{date_from.strftime('%Y%m%d')}",
            "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
            "DateRangeType": "CUSTOM_DATE",
            "Format": "TSV",
            "IncludeVAT": "NO",
            "IncludeDiscount": "NO",
        }
    }

    headers = {**_yd_headers(), "processingMode": "auto", "skipReportHeader": "true", "skipReportSummary": "true"}

    with httpx.Client(timeout=120) as client:
        resp = client.post(
            "https://api.direct.yandex.com/json/v5/reports",
            headers=headers,
            json=body,
        )

    if resp.status_code == 200:
        lines = resp.text.strip().split("\n")
        if not lines or len(lines) < 2:
            return []

        headers_row = lines[0].split("\t")
        stats = []
        for line in lines[1:]:
            values = line.split("\t")
            row = dict(zip(headers_row, values))
            stats.append(row)

        logger.info(f"Got {len(stats)} campaign stat rows from Yandex.Direct")
        return stats

    elif resp.status_code == 201:
        logger.info("Report queued by Yandex (status 201) — need to poll")
        return []

    else:
        logger.error(f"Yandex Reports API error: {resp.status_code} {resp.text[:200]}")
        return []


def get_search_query_report(
    campaign_ids: List[str],
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_clicks: int = 1,
) -> List[dict]:
    """Pull search terms (search query report) from Yandex.Direct."""
    if date_from is None:
        date_from = date.today() - timedelta(days=7)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Pulling Yandex.Direct SQR for {len(campaign_ids)} campaigns")

    body = {
        "params": {
            "SelectionCriteria": {
                "DateFrom": date_from.strftime("%Y-%m-%d"),
                "DateTo": date_to.strftime("%Y-%m-%d"),
                "Filter": [
                    {"Field": "CampaignId", "Operator": "IN", "Values": campaign_ids},
                    {"Field": "Clicks", "Operator": "GREATER_THAN", "Values": [str(min_clicks - 1)]},
                ],
            },
            "FieldNames": [
                "Date", "CampaignId", "CampaignName", "Query",
                "Impressions", "Clicks", "Cost", "Conversions",
            ],
            "ReportName": f"SQR_{date_from.strftime('%Y%m%d')}",
            "ReportType": "SEARCH_QUERY_PERFORMANCE_REPORT",
            "DateRangeType": "CUSTOM_DATE",
            "Format": "TSV",
            "IncludeVAT": "NO",
        }
    }

    headers = {**_yd_headers(), "processingMode": "auto", "skipReportHeader": "true"}

    with httpx.Client(timeout=120) as client:
        resp = client.post(
            "https://api.direct.yandex.com/json/v5/reports",
            headers=headers,
            json=body,
        )

    if resp.status_code != 200:
        logger.error(f"Yandex SQR error: {resp.status_code}")
        return []

    lines = resp.text.strip().split("\n")
    if len(lines) < 2:
        return []

    header = lines[0].split("\t")
    terms = []
    for line in lines[1:]:
        values = line.split("\t")
        row = dict(zip(header, values))
        terms.append({
            "platform": "yandex_direct",
            "term": row.get("Query", ""),
            "campaign_id": row.get("CampaignId", ""),
            "impressions": int(row.get("Impressions", 0) or 0),
            "clicks": int(row.get("Clicks", 0) or 0),
            "cost": float(row.get("Cost", 0) or 0),
            "conversions": float(row.get("Conversions", 0) or 0),
        })

    logger.info(f"Yandex.Direct SQR: {len(terms)} search terms")
    return terms


def add_negative_keywords(
    campaign_ids: List[str],
    keywords: List[str],
    campaign_db_ids: Optional[List[str]] = None,
) -> dict:
    """
    Add keywords to campaign-level negative lists in Yandex.Direct.
    Returns dict with success/failure counts.
    """
    logger.info(f"Adding {len(keywords)} negative keywords to {len(campaign_ids)} Yandex.Direct campaigns")

    results = {"success": 0, "failed": 0, "errors": []}

    for campaign_id in campaign_ids:
        # Get or create shared negative list for this campaign
        params = {
            "method": "addNegatives",
            "NegativeKeywords": [{"text": kw} for kw in keywords],
            "Level": "CAMPAIGN",
            "CampaignIds": [campaign_id],
        }

        try:
            result = _yd_request("keywords", "add", {
                "Keywords": [],
                "NegativeKeywords": [{"CampaignId": campaign_id, "NegativeKeywords": keywords}],
            })

            success_count = len(result.get("AddResults", []))
            results["success"] += success_count

            # Log to PostgreSQL
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    for kw in keywords:
                        cur.execute(
                            """INSERT INTO negative_keywords
                               (platform, platform_campaign_id, keyword, match_type, added_by)
                               VALUES ('yandex_direct', %s, %s, 'broad', 'auto_claude')
                               ON CONFLICT DO NOTHING""",
                            (campaign_id, kw),
                        )

        except Exception as e:
            logger.error(f"Failed to add negatives to campaign {campaign_id}: {e}")
            results["failed"] += len(keywords)
            results["errors"].append(str(e))

    logger.info(f"Yandex.Direct negatives: {results['success']} added, {results['failed']} failed")
    return results


def send_metrica_offline_goal(
    counter_id: str,
    goal_id: str,
    yclid: Optional[str] = None,
    deal_id: Optional[str] = None,
    conversion_value: float = 0.0,
) -> bool:
    """
    Send offline conversion to Yandex.Metrica via the Goals API.
    Used when amoCRM deal is "Closed Won".
    """
    if not yclid:
        logger.warning(f"No yclid for deal {deal_id}, skipping Metrica goal")
        return False

    logger.info(f"Sending Metrica goal for yclid={yclid}, deal={deal_id}, value={conversion_value}")

    metrica_token = os.getenv("YANDEX_METRICA_TOKEN", YANDEX_DIRECT_TOKEN)

    headers = {
        "Authorization": f"OAuth {metrica_token}",
        "Content-Type": "application/json",
    }

    payload = {
        "counter_id": int(counter_id),
        "goal_id": int(goal_id),
        "yclid": yclid,
        "revenue": conversion_value,
        "currency": "RUB",
    }

    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"https://api-metrika.yandex.net/management/v1/counter/{counter_id}/offline_conversions/upload",
            headers=headers,
            json={"conversions": [payload]},
        )

    success = resp.status_code in (200, 201)
    if not success:
        logger.error(f"Metrica offline goal failed: {resp.status_code} {resp.text[:200]}")

    return success


def test_connection() -> bool:
    """Quick connection test."""
    try:
        result = _yd_request("campaigns", "get", {
            "SelectionCriteria": {},
            "FieldNames": ["Id", "Name", "Status"],
            "Page": {"Limit": 1},
        })
        campaigns = result.get("Campaigns", [])
        logger.info(f"Yandex.Direct connection OK. Found {len(campaigns)} campaign(s)")
        return True
    except Exception as e:
        logger.error(f"Yandex.Direct connection failed: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Yandex.Direct API Client")
    parser.add_argument("--test", action="store_true", help="Test API connection")
    parser.add_argument("--sqr", action="store_true", help="Pull search query report")
    parser.add_argument("--campaign-ids", help="Comma-separated campaign IDs")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        exit(0 if ok else 1)

    if args.sqr:
        campaign_ids = (args.campaign_ids or os.getenv("YANDEX_DIRECT_CAMPAIGN_IDS", "")).split(",")
        campaign_ids = [c.strip() for c in campaign_ids if c.strip()]
        date_from = date.today() - timedelta(days=args.days)
        terms = get_search_query_report(campaign_ids, date_from)
        output = json.dumps(terms, ensure_ascii=False, indent=2)
        if args.output == "-":
            print(output)
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
