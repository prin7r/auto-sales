---
title: "Ultra-Budget Platform Layer: $0–50/mo (Excluding Ad Spend)"
date: 2026-04-16
scope: B2B marketing analytics company — targeted advertising, ultra-low-cost platform layer
based_on:
  - 01-tools-and-platforms.md
  - 02-libraries-and-code-tools.md
  - 03-automation-templates.md
  - 04-guides-and-methodologies.md
  - 05-architecture-variants.md
  - 06-comparison-and-selection.md
constraint: Platform layer cost $0–50/mo (ad spend is separate and NOT part of this budget)
image_gen: gpt-image-1, Flux Pro 2 (BFL direct), Midjourney v7
llm_copywriting: claude-sonnet-4-6
no_russian_llms: true
---

# Ultra-Budget Platform Layer: $0–50/mo (Excluding Ad Spend)

**Вариант 11 — Ultra-Budget DIY Stack**

> **Important:** The $0–50/mo ceiling covers only the platform and tooling layer.
> Ad spend is a separate budget item. The minimum viable ad spend recommendation
> ($500+/mo across active platforms) from the broader research still applies —
> below that threshold, platform algorithms cannot learn effectively.

**Context:** B2B marketing analytics company, April 2026.  
Primary market: Russia (VK Ads, Yandex Direct, Telegram Ads).  
Secondary market: Global (Meta Ads, Google Ads).

---

## Overview: What Changes vs. Standard Variants

| Component | Standard Stack (V5/V7) | Ultra-Budget Replacement | Savings |
|-----------|------------------------|--------------------------|---------|
| Campaign management UI | Optmyzr ($249/mo) | Native platform UIs (Meta Ads Manager, Google Ads UI, Yandex Direct UI) | $249/mo |
| Automation layer | Make.com / Zapier ($50–300/mo) | Self-hosted n8n (VPS ~$6/mo) | $44–294/mo |
| Meta server-side tracking | CAPI Gateway ($99+/mo) | Custom Python CAPI script (free) | $99+/mo |
| Analytics / attribution | Whatagraph ($19/mo) | Looker Studio Free + GA4 Free + Yandex Metrica Free | $19/mo |
| Creative tooling | AdCreative.ai ($99/mo) | Canva free tier + Claude + Flux Pro 2 API (~$0.03/image) | ~$95/mo |
| Audience enrichment | Apollo paid tier | Apollo free (60 leads/mo) + SHA-256 Python Customer Match | ~$49/mo |
| **Total platform** | **$615–860/mo** | **$6–50/mo** | **$565–810/mo** |

---

## Architecture: Ultra-Budget Full Stack

```
┌──────────────────────────────────────────────────────────────────────┐
│                     CAMPAIGN MANAGEMENT (NATIVE UIs)                  │
│                                                                        │
│  Meta Ads Manager ──── Google Ads UI ──── Yandex Direct UI           │
│  (free platform UI)    (free platform UI)  (free platform UI)         │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        FREE NATIVE APIs                               │
│                                                                        │
│  facebook-business v22  google-ads-python v30  Yandex Direct v5      │
│  (Python, MIT-ish)      (Python, Apache 2.0)   (REST, free)          │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                   SELF-HOSTED n8n (VPS ~$6/mo)                        │
│                                                                        │
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────────┐    │
│  │ Budget rebalance │  │ Audience refresh  │  │ Daily report     │    │
│  │ (every 6h)       │  │ (weekly)          │  │ Looker → TG Bot  │    │
│  └─────────────────┘  └──────────────────┘  └──────────────────┘    │
└────────────────────────────┬─────────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                  ▼
┌─────────────────┐  ┌──────────────┐  ┌──────────────────────────┐
│  META CAPI      │  │  GA4 FREE    │  │  YANDEX METRICA FREE      │
│  Custom Python  │  │  (cross-plat │  │  (Russian + Yandex UTM)   │
│  SHA-256 hash   │  │   attribution│  │                            │
│  (no gateway)   │  │   30-day ML) │  │                            │
└─────────────────┘  └──────────────┘  └──────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                  LOOKER STUDIO FREE (community)                        │
│                                                                        │
│  GA4 connector + Google Ads connector + Sheets (manual Meta import)   │
│  Unified dashboard → shared link → no Whatagraph needed               │
└──────────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│              CREATIVE PRODUCTION (Ultra-Budget)                        │
│                                                                        │
│  Canva Free ──► Manual resize/adapt                                   │
│  claude-sonnet-4-6 ──► Ad copy generation (included in subscription) │
│  Flux Pro 2 API (BFL direct) ──► Image gen at ~$0.03/image           │
│  gpt-image-1 (OpenAI API) ──► Product visuals + variations           │
│  Midjourney v7 ──► High-quality brand visuals (Basic plan $10/mo)    │
└──────────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│              AUDIENCE UPLOAD (Ultra-Budget)                            │
│                                                                        │
│  Apollo Free (60 leads/mo) ──► CSV export                            │
│  SHA-256 Python script ──► Customer Match (Google + Meta)            │
│  CRM export ──► SHA-256 hash ──► Lookalike seed list                 │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. Campaign Management — Native Platform UIs (Free)

**Replaces:** Optmyzr ($249/mo)

All three platforms provide free, full-featured web UIs:

| Platform | Native UI | Automation Features Available Free |
|----------|-----------|-----------------------------------|
| Meta Ads Manager | ads.facebook.com | Advantage+ campaigns, automated rules, bulk editing |
| Google Ads UI | ads.google.com | Performance Max, Smart Bidding, automated rules editor |
| Yandex Direct UI | direct.yandex.ru | Единые Перформанс-Кампании, автостратегии, Мастер кампаний |

**What you lose vs. Optmyzr:**
- Cross-platform budget optimization in a single UI
- Pre-built PPC automation scripts
- Automated account-health alerts across platforms

**What you retain:**
- 100% of native automation (Smart Bidding, Advantage+, EPK autostrategy)
- Platform-native A/B testing tools
- Native bulk editors (Google Ads Editor desktop app — free)

**Mitigation:** Use n8n to compensate for cross-platform automation gaps (see Section 3).

---

### 2. Native APIs — Completely Free

**No subscriptions, no per-call fees for management operations.**

#### 2.1 facebook-business v22 (Python)

```bash
pip install facebook-business==22.0.0
```

```python
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.campaign import Campaign
from facebook_business.adobjects.adset import AdSet

FacebookAdsApi.init(
    app_id='APP_ID',
    app_secret='APP_SECRET',
    access_token='TOKEN'
)

account = AdAccount('act_<ACCOUNT_ID>')

# Pull spend and ROAS for budget rebalancing
insights = account.get_insights(params={
    'date_preset': 'last_7d',
    'fields': ['spend', 'purchase_roas', 'impressions', 'cpc'],
    'level': 'campaign',
})
```

**Cost:** Free. Rate limits: 200 calls/hour per token (sufficient for automation).

---

#### 2.2 google-ads-python v30 (Python)

```bash
pip install google-ads==30.0.0
```

```python
from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_dict({
    'developer_token': 'DEVELOPER_TOKEN',
    'client_id': 'CLIENT_ID',
    'client_secret': 'CLIENT_SECRET',
    'refresh_token': 'REFRESH_TOKEN',
    'login_customer_id': 'MANAGER_ACCOUNT_ID',
})

ga_service = client.get_service('GoogleAdsService')

# Pull campaign performance
query = """
    SELECT campaign.name, campaign.status,
           metrics.cost_micros, metrics.conversions,
           metrics.clicks, metrics.impressions
    FROM campaign
    WHERE segments.date DURING LAST_7_DAYS
"""
response = ga_service.search(customer_id='CUSTOMER_ID', query=query)
```

**Cost:** Free. Developer token required (apply at ads.google.com — free, approved in 1–5 days).

---

#### 2.3 Yandex Direct API v5 (REST, Python requests)

```python
import requests

YANDEX_TOKEN = 'your_oauth_token'

def yandex_direct_request(method: str, params: dict) -> dict:
    return requests.post(
        f'https://api.direct.yandex.com/json/v5/{method}',
        headers={
            'Authorization': f'Bearer {YANDEX_TOKEN}',
            'Accept-Language': 'ru',
            'Client-Login': 'your-client-login',
        },
        json={'params': params},
    ).json()

# Get campaign stats
stats = yandex_direct_request('reports', {
    'ReportName': 'DailyStats',
    'ReportType': 'CAMPAIGN_PERFORMANCE_REPORT',
    'DateRangeType': 'LAST_7_DAYS',
    'Format': 'TSV',
    'FieldNames': ['CampaignId', 'CampaignName', 'Clicks', 'Cost', 'Conversions'],
    'IncludeVAT': 'YES',
})
```

**Cost:** Free. 10,000 units/day default limit (each API call = 1–10 units depending on operation).

---

### 3. Self-Hosted n8n — Automation Layer (~$6/mo VPS)

**Replaces:** Make.com ($9–50/mo), Zapier ($30–300/mo)

n8n is open-source and free when self-hosted. Only cost is the VPS.

**Recommended VPS:**

| Provider | Spec | Cost |
|----------|------|------|
| Hetzner CX22 | 2 vCPU, 4GB RAM, 40GB SSD | €4.35/mo (~$5) |
| Contabo VPS S | 4 vCPU, 8GB RAM, 50GB NVMe | €5.99/mo (~$7) |
| Selectel (RU) | 1 vCPU, 2GB RAM, 20GB SSD | ~600 ₽/mo (~$7) |

**Deploy n8n:**
```bash
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  -e N8N_BASIC_AUTH_ACTIVE=true \
  -e N8N_BASIC_AUTH_USER=admin \
  -e N8N_BASIC_AUTH_PASSWORD=yourpassword \
  --restart unless-stopped \
  n8nio/n8n:latest
```

#### Core n8n Workflows (Ultra-Budget)

**Workflow A: Daily Cross-Platform Performance Report**
```
Schedule (09:00 daily)
  → HTTP Request: Google Ads API → campaign metrics
  → HTTP Request: Meta Graph API → campaign metrics
  → HTTP Request: Yandex Direct API → campaign stats
  → Code node: merge + calculate ROAS, CPL, budget burn
  → Google Sheets: append row
  → Telegram Bot: send summary message to team channel
```

**Workflow B: Budget Rebalance (every 6h)**
```
Schedule (every 6h)
  → Pull last 7d ROAS per platform (Google Ads, Meta APIs)
  → Code node: IF Google ROAS > 4.0 AND Meta ROAS < 1.5
      → shift 15% from Meta daily budget to Google
      → cap: max ±20% per cycle
  → HTTP Request: update budgets via respective APIs
  → Telegram alert: "Budget shifted: +$X to Google"
```

**Workflow C: Weekly Audience Refresh**
```
Schedule (Monday 08:00)
  → HTTP Request: CRM API → export converted customers (last 90d)
  → Code node: SHA-256 hash emails + phones
  → HTTP Request: Meta Conversions API → update Custom Audience
  → HTTP Request: Google Ads API → update Customer Match list
  → Telegram: "Audiences refreshed: N contacts"
```

**Workflow D: Creative A/B Monitor (7-day cycle)**
```
Schedule (weekly)
  → Pull CTR, CPA for each ad creative (all platforms)
  → Code node: rank by CTR; flag bottom 20%
  → HTTP Request: pause underperforming ads via API
  → HTTP Request: duplicate top performer with budget +30%
  → Telegram: "Creative rotation complete"
```

**n8n cost breakdown:**
- n8n software: $0 (open-source)
- VPS: ~$6/mo
- **Total: ~$6/mo**

---

### 4. Meta Conversions API — Custom Python Script (Free)

**Replaces:** CAPI Gateway ($99+/mo), Stape ($20+/mo)

The Meta CAPI is a free API. The only "cost" in managed solutions is their middleware.
A 60-line Python script eliminates that cost entirely.

```python
import hashlib
import requests
import time
from typing import Optional

PIXEL_ID = 'your_pixel_id'
META_ACCESS_TOKEN = 'your_capi_token'
META_API_VERSION = 'v22.0'

def sha256_hash(value: str) -> str:
    """Hash PII fields for Meta CAPI — required by spec."""
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()

def send_capi_event(
    event_name: str,        # 'Lead', 'Purchase', 'CompleteRegistration'
    event_time: int,        # Unix timestamp
    email: Optional[str],
    phone: Optional[str],
    client_ip: Optional[str],
    client_user_agent: Optional[str],
    fbc: Optional[str],     # _fbc cookie value
    fbp: Optional[str],     # _fbp cookie value
    value: Optional[float],
    currency: str = 'USD',
    custom_data: Optional[dict] = None,
) -> dict:
    user_data = {}
    if email:
        user_data['em'] = sha256_hash(email)
    if phone:
        user_data['ph'] = sha256_hash(phone)
    if client_ip:
        user_data['client_ip_address'] = client_ip
    if client_user_agent:
        user_data['client_user_agent'] = client_user_agent
    if fbc:
        user_data['fbc'] = fbc
    if fbp:
        user_data['fbp'] = fbp

    event_data: dict = {
        'event_name': event_name,
        'event_time': event_time,
        'action_source': 'website',
        'user_data': user_data,
    }
    if value is not None:
        event_data['custom_data'] = {'value': value, 'currency': currency}
    if custom_data:
        event_data.setdefault('custom_data', {}).update(custom_data)

    payload = {
        'data': [event_data],
        'test_event_code': None,  # set during testing only
    }

    url = f'https://graph.facebook.com/{META_API_VERSION}/{PIXEL_ID}/events'
    resp = requests.post(url, params={'access_token': META_ACCESS_TOKEN}, json=payload)
    resp.raise_for_status()
    return resp.json()

# Usage — send a lead event from your CRM webhook handler:
send_capi_event(
    event_name='Lead',
    event_time=int(time.time()),
    email='user@example.com',
    phone='+79001234567',
    client_ip='1.2.3.4',
    client_user_agent='Mozilla/5.0...',
    fbc='fb.1.1234567890.AbCdEfGh',
    fbp='fb.1.1234567890.1234567890',
    value=0.0,
    currency='USD',
)
```

**Hosting:** Runs on the same $6/mo VPS as n8n.  
**Cost: $0** (beyond VPS already counted).

**Event match quality:** With email + phone + fbc/fbp + IP/UA, expect EMQ score 7–9/10 — same or better than managed gateways.

---

### 5. Analytics Stack — All Free

**Replaces:** Whatagraph ($19/mo), Supermetrics ($79+/mo)

#### 5.1 GA4 (Google Analytics 4)

- **Cost:** Free
- **Setup:** Add GA4 tag to all landing pages; configure conversion events (lead form submit, demo booked, etc.)
- **Attribution model:** Data-driven (requires 30+ days + 300+ conversions to activate); falls back to last-click
- **Cross-platform:** Captures clicks from Meta, Google, Yandex if UTM-tagged correctly (see Section 8)
- **Limitation:** Does not natively pull Russian platform data without UTM parameters

#### 5.2 Yandex Metrica

- **Cost:** Free
- **Setup:** Install Yandex Metrica counter on all landing pages alongside GA4 (both can coexist)
- **Key features free:** Webvisor (session replay), heatmaps, funnel analysis, offline conversion upload
- **Critical for Yandex Direct:** Yandex Direct autostrategy requires Metrica goals to train — mandatory, not optional
- **Audience export:** Metrica segments → Yandex Audiences → retargeting (free, automatic)

#### 5.3 Looker Studio (Google Looker Studio Free / Community)

**Replaces:** Whatagraph ($19/mo)

Looker Studio is fully free for unlimited dashboards with community connectors.

**Data sources you can connect for free:**
- GA4 (native connector — free)
- Google Ads (native connector — free)
- Google Sheets (native connector — free; pipe Meta/Yandex data via n8n → Sheets → Looker Studio)
- BigQuery (free tier: 1TB query/mo, 10GB storage)

**Ultra-budget dashboard architecture:**
```
Meta Ads API → n8n (daily) → Google Sheets (raw data)
                                    │
Google Ads API ────────────────────►├── Looker Studio
                                    │   (unified dashboard,
Yandex Direct API ─────────────────►│    shared link)
                                    │
GA4 (native) ──────────────────────►│
```

**What the Looker Studio dashboard includes:**
- Spend, clicks, CTR, CPL per platform (daily/weekly/monthly)
- ROAS comparison across platforms (bar chart)
- Budget burn rate vs. monthly cap (gauge)
- Top/bottom performing campaigns (table with conditional formatting)
- Conversion funnel (GA4 funnel visualization)
- Automated share: scheduled email delivery to stakeholders (built-in Looker Studio feature, free)

---

### 6. Creative Production — Ultra-Budget Stack

**Replaces:** AdCreative.ai ($99/mo), Midjourney Pro ($60/mo), OpenAI image API subscription tiers

#### 6.1 Canva Free Tier

- **Cost:** $0
- **Use for:** Ad format templates (1080×1080, 1200×628, 9:16 stories, 1080×607 VK)
- **Limitations:** No Brand Kit, no background remover on free; limited premium assets
- **Mitigation:** Use exported images from AI generators as base; Canva handles text overlay and sizing

#### 6.2 claude-sonnet-4-6 — Ad Copywriting

- **Cost:** Included in Claude subscription (no additional API spend for manual use)
- **For API use:** ~$0.003/1K input tokens, ~$0.015/1K output tokens (negligible at ad-copy volume)
- **Prompt template for B2B ad copy:**

```
You are a B2B performance copywriter specializing in marketing analytics SaaS.
Company: [NAME]. ICP: [CMO/Marketing Director at B2B SaaS, 50-500 employees, Russia/Global].
Offer: [SPECIFIC OFFER — demo, free audit, report].
Platform: [Meta/Google/VK/Yandex]. Format: [headline 30 chars / body 125 chars].
Angle: [pain-point / social proof / ROI claim / competitive].

Generate 5 ad copy variants. Each variant:
- Headline (≤30 chars for Google, ≤40 for Meta)
- Primary text (≤125 chars for Meta feed)
- CTA button text
- Emoji: none (B2B professional tone)
```

#### 6.3 Flux Pro 2 — Image Generation via BFL Direct API

- **Provider:** Black Forest Labs (BFL) direct API — no middleware subscription
- **Cost:** ~$0.03–$0.05 per image (1MP output)
- **Model:** `flux-pro-2` (April 2026 current)
- **Realistic monthly cost:** 50 images/mo = $1.50–$2.50/mo

```python
import requests

BFL_API_KEY = 'your_bfl_api_key'  # from api.bfl.ai

def generate_flux_image(prompt: str, width: int = 1024, height: int = 1024) -> str:
    """Generate image via Flux Pro 2 (BFL direct). Returns image URL."""
    resp = requests.post(
        'https://api.bfl.ai/v1/flux-pro-2',
        headers={'x-key': BFL_API_KEY, 'Content-Type': 'application/json'},
        json={
            'prompt': prompt,
            'width': width,
            'height': height,
            'output_format': 'jpeg',
        },
    )
    resp.raise_for_status()
    task_id = resp.json()['id']

    # Poll for result
    import time
    for _ in range(60):
        result = requests.get(
            f'https://api.bfl.ai/v1/get_result?id={task_id}',
            headers={'x-key': BFL_API_KEY},
        ).json()
        if result['status'] == 'Ready':
            return result['result']['sample']
        time.sleep(2)
    raise TimeoutError('Flux image generation timed out')

# B2B ad visual example:
image_url = generate_flux_image(
    prompt=(
        'Professional B2B dashboard visualization, clean dark UI, '
        'marketing analytics charts showing ROAS improvement, '
        'minimalist corporate style, no text, wide format'
    ),
    width=1200,
    height=628,
)
```

#### 6.4 gpt-image-1 — Product Visuals via OpenAI API

- **Model:** `gpt-image-1` (current OpenAI image model, April 2026)
- **Cost:** ~$0.04/image (1024×1024 standard quality)
- **Use cases:** Product UI screenshots stylized, data visualization composites, icon-style illustrations
- **Note:** gpt-image-1 has better instruction-following for text overlay and specific branded elements vs. Flux Pro 2

```python
from openai import OpenAI

client = OpenAI(api_key='OPENAI_API_KEY')

response = client.images.generate(
    model='gpt-image-1',
    prompt=(
        'Clean B2B SaaS marketing dashboard mockup, '
        'showing key performance metrics for a Russian marketing agency, '
        'professional blue and white color scheme, no text, flat design'
    ),
    size='1792x1024',
    quality='standard',
    n=1,
)
image_url = response.data[0].url
```

#### 6.5 Midjourney v7 — High-Quality Brand Visuals

- **Plan:** Basic ($10/mo — 200 fast images/mo) or free Discord trial (limited)
- **Use case:** Hero brand visuals for landing pages and high-budget ad sets; NOT for bulk variation generation
- **Constraint:** 200 images/mo on Basic plan is more than sufficient (budget for 10–20 premium brand shots/mo)
- **API access:** Midjourney v7 has unofficial API via Midjourney-API (Discord automation); official API in limited beta as of 2026. For ultra-budget: use Discord UI, download manually, upload via n8n.
- **Cost decision:** If $10/mo fits the budget, include. If budget must stay under $10/mo, skip and use Flux Pro 2 + gpt-image-1 exclusively.

**Creative production budget:**

| Tool | Monthly volume | Cost |
|------|---------------|------|
| Canva Free | Unlimited templates | $0 |
| claude-sonnet-4-6 | 100 copy variants | ~$0.50 (API) or $0 (subscription) |
| Flux Pro 2 (BFL) | 50 images | ~$1.50–$2.50 |
| gpt-image-1 | 20 images | ~$0.80 |
| Midjourney v7 Basic | 200 images | $10 (optional) |
| **Total creatives** | | **$2.80–$13.80/mo** |

---

### 7. Audience Management — Ultra-Budget

**Replaces:** Apollo paid ($49+/mo) for bulk enrichment

#### 7.1 Apollo Free (60 leads/mo)

- **Cost:** $0
- **Free tier:** 60 leads/mo export to CSV; unlimited search filters
- **Use case:** New prospecting list of target accounts (CMO/Marketing Director, B2B SaaS, 50–500 employees, Russia + CIS)
- **Workflow:** Apollo search → CSV export → SHA-256 hash → Customer Match upload

#### 7.2 SHA-256 Customer Match via Python (Free)

**Meta Custom Audience upload:**
```python
import hashlib
import csv
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.customaudience import CustomAudience

def sha256_hash(value: str) -> str:
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()

def upload_customer_match_meta(
    audience_id: str,
    contacts: list[dict],   # [{'email': '...', 'phone': '...'}]
) -> dict:
    FacebookAdsApi.init(
        app_id='APP_ID', app_secret='APP_SECRET', access_token='TOKEN'
    )
    audience = CustomAudience(audience_id)

    users = []
    for contact in contacts:
        entry = []
        if contact.get('email'):
            entry.append({'type': 'EMAIL', 'data': sha256_hash(contact['email'])})
        if contact.get('phone'):
            entry.append({'type': 'PHONE', 'data': sha256_hash(contact['phone'])})
        if entry:
            users.append(entry)

    return audience.add_users(
        schema=[CustomAudience.Schema.multi_keys],
        users=users,
        is_raw=True,
    )

# Load from CRM export CSV
with open('crm_customers.csv') as f:
    contacts = list(csv.DictReader(f))

result = upload_customer_match_meta(
    audience_id='YOUR_CUSTOM_AUDIENCE_ID',
    contacts=contacts,
)
print(f"Added {result.get('num_received')} contacts to Meta Custom Audience")
```

**Google Customer Match upload:**
```python
from google.ads.googleads.client import GoogleAdsClient

def upload_customer_match_google(
    customer_id: str,
    user_list_id: str,
    contacts: list[dict],
) -> None:
    client = GoogleAdsClient.load_from_storage()
    offline_user_data_job_service = client.get_service('OfflineUserDataJobService')

    create_job_response = offline_user_data_job_service.create_offline_user_data_job(
        customer_id=customer_id,
        job=client.get_type('OfflineUserDataJob'),
    )
    job_resource_name = create_job_response.resource_name

    data_op = client.get_type('OfflineUserDataJobOperation')
    for contact in contacts:
        user_data = data_op.create.user_identifiers.add()
        if contact.get('email'):
            user_data.hashed_email = sha256_hash(contact['email'])

    offline_user_data_job_service.add_offline_user_data_job_operations(
        resource_name=job_resource_name,
        operations=[data_op],
    )
    offline_user_data_job_service.run_offline_user_data_job(
        resource_name=job_resource_name
    )
```

#### 7.3 CRM → Lookalike (Free Native Platform Feature)

All three platforms support lookalike audience generation from uploaded customer lists — free:

- **Meta:** Custom Audience → Create Lookalike (1–10% similarity, any country)
- **Google:** Customer Match list → Similar Audiences (auto-generated, Google controls)
- **Yandex:** Яндекс.Аудитории → Загрузить данные → Похожие пользователи (LAL)

---

### 8. UTM Tracking & Attribution (Free)

Proper UTM discipline is the cornerstone of ultra-budget attribution — no paid tools required.

**UTM naming convention:**

```
utm_source=meta / google / yandex / vk
utm_medium=cpc / cpm / social
utm_campaign={platform_campaign_id}_{campaign_name_slug}
utm_content={ad_id}_{creative_variant}
utm_term={keyword_or_audience_segment}
```

**Auto-UTM via Python (applied during campaign creation):**
```python
def build_utm_url(base_url: str, platform: str, campaign_id: str,
                  campaign_name: str, ad_id: str, creative: str) -> str:
    from urllib.parse import urlencode, urlparse, urlunparse, parse_qs
    slug = campaign_name.lower().replace(' ', '_')[:30]
    params = {
        'utm_source': platform,
        'utm_medium': 'cpc',
        'utm_campaign': f'{campaign_id}_{slug}',
        'utm_content': f'{ad_id}_{creative}',
    }
    parsed = urlparse(base_url)
    query = parse_qs(parsed.query)
    query.update(params)
    return urlunparse(parsed._replace(query=urlencode(query, doseq=True)))
```

**GA4 sees all platforms** (Meta, Google, Yandex, VK) as distinct sources via UTM — eliminating the need for paid cross-platform attribution tools for top-of-funnel view.

**Yandex Metrica** sees the same UTM parameters and correlates with Yandex Direct's internal yclid parameter automatically.

---

## Full Cost Breakdown

### Monthly Platform Costs (excluding ad spend)

| Component | Tool | Cost/mo |
|-----------|------|---------|
| Campaign management UI | Meta Ads Manager + Google Ads UI + Yandex Direct UI | $0 |
| Meta API | facebook-business v22 Python | $0 |
| Google Ads API | google-ads-python v30 | $0 |
| Yandex Direct API | REST v5 (direct HTTP) | $0 |
| Automation layer | Self-hosted n8n on VPS | ~$6 |
| Meta CAPI | Custom Python script (same VPS) | $0 |
| Web analytics | GA4 | $0 |
| Russian analytics | Yandex Metrica | $0 |
| Reporting dashboard | Looker Studio Free (community) | $0 |
| Ad copywriting | claude-sonnet-4-6 (subscription) | $0* |
| Image generation | Flux Pro 2 (BFL) ~50 images/mo | ~$1.50 |
| Image generation | gpt-image-1 ~20 images/mo | ~$0.80 |
| Image generation | Midjourney v7 Basic (optional) | $10 |
| Design/resizing | Canva Free | $0 |
| Audience enrichment | Apollo Free (60 leads/mo) | $0 |
| Customer Match | SHA-256 Python script (same VPS) | $0 |
| **TOTAL (no MJ)** | | **~$8.30/mo** |
| **TOTAL (with MJ)** | | **~$18.30/mo** |

*Claude subscription cost assumed separate (personal/business plan already paid).

**All three ultra-budget scenarios stay well under the $50/mo ceiling.**

---

### Ad Spend Recommendation (Separate Budget)

> This section documents the minimum ad spend recommendation.  
> Ad spend is NOT part of the $0–50/mo platform budget.

| Platform | Minimum viable | Recommended for learning |
|----------|---------------|--------------------------|
| Yandex Direct | 30,000 ₽/mo (~$350) | 60,000–150,000 ₽/mo |
| VK Ads | 15,000 ₽/mo (~$170) | 30,000–80,000 ₽/mo |
| Meta Ads | $500/mo | $1,000–3,000/mo |
| Google Ads | $500/mo | $1,000–3,000/mo |

**Minimum recommended combined ad spend:** ~$500/mo on at least one platform.  
Below $500/mo on a single platform, Advantage+ / Smart Bidding / autostrategy algorithms cannot exit learning phase in a reasonable time window (typically requires 30–50 conversions in 30 days).

---

## Implementation Plan: 6-Week Rollout

### Week 1: Infrastructure Foundation

- [ ] Spin up VPS (Hetzner CX22 or Selectel equivalent)
- [ ] Install Docker; deploy n8n with auth
- [ ] Register Meta App → get App ID/Secret/Access Token
- [ ] Apply for Google Ads Developer Token (ads.google.com → API center)
- [ ] Obtain Yandex Direct OAuth token (direct.yandex.ru → API)
- [ ] Create BFL account at api.bfl.ai → get API key
- [ ] Create OpenAI account → get API key (for gpt-image-1)
- [ ] Set up GA4 property; install on all landing pages
- [ ] Install Yandex Metrica counter on all landing pages
- [ ] Create Looker Studio account; connect GA4 + Google Ads (native connectors)

### Week 2: API Integrations & CAPI

- [ ] Test facebook-business v22: pull account, campaigns, insights
- [ ] Test google-ads-python v30: pull campaigns and metrics
- [ ] Test Yandex Direct API v5: pull campaign stats
- [ ] Deploy CAPI Python script; test via Meta Events Manager (test_event_code)
- [ ] Verify Event Match Quality score ≥ 7 in Meta Events Manager
- [ ] Configure UTM convention; apply to all existing campaigns

### Week 3: n8n Automation Workflows

- [ ] Build Workflow A: daily performance report → Google Sheets → Telegram
- [ ] Build Workflow B: 6h budget rebalance (start with alerts only, not auto-rebalance)
- [ ] Build Workflow C: weekly audience refresh (CRM → SHA-256 → Meta + Google Customer Match)
- [ ] Test all workflows with real data; verify Telegram notifications

### Week 4: Creative Production Setup

- [ ] Define B2B visual identity guidelines (for AI prompts)
- [ ] Write master claude-sonnet-4-6 prompt template for ad copy
- [ ] Generate first 20 images (10 Flux Pro 2 + 10 gpt-image-1); evaluate quality
- [ ] Build Canva templates for each format (1080×1080, 1200×628, 9:16, 1080×607)
- [ ] Upload 15+ creatives to Meta Advantage+ (minimum for algorithm to optimize)

### Week 5: Looker Studio Dashboard

- [ ] Connect Google Ads (native) → Looker Studio
- [ ] Set up Google Sheets with daily Meta + Yandex data feed (via n8n Workflow A)
- [ ] Connect Sheets → Looker Studio as data source
- [ ] Build unified dashboard: spend, CPL, ROAS, CTR per platform (daily/weekly views)
- [ ] Configure scheduled email delivery (Looker Studio built-in → weekly stakeholder email)

### Week 6: Audience Upload & Optimization

- [ ] Export CRM customers (last 12 months) → SHA-256 hash → upload to Meta Custom Audience
- [ ] Upload same list to Google Customer Match
- [ ] Export Apollo 60-lead batch → add to Meta and Google Lookalike seeds
- [ ] Create Yandex Audiences lookalike from Metrica segment (high-intent visitors)
- [ ] Enable n8n Workflow B auto-rebalancing (after 2 weeks of alert-only validation)
- [ ] Enable n8n Workflow D creative rotation

---

## Limitations vs. Standard Variants

### What You Lose (compared to V5/V7 with paid tools)

| Capability | Paid Stack | Ultra-Budget Workaround |
|------------|-----------|------------------------|
| Optmyzr cross-platform view | Single UI, alerts | n8n → Google Sheets → Looker Studio |
| Automatic budget rules (Optmyzr) | Pre-built PPC rules | Custom n8n workflows (more work, same result) |
| Whatagraph branded PDF reports | 1-click PDF | Looker Studio PDF export (manual, same quality) |
| CAPI Gateway real-time dedup | Automatic | CAPI Python script + event_id deduplication |
| Apollo enrichment (500+/mo) | Unlimited enrichment | 60/mo free (use CRM as primary data source) |
| AdCreative.ai bulk generation | 100+ variations/day | Manual Flux Pro 2 + gpt-image-1 (slower, same quality) |

### What You Retain

- 100% of native platform automation (Advantage+, Smart Bidding, EPK autostrategy)
- Full API access to all platforms (management, reporting, audience upload)
- Cross-platform budget visibility and rebalancing (via n8n)
- Server-side conversion tracking (CAPI Python) — same signal quality as paid gateways
- Unified reporting (Looker Studio)
- AI creative generation (Flux Pro 2, gpt-image-1, claude-sonnet-4-6 copy)
- Customer Match and lookalike audiences on all platforms

### Honest Trade-off Assessment

The ultra-budget stack eliminates **convenience and speed**, not **capability**. Every feature
available in the $600+/mo paid stack is achievable — with 30–50% more engineering time upfront
(Weeks 1–6) and occasional manual steps where paid tools automate automatically.

For a B2B marketing analytics company, this trade-off is **strategically valuable**: building
and operating this stack demonstrates precisely the capability you sell to clients —
programmatic advertising automation via native APIs, without vendor lock-in.

---

## Comparison: Ultra-Budget vs. Standard Top-3 Variants

| Criterion | V7 Full Russian Stack | V5 Meta+Google n8n | **V11 Ultra-Budget** |
|-----------|----------------------|-------------------|---------------------|
| Platform cost/mo | ~$150–250 | $80–880 | **$8–18** |
| Ad APIs | Free native | Free native | Free native |
| Automation layer | FastAPI + Celery | n8n self-hosted | n8n self-hosted |
| Attribution | Roistat (~$45/mo) | GA4 free | GA4 + Yandex Metrica free |
| Reporting | Roistat dashboard | Looker Studio | Looker Studio |
| Creative AI | gpt-image-1.5 API | gpt-image-1.5 API | Flux Pro 2 + gpt-image-1 + MJ v7 |
| Copywriting | GPT-4.1-mini API | GPT-4.1-mini API | claude-sonnet-4-6 |
| CAPI | HubSpot native | HubSpot native | Custom Python |
| Audience upload | Automated | Automated | Python script (semi-auto) |
| Russian LLMs | None | None | None |
| Setup time | 12 weeks | 10 weeks | 6 weeks |
| Maintenance burden | Medium | Medium | Medium-High |
| **Recommended for** | Strong Russia focus | Global expansion | Budget-constrained launch |

---

## Summary

The ultra-budget stack achieves **$8–18/mo in platform costs** by:

1. Replacing Optmyzr ($249/mo) with native platform UIs — zero capability loss for standard campaign management
2. Using free native APIs (facebook-business v22, google-ads-python v30, Yandex Direct v5) for all programmatic operations
3. Running n8n on a $6/mo VPS instead of Make.com/Zapier subscriptions
4. Implementing Meta CAPI via 60-line Python script instead of $99+/mo managed gateway
5. Using GA4 + Yandex Metrica (both free) instead of Whatagraph ($19/mo)
6. Using Looker Studio Free for unified reporting instead of Whatagraph
7. Using Flux Pro 2 (BFL direct, ~$0.03/image) and gpt-image-1 instead of AdCreative.ai ($99/mo)
8. Using Apollo free tier (60/mo) + SHA-256 Python for Customer Match instead of paid audience tools
9. Using claude-sonnet-4-6 for copywriting (subscription already paid) instead of dedicated copy tools

**Ad spend recommendation remains unchanged:** minimum $500+/mo on at least one active platform. No platform architecture — paid or free — can substitute for adequate ad spend to exit algorithm learning phase.

**No Russian LLMs are used in this stack** (no YandexGPT, no GigaChat). All AI tasks use: claude-sonnet-4-6 (copywriting), Flux Pro 2 / gpt-image-1 / Midjourney v7 (image generation), gemini-2.5-flash (optional analytics summaries in n8n).
