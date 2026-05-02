#!/usr/bin/env python3
"""
GA4 Property Setup Guide + Verification
Meta + Google Dual System — Attribution Infrastructure
"""

import os
import json
import sys
from pathlib import Path

# Load .env
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


def print_ga4_setup_checklist():
    """Print step-by-step GA4 setup checklist."""
    property_id = os.environ.get("GA4_PROPERTY_ID", "NOT_SET")
    measurement_id = os.environ.get("GA4_MEASUREMENT_ID", "NOT_SET")

    print("""
=== GA4 Setup Checklist ===

STEP 1: Create GA4 Property
  1. Go to analytics.google.com
  2. Admin → Create Property → Choose "Google Analytics 4"
  3. Property name: "B2B Marketing Analytics — [Company Name]"
  4. Industry: Business & Industrial Markets
  5. Business size: 11-100 employees
  6. Save your Property ID (format: 123456789) → add to .env as GA4_PROPERTY_ID
  7. Save Measurement ID (format: G-XXXXXXXXXX) → add to .env as GA4_MEASUREMENT_ID

STEP 2: Connect Data Streams
  A. Website stream:
     - Stream URL: your website URL
     - Enhanced measurement: Enable ALL

  B. Add Google tag (gtag.js) to website:
     Paste before </head>:
     <!-- Google tag (gtag.js) -->
     <script async src="https://www.googletagmanager.com/gtag/js?id={measurement_id}"></script>
     <script>
       window.dataLayer = window.dataLayer || [];
       function gtag(){{dataLayer.push(arguments);}}
       gtag('js', new Date());
       gtag('config', '{measurement_id}');
     </script>

STEP 3: Configure Conversion Events
  In GA4 → Admin → Events → Mark as Conversions:
  - generate_lead (form submission)
  - book_appointment (demo request)
  - contact (contact form)

  Custom events to create (via gtag):
  - "demo_request" with param: value=200
  - "trial_start" with param: value=50

STEP 4: Link GA4 to Google Ads
  - GA4 Admin → Google Ads Links → Link your Google Ads account
  - Enable: "Enable Google Signals"
  - Enable: Import GA4 conversions into Google Ads

STEP 5: Enable Data-Driven Attribution
  - GA4 Admin → Attribution Settings
  - Attribution model: "Data-driven" (requires 400+ conversions/month)
  - Until enough data: use "Last click" as baseline
  - Lookback window: 30 days (acquisition), 7 days (engagement)

STEP 6: Create Service Account for API Access
  1. console.cloud.google.com → IAM → Service Accounts
  2. Create service account: "ga4-api-reader"
  3. Role: "Viewer"
  4. Create JSON key → save as config/ga4-service-account.json
  5. In GA4 Admin → Account Access Management → Add service account email
  6. Role: Viewer

STEP 7: Enable GA4 Data API
  - console.cloud.google.com → APIs → Enable "Google Analytics Data API"

STEP 8: Link HubSpot → GA4 (for CRM attribution)
  Option A: Use GA4's Measurement Protocol
    - Your GCLID is captured in HubSpot when lead submits form
    - Python script uploads conversion with GCLID → Google Ads Enhanced Conversions

  Option B: HubSpot native GA4 integration
    - HubSpot → Settings → Integrations → Google Analytics 4
    - Connect and map HubSpot events to GA4 events

""".format(measurement_id=measurement_id))

    print(f"Current config:")
    print(f"  GA4_PROPERTY_ID: {property_id}")
    print(f"  GA4_MEASUREMENT_ID: {measurement_id}")
    print(f"  Service Account: {os.environ.get('GA4_SERVICE_ACCOUNT_KEY_PATH', 'NOT_SET')}")


def verify_ga4_api():
    """Verify GA4 API connection using service account."""
    key_path = os.environ.get("GA4_SERVICE_ACCOUNT_KEY_PATH", "")
    property_id = os.environ.get("GA4_PROPERTY_ID", "")

    if not key_path or not Path(key_path).exists():
        print("\n  Service account key not found. Set GA4_SERVICE_ACCOUNT_KEY_PATH in .env")
        print("  Expected path:", key_path or "config/ga4-service-account.json")
        return False

    if not property_id:
        print("\n  GA4_PROPERTY_ID not set in .env")
        return False

    try:
        from google.analytics.data_v1beta import BetaAnalyticsDataClient
        from google.analytics.data_v1beta.types import (
            DateRange, Dimension, Metric, RunReportRequest
        )
        from google.oauth2 import service_account

        credentials = service_account.Credentials.from_service_account_file(
            key_path,
            scopes=["https://www.googleapis.com/auth/analytics.readonly"],
        )
        client = BetaAnalyticsDataClient(credentials=credentials)

        request = RunReportRequest(
            property=f"properties/{property_id}",
            date_ranges=[DateRange(start_date="7daysAgo", end_date="today")],
            metrics=[Metric(name="sessions")],
            dimensions=[Dimension(name="date")],
            limit=1,
        )
        response = client.run_report(request)
        sessions = response.rows[0].metric_values[0].value if response.rows else "0"
        print(f"\n  GA4 API: Connected (7-day sessions: {sessions})")
        return True

    except ImportError:
        print("\n  google-analytics-data package not installed. Run: pip install google-analytics-data")
        return False
    except Exception as e:
        print(f"\n  GA4 API error: {str(e)[:150]}")
        return False


def main():
    print("\n=== GA4 Attribution Setup ===")
    print_ga4_setup_checklist()

    print("\n=== Verifying GA4 API Connection ===")
    verified = verify_ga4_api()

    print("\n" + "="*50)
    if verified:
        print("GA4 API connection: VERIFIED")
    else:
        print("GA4 API connection: NOT YET CONFIGURED")
        print("Complete the checklist above first")
    print()


if __name__ == "__main__":
    main()
