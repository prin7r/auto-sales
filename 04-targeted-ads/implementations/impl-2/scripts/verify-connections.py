#!/usr/bin/env python3
"""
API Connection Verification Script
Tests all configured APIs and reports status.
"""

import os
import sys
import json
import urllib.request
import urllib.error
from pathlib import Path

# Load .env from parent directory
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


def check(name: str, fn) -> bool:
    try:
        result = fn()
        print(f"  ✅ {name}: {result}")
        return True
    except Exception as e:
        print(f"  ❌ {name}: {str(e)[:100]}")
        return False


def verify_telegram():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN not set")
    url = f"https://api.telegram.org/bot{token}/getMe"
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read())
        return f"@{data['result']['username']}"


def verify_hubspot():
    key = os.environ.get("HUBSPOT_API_KEY", "")
    if not key:
        raise ValueError("HUBSPOT_API_KEY not set")
    url = "https://api.hubapi.com/crm/v3/objects/contacts?limit=1"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return "Connected"


def verify_python_api():
    url = "http://localhost:8000/health"
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read())
        return data.get("status")


def verify_n8n():
    password = os.environ.get("N8N_BASIC_AUTH_PASSWORD", "")
    user = os.environ.get("N8N_BASIC_AUTH_USER", "admin")
    port = os.environ.get("N8N_PORT", "5678")
    url = f"http://localhost:{port}/healthz"
    req = urllib.request.Request(url)
    if password:
        import base64
        creds = base64.b64encode(f"{user}:{password}".encode()).decode()
        req.add_header("Authorization", f"Basic {creds}")
    with urllib.request.urlopen(req, timeout=5) as resp:
        return f"HTTP {resp.status}"


def verify_google_ai():
    key = os.environ.get("GOOGLE_AI_API_KEY", "")
    if not key:
        raise ValueError("GOOGLE_AI_API_KEY not set")
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}?key={key}"
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read())
        return data.get("name", "OK")


def verify_meta_token():
    token = os.environ.get("META_ACCESS_TOKEN", "")
    if not token:
        raise ValueError("META_ACCESS_TOKEN not set")
    url = f"https://graph.facebook.com/v21.0/me?access_token={token}&fields=id,name"
    with urllib.request.urlopen(url, timeout=5) as resp:
        data = json.loads(resp.read())
        return f"ID: {data.get('id')}, Name: {data.get('name', 'unknown')}"


def verify_google_ads():
    token = os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN", "")
    customer_id = os.environ.get("GOOGLE_ADS_CUSTOMER_ID", "")
    if not token or not customer_id:
        raise ValueError("GOOGLE_ADS_DEVELOPER_TOKEN or GOOGLE_ADS_CUSTOMER_ID not set")
    # Basic token format check
    if len(token) < 20:
        raise ValueError("Developer token looks invalid (too short)")
    return f"Token length OK, Customer: {customer_id}"


def main():
    print("\n=== API Connection Verification ===\n")

    checks = [
        ("n8n", verify_n8n),
        ("Python API", verify_python_api),
        ("Telegram Bot", verify_telegram),
        ("HubSpot CRM", verify_hubspot),
        ("Google AI (Gemini)", verify_google_ai),
        ("Meta Access Token", verify_meta_token),
        ("Google Ads Config", verify_google_ads),
    ]

    results = []
    for name, fn in checks:
        results.append(check(name, fn))

    total = len(results)
    passed = sum(results)
    failed = total - passed

    print(f"\n{'='*40}")
    print(f"Result: {passed}/{total} connections OK")
    if failed > 0:
        print(f"  {failed} failed — check .env and try again")
    print()

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
