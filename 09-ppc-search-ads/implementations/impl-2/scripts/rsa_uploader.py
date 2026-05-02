"""
RSA Uploader
Fetches approved copy from PostgreSQL and uploads as PAUSED ads to Google Ads and Yandex.Direct.
Human reviews paused ads in the platform UI and enables the best performers.
"""

import os
import json
import logging
from typing import List, Optional
import psycopg2
import httpx

logging.basicConfig(level=logging.INFO, format="%(asctime)s [RSA_UPLOADER] %(message)s")
logger = logging.getLogger(__name__)

GOOGLE_ADS_CUSTOMER_IDS = [c.strip() for c in os.getenv("GOOGLE_ADS_CUSTOMER_IDS", "").split(",") if c.strip()]
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_CHANNEL_COPY = os.getenv("SLACK_CHANNEL_COPY", "#ppc-copy-review")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "ppc_pipeline")
POSTGRES_USER = os.getenv("POSTGRES_USER", "ppc")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "changeme")

YANDEX_DIRECT_TOKEN = os.getenv("YANDEX_DIRECT_TOKEN", "")
YANDEX_DIRECT_LOGIN = os.getenv("YANDEX_DIRECT_LOGIN", "")
YD_API_BASE = "https://api.direct.yandex.com/json/v5"


def get_db_conn():
    return psycopg2.connect(
        host=POSTGRES_HOST, port=POSTGRES_PORT, dbname=POSTGRES_DB,
        user=POSTGRES_USER, password=POSTGRES_PASSWORD,
    )


def get_pending_copy(platform: str = None) -> List[dict]:
    """Fetch copy variants with status 'pending_review' or 'approved'."""
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            if platform:
                cur.execute(
                    """SELECT id, platform, persona, headline_1, headline_2, headline_3,
                              headline_4, headline_5, description_1, description_2,
                              description_3, description_4, status
                       FROM rsa_copy
                       WHERE status IN ('pending_review', 'approved') AND platform = %s
                       ORDER BY generated_at DESC""",
                    (platform,),
                )
            else:
                cur.execute(
                    """SELECT id, platform, persona, headline_1, headline_2, headline_3,
                              headline_4, headline_5, description_1, description_2,
                              description_3, description_4, status
                       FROM rsa_copy
                       WHERE status IN ('pending_review', 'approved')
                       ORDER BY generated_at DESC""",
                )

            columns = [d[0] for d in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]


def _mark_uploaded(record_id: int, platform_ad_id: str) -> None:
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE rsa_copy
                   SET status = 'uploaded', platform_ad_id = %s, uploaded_at = NOW()
                   WHERE id = %s""",
                (platform_ad_id, record_id),
            )


def upload_to_google_ads(
    variant: dict,
    customer_id: str,
    ad_group_id: str,
    final_url: str,
) -> Optional[str]:
    """Upload RSA copy as paused ad to Google Ads."""
    from scripts.google_ads_client import create_responsive_search_ad

    headlines = [
        v for v in [
            variant.get("headline_1"), variant.get("headline_2"), variant.get("headline_3"),
            variant.get("headline_4"), variant.get("headline_5"),
        ] if v
    ]
    descriptions = [
        v for v in [
            variant.get("description_1"), variant.get("description_2"),
            variant.get("description_3"), variant.get("description_4"),
        ] if v
    ]

    resource_name = create_responsive_search_ad(
        customer_id=customer_id,
        ad_group_id=ad_group_id,
        headlines=headlines,
        descriptions=descriptions,
        final_url=final_url,
        status="PAUSED",
    )

    return resource_name


def upload_to_yandex_direct(
    variant: dict,
    ad_group_id: str,
    final_url: str,
) -> Optional[str]:
    """
    Upload RSA-equivalent to Yandex.Direct as paused ad.
    Yandex.Direct uses "Text Ad" format — headline1 (35) + headline2 (30) + description (81).
    """
    headline1 = (variant.get("headline_1") or "")[:35]
    headline2 = (variant.get("headline_2") or "")[:30]
    description = (variant.get("description_1") or "")[:81]

    if not headline1 or not description:
        logger.warning(f"RSA variant {variant['id']} missing required fields for Yandex")
        return None

    payload = {
        "method": "add",
        "params": {
            "Ads": [{
                "AdGroupId": int(ad_group_id),
                "TextAd": {
                    "Title": headline1,
                    "Title2": headline2,
                    "Text": description,
                    "Href": final_url,
                    "Mobile": "NO",
                },
            }]
        }
    }

    headers = {
        "Authorization": f"Bearer {YANDEX_DIRECT_TOKEN}",
        "Client-Login": YANDEX_DIRECT_LOGIN,
        "Content-Type": "application/json; charset=utf-8",
    }

    with httpx.Client(timeout=20) as client:
        resp = client.post(f"{YD_API_BASE}/ads", headers=headers, json=payload)

    if resp.status_code != 200:
        logger.error(f"Yandex.Direct ad upload failed: {resp.status_code}")
        return None

    result = resp.json().get("result", {})
    added = result.get("AddResults", [{}])[0]
    ad_id = str(added.get("Id", ""))

    if ad_id:
        logger.info(f"Yandex.Direct ad created: ID {ad_id} (status: draft/paused)")
        return ad_id
    return None


def upload_all_pending(
    platform: str = None,
    google_customer_id: str = None,
    google_ad_group_id: str = None,
    yandex_ad_group_id: str = None,
    final_url: str = None,
    dry_run: bool = False,
) -> dict:
    """
    Upload all pending RSA copy to respective platforms as paused ads.
    Returns summary of uploads.
    """
    pending = get_pending_copy(platform)
    logger.info(f"RSA Uploader: {len(pending)} variants to upload")

    results = {"uploaded_google": 0, "uploaded_yandex": 0, "failed": 0}

    for variant in pending:
        p = variant["platform"]

        if p == "google" and google_customer_id and google_ad_group_id:
            if dry_run:
                logger.info(f"[DRY RUN] Would upload Google RSA: {variant['persona']}")
                results["uploaded_google"] += 1
            else:
                resource_name = upload_to_google_ads(
                    variant, google_customer_id, google_ad_group_id,
                    final_url or "https://example.com"
                )
                if resource_name:
                    _mark_uploaded(variant["id"], resource_name)
                    results["uploaded_google"] += 1
                else:
                    results["failed"] += 1

        elif p == "yandex" and yandex_ad_group_id:
            if dry_run:
                logger.info(f"[DRY RUN] Would upload Yandex ad: {variant['persona']}")
                results["uploaded_yandex"] += 1
            else:
                ad_id = upload_to_yandex_direct(
                    variant, yandex_ad_group_id, final_url or "https://example.com"
                )
                if ad_id:
                    _mark_uploaded(variant["id"], ad_id)
                    results["uploaded_yandex"] += 1
                else:
                    results["failed"] += 1

    # Slack notification
    if SLACK_WEBHOOK_URL:
        lines = [
            "*📤 RSA Copy Uploaded*",
            f"  Google Ads (paused): {results['uploaded_google']} ads",
            f"  Yandex.Direct (paused): {results['uploaded_yandex']} ads",
            f"  Failed: {results['failed']}",
            "",
            "Next step: review paused ads in platform UI and enable best performers.",
        ]
        with httpx.Client(timeout=10) as client:
            client.post(SLACK_WEBHOOK_URL, json={"text": "\n".join(lines), "channel": SLACK_CHANNEL_COPY})

    logger.info(f"RSA upload complete: {results}")
    return results


if __name__ == "__main__":
    import argparse, sys

    parser = argparse.ArgumentParser(description="RSA Uploader — upload paused ads to Google/Yandex")
    parser.add_argument("--platform", choices=["google", "yandex", "both"], default="both")
    parser.add_argument("--google-customer-id")
    parser.add_argument("--google-ad-group-id")
    parser.add_argument("--yandex-ad-group-id")
    parser.add_argument("--final-url", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()

    platform = None if args.platform == "both" else args.platform
    results = upload_all_pending(
        platform=platform,
        google_customer_id=args.google_customer_id or (GOOGLE_ADS_CUSTOMER_IDS[0] if GOOGLE_ADS_CUSTOMER_IDS else None),
        google_ad_group_id=args.google_ad_group_id,
        yandex_ad_group_id=args.yandex_ad_group_id,
        final_url=args.final_url,
        dry_run=args.dry_run,
    )

    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output == "-":
        print(output)
    else:
        with open(args.output, "w") as f:
            f.write(output)
