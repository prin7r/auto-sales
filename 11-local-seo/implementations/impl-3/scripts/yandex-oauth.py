#!/usr/bin/env python3
"""
Yandex Business API OAuth2 Token Helper
Run: python3 scripts/yandex-oauth.py

This script guides you through getting an OAuth2 access token for the Yandex Business API.
The token is needed for n8n WF-1 (Yandex review responder).

Docs: https://yandex.ru/dev/id/doc/en/concepts/oauth
"""

import os
import sys
import json
import urllib.request
import urllib.parse
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import webbrowser

CLIENT_ID = os.environ.get("YANDEX_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("YANDEX_CLIENT_SECRET", "")

REDIRECT_URI = "http://localhost:8765/callback"
AUTH_URL = "https://oauth.yandex.ru/authorize"
TOKEN_URL = "https://oauth.yandex.ru/token"

# Yandex Business API scope
SCOPE = "ynx:read ynx:write"

received_code = None


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global received_code
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if "code" in params:
            received_code = params["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"""
                <html><body style="font-family:sans-serif;padding:40px;text-align:center">
                <h2>Authorization successful!</h2>
                <p>You can close this tab and return to the terminal.</p>
                </body></html>
            """)
        else:
            error = params.get("error", ["unknown"])[0]
            self.send_response(400)
            self.end_headers()
            self.wfile.write(f"<html><body>Error: {error}</body></html>".encode())

    def log_message(self, format, *args):
        pass  # Suppress access log


def get_access_token(code: str) -> dict:
    data = urllib.parse.urlencode({
        "grant_type": "authorization_code",
        "code": code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
    }).encode()

    req = urllib.request.Request(TOKEN_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def main():
    print("=" * 60)
    print("Yandex Business API OAuth2 Token Helper")
    print("=" * 60)

    if not CLIENT_ID or not CLIENT_SECRET:
        print("\nERROR: Set YANDEX_CLIENT_ID and YANDEX_CLIENT_SECRET in .env")
        print("\nTo get credentials:")
        print("1. Go to https://oauth.yandex.ru")
        print("2. Click 'Create new application'")
        print("3. Name: Your Company Local SEO")
        print("4. Platforms: Web services")
        print("5. Callback URI: http://localhost:8765/callback")
        print("6. Scopes: Yandex Business (ynx:read, ynx:write)")
        print("7. Save Client ID and Client Secret to .env")
        sys.exit(1)

    auth_params = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPE,
        "force_confirm": "yes",
    })

    auth_url = f"{AUTH_URL}?{auth_params}"

    print(f"\nOpening browser for authorization...")
    print(f"URL: {auth_url}\n")

    webbrowser.open(auth_url)

    print("Waiting for authorization callback on localhost:8765...")
    print("(If browser didn't open, copy the URL above and paste it manually)\n")

    server = HTTPServer(("localhost", 8765), CallbackHandler)
    server.handle_request()  # Handle one request (the callback)

    if not received_code:
        print("ERROR: No authorization code received")
        sys.exit(1)

    print(f"Authorization code received. Exchanging for access token...\n")

    try:
        token_data = get_access_token(received_code)
    except urllib.error.HTTPError as e:
        error_body = e.read().decode()
        print(f"ERROR getting token: HTTP {e.code}")
        print(f"Response: {error_body}")
        sys.exit(1)

    access_token = token_data.get("access_token", "")
    refresh_token = token_data.get("refresh_token", "")
    expires_in = token_data.get("expires_in", 0)

    print("=" * 60)
    print("SUCCESS! Add these to your .env file:")
    print("=" * 60)
    print(f"\nYANDEX_OAUTH_TOKEN={access_token}")
    if refresh_token:
        print(f"YANDEX_REFRESH_TOKEN={refresh_token}")
    print(f"\n(Token expires in: {expires_in // 3600} hours)")
    print(f"\nAlso add to n8n credentials:")
    print(f"  Header Name: Authorization")
    print(f"  Header Value: OAuth {access_token}")
    print("=" * 60)

    # Save to .env-yandex-tokens (don't overwrite .env)
    token_file = ".env-yandex-tokens"
    with open(token_file, "w") as f:
        f.write(f"YANDEX_OAUTH_TOKEN={access_token}\n")
        if refresh_token:
            f.write(f"YANDEX_REFRESH_TOKEN={refresh_token}\n")
    print(f"\nTokens saved to: {token_file}")


if __name__ == "__main__":
    main()
