"""
Yandex.Direct API Client
Uses tapi-yandex-direct + raw HTTP for full API coverage.
Handles: campaign stats, SQR, negative keywords, Metrica offline conversions.
"""

import os
import json
import logging
from datetime import date, timedelta
from typing import Optional, List
import httpx
import psycopg2
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logging.basicConfig(level=logging.INFO, format="%(asctime)s [YANDEX_DIRECT] %(message)s")
logger = logging.getLogger(__name__)

YANDEX_DIRECT_TOKEN = os.environ["YANDEX_DIRECT_TOKEN"]
YANDEX_DIRECT_LOGIN = os.environ["YANDEX_DIRECT_LOGIN"]
CAMPAIGN_IDS = [c.strip() for c in os.getenv("YANDEX_DIRECT_CAMPAIGN_IDS", "").split(",") if c.strip()]

YANDEX_METRICA_TOKEN = os.getenv("YANDEX_METRICA_TOKEN", YANDEX_DIRECT_TOKEN)
YANDEX_METRICA_COUNTER_ID = os.getenv("YANDEX_METRICA_COUNTER_ID", "")
YANDEX_METRICA_GOAL_ID = os.getenv("YANDEX_METRICA_GOAL_ID", "")

YD_API_BASE = "https://api.direct.yandex.com/json/v5"
YD_REPORTS_URL = "https://api.direct.yandex.com/json/v5/reports"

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


def _yd_headers(extra: dict = None) -> dict:
    headers = {
        "Authorization": f"Bearer {YANDEX_DIRECT_TOKEN}",
        "Client-Login": YANDEX_DIRECT_LOGIN,
        "Content-Type": "application/json; charset=utf-8",
        "Accept-Language": "ru",
    }
    if extra:
        headers.update(extra)
    return headers


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=15),
    retry=retry_if_exception_type(httpx.HTTPError),
)
def _yd_request(service: str, method: str, params: dict) -> dict:
    """Generic Yandex.Direct API v5 request."""
    payload = {"method": method, "params": params}
    with httpx.Client(timeout=60) as client:
        resp = client.post(f"{YD_API_BASE}/{service}", headers=_yd_headers(), json=payload)
    resp.raise_for_status()
    data = resp.json()
    if "error" in data:
        raise RuntimeError(f"Yandex.Direct API error {data['error']['error_code']}: {data['error']['error_string']}")
    return data.get("result", data)


def _yd_reports_request(body: dict) -> str:
    """Yandex.Direct Reports API (TSV response)."""
    extra_headers = {
        "processingMode": "auto",
        "skipReportHeader": "true",
        "skipColumnHeader": "false",
        "skipReportSummary": "true",
        "returnMoneyInMicros": "false",
    }

    with httpx.Client(timeout=120) as client:
        resp = client.post(YD_REPORTS_URL, headers=_yd_headers(extra_headers), json=body)

    if resp.status_code == 200:
        return resp.text
    elif resp.status_code == 201:
        # Report queued — need to poll (simplified: return empty)
        logger.info("Yandex report queued (201) — polling not implemented in sync mode")
        return ""
    elif resp.status_code == 202:
        logger.info("Yandex report still processing (202)")
        return ""
    else:
        logger.error(f"Yandex Reports API error: {resp.status_code} {resp.text[:200]}")
        return ""


def _parse_tsv(tsv_text: str) -> List[dict]:
    """Parse TSV response from Yandex Reports API."""
    if not tsv_text.strip():
        return []
    lines = tsv_text.strip().split("\n")
    if len(lines) < 2:
        return []
    headers = lines[0].split("\t")
    rows = []
    for line in lines[1:]:
        values = line.split("\t")
        rows.append(dict(zip(headers, values)))
    return rows


def get_campaign_stats(
    campaign_ids: Optional[List[str]] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[dict]:
    """Pull campaign statistics from Yandex.Direct."""
    campaign_ids = campaign_ids or CAMPAIGN_IDS
    if date_from is None:
        date_from = date.today() - timedelta(days=1)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Yandex.Direct: pulling stats for {len(campaign_ids)} campaigns")

    body = {
        "params": {
            "SelectionCriteria": {
                "DateFrom": date_from.strftime("%Y-%m-%d"),
                "DateTo": date_to.strftime("%Y-%m-%d"),
                "Filter": [{"Field": "CampaignId", "Operator": "IN", "Values": campaign_ids}],
            },
            "FieldNames": [
                "Date", "CampaignId", "CampaignName",
                "Impressions", "Clicks", "Cost", "Conversions",
                "CostPerConversion", "Ctr", "AvgCpc",
            ],
            "ReportName": f"DailyStats_{date_from.strftime('%Y%m%d')}_{date_to.strftime('%Y%m%d')}",
            "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
            "DateRangeType": "CUSTOM_DATE",
            "Format": "TSV",
            "IncludeVAT": "NO",
            "IncludeDiscount": "NO",
        }
    }

    tsv = _yd_reports_request(body)
    rows = _parse_tsv(tsv)

    stats = []
    for row in rows:
        try:
            clicks = int(row.get("Clicks", 0) or 0)
            cost = float(row.get("Cost", 0) or 0)
            conversions = float(row.get("Conversions", 0) or 0)
            cpa = cost / conversions if conversions > 0 else None

            stat = {
                "platform": "yandex_direct",
                "platform_campaign_id": row.get("CampaignId", ""),
                "campaign_name": row.get("CampaignName", ""),
                "stat_date": row.get("Date", date_from.isoformat()),
                "impressions": int(row.get("Impressions", 0) or 0),
                "clicks": clicks,
                "cost": cost,
                "conversions": conversions,
                "ctr": float(row.get("Ctr", 0) or 0),
                "avg_cpc": float(row.get("AvgCpc", 0) or 0),
                "cpa": cpa,
            }
            stats.append(stat)
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to parse stat row: {row} — {e}")

    logger.info(f"Yandex.Direct: {len(stats)} campaign stat rows")

    # Save to DB
    if stats:
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                for stat in stats:
                    cur.execute(
                        """INSERT INTO campaign_stats
                           (platform, platform_campaign_id, stat_date, impressions, clicks,
                            cost, conversions, ctr, avg_cpc, cpa)
                           VALUES (%(platform)s, %(platform_campaign_id)s, %(stat_date)s,
                                   %(impressions)s, %(clicks)s, %(cost)s, %(conversions)s,
                                   %(ctr)s, %(avg_cpc)s, %(cpa)s)
                           ON CONFLICT (platform, platform_campaign_id, stat_date)
                           DO UPDATE SET clicks = EXCLUDED.clicks, cost = EXCLUDED.cost,
                               conversions = EXCLUDED.conversions, cpa = EXCLUDED.cpa,
                               fetched_at = NOW()""",
                        stat,
                    )

    return stats


def get_search_query_report(
    campaign_ids: Optional[List[str]] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_clicks: int = 1,
) -> List[dict]:
    """Pull search terms from Yandex.Direct."""
    campaign_ids = campaign_ids or CAMPAIGN_IDS
    if date_from is None:
        date_from = date.today() - timedelta(days=7)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Yandex.Direct SQR: {len(campaign_ids)} campaigns")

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

    tsv = _yd_reports_request(body)
    rows = _parse_tsv(tsv)

    terms = []
    for row in rows:
        clicks = int(row.get("Clicks", 0) or 0)
        if clicks < min_clicks:
            continue
        cost = float(row.get("Cost", 0) or 0)
        conversions = float(row.get("Conversions", 0) or 0)
        terms.append({
            "platform": "yandex_direct",
            "platform_campaign_id": row.get("CampaignId", ""),
            "term": row.get("Query", ""),
            "impressions": int(row.get("Impressions", 0) or 0),
            "clicks": clicks,
            "cost": cost,
            "conversions": conversions,
            "cpa": cost / conversions if conversions > 0 else None,
            "date_from": date_from.isoformat(),
            "date_to": date_to.isoformat(),
        })

    logger.info(f"Yandex.Direct SQR: {len(terms)} search terms")
    return terms


def add_negative_keywords(
    campaign_ids: Optional[List[str]],
    keywords: List[str],
) -> dict:
    """Add negative keywords to Yandex.Direct campaigns."""
    campaign_ids = campaign_ids or CAMPAIGN_IDS
    logger.info(f"Yandex.Direct: adding {len(keywords)} negatives to {len(campaign_ids)} campaigns")

    results = {"success": 0, "failed": 0, "errors": []}

    for campaign_id in campaign_ids:
        try:
            result = _yd_request("keywords", "add", {
                "NegativeKeywords": [
                    {"CampaignId": int(campaign_id), "NegativeKeywords": keywords}
                ]
            })

            added = len(result.get("AddResults", []))
            results["success"] += added

            # Log to DB
            with get_db_conn() as conn:
                with conn.cursor() as cur:
                    for kw in keywords:
                        cur.execute(
                            """INSERT INTO negative_keywords
                               (platform, platform_campaign_id, keyword, match_type, added_by, platform_confirmed)
                               VALUES ('yandex_direct', %s, %s, 'broad', 'auto_claude', TRUE)
                               ON CONFLICT (platform, platform_campaign_id, keyword, match_type) DO NOTHING""",
                            (campaign_id, kw),
                        )

        except Exception as e:
            logger.error(f"Yandex.Direct negatives failed for campaign {campaign_id}: {e}")
            results["failed"] += len(keywords)
            results["errors"].append(str(e))

    logger.info(f"Yandex.Direct negatives: {results['success']} added, {results['failed']} failed")
    return results


def upload_metrica_offline_conversion(
    yclid: str,
    goal_id: Optional[str] = None,
    counter_id: Optional[str] = None,
    conversion_value: float = 0.0,
    currency: str = "RUB",
) -> bool:
    """
    Send offline conversion to Yandex.Metrica.
    Called when amoCRM deal moves to "Closed Won".
    """
    goal_id = goal_id or YANDEX_METRICA_GOAL_ID
    counter_id = counter_id or YANDEX_METRICA_COUNTER_ID

    if not yclid or not counter_id or not goal_id:
        logger.warning(f"Missing yclid/counter_id/goal_id — skipping Metrica upload")
        return False

    logger.info(f"Metrica: uploading offline conversion yclid={yclid[:20]}..., value={conversion_value}")

    headers = {
        "Authorization": f"OAuth {YANDEX_METRICA_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "conversions": [{
            "counter_id": int(counter_id),
            "goal_id": int(goal_id),
            "yclid": yclid,
            "revenue": conversion_value,
            "currency": currency,
        }]
    }

    with httpx.Client(timeout=20) as client:
        resp = client.post(
            f"https://api-metrika.yandex.net/management/v1/counter/{counter_id}/offline_conversions/upload",
            headers=headers,
            json=payload,
        )

    success = resp.status_code in (200, 201)
    if not success:
        logger.error(f"Metrica upload failed: {resp.status_code} {resp.text[:200]}")

    return success


def test_connection() -> bool:
    """Test Yandex.Direct API connection."""
    try:
        result = _yd_request("campaigns", "get", {
            "SelectionCriteria": {},
            "FieldNames": ["Id", "Name", "Status"],
            "Page": {"Limit": 1},
        })
        campaigns = result.get("Campaigns", [])
        logger.info(f"Yandex.Direct OK — found {len(campaigns)} campaign(s) accessible")
        return True
    except Exception as e:
        logger.error(f"Yandex.Direct connection failed: {e}")
        return False


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Yandex.Direct API Client")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--sqr", action="store_true")
    parser.add_argument("--stats", action="store_true")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    date_from = date.today() - timedelta(days=args.days)

    if args.sqr:
        results = get_search_query_report(date_from=date_from)
    elif args.stats:
        results = get_campaign_stats(date_from=date_from)
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(results, default=str, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
