#!/usr/bin/env python3
"""
yandex_webmaster.py — SEO Content Factory
Phase 5: Yandex Webmaster API URL Submission

Submits new URLs to Yandex Webmaster for explicit indexing.
Yandex requires explicit URL submission for new content.

Usage:
    python yandex_webmaster.py --url https://yourdomain.ru/article-slug/
    python yandex_webmaster.py --check-quota
"""

import argparse
import json
import os
import sys

import requests


YANDEX_WEBMASTER_BASE = "https://api.webmaster.yandex.net/v4"


def get_headers() -> dict:
    token = os.environ["YANDEX_OAUTH_TOKEN"]
    return {
        "Authorization": f"OAuth {token}",
        "Content-Type": "application/json"
    }


def get_host_id() -> str:
    """Get Yandex Webmaster host ID for the configured site."""
    user_id = os.environ["YANDEX_WEBMASTER_USER_ID"]
    headers = get_headers()

    resp = requests.get(
        f"{YANDEX_WEBMASTER_BASE}/user/{user_id}/hosts",
        headers=headers,
        timeout=15
    )
    resp.raise_for_status()
    hosts = resp.json().get("hosts", [])

    configured_host = os.environ.get("YANDEX_WEBMASTER_HOST", "").rstrip("/")
    if not configured_host:
        raise ValueError("YANDEX_WEBMASTER_HOST is not set")

    for host in hosts:
        host_url = host.get("ascii_host_url", "").rstrip("/")
        if host_url == configured_host or host.get("host_id", "") == configured_host:
            print(f"[yandex_webmaster] Using host: {host_url} (ID: {host['host_id']})", file=sys.stderr)
            return host["host_id"]

    # List available hosts for debugging
    host_list = [h.get("ascii_host_url", h.get("host_id", "?")) for h in hosts]
    raise ValueError(f"Host {configured_host} not found. Available: {host_list}")


def check_quota(host_id: str) -> dict:
    """Check remaining URL submission quota."""
    user_id = os.environ["YANDEX_WEBMASTER_USER_ID"]
    resp = requests.get(
        f"{YANDEX_WEBMASTER_BASE}/user/{user_id}/hosts/{host_id}/indexing/url-quota",
        headers=get_headers(),
        timeout=15
    )
    resp.raise_for_status()
    quota = resp.json()
    print(f"[yandex_webmaster] Quota: {quota}", file=sys.stderr)
    return quota


def submit_url(url: str, host_id: str) -> dict:
    """Submit a single URL for indexing via Yandex Webmaster API."""
    user_id = os.environ["YANDEX_WEBMASTER_USER_ID"]

    payload = {"url": url}
    resp = requests.post(
        f"{YANDEX_WEBMASTER_BASE}/user/{user_id}/hosts/{host_id}/indexing/url-add",
        headers=get_headers(),
        json=payload,
        timeout=15
    )

    if resp.status_code == 200:
        result = resp.json()
        print(f"[yandex_webmaster] URL submitted: {url}", file=sys.stderr)
        return {"url": url, "status": "submitted", "response": result}
    elif resp.status_code == 400:
        error = resp.json()
        print(f"[yandex_webmaster][WARN] URL submission failed: {error}", file=sys.stderr)
        return {"url": url, "status": "failed", "error": error}
    else:
        resp.raise_for_status()
        return {"url": url, "status": "unknown"}


def get_url_status(url: str, host_id: str) -> dict:
    """Check indexing status for a URL."""
    user_id = os.environ["YANDEX_WEBMASTER_USER_ID"]
    import urllib.parse
    encoded_url = urllib.parse.quote(url, safe="")

    resp = requests.get(
        f"{YANDEX_WEBMASTER_BASE}/user/{user_id}/hosts/{host_id}/indexing/url-info?url={encoded_url}",
        headers=get_headers(),
        timeout=15
    )
    if resp.status_code == 200:
        return resp.json()
    return {"url": url, "status": "unknown"}


def main():
    parser = argparse.ArgumentParser(description="Yandex Webmaster URL Submission")
    parser.add_argument("--url", help="URL to submit for indexing")
    parser.add_argument("--check-quota", action="store_true", help="Check remaining submission quota")
    parser.add_argument("--check-status", help="Check indexing status for URL")
    args = parser.parse_args()

    host_id = get_host_id()

    if args.check_quota:
        quota = check_quota(host_id)
        print(json.dumps(quota, ensure_ascii=False))
        return

    if args.check_status:
        status = get_url_status(args.check_status, host_id)
        print(json.dumps(status, ensure_ascii=False))
        return

    if args.url:
        result = submit_url(args.url, host_id)
        print(json.dumps(result, ensure_ascii=False))
        return

    print("[yandex_webmaster][ERROR] Provide --url, --check-quota, or --check-status", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
