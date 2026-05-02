"""
Google Ads API Client
Official google-ads-python v30 wrapper.
Handles: campaign stats, search query report, negative keywords, offline conversions, RSA upload.
"""

import os
import json
import logging
from datetime import date, timedelta
from typing import Optional, List
import psycopg2
from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException

logging.basicConfig(level=logging.INFO, format="%(asctime)s [GOOGLE_ADS] %(message)s")
logger = logging.getLogger(__name__)

GOOGLE_ADS_DEVELOPER_TOKEN = os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"]
GOOGLE_ADS_CLIENT_ID = os.environ["GOOGLE_ADS_CLIENT_ID"]
GOOGLE_ADS_CLIENT_SECRET = os.environ["GOOGLE_ADS_CLIENT_SECRET"]
GOOGLE_ADS_REFRESH_TOKEN = os.environ["GOOGLE_ADS_REFRESH_TOKEN"]
GOOGLE_ADS_LOGIN_CUSTOMER_ID = os.environ["GOOGLE_ADS_LOGIN_CUSTOMER_ID"]
CUSTOMER_IDS = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]
CONVERSION_ACTION_ID = os.getenv("GOOGLE_ADS_CONVERSION_ACTION_ID", "")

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


def _build_client() -> GoogleAdsClient:
    """Build Google Ads API client from environment variables."""
    config = {
        "developer_token": GOOGLE_ADS_DEVELOPER_TOKEN,
        "client_id": GOOGLE_ADS_CLIENT_ID,
        "client_secret": GOOGLE_ADS_CLIENT_SECRET,
        "refresh_token": GOOGLE_ADS_REFRESH_TOKEN,
        "login_customer_id": GOOGLE_ADS_LOGIN_CUSTOMER_ID,
        "use_proto_plus": True,
    }
    return GoogleAdsClient.load_from_dict(config)


def get_campaign_stats(
    customer_id: str,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[dict]:
    """
    Pull campaign statistics for date range.
    Returns list of campaign stat dicts.
    """
    if date_from is None:
        date_from = date.today() - timedelta(days=1)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Google Ads: pulling stats for customer {customer_id}, "
                f"{date_from} → {date_to}")

    client = _build_client()
    ga_service = client.get_service("GoogleAdsService")

    query = f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            campaign.advertising_channel_type,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value,
            metrics.average_cpc,
            metrics.ctr,
            metrics.cost_per_conversion,
            metrics.search_impression_share
        FROM campaign
        WHERE segments.date BETWEEN '{date_from.strftime("%Y-%m-%d")}' AND '{date_to.strftime("%Y-%m-%d")}'
          AND campaign.status = 'ENABLED'
        ORDER BY metrics.cost_micros DESC
        LIMIT 100
    """

    stream = ga_service.search_stream(customer_id=customer_id, query=query)
    stats = []

    try:
        for batch in stream:
            for row in batch.results:
                campaign = row.campaign
                metrics = row.metrics
                cost = metrics.cost_micros / 1_000_000  # micros → currency units

                stat = {
                    "platform": "google_ads",
                    "platform_campaign_id": str(campaign.id),
                    "campaign_name": campaign.name,
                    "stat_date": date_from.isoformat(),
                    "impressions": metrics.impressions,
                    "clicks": metrics.clicks,
                    "cost": round(cost, 2),
                    "conversions": metrics.conversions,
                    "conversion_value": round(metrics.conversions_value, 2),
                    "ctr": round(metrics.ctr, 6),
                    "avg_cpc": round(metrics.average_cpc / 1_000_000, 2),
                    "cpa": round(metrics.cost_per_conversion / 1_000_000, 2) if metrics.conversions > 0 else None,
                    "impression_share": round(metrics.search_impression_share, 4),
                }
                stats.append(stat)

        logger.info(f"Google Ads: {len(stats)} campaign stat rows")
        _save_stats_to_db(stats)
        return stats

    except GoogleAdsException as ex:
        logger.error(f"Google Ads API error: {ex.error.code().name}")
        for error in ex.failure.errors:
            logger.error(f"  Error: {error.message}")
        return []


def _save_stats_to_db(stats: List[dict]) -> None:
    """Upsert campaign stats to PostgreSQL."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            for stat in stats:
                cur.execute(
                    """INSERT INTO campaign_stats
                       (platform, platform_campaign_id, stat_date, impressions, clicks, cost,
                        conversions, conversion_value, ctr, avg_cpc, cpa, impression_share)
                       VALUES (%(platform)s, %(platform_campaign_id)s, %(stat_date)s,
                               %(impressions)s, %(clicks)s, %(cost)s, %(conversions)s,
                               %(conversion_value)s, %(ctr)s, %(avg_cpc)s, %(cpa)s, %(impression_share)s)
                       ON CONFLICT (platform, platform_campaign_id, stat_date)
                       DO UPDATE SET
                           impressions = EXCLUDED.impressions,
                           clicks = EXCLUDED.clicks,
                           cost = EXCLUDED.cost,
                           conversions = EXCLUDED.conversions,
                           cpa = EXCLUDED.cpa,
                           fetched_at = NOW()""",
                    stat,
                )


def get_search_query_report(
    customer_id: str,
    campaign_ids: Optional[List[str]] = None,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    min_clicks: int = 1,
) -> List[dict]:
    """
    Pull search term (search query) report from Google Ads.
    Returns terms with clicks >= min_clicks.
    """
    if date_from is None:
        date_from = date.today() - timedelta(days=7)
    if date_to is None:
        date_to = date.today() - timedelta(days=1)

    logger.info(f"Google Ads SQR: customer {customer_id}, {date_from} → {date_to}")

    client = _build_client()
    ga_service = client.get_service("GoogleAdsService")

    campaign_filter = ""
    if campaign_ids:
        ids_str = ", ".join(campaign_ids)
        campaign_filter = f"AND campaign.id IN ({ids_str})"

    query = f"""
        SELECT
            search_term_view.search_term,
            campaign.id,
            campaign.name,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.cost_per_conversion,
            search_term_view.status
        FROM search_term_view
        WHERE segments.date BETWEEN '{date_from.strftime("%Y-%m-%d")}' AND '{date_to.strftime("%Y-%m-%d")}'
          AND metrics.clicks >= {min_clicks}
          AND search_term_view.status = 'ADDED'
          {campaign_filter}
        ORDER BY metrics.clicks DESC
        LIMIT 500
    """

    stream = ga_service.search_stream(customer_id=customer_id, query=query)
    terms = []

    try:
        for batch in stream:
            for row in batch.results:
                term = {
                    "platform": "google_ads",
                    "platform_campaign_id": str(row.campaign.id),
                    "term": row.search_term_view.search_term,
                    "impressions": row.metrics.impressions,
                    "clicks": row.metrics.clicks,
                    "cost": round(row.metrics.cost_micros / 1_000_000, 2),
                    "conversions": row.metrics.conversions,
                    "cpa": round(row.metrics.cost_per_conversion / 1_000_000, 2)
                           if row.metrics.conversions > 0 else None,
                    "date_from": date_from.isoformat(),
                    "date_to": date_to.isoformat(),
                }
                terms.append(term)

        logger.info(f"Google Ads SQR: {len(terms)} search terms")
        return terms

    except GoogleAdsException as ex:
        logger.error(f"Google Ads SQR error: {ex.error.code().name}")
        return []


def add_negative_keywords(
    customer_id: str,
    campaign_id: str,
    keywords: List[str],
    match_type: str = "broad",
) -> dict:
    """
    Add negative keywords to a campaign-level negative keyword list.
    match_type: 'broad', 'phrase', 'exact'
    """
    logger.info(f"Google Ads: adding {len(keywords)} negatives to campaign {campaign_id}")

    client = _build_client()
    campaign_criterion_service = client.get_service("CampaignCriterionService")
    campaign_resource_name = client.get_service("CampaignService").campaign_path(
        customer_id, campaign_id
    )

    match_type_map = {
        "broad": client.enums.KeywordMatchTypeEnum.BROAD,
        "phrase": client.enums.KeywordMatchTypeEnum.PHRASE,
        "exact": client.enums.KeywordMatchTypeEnum.EXACT,
    }

    operations = []
    for kw in keywords:
        operation = client.get_type("CampaignCriterionOperation")
        criterion = operation.create
        criterion.campaign = campaign_resource_name
        criterion.negative = True
        criterion.keyword.text = kw
        criterion.keyword.match_type = match_type_map.get(match_type, client.enums.KeywordMatchTypeEnum.BROAD)
        operations.append(operation)

    if not operations:
        return {"success": 0, "failed": 0}

    results = {"success": 0, "failed": 0, "errors": []}

    try:
        response = campaign_criterion_service.mutate_campaign_criteria(
            customer_id=customer_id,
            operations=operations,
            partial_failure=True,
        )
        results["success"] = len(response.results)

        # Log to PostgreSQL
        with get_db_conn() as conn:
            with conn.cursor() as cur:
                for kw in keywords:
                    cur.execute(
                        """INSERT INTO negative_keywords
                           (platform, platform_campaign_id, keyword, match_type, added_by, platform_confirmed)
                           VALUES ('google_ads', %s, %s, %s, 'auto_claude', TRUE)
                           ON CONFLICT (platform, platform_campaign_id, keyword, match_type) DO NOTHING""",
                        (campaign_id, kw, match_type),
                    )

    except GoogleAdsException as ex:
        logger.error(f"Google Ads negative keyword error: {ex.error.code().name}")
        results["failed"] = len(keywords)
        results["errors"].append(str(ex.error.code().name))

    logger.info(f"Google Ads negatives: {results['success']} added, {results['failed']} failed")
    return results


def upload_offline_conversion(
    customer_id: str,
    gclid: str,
    conversion_action_id: str,
    conversion_value: float,
    conversion_date_time: str,
    currency_code: str = "RUB",
) -> bool:
    """
    Upload offline conversion to Google Ads.
    conversion_date_time: "2026-01-15 14:30:00+03:00" (must be within 90 days of click)
    """
    logger.info(f"Google Ads: uploading offline conversion gclid={gclid[:20]}..., value={conversion_value}")

    client = _build_client()
    conversion_upload_service = client.get_service("ConversionUploadService")

    click_conversion = client.get_type("ClickConversion")
    click_conversion.gclid = gclid
    click_conversion.conversion_action = client.get_service("ConversionActionService").conversion_action_path(
        customer_id, conversion_action_id
    )
    click_conversion.conversion_date_time = conversion_date_time
    click_conversion.conversion_value = conversion_value
    click_conversion.currency_code = currency_code

    try:
        response = conversion_upload_service.upload_click_conversions(
            customer_id=customer_id,
            conversions=[click_conversion],
            partial_failure=True,
        )
        if response.results:
            logger.info(f"Google Ads offline conversion uploaded: {gclid[:20]}...")
            return True
        else:
            logger.warning(f"Google Ads offline conversion upload returned no results")
            return False

    except GoogleAdsException as ex:
        logger.error(f"Google Ads offline conversion error: {ex.error.code().name}")
        return False


def create_responsive_search_ad(
    customer_id: str,
    ad_group_id: str,
    headlines: List[str],
    descriptions: List[str],
    final_url: str,
    status: str = "PAUSED",
) -> Optional[str]:
    """
    Create Responsive Search Ad in specified ad group.
    Returns resource name of created ad, or None on failure.
    status: 'PAUSED' (for human review) or 'ENABLED'
    """
    logger.info(f"Google Ads: creating RSA in ad group {ad_group_id}")

    client = _build_client()
    ad_group_ad_service = client.get_service("AdGroupAdService")

    operation = client.get_type("AdGroupAdOperation")
    ad_group_ad = operation.create
    ad_group_ad.ad_group = client.get_service("AdGroupService").ad_group_path(
        customer_id, ad_group_id
    )
    ad_group_ad.status = client.enums.AdGroupAdStatusEnum[status]

    rsa = ad_group_ad.ad.responsive_search_ad
    rsa.final_urls.append(final_url)

    # Add headlines (max 15 for RSA)
    for i, headline_text in enumerate(headlines[:15]):
        headline = client.get_type("AdTextAsset")
        headline.text = headline_text[:30]  # Google Ads headline limit: 30 chars
        if i < 3:
            headline.pinned_field = client.enums.ServedAssetFieldTypeEnum.HEADLINE_1 + i
        rsa.headlines.append(headline)

    # Add descriptions (max 4 for RSA)
    for i, desc_text in enumerate(descriptions[:4]):
        description = client.get_type("AdTextAsset")
        description.text = desc_text[:90]  # Google Ads description limit: 90 chars
        rsa.descriptions.append(description)

    try:
        response = ad_group_ad_service.mutate_ad_group_ads(
            customer_id=customer_id,
            operations=[operation],
        )
        resource_name = response.results[0].resource_name
        logger.info(f"Google Ads RSA created: {resource_name}")
        return resource_name

    except GoogleAdsException as ex:
        logger.error(f"Google Ads RSA creation error: {ex.error.code().name}")
        for error in ex.failure.errors:
            logger.error(f"  Error: {error.message}")
        return None


def test_connection() -> bool:
    """Test Google Ads API connection."""
    try:
        client = _build_client()
        ga_service = client.get_service("GoogleAdsService")

        customer_id = CUSTOMER_IDS[0] if CUSTOMER_IDS else GOOGLE_ADS_LOGIN_CUSTOMER_ID

        query = "SELECT customer.id, customer.descriptive_name FROM customer LIMIT 1"
        stream = ga_service.search_stream(customer_id=customer_id, query=query)

        for batch in stream:
            for row in batch.results:
                logger.info(f"Google Ads OK: {row.customer.descriptive_name} (ID: {row.customer.id})")
                return True
        return False

    except Exception as e:
        logger.error(f"Google Ads connection failed: {e}")
        return False


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="Google Ads API Client")
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--sqr", action="store_true", help="Pull search query report")
    parser.add_argument("--stats", action="store_true", help="Pull campaign stats")
    parser.add_argument("--customer-id")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    if args.test:
        ok = test_connection()
        sys.exit(0 if ok else 1)

    customer_id = args.customer_id or (CUSTOMER_IDS[0] if CUSTOMER_IDS else "")
    if not customer_id:
        parser.error("--customer-id required or set GOOGLE_ADS_CUSTOMER_IDS in .env")

    date_from = date.today() - timedelta(days=args.days)

    if args.sqr:
        results = get_search_query_report(customer_id, date_from=date_from)
    elif args.stats:
        results = get_campaign_stats(customer_id, date_from=date_from)
    else:
        parser.print_help()
        sys.exit(1)

    output = json.dumps(results, default=str, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
