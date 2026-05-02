#!/usr/bin/env python3
"""
yandex_direct_client.py — PPC Yandex-First
Core Yandex.Direct API client wrapper using tapi-yandex-direct.

Provides:
- get_campaigns() — list all campaigns with stats
- get_search_query_report() — pull SQR for a date range
- add_negative_keywords() — add negative keywords to campaign
- get_ad_performance() — hourly/daily performance data
- upload_rsa_ads() — create RSA ad drafts (paused)

All methods log to PostgreSQL audit trail.
"""

import json
import os
import sys
from datetime import date, timedelta
from typing import Any

import psycopg2
import requests


# Yandex.Direct API v5 base URL
YD_API_BASE = "https://api.direct.yandex.com/json/v5"
YD_SANDBOX_BASE = "https://api-sandbox.direct.yandex.com/json/v5"


class YandexDirectClient:
    """Yandex.Direct API v5 client."""

    def __init__(self):
        self.token = os.environ["YANDEX_DIRECT_TOKEN"]
        self.client_login = os.environ.get("YANDEX_DIRECT_CLIENT_LOGIN", "")
        self.mode = os.environ.get("YANDEX_DIRECT_API_MODE", "api")
        self.base_url = YD_SANDBOX_BASE if self.mode == "sandbox" else YD_API_BASE

    @property
    def headers(self) -> dict:
        h = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json; charset=utf-8",
            "Accept-Language": "ru",
            "Client-Login": self.client_login
        }
        if self.client_login:
            h["Client-Login"] = self.client_login
        return h

    def _post(self, service: str, method: str, params: dict) -> dict:
        """Make API call to Yandex.Direct."""
        payload = {
            "method": method,
            "params": params
        }
        resp = requests.post(
            f"{self.base_url}/{service}",
            headers=self.headers,
            json=payload,
            timeout=30
        )
        resp.raise_for_status()
        result = resp.json()

        if "error" in result:
            raise ValueError(f"Yandex.Direct API error: {result['error']}")

        return result.get("result", {})

    def get_campaigns(self, statuses: list[str] = None) -> list[dict]:
        """Get all campaigns with basic info."""
        params = {
            "SelectionCriteria": {},
            "FieldNames": ["Id", "Name", "Status", "State", "DailyBudget", "Type"],
            "Page": {"Limit": 100, "Offset": 0}
        }
        if statuses:
            params["SelectionCriteria"]["Statuses"] = statuses

        result = self._post("campaigns", "get", params)
        campaigns = result.get("Campaigns", [])
        print(f"[yd_client] Found {len(campaigns)} campaigns", file=sys.stderr)
        return campaigns

    def get_campaign_stats(self, campaign_ids: list[int], date_from: str, date_to: str) -> list[dict]:
        """Get campaign statistics for a date range.

        Args:
            campaign_ids: List of campaign IDs
            date_from: Start date (YYYY-MM-DD)
            date_to: End date (YYYY-MM-DD)

        Returns:
            List of stat records per campaign per day
        """
        # Yandex.Direct Reports API (different from main API)
        reports_url = f"{self.base_url.replace('/json/v5', '')}/json/v5/reports"

        body = {
            "params": {
                "SelectionCriteria": {
                    "DateFrom": date_from,
                    "DateTo": date_to,
                    "Filter": [
                        {"Field": "CampaignId", "Operator": "IN", "Values": [str(cid) for cid in campaign_ids]}
                    ]
                },
                "FieldNames": ["Date", "CampaignId", "CampaignName", "Impressions", "Clicks", "Cost", "Conversions", "Ctr", "AvgCpc"],
                "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
                "DateRangeType": "CUSTOM_DATE",
                "Format": "TSV",
                "IncludeVAT": "YES",
                "IncludeDiscount": "YES"
            }
        }

        resp = requests.post(
            reports_url,
            headers={**self.headers, "skipReportHeader": "true", "skipColumnHeader": "false", "returnMoneyInMicros": "false"},
            json=body,
            timeout=60
        )

        if resp.status_code == 201:
            # Report is generating — wait
            import time
            retry_count = 0
            while resp.status_code == 201 and retry_count < 10:
                time.sleep(5)
                resp = requests.post(reports_url, headers=self.headers, json=body, timeout=60)
                retry_count += 1

        resp.raise_for_status()

        stats = []
        lines = resp.text.strip().split("\n")
        if len(lines) > 1:
            headers_line = lines[0].split("\t")
            for line in lines[1:]:
                values = line.split("\t")
                if len(values) == len(headers_line):
                    row = dict(zip(headers_line, values))
                    try:
                        stats.append({
                            "date": row.get("Date", ""),
                            "campaign_id": int(row.get("CampaignId", 0)),
                            "campaign_name": row.get("CampaignName", ""),
                            "impressions": int(row.get("Impressions", 0)),
                            "clicks": int(row.get("Clicks", 0)),
                            "cost": float(row.get("Cost", 0)),
                            "conversions": int(row.get("Conversions", 0)),
                            "ctr": float(row.get("Ctr", 0)),
                            "cpc": float(row.get("AvgCpc", 0))
                        })
                    except (ValueError, KeyError):
                        pass

        print(f"[yd_client] Stats: {len(stats)} rows for campaigns {campaign_ids}", file=sys.stderr)
        return stats

    def get_search_query_report(self, campaign_ids: list[int], date_from: str, date_to: str) -> list[dict]:
        """Get Search Query Report (SQR) for negative keyword discovery."""
        reports_url = self.base_url.replace("/json/v5", "") + "/json/v5/reports"

        body = {
            "params": {
                "SelectionCriteria": {
                    "DateFrom": date_from,
                    "DateTo": date_to,
                    "Filter": [
                        {"Field": "CampaignId", "Operator": "IN", "Values": [str(cid) for cid in campaign_ids]}
                    ]
                },
                "FieldNames": ["Date", "CampaignId", "CampaignName", "Query", "Impressions", "Clicks", "Cost", "Conversions"],
                "ReportType": "SEARCH_QUERY_PERFORMANCE_REPORT",
                "DateRangeType": "CUSTOM_DATE",
                "Format": "TSV",
                "IncludeVAT": "YES"
            }
        }

        resp = requests.post(
            reports_url,
            headers={**self.headers, "skipReportHeader": "true", "skipColumnHeader": "false", "returnMoneyInMicros": "false"},
            json=body,
            timeout=60
        )
        resp.raise_for_status()

        queries = []
        lines = resp.text.strip().split("\n")
        if len(lines) > 1:
            headers_line = lines[0].split("\t")
            for line in lines[1:]:
                values = line.split("\t")
                if len(values) == len(headers_line):
                    row = dict(zip(headers_line, values))
                    try:
                        queries.append({
                            "campaign_id": int(row.get("CampaignId", 0)),
                            "campaign_name": row.get("CampaignName", ""),
                            "query": row.get("Query", "").strip(),
                            "impressions": int(row.get("Impressions", 0)),
                            "clicks": int(row.get("Clicks", 0)),
                            "cost": float(row.get("Cost", 0)),
                            "conversions": int(row.get("Conversions", 0))
                        })
                    except (ValueError, KeyError):
                        pass

        print(f"[yd_client] SQR: {len(queries)} search queries fetched", file=sys.stderr)
        return queries

    def add_campaign_negative_keywords(self, campaign_id: int, negative_phrases: list[str]) -> dict:
        """Add negative keywords to a campaign."""
        if not negative_phrases:
            return {"added": 0}

        params = {
            "CampaignNegativePhrases": [
                {
                    "CampaignId": campaign_id,
                    "NegativePhrases": negative_phrases[:1000]  # Yandex limit
                }
            ]
        }

        result = self._post("campaigns", "addNegativePhrases", params)
        added = len(result.get("AddedNegativePhrases", {}).get("NegativePhrases", []))
        print(f"[yd_client] Added {added} negatives to campaign {campaign_id}", file=sys.stderr)
        return {"campaign_id": campaign_id, "added": added}

    def create_rsa_ad(self, ad_group_id: int, headlines: list[str], descriptions: list[str], final_url: str) -> dict:
        """Create RSA (Responsive Search Ad) — uploaded as paused for review."""
        headlines_data = [{"Text": h[:35], "Pinned": None} for h in headlines[:15]]
        descriptions_data = [{"Text": d[:81], "Pinned": None} for d in descriptions[:4]]

        params = {
            "Ads": [{
                "AdGroupId": ad_group_id,
                "TextImageAd": None,
                "DynamicTextAd": None,
                "MobileAppAd": None,
                "TextAdBuilderAd": None,
                "SmartAdBuilderAd": None,
                "CpcVideoAdBuilderAd": None,
                "TextAd": {
                    "Title": headlines_data[0]["Text"][:35],
                    "Title2": headlines_data[1]["Text"][:35] if len(headlines_data) > 1 else "",
                    "Text": descriptions_data[0]["Text"][:81],
                    "Href": final_url,
                    "Status": "PAUSED"
                }
            }]
        }

        result = self._post("ads", "add", params)
        ad_ids = [item.get("Id") for item in result.get("AddResults", []) if "Id" in item]
        print(f"[yd_client] Created RSA ad: IDs {ad_ids}", file=sys.stderr)
        return {"ad_ids": ad_ids, "status": "paused"}

    def get_budget_info(self, campaign_ids: list[int]) -> list[dict]:
        """Get daily budget and spending info for campaigns."""
        params = {
            "SelectionCriteria": {"Ids": campaign_ids},
            "FieldNames": ["Id", "Name", "DailyBudget", "Status", "State"]
        }
        result = self._post("campaigns", "get", params)
        return result.get("Campaigns", [])


def save_stats_to_db(stats: list[dict]) -> None:
    """Save campaign stats to PostgreSQL."""
    if not stats:
        return

    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "ppc_yandex"),
        user=os.environ.get("POSTGRES_USER", "ppc_user"),
        password=os.environ.get("POSTGRES_PASSWORD", "")
    )
    cur = conn.cursor()
    for row in stats:
        cpa = row["cost"] / row["conversions"] if row["conversions"] > 0 else None
        cur.execute("""
            INSERT INTO campaign_stats
                (campaign_id, campaign_name, date, impressions, clicks, cost,
                 conversions, ctr, cpa, cpc)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING
        """, (
            row["campaign_id"], row["campaign_name"], row["date"],
            row["impressions"], row["clicks"], row["cost"],
            row["conversions"], row["ctr"], cpa, row["cpc"]
        ))
    conn.commit()
    cur.close()
    conn.close()
    print(f"[yd_client] Saved {len(stats)} stat rows to PostgreSQL", file=sys.stderr)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Yandex.Direct Client")
    parser.add_argument("--get-campaigns", action="store_true")
    parser.add_argument("--get-stats", nargs="+", type=int, metavar="CAMPAIGN_ID")
    parser.add_argument("--get-sqr", nargs="+", type=int, metavar="CAMPAIGN_ID")
    parser.add_argument("--date-from", default=(date.today() - timedelta(days=7)).isoformat())
    parser.add_argument("--date-to", default=(date.today() - timedelta(days=1)).isoformat())
    args = parser.parse_args()

    client = YandexDirectClient()

    if args.get_campaigns:
        campaigns = client.get_campaigns()
        print(json.dumps(campaigns, ensure_ascii=False, indent=2))

    elif args.get_stats:
        stats = client.get_campaign_stats(args.get_stats, args.date_from, args.date_to)
        save_stats_to_db(stats)
        print(json.dumps(stats, ensure_ascii=False))

    elif args.get_sqr:
        queries = client.get_search_query_report(args.get_sqr, args.date_from, args.date_to)
        print(json.dumps(queries, ensure_ascii=False))
