"""
yandex_oauth.py — Yandex OAuth2 flow helper

Run once to obtain the initial YANDEX_OAUTH_TOKEN for Yandex Business API access.
The token is valid for ~1 year. Re-run if it expires.

Usage:
  python yandex_oauth.py
"""

import os
import sys
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.environ.get("YANDEX_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("YANDEX_CLIENT_SECRET", "")
REDIRECT_URI = "http://localhost:8765/callback"

if not CLIENT_ID or not CLIENT_SECRET:
    print("ERROR: Set YANDEX_CLIENT_ID and YANDEX_CLIENT_SECRET in .env first")
    print("Register your app at: https://oauth.yandex.ru/")
    sys.exit(1)

auth_code = None


class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        parsed = urlparse(self.path)
        if parsed.path == "/callback":
            params = parse_qs(parsed.query)
            auth_code = params.get("code", [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            if auth_code:
                self.wfile.write(b"<html><body><h1>Authorization successful!</h1><p>You can close this window.</p></body></html>")
            else:
                self.wfile.write(b"<html><body><h1>Authorization failed.</h1></body></html>")

    def log_message(self, format, *args):
        pass  # Suppress server logs


def get_oauth_token():
    global auth_code

    auth_url = (
        f"https://oauth.yandex.ru/authorize"
        f"?response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&scope=business:read+business:write+maps-organizations:read"
    )

    print(f"\nOpening browser for Yandex authorization...")
    print(f"URL: {auth_url}\n")
    webbrowser.open(auth_url)

    print("Waiting for authorization callback on http://localhost:8765...")
    server = HTTPServer(("localhost", 8765), OAuthHandler)
    server.handle_request()  # Handle one request then stop

    if not auth_code:
        print("ERROR: No authorization code received")
        sys.exit(1)

    print(f"\nAuthorization code received: {auth_code[:10]}...")

    # Exchange for token
    resp = requests.post(
        "https://oauth.yandex.ru/token",
        data={
            "grant_type": "authorization_code",
            "code": auth_code,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": REDIRECT_URI,
        },
        timeout=15,
    )

    if resp.status_code != 200:
        print(f"ERROR: Token exchange failed: {resp.status_code}: {resp.text}")
        sys.exit(1)

    token_data = resp.json()
    access_token = token_data.get("access_token")
    refresh_token = token_data.get("refresh_token", "")
    expires_in = token_data.get("expires_in", 0)

    print(f"\nAccess token obtained (expires in {expires_in//86400} days)")
    print(f"\nAdd to your .env file:")
    print(f"YANDEX_OAUTH_TOKEN={access_token}")
    if refresh_token:
        print(f"YANDEX_REFRESH_TOKEN={refresh_token}")

    # Auto-update .env if it exists
    if os.path.exists(".env"):
        with open(".env", "r") as f:
            env_content = f.read()

        if "YANDEX_OAUTH_TOKEN=" in env_content:
            import re
            env_content = re.sub(
                r"YANDEX_OAUTH_TOKEN=.*",
                f"YANDEX_OAUTH_TOKEN={access_token}",
                env_content,
            )
        else:
            env_content += f"\nYANDEX_OAUTH_TOKEN={access_token}\n"

        with open(".env", "w") as f:
            f.write(env_content)
        print(f"\n.env updated with new YANDEX_OAUTH_TOKEN")

    return access_token


if __name__ == "__main__":
    get_oauth_token()
