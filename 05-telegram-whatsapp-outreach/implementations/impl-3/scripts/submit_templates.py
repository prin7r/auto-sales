#!/usr/bin/env python3
"""Submit WhatsApp message templates to Meta for approval."""
import json
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

WA_BASE = "https://graph.facebook.com/v20.0"
ACCESS_TOKEN = os.environ.get("META_WHATSAPP_ACCESS_TOKEN", "")
BUSINESS_ACCOUNT_ID = os.environ.get("META_WHATSAPP_BUSINESS_ACCOUNT_ID", "")

TEMPLATES = [
    {
        "name": "wa_welcome_ctwa",
        "language": "en_US",
        "category": "MARKETING",
        "components": [
            {
                "type": "HEADER",
                "format": "TEXT",
                "text": "Welcome to {{1}}",
                "example": {"header_text": ["Analytics Platform"]},
            },
            {
                "type": "BODY",
                "text": (
                    "Hi {{1}}! Thanks for your interest in our marketing analytics platform. "
                    "We help B2B companies get clear ROMI attribution across all ad channels.\n\n"
                    "To help us understand your needs, I'd love to ask a few quick questions. "
                    "It only takes 2 minutes."
                ),
                "example": {"body_text": [["there"]]},
            },
            {
                "type": "FOOTER",
                "text": "Reply STOP to unsubscribe",
            },
            {
                "type": "BUTTONS",
                "buttons": [
                    {"type": "QUICK_REPLY", "text": "Sure, let's chat"},
                    {"type": "QUICK_REPLY", "text": "Not interested"},
                ],
            },
        ],
    },
    {
        "name": "wa_followup_24h",
        "language": "en_US",
        "category": "MARKETING",
        "components": [
            {
                "type": "BODY",
                "text": (
                    "Hi {{1}}, just following up on my earlier message about marketing analytics. "
                    "Are you still interested in learning how we help companies track ROMI across "
                    "Yandex, VK, Meta and Google in one dashboard?"
                ),
                "example": {"body_text": [["there"]]},
            },
            {
                "type": "FOOTER",
                "text": "Reply STOP to unsubscribe",
            },
        ],
    },
    {
        "name": "wa_demo_invite",
        "language": "en_US",
        "category": "MARKETING",
        "components": [
            {
                "type": "BODY",
                "text": (
                    "Hi {{1}}! Based on our conversation, I think you'd get a lot of value from "
                    "a 20-minute demo of our analytics platform.\n\n"
                    "Would you like to book a time this week? Here's the link: {{2}}"
                ),
                "example": {"body_text": [["there", "https://cal.com/your-link"]]},
            },
            {
                "type": "FOOTER",
                "text": "Reply STOP to unsubscribe",
            },
            {
                "type": "BUTTONS",
                "buttons": [
                    {"type": "URL", "text": "Book a Demo", "url": "{{1}}", "example": ["https://cal.com/demo"]},
                ],
            },
        ],
    },
]


def submit_templates():
    if not ACCESS_TOKEN or not BUSINESS_ACCOUNT_ID:
        print("ERROR: META_WHATSAPP_ACCESS_TOKEN and META_WHATSAPP_BUSINESS_ACCOUNT_ID required")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    for template in TEMPLATES:
        print(f"Submitting template: {template['name']}...")
        resp = httpx.post(
            f"{WA_BASE}/{BUSINESS_ACCOUNT_ID}/message_templates",
            headers=headers,
            json=template,
            timeout=30,
        )
        if resp.is_success:
            data = resp.json()
            print(f"  ✓ Submitted: ID={data.get('id')} Status={data.get('status')}")
        else:
            print(f"  ✗ Failed: {resp.status_code} — {resp.text}")

    print("\nTemplate submission complete. Approval typically takes 1–24 hours.")
    print("Check status at: https://business.facebook.com/wa/manage/message-templates/")


if __name__ == "__main__":
    submit_templates()
