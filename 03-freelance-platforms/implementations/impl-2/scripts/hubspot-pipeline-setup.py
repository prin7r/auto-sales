#!/usr/bin/env python3
"""
HubSpot CRM Pipeline Setup
SaaS Hybrid RU+Global — Freelance Lead Generation
Creates a custom pipeline for tracking freelance leads through the funnel.
"""

import os
import json
import sys
import urllib.request
import urllib.error

HUBSPOT_API_KEY = os.environ.get("HUBSPOT_API_KEY", "")
HUBSPOT_BASE_URL = "https://api.hubapi.com"


def hubspot_request(method: str, endpoint: str, data: dict = None) -> dict:
    url = f"{HUBSPOT_BASE_URL}{endpoint}"
    headers = {
        "Authorization": f"Bearer {HUBSPOT_API_KEY}",
        "Content-Type": "application/json",
    }
    body = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        print(f"  HTTP {e.code}: {body[:200]}")
        return {}


def create_pipeline() -> str | None:
    """Create a Freelance Leads pipeline in HubSpot Deals."""
    print("\n[1] Creating Freelance Leads pipeline...")

    pipeline_data = {
        "label": "Freelance Leads Pipeline",
        "displayOrder": 0,
        "stages": [
            {
                "label": "New Lead",
                "displayOrder": 0,
                "metadata": {"probability": 0.1, "isClosed": False},
            },
            {
                "label": "Proposal Sent",
                "displayOrder": 1,
                "metadata": {"probability": 0.2, "isClosed": False},
            },
            {
                "label": "View Confirmed",
                "displayOrder": 2,
                "metadata": {"probability": 0.35, "isClosed": False},
            },
            {
                "label": "In Negotiation",
                "displayOrder": 3,
                "metadata": {"probability": 0.6, "isClosed": False},
            },
            {
                "label": "Contract Sent",
                "displayOrder": 4,
                "metadata": {"probability": 0.8, "isClosed": False},
            },
            {
                "label": "Won",
                "displayOrder": 5,
                "metadata": {"probability": 1.0, "isClosed": True},
            },
            {
                "label": "Lost",
                "displayOrder": 6,
                "metadata": {"probability": 0.0, "isClosed": True},
            },
        ],
    }

    result = hubspot_request("POST", "/crm/v3/pipelines/deals", pipeline_data)
    if not result.get("id"):
        print("  Failed to create pipeline — it may already exist or API key is invalid")
        return None

    pipeline_id = result["id"]
    print(f"  Pipeline created: {pipeline_id}")
    print(f"  Stages:")
    for stage in result.get("stages", []):
        print(f"    {stage['label']}: {stage['id']}")

    return pipeline_id


def create_custom_properties():
    """Create custom deal properties for freelance tracking."""
    print("\n[2] Creating custom deal properties...")

    properties = [
        {
            "name": "freelance_platform",
            "label": "Freelance Platform",
            "type": "enumeration",
            "fieldType": "select",
            "groupName": "dealinformation",
            "options": [
                {"label": "Upwork", "value": "upwork", "displayOrder": 0},
                {"label": "Kwork", "value": "kwork", "displayOrder": 1},
                {"label": "FL.ru", "value": "fl_ru", "displayOrder": 2},
                {"label": "Freelance.ru", "value": "freelance_ru", "displayOrder": 3},
                {"label": "Profi.ru", "value": "profi_ru", "displayOrder": 4},
                {"label": "Guru", "value": "guru", "displayOrder": 5},
                {"label": "PeoplePerHour", "value": "pph", "displayOrder": 6},
            ],
        },
        {
            "name": "ai_score",
            "label": "AI Relevance Score (1-10)",
            "type": "number",
            "fieldType": "number",
            "groupName": "dealinformation",
        },
        {
            "name": "job_url",
            "label": "Job/Project URL",
            "type": "string",
            "fieldType": "text",
            "groupName": "dealinformation",
        },
        {
            "name": "source_tool",
            "label": "Source Tool",
            "type": "enumeration",
            "fieldType": "select",
            "groupName": "dealinformation",
            "options": [
                {"label": "Vollna", "value": "vollna", "displayOrder": 0},
                {"label": "WorkSonar", "value": "worksonar", "displayOrder": 1},
                {"label": "Flaks.pro", "value": "flaks", "displayOrder": 2},
                {"label": "Manual", "value": "manual", "displayOrder": 3},
            ],
        },
        {
            "name": "proposal_draft",
            "label": "AI Proposal Draft",
            "type": "string",
            "fieldType": "textarea",
            "groupName": "dealinformation",
        },
        {
            "name": "budget_currency",
            "label": "Budget Currency",
            "type": "enumeration",
            "fieldType": "select",
            "groupName": "dealinformation",
            "options": [
                {"label": "USD", "value": "USD", "displayOrder": 0},
                {"label": "RUB", "value": "RUB", "displayOrder": 1},
            ],
        },
    ]

    for prop in properties:
        result = hubspot_request(
            "POST", "/crm/v3/properties/deals", prop
        )
        if result.get("name"):
            print(f"  Created property: {prop['name']}")
        else:
            print(f"  Property {prop['name']} may already exist (skip)")


def setup_google_sheets_instructions():
    """Print Google Sheets setup instructions."""
    print("\n[3] Google Sheets Setup Required")
    print("  Create a new Google Sheet with the following tabs:")
    print("")
    print("  Tab 1: jobs_seen")
    print("    Columns: platform | external_id | title | url | added_at")
    print("")
    print("  Tab 2: jobs_log")
    print("    Columns: platform | external_id | title | url | ai_score |")
    print("             ai_rationale | budget_range | status | logged_at")
    print("")
    print("  Tab 3: daily_metrics")
    print("    Columns: date | total_seen | total_notified | total_approved |")
    print("             top_score | recorded_at")
    print("")
    print("  After creating:")
    print("  1. Copy the Sheet ID from URL: docs.google.com/spreadsheets/d/SHEET_ID/")
    print("  2. Add to .env: GOOGLE_SHEETS_DOC_ID=your_sheet_id")
    print("  3. Share the sheet with your Google service account email")
    print("  4. Add Google Sheets credentials in n8n: Settings → Credentials")


def main():
    if not HUBSPOT_API_KEY:
        print("ERROR: HUBSPOT_API_KEY not set in environment")
        sys.exit(1)

    print("HubSpot Pipeline Setup — Freelance Lead Generation")
    print("=" * 50)

    # Test API connection
    print("\n[0] Testing HubSpot API connection...")
    result = hubspot_request("GET", "/crm/v3/pipelines/deals")
    if not isinstance(result, dict):
        print("  API connection failed. Check HUBSPOT_API_KEY")
        sys.exit(1)
    print("  Connection OK")

    pipeline_id = create_pipeline()
    create_custom_properties()
    setup_google_sheets_instructions()

    print("\n" + "=" * 50)
    print("HubSpot setup complete!")
    if pipeline_id:
        print(f"\nAdd to .env:")
        print(f"  HUBSPOT_PIPELINE_ID={pipeline_id}")
    print("\nNext: Import n8n workflows and configure credentials")


if __name__ == "__main__":
    main()
