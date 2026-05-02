#!/usr/bin/env python3
"""Manual trigger for monthly A/B prompt review and reporting."""
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


def main():
    print("=== Monthly A/B Prompt Review ===\n")

    # Get analytics
    resp = httpx.get(f"{BASE_URL}/api/analytics", timeout=30)
    if not resp.is_success:
        print(f"ERROR: Could not reach API: {resp.status_code}")
        sys.exit(1)

    analytics = resp.json()
    print(f"Total sequences: {analytics['total_sequences']}")
    print(f"Total replied: {analytics['total_replied']}")
    print(f"Overall reply rate: {analytics['overall_reply_rate']:.1%}")
    print(f"By signal type: {analytics['signals_by_type']}")
    print(f"By language: {analytics['sequences_by_language']}")

    print("\n--- Prompt Versions ---")
    prompts_resp = httpx.get(f"{BASE_URL}/api/prompts", timeout=30)
    if prompts_resp.is_success:
        for p in prompts_resp.json():
            rate = f"{p['reply_rate']:.1%}" if p['reply_rate'] else "N/A"
            status = "ACTIVE" if p['is_active'] else "retired"
            print(f"  v{p['version']} variant={p['variant']} rate={rate} n={p['sequences_count']} [{status}]")

    print("\n✓ Review complete. Update app/ai_engine/prompts.py based on winning patterns.")
    print("  Commit changes with: git add app/ai_engine/prompts.py && git commit -m 'prompt: v{N} improvements'")


if __name__ == "__main__":
    main()
