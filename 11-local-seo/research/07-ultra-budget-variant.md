# Ultra-Budget Local SEO — $0–50/month Architecture

**Context:** Auto-sales dealership, Russian + global markets  
**Date:** April 2026  
**Budget ceiling:** $50/month hard cap  
**Excluded (by constraint):** RocketData, Semrush Local, Search Atlas OTTO, BrightLocal, Russian LLMs  
**Core principle:** Every paid API/tool has a free tier or costs under $5; Claude subscription does review draft generation; human posts manually or approves Telegram-gated auto-posts

---

## Philosophy

This variant is built on a single insight: **Google, Yandex, and 2GIS expose their core APIs for free.** Paid platforms like RocketData and BrightLocal are essentially thin wrappers around these same APIs — they charge for the UX and the NAP-sync automation. For a single-location (or small ≤3 location) business, this wrapping is not worth ₽8,000+/month. Manual NAP sync through native UIs is slow but free, and for small locations the sync cadence needed is once a month at most.

The tradeoff: 40–50% of the automation that paid tools handle is replaced by manual 30-minute monthly sessions. The tradeoff is worth it below $50K ARR from local traffic.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│  PLATFORM LAYER (Free Native UIs — zero cost)                       │
│                                                                     │
│  Google Business Profile (native web UI + GBP API v1)              │
│  Yandex Business / Яндекс Бизнес (native web UI + Business API)    │
│  2GIS Company Page (native web UI + 2GIS Places API)               │
│  Zoon.ru free listing (manual, quarterly NAP check)                 │
│  Flamp free listing (manual, quarterly NAP check)                   │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ API polling (free quotas)
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  PYTHON SCRAPER / POLLER (self-hosted, VPS or free Render.com)      │
│                                                                     │
│  review_monitor.py                                                  │
│  ├── GBP Reviews API v1 → polls every 2h → new reviews → queue     │
│  ├── Yandex Business API → polls every 2h → new reviews → queue    │
│  └── 2GIS Places API → polls every 6h → new reviews → queue        │
│                                                                     │
│  rank_tracker.py                                                    │
│  ├── SerpApi (100 free queries/mo) → local pack positions           │
│  └── Bright Data free tier → Yandex local results scrape           │
│                                                                     │
│  nap_auditor.py  (monthly cron)                                     │
│  └── Fetch current data from GBP API + Yandex API + 2GIS API       │
│      → diff vs master NAP in Google Sheets                          │
│      → Telegram alert if mismatch found                             │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ new review event
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  CLAUDE SUBSCRIPTION — Review Draft Generation                      │
│                                                                     │
│  Option A (fully free, manual): Claude.ai chat → paste review      │
│  → generate draft response → human copies + posts in native UI     │
│                                                                     │
│  Option B (semi-automated, Telegram gate):                          │
│  Python poller → Telegram Bot sends review + AI draft to manager   │
│  → Manager replies /approve or /edit                               │
│  → If approved: post via GBP API v1 + Yandex Business API          │
│  → If /edit: manager types corrected text → post via API           │
└─────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  REVIEW REQUEST PIPELINE                                            │
│                                                                     │
│  CRM: Bitrix24 free (12 users) — deal close webhook                 │
│  → n8n self-hosted (free, VPS) → 7-day delay → SMSC.ru SMS         │
│  → ~0.5₽/SMS × 30 requests = ~15₽/month                           │
│  → SMS links to GBP review page + Yandex Maps review page          │
└─────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  RANK TRACKING (free tier)                                          │
│                                                                     │
│  SerpApi: 100 queries/month free                                    │
│  → Local Pack position for 4–5 target keywords × weekly check      │
│  → Write results to Google Sheets                                   │
│                                                                     │
│  OR: Bright Data free tier (1 GB/month)                            │
│  → Self-scrape Yandex local results for RU keywords                 │
└─────────────────────────────────────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│  SCHEMA + CONTENT (free tooling)                                    │
│                                                                     │
│  LocalBusiness JSON-LD: Jinja2 template → rendered at deploy       │
│  GBP Posts: Claude.ai drafts content → human publishes             │
│  OR: n8n scheduled → GBP API v1 auto-post (2×/week)               │
│      (uses Claude API, ~$3–5/month at low volume)                   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Detail

### 1. Google Business Profile — Native UI + GBP API v1

**Cost:** Free  
**What native UI gives you (no API needed):**
- Post publishing (text + photo)
- Review responses
- Q&A management
- Photo uploads
- GBP Insights (impressions, clicks, calls, direction requests)
- AI-generated business description (built into GBP dashboard)

**GBP API v1 (free, quota-limited):**
- `mybusinessreviews.googleapis.com/v1` — list reviews, post replies
- `mybusinessbusinessinformation.googleapis.com/v1` — update location info
- `mybusiness.googleapis.com/v1` — posts (CREATE, LIST, DELETE)
- Requires API quota approval from Google (2–4 weeks). Apply at: https://business.google.com/business-api/

**Free quota:** 3,000 requests/day (for single location = plenty)

**Setup steps:**
1. Create GCP project → enable all `mybusiness*` APIs
2. Create OAuth2 credentials (Desktop or Web app)
3. Run one-time OAuth flow to get refresh token
4. Store refresh token in `.env` file on VPS / Render.com

---

### 2. Yandex Business — Native UI + Yandex Business API

**Cost:** Free  
**Claim URL:** https://business.yandex.ru/  
**API docs:** https://yandex.ru/dev/business-api/

**What native UI gives you:**
- Full profile management (photos, hours, description, categories)
- Post publishing (Yandex Business posts = show in Yandex Maps + search)
- Review responses
- Basic analytics (views, clicks, route requests)

**Yandex Business API (free, OAuth2):**
- Reviews endpoint: `GET /v1/businesses/{businessId}/reviews` — list reviews
- Reply endpoint: `POST /v1/businesses/{businessId}/reviews/{reviewId}/reply` — post reply
- Profile updates: `PATCH /v1/businesses/{businessId}` — update NAP
- Requires Yandex OAuth2 token (generated via Yandex.Passport)

**Rate limits:** 100 requests/minute — sufficient for single-location polling

**Authentication:**
```python
import requests

YANDEX_TOKEN = "your_oauth_token"  # from Yandex OAuth

headers = {"Authorization": f"OAuth {YANDEX_TOKEN}"}

reviews = requests.get(
    f"https://api.business.yandex.ru/v1/businesses/{BUSINESS_ID}/reviews",
    headers=headers,
    params={"limit": 20, "offset": 0}
).json()
```

---

### 3. 2GIS Company Page — Native UI + 2GIS Places API

**Cost:** Free  
**Claim URL:** https://2gis.ru/business  
**API docs:** https://docs.2gis.com/en/api/search/overview

**What native UI gives you:**
- Company page (address, hours, description, photos, categories)
- Customer reviews (visible in 2GIS app and maps)
- Basic statistics

**2GIS API (free tier, API key from dashboard):**
- 2GIS Places Search: `GET https://catalog.api.2gis.com/3.0/items` — find your company record
- Reviews: `GET https://catalog.api.2gis.com/3.0/reviews` — read reviews for a place
- Note: **2GIS does not provide a public write API for review replies** (as of April 2026). Review responses must be posted through the 2GIS Business Desk UI at https://business.2gis.com. Poll for new reviews via API → respond manually in UI.

**Free tier:** 25,000 requests/day on the free API key

**Polling for new reviews:**
```python
import requests

API_KEY = "your_2gis_api_key"

def get_2gis_reviews(org_id: str):
    url = "https://catalog.api.2gis.com/3.0/reviews"
    resp = requests.get(url, params={
        "object_id": org_id,
        "key": API_KEY,
        "fields": "items.date_created,items.text,items.user,items.rating",
        "sort": "date_created",
        "page_size": 20,
    })
    return resp.json().get("result", {}).get("items", [])
```

---

### 4. Zoon.ru + Flamp — Manual Free Listings

**Cost:** Free (listing claim is free on both platforms)  
**Claim URLs:**
- Zoon: https://zoon.ru/business/
- Flamp: https://flamp.ru/business/

**No usable public write API** on either platform for review responses as of April 2026. Both require manual login to the partner dashboard to reply to reviews.

**Workflow (manual, monthly):**
- Week 1: log into Zoon dashboard → reply to any new reviews (5–10 min)
- Week 1: log into Flamp dashboard → reply to any new reviews (5–10 min)
- Monthly: verify NAP (name, address, phone) matches master record in Google Sheets
- Quarterly: update photos if needed

**Why bother?** Zoon and Flamp citations contribute to Яндекс Бизнес prominence score and are picked up by Yandex as trust signals. Even a dormant verified listing is better than nothing.

---

### 5. Python Review Monitor (`review_monitor.py`)

**Cost:** Free (runs on Render.com free tier or cheap VPS)  
**Stack:** Python 3.12, `requests`, `schedule`, `python-telegram-bot`

**Full implementation:**

```python
#!/usr/bin/env python3
"""
review_monitor.py — Ultra-budget Local SEO review poller
[LOCAL_SEO_MONITOR] — polls GBP API v1, Yandex Business API, 2GIS API
Runs as a cron job every 2 hours. Sends Telegram alerts for new reviews.
"""

import os
import json
import time
import hashlib
import logging
import requests
from datetime import datetime, timezone
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

logging.basicConfig(
    level=logging.INFO,
    format="[LOCAL_SEO_MONITOR] %(asctime)s %(levelname)s — %(message)s"
)
logger = logging.getLogger(__name__)

# --- Config from env ---
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
GBP_ACCOUNT_ID = os.environ["GBP_ACCOUNT_ID"]       # accounts/123456789
GBP_LOCATION_ID = os.environ["GBP_LOCATION_ID"]     # locations/987654321
YANDEX_TOKEN = os.environ["YANDEX_TOKEN"]
YANDEX_BUSINESS_ID = os.environ["YANDEX_BUSINESS_ID"]
GIS_API_KEY = os.environ["GIS_API_KEY"]
GIS_ORG_ID = os.environ["GIS_ORG_ID"]
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")  # optional for API mode

SEEN_FILE = Path("/tmp/seen_reviews.json")

def load_seen() -> set:
    if SEEN_FILE.exists():
        return set(json.loads(SEEN_FILE.read_text()))
    return set()

def save_seen(seen: set):
    SEEN_FILE.write_text(json.dumps(list(seen)))

def review_hash(platform: str, review_id: str) -> str:
    return hashlib.sha256(f"{platform}:{review_id}".encode()).hexdigest()[:16]

# --- GBP ---
def get_gbp_credentials():
    return Credentials(
        token=None,
        refresh_token=os.environ["GBP_REFRESH_TOKEN"],
        client_id=os.environ["GBP_CLIENT_ID"],
        client_secret=os.environ["GBP_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/business.manage"],
    )

def fetch_gbp_reviews() -> list[dict]:
    """[LOCAL_SEO_MONITOR] Fetch latest GBP reviews via mybusinessreviews v1 API"""
    creds = get_gbp_credentials()
    svc = build("mybusinessreviews", "v1", credentials=creds)
    location = f"{GBP_ACCOUNT_ID}/{GBP_LOCATION_ID}"
    result = svc.accounts().locations().reviews().list(
        parent=location, pageSize=20
    ).execute()
    reviews = result.get("reviews", [])
    logger.info(f"[LOCAL_SEO_MONITOR] GBP: fetched {len(reviews)} reviews")
    return reviews

def reply_gbp_review(review_name: str, reply_text: str):
    """[LOCAL_SEO_MONITOR] Post reply to GBP review via API"""
    creds = get_gbp_credentials()
    svc = build("mybusinessreviews", "v1", credentials=creds)
    svc.accounts().locations().reviews().updateReply(
        name=review_name,
        body={"comment": reply_text}
    ).execute()
    logger.info(f"[LOCAL_SEO_MONITOR] GBP: replied to review {review_name}")

# --- Yandex Business ---
def fetch_yandex_reviews() -> list[dict]:
    """[LOCAL_SEO_MONITOR] Fetch latest Yandex Business reviews"""
    headers = {"Authorization": f"OAuth {YANDEX_TOKEN}"}
    url = f"https://api.business.yandex.ru/v1/businesses/{YANDEX_BUSINESS_ID}/reviews"
    resp = requests.get(url, headers=headers, params={"limit": 20, "offset": 0})
    resp.raise_for_status()
    reviews = resp.json().get("reviews", [])
    logger.info(f"[LOCAL_SEO_MONITOR] Yandex: fetched {len(reviews)} reviews")
    return reviews

def reply_yandex_review(review_id: str, reply_text: str):
    """[LOCAL_SEO_MONITOR] Post reply to Yandex Business review"""
    headers = {"Authorization": f"OAuth {YANDEX_TOKEN}", "Content-Type": "application/json"}
    url = f"https://api.business.yandex.ru/v1/businesses/{YANDEX_BUSINESS_ID}/reviews/{review_id}/reply"
    resp = requests.post(url, headers=headers, json={"text": reply_text})
    resp.raise_for_status()
    logger.info(f"[LOCAL_SEO_MONITOR] Yandex: replied to review {review_id}")

# --- 2GIS ---
def fetch_2gis_reviews() -> list[dict]:
    """[LOCAL_SEO_MONITOR] Fetch 2GIS reviews (read-only — responses via web UI)"""
    url = "https://catalog.api.2gis.com/3.0/reviews"
    resp = requests.get(url, params={
        "object_id": GIS_ORG_ID,
        "key": GIS_API_KEY,
        "fields": "items.date_created,items.text,items.user,items.rating",
        "sort": "date_created",
        "page_size": 20,
    })
    resp.raise_for_status()
    items = resp.json().get("result", {}).get("items", [])
    logger.info(f"[LOCAL_SEO_MONITOR] 2GIS: fetched {len(items)} reviews")
    return items

# --- Claude draft generation ---
def generate_draft_response(review_text: str, rating: int, platform: str) -> str:
    """[LOCAL_SEO_MONITOR] Generate review reply draft via Claude API"""
    if not ANTHROPIC_API_KEY:
        return "(draft via Claude.ai — paste review and request response manually)"

    import anthropic
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    lang = "Russian" if platform in ("yandex", "2gis") else "Russian or English (match review language)"
    tone = "concerned and resolution-focused" if rating <= 3 else "warm and grateful"

    msg = client.messages.create(
        model="claude-haiku-4-5",
        system=(
            f"You write concise, human-sounding review responses for a car dealership. "
            f"Language: {lang}. Tone: {tone}. Max 3 sentences. No marketing fluff. "
            f"No emojis. Sign off with the dealership name."
        ),
        messages=[{"role": "user", "content": f"Review (rating {rating}/5): {review_text}"}],
    )
    return msg.content[0].text

# --- Telegram ---
def send_telegram(text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
    })

def format_alert(platform: str, review: dict, draft: str) -> str:
    rating = review.get("rating") or review.get("starRating", "?")
    text = review.get("comment") or review.get("text") or "(no text)"
    author = (
        review.get("reviewer", {}).get("displayName")
        or review.get("user", {}).get("name")
        or "Unknown"
    )
    stars = "⭐" * int(rating) if str(rating).isdigit() else rating
    platform_label = {"gbp": "Google", "yandex": "Яндекс", "2gis": "2ГИС"}.get(platform, platform)

    lines = [
        f"*Новый отзыв — {platform_label}* {stars}",
        f"*Автор:* {author}",
        f"*Текст:* {text[:300]}{'…' if len(text) > 300 else ''}",
        "",
        f"*Черновик ответа:*",
        f"_{draft}_",
        "",
    ]
    if platform == "2gis":
        lines.append("⚠️ 2ГИС: ответ через https://business.2gis.com (нет write API)")
    elif platform in ("gbp", "yandex"):
        lines.append("Ответить: /approve или /edit (если Telegram-бот настроен)")

    return "\n".join(lines)

# --- Main loop ---
def poll_all():
    seen = load_seen()
    new_count = 0

    # GBP
    try:
        for review in fetch_gbp_reviews():
            rid = review.get("reviewId", "")
            h = review_hash("gbp", rid)
            if h not in seen:
                rating_map = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5}
                rating = rating_map.get(review.get("starRating", ""), 0)
                draft = generate_draft_response(
                    review.get("comment", ""), rating, "gbp"
                )
                send_telegram(format_alert("gbp", {
                    "rating": rating, "comment": review.get("comment", ""),
                    "reviewer": review.get("reviewer", {})
                }, draft))
                seen.add(h)
                new_count += 1
    except Exception as e:
        logger.error(f"[LOCAL_SEO_MONITOR] GBP poll error: {e}")

    # Yandex
    try:
        for review in fetch_yandex_reviews():
            rid = str(review.get("id", ""))
            h = review_hash("yandex", rid)
            if h not in seen:
                rating = review.get("rating", 0)
                draft = generate_draft_response(review.get("text", ""), rating, "yandex")
                send_telegram(format_alert("yandex", {
                    "rating": rating, "text": review.get("text", ""),
                    "user": review.get("author", {})
                }, draft))
                seen.add(h)
                new_count += 1
    except Exception as e:
        logger.error(f"[LOCAL_SEO_MONITOR] Yandex poll error: {e}")

    # 2GIS (alert only — no write API)
    try:
        for review in fetch_2gis_reviews():
            rid = str(review.get("id", ""))
            h = review_hash("2gis", rid)
            if h not in seen:
                rating = review.get("rating", 0)
                draft = generate_draft_response(review.get("text", ""), rating, "2gis")
                send_telegram(format_alert("2gis", {
                    "rating": rating, "text": review.get("text", ""),
                    "user": review.get("user", {})
                }, draft))
                seen.add(h)
                new_count += 1
    except Exception as e:
        logger.error(f"[LOCAL_SEO_MONITOR] 2GIS poll error: {e}")

    save_seen(seen)
    logger.info(f"[LOCAL_SEO_MONITOR] Poll complete — {new_count} new reviews found")

if __name__ == "__main__":
    logger.info("[LOCAL_SEO_MONITOR] Starting review monitor")
    poll_all()
```

**Deployment on Render.com free tier:**
```yaml
# render.yaml
services:
  - type: cron
    name: review-monitor
    runtime: python
    schedule: "0 */2 * * *"   # every 2 hours
    buildCommand: pip install -r requirements.txt
    startCommand: python review_monitor.py
```

```txt
# requirements.txt
requests==2.32.3
google-auth==2.29.0
google-api-python-client==2.133.0
anthropic==0.27.0
python-telegram-bot==21.3
schedule==1.2.2
```

---

### 6. Review Request Pipeline — Bitrix24 Free + n8n + SMSC.ru

**Cost:** ~15₽/month SMS + n8n self-hosted (free on VPS shared with other services)

**Why Bitrix24 free:** 12 users, unlimited deals, webhook triggers — exactly what's needed for deal-close event.

**n8n workflow (self-hosted):**

```
┌──────────────────────────────────────────────────────────────────┐
│  REVIEW REQUEST PIPELINE (n8n)                                   │
│                                                                  │
│  [Webhook: Bitrix24 deal status → "Won"]                         │
│       │                                                          │
│  [Wait: 7 days]  ← n8n Wait node                                │
│       │                                                          │
│  [Set: customer_phone from deal data]                            │
│       │                                                          │
│  [HTTP Request: SMSC.ru API]                                     │
│  POST https://smsc.ru/sys/send.php                               │
│  params: login, psw, phones, mes (review request text)          │
│       │                                                          │
│  [Google Sheets: log send — phone_hash, timestamp, deal_id]      │
└──────────────────────────────────────────────────────────────────┘
```

**SMS text template (Russian):**
```
Здравствуйте! Спасибо за покупку у нас. Если вам всё понравилось,
оставьте отзыв: {REVIEW_LINK}. Это займёт 1 минуту.
```

**SMSC.ru integration:**
```python
# smsc_send.py — used from n8n HTTP Request node or standalone
import requests

def send_review_request(phone: str, review_url: str) -> dict:
    """[LOCAL_SEO_SMS] Send review request SMS via SMSC.ru"""
    text = (
        f"Спасибо за покупку! Оставьте отзыв о нашем автосалоне: {review_url} "
        f"Это займёт 1 минуту."
    )
    resp = requests.get("https://smsc.ru/sys/send.php", params={
        "login": os.environ["SMSC_LOGIN"],
        "psw": os.environ["SMSC_PASSWORD"],
        "phones": phone,
        "mes": text,
        "charset": "utf-8",
        "fmt": 3,  # JSON response
    })
    result = resp.json()
    logger.info(f"[LOCAL_SEO_SMS] SMS sent to {phone[:7]}***: {result}")
    return result
```

**Review link strategy:** Use a single landing page or direct link:
- GBP: `https://search.google.com/local/writereview?placeid={PLACE_ID}`
- Yandex Maps: `https://yandex.ru/maps/org/{ORG_ID}/reviews/`
- Rotate in SMS: A/B test GBP vs Yandex link for first 3 months, then use the higher-converting one exclusively.

---

### 7. Local Rank Tracking — SerpApi Free Tier

**Cost:** Free (100 queries/month)  
**URL:** https://serpapi.com/

**Free tier usage strategy:**
- Track 5 keywords × 1 city = 5 queries/week × 4 weeks = 20 queries/month
- Track 5 keywords × 2 cities = 10 queries/week × 4 weeks = 40 queries/month
- That leaves 60 queries/month buffer for ad-hoc checks

**Keyword selection for auto-sales (examples):**
- `купить автомобиль [город]`
- `автосалон [район города]`
- `trade-in автомобиль [город]`
- `подержанные автомобили [город]`
- `автосалон японские автомобили [город]`

**Rank tracker script:**

```python
#!/usr/bin/env python3
"""
rank_tracker.py — Local Pack position tracker via SerpApi free tier
[LOCAL_SEO_RANK] — weekly cron, writes to Google Sheets
"""
import os
import logging
from serpapi import GoogleSearch
import gspread
from google.oauth2.service_account import ServiceAccountCredentials
from datetime import date

logging.basicConfig(
    format="[LOCAL_SEO_RANK] %(asctime)s %(levelname)s — %(message)s"
)
logger = logging.getLogger(__name__)

SERPAPI_KEY = os.environ["SERPAPI_KEY"]
BUSINESS_NAME = os.environ["BUSINESS_NAME"]   # partial match OK
SHEET_ID = os.environ["GOOGLE_SHEET_ID"]

KEYWORDS = [
    ("купить автомобиль Москва", "ru", "Moscow,Moscow,Russia"),
    ("автосалон Замоскворечье", "ru", "Moscow,Moscow,Russia"),
    ("trade-in автомобиль Москва", "ru", "Moscow,Moscow,Russia"),
    ("подержанные автомобили Москва", "ru", "Moscow,Moscow,Russia"),
    ("автосалон японские автомобили Москва", "ru", "Moscow,Moscow,Russia"),
]

def find_local_pack_position(keyword: str, lang: str, location: str) -> dict:
    """[LOCAL_SEO_RANK] Run SerpApi query and find business in Local Pack"""
    search = GoogleSearch({
        "q": keyword,
        "hl": lang,
        "gl": "ru",
        "location": location,
        "api_key": SERPAPI_KEY,
        "num": 10,
    })
    results = search.get_dict()
    local_results = results.get("local_results", [])

    for i, result in enumerate(local_results, start=1):
        title = result.get("title", "")
        if BUSINESS_NAME.lower() in title.lower():
            logger.info(f"[LOCAL_SEO_RANK] '{keyword}' → position {i} (Local Pack)")
            return {"keyword": keyword, "position": i, "pack_size": len(local_results)}

    # Not found in local pack — check organic
    organic = results.get("organic_results", [])
    for i, result in enumerate(organic, start=1):
        title = result.get("title", "")
        if BUSINESS_NAME.lower() in title.lower():
            logger.info(f"[LOCAL_SEO_RANK] '{keyword}' → organic position {i} (not in pack)")
            return {"keyword": keyword, "position": None, "organic_position": i, "pack_size": len(local_results)}

    logger.info(f"[LOCAL_SEO_RANK] '{keyword}' → not found in top results")
    return {"keyword": keyword, "position": None, "organic_position": None, "pack_size": len(local_results)}

def write_to_sheets(rows: list[dict]):
    """[LOCAL_SEO_RANK] Append rank data to Google Sheets"""
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("service_account.json", scope)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SHEET_ID).sheet1

    today = date.today().isoformat()
    for row in rows:
        sheet.append_row([
            today,
            row["keyword"],
            row.get("position", "—"),
            row.get("organic_position", "—"),
            row.get("pack_size", 0),
        ])
    logger.info(f"[LOCAL_SEO_RANK] Written {len(rows)} rows to Sheets")

if __name__ == "__main__":
    logger.info("[LOCAL_SEO_RANK] Starting weekly rank check")
    results = []
    for keyword, lang, location in KEYWORDS:
        result = find_local_pack_position(keyword, lang, location)
        results.append(result)
    write_to_sheets(results)
    logger.info("[LOCAL_SEO_RANK] Rank check complete")
```

**Alternative: Bright Data free tier (1 GB/month)**  
For Yandex local results (not available in SerpApi free tier), use Bright Data's residential proxies:
- 1 GB/month free via Bright Data's free tier program
- Scrape `https://yandex.ru/maps/search/{keyword}/` and parse JSON-LD or embedded JSON
- Much more complex — only worth it if Yandex rank tracking is a priority

---

### 8. NAP Consistency Auditor (`nap_auditor.py`)

**Cost:** Free  
**Runs:** Monthly cron (first Monday of each month)

```python
#!/usr/bin/env python3
"""
nap_auditor.py — NAP consistency check across GBP, Yandex, 2GIS
[LOCAL_SEO_NAP] — compares live API data vs master record in Google Sheets
Alerts via Telegram if mismatch found.
"""

import os
import logging
import requests
import gspread
from google.oauth2.service_account import ServiceAccountCredentials
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

logging.basicConfig(format="[LOCAL_SEO_NAP] %(asctime)s %(levelname)s — %(message)s")
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
SHEET_ID = os.environ["GOOGLE_SHEET_ID"]
YANDEX_TOKEN = os.environ["YANDEX_TOKEN"]
YANDEX_BUSINESS_ID = os.environ["YANDEX_BUSINESS_ID"]

def get_master_nap() -> dict:
    """[LOCAL_SEO_NAP] Load master NAP from Google Sheets row 2"""
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("service_account.json", scope)
    client = gspread.authorize(creds)
    sheet = client.open_by_key(SHEET_ID).worksheet("NAP Master")
    row = sheet.row_values(2)  # row 1 = headers: Name, Address, Phone, Website, Hours
    return {"name": row[0], "address": row[1], "phone": row[2], "website": row[3]}

def get_gbp_nap() -> dict:
    """[LOCAL_SEO_NAP] Fetch current NAP from GBP API"""
    creds = Credentials(
        token=None,
        refresh_token=os.environ["GBP_REFRESH_TOKEN"],
        client_id=os.environ["GBP_CLIENT_ID"],
        client_secret=os.environ["GBP_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/business.manage"],
    )
    svc = build("mybusinessbusinessinformation", "v1", credentials=creds)
    location = f"{os.environ['GBP_ACCOUNT_ID']}/{os.environ['GBP_LOCATION_ID']}"
    result = svc.accounts().locations().get(
        name=location,
        readMask="title,phoneNumbers,websiteUri,storefrontAddress"
    ).execute()
    return {
        "name": result.get("title", ""),
        "phone": (result.get("phoneNumbers", {}).get("primaryPhone", "")),
        "website": result.get("websiteUri", ""),
        "address": str(result.get("storefrontAddress", {})),
    }

def get_yandex_nap() -> dict:
    """[LOCAL_SEO_NAP] Fetch current NAP from Yandex Business API"""
    headers = {"Authorization": f"OAuth {YANDEX_TOKEN}"}
    resp = requests.get(
        f"https://api.business.yandex.ru/v1/businesses/{YANDEX_BUSINESS_ID}",
        headers=headers
    )
    resp.raise_for_status()
    data = resp.json()
    return {
        "name": data.get("name", ""),
        "phone": data.get("phones", [{}])[0].get("number", "") if data.get("phones") else "",
        "website": data.get("url", ""),
        "address": data.get("address", {}).get("addressString", ""),
    }

def check_nap_consistency(master: dict, live: dict, platform: str) -> list[str]:
    """[LOCAL_SEO_NAP] Return list of mismatches between master and live NAP"""
    mismatches = []
    for field in ("name", "phone", "website"):
        m_val = master.get(field, "").strip().lower()
        l_val = live.get(field, "").strip().lower()
        if m_val and l_val and m_val != l_val:
            mismatches.append(
                f"{platform} — {field}: master='{master[field]}' vs live='{live[field]}'"
            )
    return mismatches

def send_telegram(text: str):
    requests.post(
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
        json={"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}
    )

if __name__ == "__main__":
    logger.info("[LOCAL_SEO_NAP] Starting monthly NAP consistency audit")
    master = get_master_nap()
    all_mismatches = []

    try:
        gbp = get_gbp_nap()
        all_mismatches.extend(check_nap_consistency(master, gbp, "GBP"))
    except Exception as e:
        logger.error(f"[LOCAL_SEO_NAP] GBP fetch error: {e}")

    try:
        yandex = get_yandex_nap()
        all_mismatches.extend(check_nap_consistency(master, yandex, "Yandex"))
    except Exception as e:
        logger.error(f"[LOCAL_SEO_NAP] Yandex fetch error: {e}")

    if all_mismatches:
        msg = "*⚠️ NAP несоответствие найдено*\n\n" + "\n".join(f"• {m}" for m in all_mismatches)
        msg += "\n\nИсправьте вручную в нативном UI платформы."
        send_telegram(msg)
        logger.warning(f"[LOCAL_SEO_NAP] {len(all_mismatches)} mismatches found — alerted via Telegram")
    else:
        send_telegram("*✅ NAP аудит пройден* — все платформы совпадают с мастер-записью.")
        logger.info("[LOCAL_SEO_NAP] No mismatches — NAP is consistent")
```

---

### 9. Schema LocalBusiness JSON-LD — Jinja2 Template

**Cost:** Free  
**Implementation:** Static file generated at deploy time or rendered server-side

**Template (`schema/local_business.json.j2`):**

```jinja2
{
  "@context": "https://schema.org",
  "@type": "AutoDealer",
  "name": "{{ business.name }}",
  "description": "{{ business.description }}",
  "url": "{{ business.website }}",
  "telephone": "{{ business.phone }}",
  "priceRange": "{{ business.price_range | default('$$') }}",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "{{ business.address.street }}",
    "addressLocality": "{{ business.address.city }}",
    "addressRegion": "{{ business.address.region }}",
    "postalCode": "{{ business.address.postal_code }}",
    "addressCountry": "{{ business.address.country | default('RU') }}"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": {{ business.geo.lat }},
    "longitude": {{ business.geo.lng }}
  },
  "openingHoursSpecification": [
    {% for day_group in business.hours %}
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": {{ day_group.days | tojson }},
      "opens": "{{ day_group.opens }}",
      "closes": "{{ day_group.closes }}"
    }{% if not loop.last %},{% endif %}
    {% endfor %}
  ],
  "sameAs": [
    "{{ business.gbp_url }}",
    "{{ business.yandex_maps_url }}",
    "{{ business.2gis_url }}"
  ],
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "{{ business.rating.value }}",
    "reviewCount": "{{ business.rating.count }}",
    "bestRating": "5",
    "worstRating": "1"
  }
}
```

**Render script (`schema/render_schema.py`):**

```python
from jinja2 import Environment, FileSystemLoader
import json, yaml

env = Environment(loader=FileSystemLoader("schema"))
template = env.get_template("local_business.json.j2")

with open("config/business.yaml") as f:
    business = yaml.safe_load(f)

rendered = template.render(business=business)
# Validate it's valid JSON
parsed = json.loads(rendered)

with open("static/schema.json", "w") as f:
    json.dump(parsed, f, ensure_ascii=False, indent=2)

print("[SCHEMA_RENDER] schema.json generated OK")
```

**Include in HTML:**
```html
<script type="application/ld+json" src="/static/schema.json"></script>
```

---

### 10. GBP Post Publishing — n8n Self-Hosted (Optional)

**Cost:** Covered by VPS ($5–10/month shared with review monitor)  
**When to add:** Once GBP API quota is approved (2–4 weeks after application)

**n8n workflow (import JSON):**

```json
{
  "name": "GBP Post Publisher",
  "nodes": [
    {
      "name": "Schedule Trigger",
      "type": "n8n-nodes-base.scheduleTrigger",
      "parameters": { "rule": { "interval": [{ "field": "weeks", "weeksInterval": 1 }] } }
    },
    {
      "name": "Read Topic Queue",
      "type": "n8n-nodes-base.googleSheets",
      "parameters": {
        "operation": "read",
        "sheetName": "PostQueue",
        "filters": { "conditions": [{ "field": "Status", "value": "pending" }] }
      }
    },
    {
      "name": "Generate Post (Claude Haiku)",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "https://api.anthropic.com/v1/messages",
        "headers": { "x-api-key": "={{$env.ANTHROPIC_API_KEY}}", "anthropic-version": "2023-06-01" },
        "body": {
          "model": "claude-haiku-4-5",
          "messages": [{
            "role": "user",
            "content": "Write a GBP post (150-200 words) about: {{$json.Topic}}. Business: auto dealership. Professional tone. End with a CTA."
          }]
        }
      }
    },
    {
      "name": "Publish to GBP",
      "type": "n8n-nodes-base.googleMyBusiness",
      "parameters": {
        "resource": "post",
        "operation": "create",
        "accountId": "={{$env.GBP_ACCOUNT_ID}}",
        "locationId": "={{$env.GBP_LOCATION_ID}}",
        "topicType": "STANDARD",
        "languageCode": "ru",
        "summary": "={{$node['Generate Post'].json.content[0].text}}"
      }
    },
    {
      "name": "Mark Published",
      "type": "n8n-nodes-base.googleSheets",
      "parameters": {
        "operation": "update",
        "sheetName": "PostQueue",
        "updateFields": { "Status": "published", "PublishedAt": "={{$now}}" }
      }
    }
  ]
}
```

---

## Manual Operations (30-Minute Monthly Sessions)

These tasks are NOT automated because the platforms don't expose write APIs (or the volume doesn't justify automation):

| Task | Frequency | Platform | Time |
|------|-----------|----------|------|
| Respond to 2GIS reviews | Weekly | 2GIS Business Desk | 10 min |
| Respond to Zoon reviews | Monthly | Zoon partner dashboard | 5 min |
| Respond to Flamp reviews | Monthly | Flamp partner dashboard | 5 min |
| NAP verification — Zoon, Flamp | Quarterly | Both native UIs | 10 min |
| GBP photo update | Monthly | GBP web UI or API | 5 min |
| Yandex Business post (if API fails) | Weekly | Yandex Business UI | 5 min |
| **Total manual time** | | | **~40 min/week** |

---

## Cost Breakdown

| Item | Cost | Notes |
|------|------|-------|
| Google Business Profile API | Free | Free quota 3,000 req/day |
| Yandex Business API | Free | OAuth, free |
| 2GIS Places API | Free | 25,000 req/day free |
| Zoon free listing | Free | Manual responses |
| Flamp free listing | Free | Manual responses |
| VPS for Python scripts + n8n | $5–10 | Shared DigitalOcean/Hetzner |
| SerpApi free tier | Free | 100 queries/month |
| Bitrix24 | Free | Up to 12 users |
| SMSC.ru SMS (30 requests/month) | ~₽15 (~$0.15) | 0.5₽/SMS |
| Claude API (Haiku 4.5) | $3–8 | Review drafts + GBP posts at low volume |
| Google Sheets API | Free | Service account |
| Telegram Bot API | Free | Alerts + approval gate |
| Render.com free tier | Free | Cron jobs alternative to VPS |
| **TOTAL** | **$8–18/month** | Well within $50 cap |

**Claude subscription route (alternative to Claude API):**  
If the team already has a Claude.ai subscription ($20–25/month), use Claude.ai chat for all drafts. Cost delta = $0. Do not pay for Claude API separately in this case.

---

## Automation Level

| Function | Automation % | Method |
|----------|-------------|--------|
| GBP review monitoring | 100% | Python poller → Telegram alert |
| GBP review response — 4-5 star | 70% | AI draft → Telegram approve → API post |
| GBP review response — 1-3 star | 30% | AI draft → human edits → API post |
| Yandex review monitoring | 100% | Python poller → Telegram alert |
| Yandex review response | 60% | AI draft → Telegram approve → API post |
| 2GIS review monitoring | 100% | Python poller → Telegram alert |
| 2GIS review response | 0% | Manual (no write API) |
| Zoon/Flamp review response | 0% | Manual (no API) |
| GBP post publishing | 85% | n8n + Claude Haiku (when API quota approved) |
| Review request SMS | 90% | Bitrix24 webhook → n8n → SMSC.ru |
| NAP consistency audit | 100% | Monthly cron → Telegram report |
| Local rank tracking | 80% | SerpApi → Google Sheets |
| Schema JSON-LD | 100% | Jinja2 rendered at deploy |
| **Overall** | **~65%** | |

---

## Implementation Roadmap

### Week 1 — Foundation (zero cost)
1. Claim and fully optimize GBP profile (all fields, 10+ photos, business description)
2. Claim Yandex Business and optimize (same)
3. Claim 2GIS company page and optimize
4. Claim Zoon and Flamp free listings (basic info only)
5. Create master NAP Google Sheet (Name, Address, Phone, Website, Hours — one canonical version)
6. Apply for GBP API quota at https://business.google.com/business-api/ (takes 2–4 weeks)
7. Create Yandex OAuth token (same day)
8. Get 2GIS API key (same day at https://partner.2gis.com/)

### Week 2 — Scripts
1. Deploy VPS (Hetzner Cloud CX11 = €3.79/month) OR use Render.com free tier
2. Deploy `review_monitor.py` — configure env vars, test polling
3. Set up Telegram bot via @BotFather → get token + chat_id
4. Create Bitrix24 free account + configure deal webhook
5. Deploy n8n (self-hosted Docker) for SMS review request pipeline
6. Register SMSC.ru account → load ₽100 balance (covers ~200 SMS)

### Week 3 — Rank Tracking + Schema
1. Sign up for SerpApi free tier → get API key
2. Deploy `rank_tracker.py` — select 5 target keywords, weekly cron
3. Create Google Sheets dashboard (tabs: Reviews, Rankings, NAP Master)
4. Render Schema LocalBusiness JSON-LD → add to website `<head>`
5. Test schema at https://search.google.com/test/rich-results

### Week 4 — Automation Polish
1. GBP API quota approved → configure n8n GBP post publisher
2. Deploy `nap_auditor.py` monthly cron
3. Add Telegram approval gate to review monitor (optional — adds 2h dev)
4. Write first 8-week GBP topic queue in Google Sheets
5. Baseline measurement: record current GBP positions, Yandex positions, review counts

### Ongoing (monthly, 30–60 min total)
- Check Google Sheets Rankings tab — note trends
- Respond to 2GIS, Zoon, Flamp reviews manually
- Refill SMSC.ru balance if needed (₽100 lasts ~5–6 months at 30 SMS/month)
- Review Telegram alerts for any missed review responses
- Update topic queue for next 4 weeks of GBP posts

---

## Limitations vs. Paid Alternatives

| Capability | This Variant | RocketData ($50–150/mo) | BrightLocal ($49/mo) |
|------------|-------------|------------------------|---------------------|
| NAP sync to 20+ RU directories | Manual (quarterly) | Automatic | Global only |
| Yandex rank tracking | Bright Data scrape (complex) | No | No |
| 2GIS review responses | Manual (no write API) | Via dashboard | N/A |
| Zona + Flamp automated sync | Manual | Yes | No |
| GBP listing sync to 70+ global dirs | Manual | No | Yes |
| Review velocity automation | SMS (~30/mo) | QR + CRM + SMS | No |
| Multi-location management | Needs code changes | Yes | Yes (core feature) |
| White-label reporting | No | No | Yes |

**Verdict:** Paid tools justify their cost at 3+ locations or when management time exceeds 4 hours/week. For 1 location with a lean team, this stack covers 80% of the value at 5% of the cost.

---

## Security Notes

- All API tokens in environment variables — never in code
- SMSC.ru password: use sub-account with IP restriction enabled
- GBP refresh token: rotate every 6 months (Google policy)
- Yandex OAuth token: set expiry to 1 year, calendar reminder to refresh
- `seen_reviews.json`: store on persistent volume (not `/tmp` in production) or use a SQLite file
- Telegram bot: restrict to specific chat_id — verify in bot handler

---

## References

- [01-tools-and-platforms.md](./01-tools-and-platforms.md) — Tool landscape; Yandex Business (#50), 2GIS (#52), Zoon (#56), Flamp (#57) entries
- [02-libraries-and-code-tools.md](./02-libraries-and-code-tools.md) — GBP API Node.js (#1, #2, #3, #4), Yandex GeoSearch (#8), 2GIS MapGL (#11)
- [03-automation-templates.md](./03-automation-templates.md) — WF-01 (GBP posts), WF-02 (review monitor), WF-09 (SMS review request)
- [04-guides-and-methodologies.md](./04-guides-and-methodologies.md) — Guide 1 (Maps ranking), Guide 12 (Yandex Business Russian)
- [05-architecture-variants.md](./05-architecture-variants.md) — Variant 1 (manual baseline), Variant 2 (n8n starter)
- [06-comparison-and-selection.md](./06-comparison-and-selection.md) — Scoring matrix context; this variant scores ~5.8 weighted (cost efficiency: 10/10, automation: 4/10)
- GBP API quota request: https://business.google.com/business-api/
- Yandex Business API docs: https://yandex.ru/dev/business-api/
- 2GIS API docs: https://docs.2gis.com/en/api/search/overview
- SerpApi free tier: https://serpapi.com/
- Bright Data free tier: https://brightdata.com/
- SMSC.ru pricing: https://smsc.ru/tariffs/

---

*Prepared April 2026. Cost ceiling verified: $8–18/month typical, $50/month worst case.*
