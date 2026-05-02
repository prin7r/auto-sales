#!/usr/bin/env python3
"""
indexnow_ping.py — SEO Content Factory
Phase 5: IndexNow Multi-Engine Submission

Pings IndexNow to notify Google, Bing, Yandex of new/updated URLs.
IndexNow is a single submission to multiple search engines.

Usage:
    python indexnow_ping.py --url https://yourdomain.com/article-slug/
    python indexnow_ping.py --url-list urls.txt
"""

import argparse
import json
import os
import sys

import requests


# IndexNow endpoints (all major engines)
INDEXNOW_ENDPOINTS = [
    "https://api.indexnow.org/indexnow",
    "https://www.bing.com/indexnow",
    "https://yandex.com/indexnow",
]


def ping_indexnow(urls: list[str]) -> dict:
    """Submit URLs to IndexNow API."""
    api_key = os.environ["INDEXNOW_API_KEY"]
    host = os.environ["INDEXNOW_HOST"].rstrip("/")
    # Remove protocol from host
    host_clean = host.replace("https://", "").replace("http://", "")

    payload = {
        "host": host_clean,
        "key": api_key,
        "keyLocation": f"{host}/.well-known/{api_key}.txt",
        "urlList": urls
    }

    results = {}
    for endpoint in INDEXNOW_ENDPOINTS:
        try:
            resp = requests.post(
                endpoint,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            results[endpoint] = {
                "status_code": resp.status_code,
                "ok": resp.status_code in (200, 202)
            }
            if resp.status_code in (200, 202):
                print(f"[indexnow] Submitted to {endpoint}: {resp.status_code}", file=sys.stderr)
            else:
                print(f"[indexnow][WARN] {endpoint}: {resp.status_code} — {resp.text[:200]}", file=sys.stderr)
        except Exception as e:
            results[endpoint] = {"status_code": 0, "ok": False, "error": str(e)}
            print(f"[indexnow][WARN] {endpoint} failed: {e}", file=sys.stderr)

    return results


def ensure_key_file_exists() -> None:
    """Check that IndexNow key verification file is accessible."""
    api_key = os.environ["INDEXNOW_API_KEY"]
    host = os.environ["INDEXNOW_HOST"].rstrip("/")
    key_url = f"{host}/.well-known/{api_key}.txt"

    try:
        resp = requests.get(key_url, timeout=10)
        if resp.status_code == 200 and resp.text.strip() == api_key:
            print(f"[indexnow] Key file verified at {key_url}", file=sys.stderr)
        else:
            print(f"[indexnow][WARN] Key file not found or invalid at {key_url}", file=sys.stderr)
            print(f"  Create file at: {host}/.well-known/{api_key}.txt", file=sys.stderr)
            print(f"  Content should be exactly: {api_key}", file=sys.stderr)
    except Exception as e:
        print(f"[indexnow][WARN] Cannot verify key file: {e}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="IndexNow URL Submission")
    parser.add_argument("--url", help="Single URL to submit")
    parser.add_argument("--url-list", help="File with one URL per line")
    parser.add_argument("--verify-key", action="store_true", help="Verify key file exists")
    args = parser.parse_args()

    if args.verify_key:
        ensure_key_file_exists()

    urls = []
    if args.url:
        urls = [args.url]
    elif args.url_list:
        with open(args.url_list) as f:
            urls = [line.strip() for line in f if line.strip()]

    if not urls:
        print("[indexnow][ERROR] No URLs to submit", file=sys.stderr)
        sys.exit(1)

    print(f"[indexnow] Submitting {len(urls)} URL(s) to IndexNow...", file=sys.stderr)
    results = ping_indexnow(urls)

    success_count = sum(1 for r in results.values() if r.get("ok"))
    print(json.dumps({
        "urls_submitted": urls,
        "engines_notified": success_count,
        "total_engines": len(INDEXNOW_ENDPOINTS),
        "results": results
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
