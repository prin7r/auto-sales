"""
Google Ads API Client
Wraps google-ads-python v30 for campaigns, SQR, negative keywords, offline conversions.
"""

import os
import json
import logging
from datetime import datetime, timedelta, date, timezone
from typing import Optional, List
import psycopg2

logging.basicConfig(level=logging.INFO, format="%(asctime)s [GOOGLE_ADS] %(message)s")
logger = logging.getLogger(__name__)

GOOGLE_ADS_DEVELOPER_TOKEN = os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN", "")
GOOGLE_ADS_CLIENT_ID = os.environ.get("GOOGLE_ADS_CLIENT_ID", "")
GOOGLE_ADS_CLIENT_SECRET = os.environ.get("GOOGLE_ADS_CLIENT_SECRET", "")
GOOGLE_ADS_REFRESH_TOKEN = os.environ.get("GOOGLE_ADS_REFRESH_TOKEN", "")
GOOGLE_ADS_CUSTOMER_ID = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "").replace("-", "")
GOOGLE_ADS_LOGIN_CUSTOMER_ID = os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "").replace("-", "")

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


def get_google_ads_client():
    """Initialize Google Ads API client."""
    try:
        from google.ads.googleads.client import GoogleAdsClient

        credentials = {
            "developer_token": GOOGLE_ADS_DEVELOPER_TOKEN,
            "client_id": GOOGLE_ADS_CLIENT_ID,
            "client_secret": GOOGLE_ADS_CLIENT_SECRET,
            "refresh_token": GOOGLE_ADS_REFRESH_TOKEN,
            "use_proto_plus": True,
        }
        if GOOGLE_ADS_LOGIN_CUSTOMER_ID:
            credentials["login_customer_id"] = GOOGLE_ADS_LOGIN_CUSTOMER_ID

        return GoogleAdsClient.load_from_dict(credentials)
    except ImportError:
        logger.error("google-ads package not installed. Run: pip install google-ads")
        raise


def get_campaign_stats(
    campaign_ids: Optional[List[str]] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[dict]:
    """Pull campaign performance data via GAQL."""
    if date_from is None:
        date_from = date.today() - timedelta(days=1)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Pulling Google Ads stats: {date_from} → {date_to}")

    client = get_google_ads_client()
    ga_service = client.get_service("GoogleAdsService")

    campaign_filter = ""
    if campaign_ids:
        ids_str = ", ".join(campaign_ids)
        campaign_filter = f"AND campaign.id IN ({ids_str})"

    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.ctr,
            metrics.average_cpc,
            metrics.cost_per_conversion,
            metrics.search_impression_share
        FROM campaign
        WHERE segments.date BETWEEN '{date_from}' AND '{date_to}'
            AND campaign.status != 'REMOVED'
            {campaign_filter}
        ORDER BY metrics.cost_micros DESC
    """

    response = ga_service.search(customer_id=GOOGLE_ADS_CUSTOMER_ID, query=query)
    stats = []

    for row in response:
        cost = row.metrics.cost_micros / 1_000_000
        cpa = cost / row.metrics.conversions if row.metrics.conversions > 0 else None
        stats.append({
            "platform": "google_ads",
            "platform_campaign_id": str(row.campaign.id),
            "name": row.campaign.name,
            "status": row.campaign.status.name,
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "cost": cost,
            "conversions": row.metrics.conversions,
            "ctr": row.metrics.ctr,
            "avg_cpc": row.metrics.average_cpc / 1_000_000,
            "cpa": cpa,
            "impression_share": row.metrics.search_impression_share,
        })

    logger.info(f"Google Ads: got {len(stats)} campaign stat rows")
    return stats


def get_search_query_report(
    campaign_ids: Optional[List[str]] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_clicks: int = 1,
) -> List[dict]:
    """Pull search terms (SQR) from Google Ads."""
    if date_from is None:
        date_from = date.today() - timedelta(days=7)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Pulling Google Ads SQR: {date_from} → {date_to}")

    client = get_google_ads_client()
    ga_service = client.get_service("GoogleAdsService")

    campaign_filter = ""
    if campaign_ids:
        ids_str = ", ".join(campaign_ids)
        campaign_filter = f"AND campaign.id IN ({ids_str})"

    query = f"""
        SELECT
            search_term_view.search_term,
            search_term_view.status,
            campaign.id,
            campaign.name,
            ad_group.id,
            ad_group.name,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions
        FROM search_term_view
        WHERE segments.date BETWEEN '{date_from}' AND '{date_to}'
            AND metrics.clicks >= {min_clicks}
            AND search_term_view.status != 'ADDED_EXCLUDED'
            {campaign_filter}
        ORDER BY metrics.clicks DESC
        LIMIT 2000
    """

    response = ga_service.search(customer_id=GOOGLE_ADS_CUSTOMER_ID, query=query)
    terms = []

    for row in response:
        terms.append({
            "platform": "google_ads",
            "term": row.search_term_view.search_term,
            "campaign_id": str(row.campaign.id),
            "campaign_name": row.campaign.name,
            "ad_group_id": str(row.ad_group.id),
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "cost": row.metrics.cost_micros / 1_000_000,
            "conversions": row.metrics.conversions,
        })

    logger.info(f"Google Ads SQR: {len(terms)} search terms")
    return terms


def add_campaign_negative_keywords(
    campaign_id: str,
    keywords: List[str],
    match_type: str = "BROAD",
) -> dict:
    """
    Add campaign-level negative keywords to a Google Ads campaign.
    match_type: 'BROAD', 'PHRASE', 'EXACT'
    """
    logger.info(f"Adding {len(keywords)} negatives to Google Ads campaign {campaign_id}")

    client = get_google_ads_client()
    campaign_criterion_service = client.get_service("CampaignCriterionService")
    campaign_criterion_operation = client.get_type("CampaignCriterionOperation")

    operations = []
    for kw in keywords:
        operation = campaign_criterion_operation()
        criterion = operation.create
        criterion.campaign = client.get_service("GoogleAdsService").campaign_path(
            GOOGLE_ADS_CUSTOMER_ID, campaign_id
        )
        criterion.negative = True
        criterion.keyword.text = kw
        criterion.keyword.match_type = getattr(
            client.enums.KeywordMatchTypeEnum.KeywordMatchType, match_type
        )
        operations.append(operation)

    try:
        response = campaign_criterion_service.mutate_campaign_criteria(
            customer_id=GOOGLE_ADS_CUSTOMER_ID,
            operations=operations,
        )
        added = len(response.results)
        logger.info(f"Google Ads: added {added} negative keywords to campaign {campaign_id}")

        # Log to PostgreSQL
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                for kw in keywords:
                    cur.execute(
                        """INSERT INTO negative_keywords
                           (platform, keyword, match_type, added_by)
                           VALUES ('google_ads', %s, %s, 'auto_claude')
                           ON CONFLICT DO NOTHING""",
                        (kw, match_type.lower()),
                    )

        return {"success": added, "failed": 0}

    except Exception as e:
        logger.error(f"Google Ads negative keyword error: {e}")
        return {"success": 0, "failed": len(keywords), "error": str(e)}


def upload_offline_conversion(
    gclid: str,
    conversion_action_id: str,
    conversion_time: datetime,
    conversion_value: float = 0.0,
    currency_code: str = "USD",
) -> dict:
    """
    Upload offline conversion to Google Ads (for CRM-based attribution).
    Call this when HubSpot deal is "Closed Won" and gclid is available.
    """
    logger.info(f"Uploading Google Ads offline conversion: gclid={gclid[:10]}..., value={conversion_value}")

    client = get_google_ads_client()
    conversion_upload_service = client.get_service("ConversionUploadService")
    conversion_action_service = client.get_service("ConversionActionService")

    click_conversion = client.get_type("ClickConversion")
    click_conversion.gclid = gclid
    click_conversion.conversion_action = conversion_action_service.conversion_action_path(
        GOOGLE_ADS_CUSTOMER_ID, conversion_action_id
    )
    click_conversion.conversion_date_time = conversion_time.strftime("%Y-%m-%d %H:%M:%S+00:00")
    click_conversion.conversion_value = conversion_value
    click_conversion.currency_code = currency_code

    try:
        response = conversion_upload_service.upload_click_conversions(
            customer_id=GOOGLE_ADS_CUSTOMER_ID,
            conversions=[click_conversion],
            partial_failure=True,
        )

        if response.partial_failure_error:
            logger.warning(f"Partial failure: {response.partial_failure_error.message}")
            return {"status": "partial_failure", "error": response.partial_failure_error.message}

        logger.info(f"Offline conversion uploaded successfully: gclid={gclid[:10]}...")
        return {"status": "success", "gclid": gclid}

    except Exception as e:
        logger.error(f"Google Ads offline conversion upload failed: {e}")
        return {"status": "failed", "error": str(e)}


def test_connection() -> bool:
    """Test Google Ads API connection."""
    try:
        client = get_google_ads_client()
        ga_service = client.get_service("GoogleAdsService")
        response = ga_service.search(
            customer_id=GOOGLE_ADS_CUSTOMER_ID,
            query="SELECT customer.id, customer.descriptive_name FROM customer LIMIT 1",
        )
        for row in response:
            logger.info(f"Google Ads connection OK. Account: {row.customer.descriptive_name}")
        return True
    except Exception as e:
        logger.error(f"Google Ads connection failed: {e}")
        return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Google Ads API Client")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--sqr", action="store_true")
    parser.add_argument("--campaign-ids")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        exit(0 if ok else 1)

    if args.sqr:
        campaign_ids = None
        if args.campaign_ids:
            campaign_ids = [c.strip() for c in args.campaign_ids.split(",")]
        date_from = date.today() - timedelta(days=args.days)
        terms = get_search_query_report(campaign_ids, date_from)
        output = json.dumps(terms, ensure_ascii=False, indent=2)
        if args.output == "-":
            print(output)
        else:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
