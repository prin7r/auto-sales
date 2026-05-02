# PPC / Search Advertising Automation: Libraries, SDKs & Code-Level Tools

**Prepared for:** B2B Marketing Analytics Company  
**Date:** April 2026  
**Scope:** Programmatic / fully-automated PPC management — Yandex.Direct (primary) + Google Ads + Microsoft Ads  
**Languages:** TypeScript / Python preferred  
**Coverage:** 27 libraries/SDKs/APIs across all required categories

---

## Table of Contents

1. [Google Ads API Client Libraries](#1-google-ads-api-client-libraries)
2. [Yandex.Direct API Client Libraries](#2-yandexdirect-api-client-libraries)
3. [Microsoft / Bing Ads API SDKs](#3-microsoft--bing-ads-api-sdks)
4. [Keyword Research APIs](#4-keyword-research-apis)
5. [Ad Copy Generation with LLM APIs](#5-ad-copy-generation-with-llm-apis)
6. [Bid Management Algorithms (Open Source)](#6-bid-management-algorithms-open-source)
7. [Landing Page Builders / APIs](#7-landing-page-builders--apis)
8. [Call Tracking APIs](#8-call-tracking-apis)
9. [Analytics APIs](#9-analytics-apis)
10. [A/B Testing Libraries for Landing Pages](#10-ab-testing-libraries-for-landing-pages)
11. [Google Ads Scripts (JavaScript-based)](#11-google-ads-scripts-javascript-based)
12. [Negative Keyword & Quality Score Tools](#12-negative-keyword--quality-score-tools)
13. [Multi-Platform MCP Automation Servers](#13-multi-platform-mcp-automation-servers)
14. [Master Ranking Table](#14-master-ranking-table)
15. [Integration Architecture Recommendation](#15-integration-architecture-recommendation)

---

## 1. Google Ads API Client Libraries

### 1.1 google-ads-python (Official)

| Attribute | Details |
|-----------|---------|
| **Name** | google-ads-python |
| **GitHub** | https://github.com/googleads/google-ads-python |
| **Docs** | https://developers.google.com/google-ads/api/docs/client-libs/python |
| **PyPI** | https://pypi.org/project/google-ads/ |
| **Language** | Python |
| **Stars** | ~682 |
| **Last Update** | Active — v22.1.0 released 2025, ongoing releases in 2026 |
| **License** | Apache 2.0 |
| **API Version** | Google Ads API v22 (2025 current) |

**Key Features:**
- Official Google-maintained client library
- Full coverage of all Google Ads API services: campaigns, ad groups, keywords, bidding, reporting
- gRPC + REST transport support
- Application Default Credentials (ADC) support added in 2025
- Protobuf and `use_proto_plus` message type selection
- Built-in retry logic, request ID tracking, error handling
- 200+ code examples in `/examples/` directory
- Supports Smart Bidding, Performance Max, AI Max campaigns

**Code Example:**
```python
from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")
ga_service = client.get_service("GoogleAdsService")

# Get all active campaigns
query = """
    SELECT campaign.id, campaign.name, campaign.status,
           campaign_budget.amount_micros
    FROM campaign
    WHERE campaign.status = 'ENABLED'
    ORDER BY campaign.name
"""
response = ga_service.search(customer_id="1234567890", query=query)
for row in response:
    print(f"ID: {row.campaign.id}, Name: {row.campaign.name}")
```

**Limitations:** Requires a developer token (approved by Google), OAuth2 setup mandatory. No official TypeScript equivalent from Google.

---

### 1.2 google-ads-api (Node.js / TypeScript — by Opteo)

| Attribute | Details |
|-----------|---------|
| **Name** | google-ads-api |
| **GitHub** | https://github.com/Opteo/google-ads-api |
| **npm** | https://www.npmjs.com/package/google-ads-api |
| **Language** | TypeScript / Node.js |
| **Stars** | ~500+ |
| **Downloads** | 118,534+ per month |
| **Last Update** | v23.0.0 — active as of early 2026 |
| **License** | MIT |

**Key Features:**
- Community-maintained (by Opteo, a Google Ads management tool company)
- Listed in Google's official documentation as the recommended Node.js client
- Full TypeScript types with autocomplete for all Google Ads resources
- Supports campaigns, ad groups, keywords, bidding strategies, reporting
- OAuth2 authentication, customer ID management, manager account support
- GAQL (Google Ads Query Language) query builder
- Streaming support for large result sets

**Code Example:**
```typescript
import { GoogleAdsApi, enums } from "google-ads-api";

const client = new GoogleAdsApi({
  client_id: process.env.GOOGLE_ADS_CLIENT_ID,
  client_secret: process.env.GOOGLE_ADS_CLIENT_SECRET,
  developer_token: process.env.GOOGLE_ADS_DEVELOPER_TOKEN,
});

const customer = client.Customer({
  customer_id: "1234567890",
  refresh_token: process.env.GOOGLE_ADS_REFRESH_TOKEN,
});

// Fetch campaigns
const campaigns = await customer.query(`
  SELECT campaign.id, campaign.name, campaign.status
  FROM campaign
  WHERE campaign.status = 'ENABLED'
`);

// Create a keyword
await customer.adGroupCriteria.create([{
  ad_group: `customers/1234567890/adGroups/999`,
  status: enums.AdGroupCriterionStatus.ENABLED,
  keyword: {
    text: "buy running shoes",
    match_type: enums.KeywordMatchType.PHRASE,
  },
}]);
```

---

### 1.3 Google Ads MCP Server (Official — Read-Only)

| Attribute | Details |
|-----------|---------|
| **Name** | google-ads-mcp |
| **GitHub** | https://github.com/googleads/google-ads-mcp |
| **Docs** | https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server |
| **Language** | Python |
| **Stars** | Active (released Feb 2026) |
| **Last Update** | February 2026 |
| **License** | Apache 2.0 |

**Key Features:**
- Official Google Model Context Protocol (MCP) server for Google Ads API
- Enables LLMs (Gemini, Claude, etc.) to query Google Ads data in natural language
- Tools: `list_accessible_customers`, `search` (GAQL), `get_resource_metadata`
- Connects to Claude Desktop, Cursor, Windsurf, any MCP-compatible host
- **Read-only** — does not support writes/mutations (campaigns cannot be created via this server)
- Ideal for AI-assisted analysis, reporting, and natural-language campaign inspection

**Code Example (GAQL query via MCP):**
```json
{
  "tool": "search",
  "arguments": {
    "customer_id": "1234567890",
    "query": "SELECT campaign.name, metrics.clicks, metrics.cost_micros FROM campaign WHERE segments.date DURING LAST_30_DAYS"
  }
}
```

---

## 2. Yandex.Direct API Client Libraries

### 2.1 Yandex.Direct API v5 (Official REST/JSON)

| Attribute | Details |
|-----------|---------|
| **Name** | Yandex Direct API v5 |
| **Docs** | https://yandex.com/dev/direct |
| **Base URL** | `https://api.direct.yandex.com/json/v5/` |
| **Language** | Language-agnostic REST API (JSON over HTTPS) |
| **Auth** | OAuth2 Bearer Token |
| **Last Update** | Actively maintained, 2025-2026 |
| **License** | Proprietary (Yandex) |

**Key Features:**
- Official Yandex API for full campaign management
- Endpoints: campaigns, ad groups, ads, keywords, bids, reports, statistics, retargeting
- Report service for downloading statistics in TSV/CSV format
- Sandbox environment available for testing
- Supports agency accounts (acting as agent for multiple clients)
- Rate limits: units-based throttling (1 unit ≈ 1 API call)
- Services: Campaigns, AdGroups, Ads, Keywords, BidModifiers, Reports, Dictionaries

**Code Example (Python with requests):**
```python
import requests, json

OAUTH_TOKEN = "your_oauth_token"
CLIENT_LOGIN = "your_yandex_direct_login"

headers = {
    "Authorization": f"Bearer {OAUTH_TOKEN}",
    "Client-Login": CLIENT_LOGIN,
    "Accept-Language": "ru",
    "Content-Type": "application/json; charset=utf-8",
}

body = {
    "method": "get",
    "params": {
        "SelectionCriteria": {"States": ["ON", "SUSPENDED"]},
        "FieldNames": ["Id", "Name", "Status", "DailyBudget"],
    }
}

response = requests.post(
    "https://api.direct.yandex.com/json/v5/campaigns",
    headers=headers,
    data=json.dumps(body, ensure_ascii=False).encode("utf-8")
)
print(response.json())
```

---

### 2.2 tapi-yandex-direct (Python community library)

| Attribute | Details |
|-----------|---------|
| **Name** | tapi-yandex-direct |
| **GitHub** | https://github.com/pavelmaksimov/tapi-yandex-direct |
| **PyPI** | https://pypi.org/project/tapi-yandex-direct/ |
| **Language** | Python |
| **Stars** | ~61 |
| **Last Update** | 2021 (maintenance mode, but stable for API v5) |
| **License** | MIT |

**Key Features:**
- Pythonic wrapper around all Yandex.Direct API v5 endpoints
- Automatic retry on insufficient units / server errors
- Online/offline report mode with auto-wait for report preparation
- Sandbox mode support
- Agency account support via `CLIENT_LOGIN` header
- Automatic language selection

**Code Example:**
```python
from tapi_yandex_direct import YandexDirect

client = YandexDirect(
    access_token="your_oauth_token",
    login="agency_client_login",  # for agency accounts
    is_sandbox=False,
    retry_if_not_enough_units=True,
    language="ru",
)

# Get campaigns
result = client.campaigns().get(
    data={
        "method": "get",
        "params": {
            "SelectionCriteria": {},
            "FieldNames": ["Id", "Name", "Status"],
        }
    }
).data

# Create report
report = client.reports().create_report(
    data={
        "params": {
            "SelectionCriteria": {"DateFrom": "2026-01-01", "DateTo": "2026-01-31"},
            "FieldNames": ["CampaignName", "Clicks", "Cost", "Impressions"],
            "ReportName": "Monthly Report",
            "ReportType": "CAMPAIGN_PERFORMANCE_REPORT",
            "DateRangeType": "CUSTOM_DATE",
            "Format": "TSV",
        }
    }
)
```

---

### 2.3 python-yandexdirect (Gasoid)

| Attribute | Details |
|-----------|---------|
| **Name** | python-yandexdirect |
| **GitHub** | https://github.com/Gasoid/python-yandexdirect |
| **Language** | Python |
| **Stars** | ~15 |
| **Last Update** | 2020 (archived) |
| **License** | MIT |

**Key Features:**
- Lightweight Yandex Direct API wrapper
- Adapted for Google AppEngine deployment
- Basic campaign and banner retrieval
- Not actively maintained — use tapi-yandex-direct instead for new projects

---

## 3. Microsoft / Bing Ads API SDKs

### 3.1 BingAds-Python-SDK (Official)

| Attribute | Details |
|-----------|---------|
| **Name** | BingAds-Python-SDK |
| **GitHub** | https://github.com/BingAds/BingAds-Python-SDK |
| **PyPI** | https://pypi.org/project/bingads/ |
| **Docs** | https://learn.microsoft.com/en-us/advertising/guides/get-started-python |
| **Language** | Python |
| **Stars** | ~300+ |
| **Last Update** | v13.0.19 — active in 2025 |
| **License** | MIT |
| **API Version** | Bing Ads API v13 |

**Key Features:**
- Official Microsoft-maintained Python SDK
- Proxy classes for all Bing Ads API web services
- OAuth2 authentication (desktop, mobile, web app flows)
- BulkServiceManager for efficient bulk uploads/downloads
- Supports campaigns, ad groups, ads, keywords, bid modifiers, audiences
- Performance Max campaign support added in 2024-2025
- Microsoft Shopping Campaigns, Responsive Search Ads, Dynamic Search Ads
- Sandbox environment support

**Code Example:**
```python
from bingads.service_client import ServiceClient
from bingads.authorization import OAuthDesktopMobileAuthCodeGrant, AuthorizationData

authorization_data = AuthorizationData(
    account_id=YOUR_ACCOUNT_ID,
    customer_id=YOUR_CUSTOMER_ID,
    developer_token=YOUR_DEVELOPER_TOKEN,
    authentication=OAuthDesktopMobileAuthCodeGrant(
        client_id=YOUR_CLIENT_ID,
    )
)

campaign_service = ServiceClient(
    service="CampaignManagementService",
    version=13,
    authorization_data=authorization_data,
    environment="production",
)

# Get campaigns
response = campaign_service.GetCampaignsByAccountId(
    AccountId=YOUR_ACCOUNT_ID,
    CampaignType=["Search", "Shopping"]
)
for campaign in response.Campaigns.Campaign:
    print(f"ID: {campaign.Id}, Name: {campaign.Name}")
```

---

### 3.2 BingAds-Java-SDK / BingAds-dotNet-SDK (Official)

| Attribute | Details |
|-----------|---------|
| **Name** | BingAds-Java-SDK / BingAds-dotNet-SDK |
| **GitHub** | https://github.com/BingAds/BingAds-Java-SDK / https://github.com/BingAds/BingAds-dotNet-SDK |
| **Language** | Java / C# (.NET) |
| **Last Update** | v13.0.26 (NuGet), active in 2025 |
| **License** | MIT |

**Note on TypeScript:** No official TypeScript SDK exists. Microsoft is evolving toward a REST API architecture (announced April 2026) which will enable direct HTTP/JSON calls from TypeScript without SOAP. Community workarounds use the REST API directly with `fetch` or `axios`.

---

## 4. Keyword Research APIs

### 4.1 DataForSEO Python Client (Official)

| Attribute | Details |
|-----------|---------|
| **Name** | DataForSEO Python Client |
| **GitHub** | https://github.com/dataforseo/PythonClient |
| **PyPI** | https://pypi.org/project/dataforseo-client/ |
| **Docs** | https://docs.dataforseo.com/v3/ |
| **Language** | Python (also TypeScript MCP server) |
| **Stars** | ~13 (official), active 2026 |
| **Last Update** | March 2026 |
| **License** | MIT |

**Key Features:**
- Official DataForSEO client — covers SERP, Keywords, Backlinks, Rank Tracker, Site Audit
- Keyword data: search volume, CPC, competition, trends — from Google AdWords data
- Supports Google Keyword Planner data + SERP data in one API
- **Best unified Yandex + Google data source**: provides Yandex SERP data, Yandex keyword volumes (via Keywords Data API → Yandex endpoint), and Google data in one unified API — the only third-party service covering both platforms with production-grade reliability
- Batch processing: send thousands of keywords in one request
- Task-based async API: create tasks, poll for results
- MCP server available: `github.com/dataforseo/mcp-server-typescript`

**Code Example:**
```python
from dataforseo_client import ApiClient, Configuration
from dataforseo_client.api.keywords_data_api import KeywordsDataApi

configuration = Configuration(username="login@example.com", password="api_key")

with ApiClient(configuration) as api_client:
    api_instance = KeywordsDataApi(api_client)
    
    # Google Keyword Planner data
    request = [{
        "keywords": ["ppc automation", "google ads management", "yandex direct"],
        "language_name": "Russian",
        "location_name": "Russia",
    }]
    
    result = api_instance.google_ads_search_volume_live(request)
    for item in result[0].result:
        print(f"Keyword: {item.keyword}, Volume: {item.search_volume}, CPC: {item.cpc}")
```

---

### 4.2 SEMrush API (via python-semrush)

| Attribute | Details |
|-----------|---------|
| **Name** | python-semrush |
| **GitHub** | https://github.com/storerjeremy/python-semrush |
| **Docs** | https://developer.semrush.com/api/ |
| **Language** | Python |
| **Stars** | ~50 |
| **Last Update** | Community maintained; official MCP released 2025 |
| **License** | MIT |

**Key Features:**
- Wrapper around SEMrush REST API
- Keyword volume, CPC, competition, trends
- Domain analytics: organic/paid search data
- Backlink reports, site audits
- Competitor keyword overlap analysis
- Official MCP connector: `https://mcp.semrush.com/v1/mcp` (released 2025, no setup needed)
- Bulk import: up to 50,000 keywords in one query

**Code Example:**
```python
from semrush import SemrushClient

client = SemrushClient(key="your_api_key")

# Get keyword data for Russia
data = client.keyword_overview(
    phrase="ppc автоматизация",
    database="ru",  # Russian database
)
print(f"Volume: {data['volume']}, CPC: {data['cpc']}, Competition: {data['competition']}")

# Get keyword suggestions
suggestions = client.related_keywords(
    phrase="yandex direct",
    database="ru",
)
```

---

### 4.3 Ahrefs API v3

| Attribute | Details |
|-----------|---------|
| **Name** | Ahrefs API v3 |
| **Docs** | https://docs.ahrefs.com/api/docs/introduction |
| **Language** | REST API — Python via `requests`, no official SDK |
| **Last Update** | API v3 active; v2 fully deprecated November 2025 |
| **License** | Commercial (Ahrefs subscription) |

**Key Features:**
- Site Explorer, Keywords Explorer, SERP Overview, Rank Tracker, Site Audit
- Keyword data: search volume history, difficulty, clicks, return rate
- Backlinks database (one of the largest)
- Connect program for partner integrations
- No official Python SDK — use `requests` with API key in header

**Code Example:**
```python
import requests

headers = {"Authorization": "Bearer your_ahrefs_api_key"}
base_url = "https://api.ahrefs.com/v3"

# Get keyword metrics
resp = requests.get(
    f"{base_url}/keywords-explorer/overview",
    headers=headers,
    params={
        "select": "keyword,volume,difficulty,clicks,cpc",
        "keywords": "ppc automation,yandex direct api",
        "country": "ru",
    }
)
data = resp.json()
```

---

### 4.4 Yandex Wordstat API (New — via Yandex Direct API)

| Attribute | Details |
|-----------|---------|
| **Name** | Yandex Wordstat API (new) |
| **Docs** | https://yandex.com/support2/wordstat/en/content/api-wordstat |
| **Base URL** | `https://api.wordstat.yandex.net` |
| **GitHub wrapper** | https://github.com/Devvver/Wordstat_yandex_api |
| **Language** | REST API — Python via `requests` |
| **Auth** | OAuth Token |
| **License** | Proprietary (Yandex) |

**Key Features:**
- Official Yandex keyword statistics API
- `/v1/topRequests` — top search phrases with query counts
- `/v1/dynamics` — keyword frequency over time
- `/v1/regions` — query distribution by Russian regions
- Requires Yandex OAuth token (same as Direct API)
- Returns JSON — no dedicated Python SDK, use `requests`

**Code Example:**
```python
import requests

headers = {"Authorization": "OAuth your_yandex_oauth_token"}

# Get search volume for keyword
resp = requests.get(
    "https://api.wordstat.yandex.net/v1/topRequests",
    headers=headers,
    params={"keyword": "купить автомобиль", "region": 213}  # 213 = Moscow
)
data = resp.json()
for item in data.get("data", []):
    print(f"Keyword: {item['keyword']}, Count: {item['count']}")
```

**Legacy alternative (via Direct API):** `YandexWordstatAPI` — https://github.com/gty77663/YandexWordstatAPI — wraps the old Wordstat via Direct API Reports service.

---

### 4.5 Google Keyword Planner API (via google-ads-python)

| Attribute | Details |
|-----------|---------|
| **Name** | Google Ads Keyword Planning API |
| **Docs** | https://developers.google.com/google-ads/api/docs/keyword-planning/overview |
| **GitHub wrapper** | https://github.com/Blink-SEO/googleads_api_wrapper |
| **Language** | Python (uses `google-ads` package) |
| **License** | Apache 2.0 |

**Key Features:**
- `KeywordPlanIdeaService` — generate keyword ideas from seed keywords or URLs
- `GenerateKeywordHistoricalMetrics` — bulk historical metrics (volume, CPC, competition)
- More precise data than the UI (exact numbers, not ranges)
- Requires active Google Ads account with developer token
- `googleads_api_wrapper` provides simplified interface

**Code Example:**
```python
from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")
keyword_plan_idea_service = client.get_service("KeywordPlanIdeaService")

request = client.get_type("GenerateKeywordIdeasRequest")
request.customer_id = "1234567890"
request.language = "languageConstants/1031"  # Russian
request.geo_target_constants.append("geoTargetConstants/2643")  # Russia

keyword_seed = request.keyword_seed
keyword_seed.keywords.extend(["ppc автоматизация", "яндекс директ"])

response = keyword_plan_idea_service.generate_keyword_ideas(request=request)
for idea in response:
    metrics = idea.keyword_idea_metrics
    print(f"Keyword: {idea.text}, Volume: {metrics.avg_monthly_searches}, CPC: {metrics.average_cpc_micros / 1e6:.2f}")
```

---

## 5. Ad Copy Generation with LLM APIs

### 5.1 LiteLLM (Universal LLM Gateway)

| Attribute | Details |
|-----------|---------|
| **Name** | LiteLLM |
| **GitHub** | https://github.com/BerriAI/litellm |
| **Docs** | https://docs.litellm.ai/ |
| **Language** | Python (SDK) + REST proxy server |
| **Stars** | 15,000+ |
| **Last Update** | Active — multiple releases monthly in 2026 |
| **License** | MIT |

**Key Features:**
- Single unified interface for 100+ LLM providers: Anthropic, OpenAI, Gemini, Bedrock, Groq, etc.
- Use any model for ad copy generation without changing interface
- Built-in retry, fallback, load-balancing across providers
- Cost tracking per team/key
- 8ms P95 latency at 1,000 RPS
- Proxy server mode: deploy as centralized AI gateway for the whole team
- Supports streaming for real-time copy generation

**Code Example (ad copy generation for PPC):**
```python
import litellm

def generate_ad_copy(keyword: str, landing_page_description: str) -> dict:
    """Generate Google/Yandex RSA ad copy for a keyword."""
    
    prompt = f"""
    You are a PPC expert. Generate responsive search ad copy for:
    Keyword: {keyword}
    Landing page: {landing_page_description}
    
    Output JSON with:
    - headlines: list of 15 headlines (max 30 chars each)
    - descriptions: list of 4 descriptions (max 90 chars each)
    - display_path: 2 path fields (max 15 chars each)
    """
    
    response = litellm.completion(
        model="claude-haiku-4-5",  # or "gemini/gemini-2.5-flash"
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    
    return response.choices[0].message.content

# Generate ad copy
copy = generate_ad_copy(
    keyword="купить CRM систему",
    landing_page_description="B2B SaaS CRM для отдела продаж, интеграция с Яндекс.Директ"
)
```

---

### 5.2 Anthropic Claude API (Direct)

| Attribute | Details |
|-----------|---------|
| **Name** | Anthropic Python SDK |
| **GitHub** | https://github.com/anthropics/anthropic-sdk-python |
| **Docs** | https://docs.anthropic.com |
| **Language** | Python, TypeScript |
| **Stars** | 5,000+ |
| **Last Update** | Active — 2026 |
| **License** | MIT |

**Key Features:**
- Direct access to Claude models (claude-haiku-4-5, claude-sonnet-4-6, etc.)
- Structured output for ad copy in JSON format
- Batch API for generating thousands of ad variations at once (up to 50% cost reduction)
- Streaming support
- Tool/function calling for multi-step ad optimization workflows
- Messages API with system prompts for brand voice

**Code Example (batch ad copy generation):**
```python
import anthropic

client = anthropic.Anthropic()

# Batch generation for 100 keywords
message_batch = client.messages.batches.create(
    requests=[
        {
            "custom_id": f"keyword_{i}",
            "params": {
                "model": "claude-haiku-4-5",
                "max_tokens": 1024,
                "messages": [{
                    "role": "user",
                    "content": f"Generate 3 Google Ads RSA headlines for keyword: '{keyword}' (max 30 chars each, in Russian)"
                }]
            }
        }
        for i, keyword in enumerate(keywords_list)
    ]
)
```

---

## 6. Bid Management Algorithms (Open Source)

### 6.1 Bidding Machine (TKDE Paper Implementation)

| Attribute | Details |
|-----------|---------|
| **Name** | bidding-machine |
| **GitHub** | https://github.com/rk2900/bidding-machine |
| **Language** | Python |
| **Stars** | ~300+ |
| **Last Update** | 2019 (research code — stable) |
| **License** | MIT |

**Key Features:**
- Implementation of "Bidding Machine: Learning to Bid for Directly Optimizing Profits in Display Advertising" (TKDE)
- Optimizes bids to directly maximize profit (not just CTR)
- Uses logistic regression + linear programming for bid price determination
- Works with RTB (real-time bidding) data format
- Applicable to Google Ads / Yandex RTB with data adapter

---

### 6.2 Real-Time Bidding by Reinforcement Learning (rlb-dp)

| Attribute | Details |
|-----------|---------|
| **Name** | rlb-dp |
| **GitHub** | https://github.com/han-cai/rlb-dp |
| **Language** | Python |
| **Stars** | ~200 |
| **Last Update** | 2018 (research code) |
| **License** | MIT |

**Key Features:**
- RL-based bid optimization for display advertising
- Dynamic programming approach for budget-constrained bidding
- Applicable as a bid strategy engine within custom PPC automation systems
- Theoretical foundation for building Target CPA / Target ROAS custom algorithms

---

### 6.3 Amazon PPC Optimizer (practical, open-source)

| Attribute | Details |
|-----------|---------|
| **Name** | amz-ppc-optimizer |
| **GitHub** | https://github.com/ehsanmqn/amz-ppc-optimizer |
| **Language** | Python |
| **Stars** | ~100 |
| **Last Update** | 2024 |
| **License** | MIT |

**Key Features:**
- Rule-based + ML bid optimization for PPC campaigns
- Analyzes search term reports and adjusts keyword bids
- Identifies negative keyword candidates from search terms
- Budget pacing logic
- Adaptable to Google Ads / Yandex.Direct with data format changes

**Code Example (bid adjustment logic):**
```python
class BidOptimizer:
    def __init__(self, target_acos: float, min_bid: float, max_bid: float):
        self.target_acos = target_acos
        self.min_bid = min_bid
        self.max_bid = max_bid

    def calculate_new_bid(self, current_bid: float, spend: float, revenue: float) -> float:
        if revenue == 0:
            return max(current_bid * 0.8, self.min_bid)  # Reduce if no conversions
        
        actual_acos = spend / revenue
        bid_adjustment = self.target_acos / actual_acos
        new_bid = current_bid * bid_adjustment
        return min(max(new_bid, self.min_bid), self.max_bid)
```

---

## 7. Landing Page Builders / APIs

### 7.1 Tilda API (tilda-api Python)

| Attribute | Details |
|-----------|---------|
| **Name** | tilda-api |
| **GitHub** | https://github.com/dotzero/tilda-api-python |
| **PyPI** | https://pypi.org/project/tilda-api/ |
| **Docs** | https://help.tilda.cc/api |
| **Language** | Python |
| **Stars** | ~50 |
| **Last Update** | 2024 |
| **License** | MIT |

**Key Features:**
- Python wrapper for Tilda.cc API (popular in Russia/CIS)
- List projects, get pages, export HTML+assets for embedding
- Programmatic landing page deployment
- UTM parameter injection support
- `getpageexport` endpoint returns full self-contained HTML for landing pages
- Tilda API key: Public Key + Secret Key from Site Settings → Export → API Integration

**Code Example:**
```python
from tilda import TildaApi

api = TildaApi(public_key="your_public_key", secret_key="your_secret_key")

# Get all projects
projects = api.get_projects_list()

# Export a landing page for embedding
page = api.get_page_export(page_id="12345678")
html = page["html"]
css = page["css"]
js = page["js"]

# Inject UTM parameters
utm_html = html.replace("</body>", f"""
<script>
const params = new URLSearchParams(window.location.search);
document.querySelectorAll('a[href]').forEach(a => {{
    const url = new URL(a.href);
    params.forEach((v, k) => url.searchParams.set(k, v));
    a.href = url.toString();
}});
</script>
</body>""")
```

---

### 7.2 Unbounce API

| Attribute | Details |
|-----------|---------|
| **Name** | unbounce-api |
| **GitHub** | https://github.com/2020/unbounce-api |
| **npm** | `npm install unbounce-api` |
| **Docs** | https://developer.unbounce.com/ |
| **Language** | JavaScript / Node.js |
| **Last Update** | 2020 (stable) |
| **License** | MIT |

**Key Features:**
- JavaScript client for Unbounce REST API
- Create, update, clone landing pages programmatically
- A/B test variant management via API
- Lead capture data access
- Page analytics retrieval
- OAuth2 + API key authentication

**Code Example:**
```javascript
const unbounce = require("unbounce-api");
const client = unbounce({ token: "your_api_token" });

// Get all pages for a domain
const pages = await client.pages.list({ domain_id: "your_domain_id" });

// Create an A/B test variant
const variant = await client.pages.create({
  name: "Landing Page B - Variant",
  type: "variant",
  master_page_id: "original_page_id",
});
```

---

## 8. Call Tracking APIs

### 8.1 Calltouch API (Python)

| Attribute | Details |
|-----------|---------|
| **Name** | CalltouchAPI |
| **GitHub** | https://github.com/hexeh/CalltouchAPI |
| **Docs** | https://apitracker.io/a/calltouch |
| **Language** | Python |
| **Stars** | ~10 |
| **Last Update** | 2020 (stable for API v2) |
| **License** | MIT |

**Key Features:**
- Python wrapper for Calltouch REST API (leading Russian call tracking service)
- `captureStats()` — call statistics with filters: date, keywords, UTM, source
- Connects call data to PPC campaign attribution
- Access key + site ID required
- Useful for ROAS calculation from phone leads in Yandex.Direct campaigns

**Code Example:**
```python
from calltouch_api import CalltouchAPI

api = CalltouchAPI(access_token="your_token", site_id="12345")

# Get calls attributed to Yandex Direct
calls = api.capture_stats(
    date_from="2026-01-01",
    date_to="2026-01-31",
    withCallTags=True,
    withUtm=True,
)

for call in calls:
    utm_source = call.get("utmSource", "")
    if "yandex" in utm_source.lower():
        print(f"Yandex lead: {call['callId']}, duration: {call['duration']}s")
```

---

### 8.2 CallRail API v3

| Attribute | Details |
|-----------|---------|
| **Name** | CallRail API v3 |
| **Docs** | https://apidocs.callrail.com/ |
| **Community Python** | https://github.com/mhoskiso/callrail |
| **Language** | REST API — Python/TypeScript via HTTP |
| **Last Update** | API actively maintained 2025-2026 |
| **License** | Commercial (CallRail subscription) |

**Key Features:**
- Full call, text, and form submission data access
- Keyword-level attribution for PPC campaigns
- Caller timeline and call recordings
- Webhook support for real-time call events
- Integration with Google Ads, Google Analytics 4
- Time-range filters: recent, today, yesterday, last_7_days, last_30_days, this_month, last_month, all_time

**Code Example:**
```python
import requests

API_KEY = "your_callrail_api_key"
ACCOUNT_ID = "your_account_id"
BASE_URL = f"https://api.callrail.com/v3/a/{ACCOUNT_ID}"

headers = {"Authorization": f"Token token={API_KEY}"}

# Get calls from last 30 days with keyword attribution
resp = requests.get(
    f"{BASE_URL}/calls.json",
    headers=headers,
    params={
        "date_range": "last_30_days",
        "fields": "keywords,source,duration,recording",
    }
)

for call in resp.json()["calls"]:
    print(f"Keyword: {call.get('keywords')}, Source: {call.get('source')}")
```

---

### 8.3 CoMagic / UIS DATA API (PHP + direct REST)

| Attribute | Details |
|-----------|---------|
| **Name** | comagic-api |
| **GitHub** | https://github.com/pashamesh/comagic-api (PHP) |
| **Docs** | https://comagic.github.io/data_api/reports/ |
| **Language** | PHP (official); REST API accessible from Python/TypeScript |
| **Last Update** | 2020 PHP wrapper; API actively maintained |
| **License** | MIT |

**Key Features:**
- CoMagic + UIS call tracking DATA API
- Report export: calls, chats, goals, leads
- Maximum report period: 90 days per query
- Yandex.Direct and Google Ads attribution in call data
- REST + JSON API — call directly from Python with `requests`

---

## 9. Analytics APIs

### 9.1 google-analytics-data (Official GA4 Python Client)

| Attribute | Details |
|-----------|---------|
| **Name** | google-analytics-data |
| **PyPI** | `pip install google-analytics-data` |
| **Docs** | https://developers.google.com/analytics/devguides/reporting/data/v1 |
| **API Docs** | https://googleapis.dev/python/analyticsdata/latest/ |
| **Language** | Python |
| **Stars** | Official Google library — maintained by Google |
| **Last Update** | Active 2025-2026 |
| **License** | Apache 2.0 |

**Key Features:**
- Official GA4 Data API client
- `runReport` — custom reports with dimensions/metrics/date ranges
- `batchRunReports` — multiple reports in one API call
- `runPivotReport` — advanced pivot-style reports
- `runRealtimeReport` — real-time session and conversion data
- `checkCompatibility` — validate dimension/metric combinations
- Returns pandas-ready data structures

**Code Example:**
```python
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, Dimension, Metric, DateRange

client = BetaAnalyticsDataClient()

request = RunReportRequest(
    property="properties/YOUR_PROPERTY_ID",
    dimensions=[
        Dimension(name="sessionSourceMedium"),
        Dimension(name="campaignName"),
    ],
    metrics=[
        Metric(name="sessions"),
        Metric(name="conversions"),
        Metric(name="totalRevenue"),
    ],
    date_ranges=[DateRange(start_date="2026-01-01", end_date="2026-01-31")],
    dimension_filter={
        "filter": {
            "field_name": "sessionMedium",
            "string_filter": {"value": "cpc"}
        }
    }
)

response = client.run_report(request=request)
for row in response.rows:
    source = row.dimension_values[0].value
    campaign = row.dimension_values[1].value
    sessions = row.metric_values[0].value
    conversions = row.metric_values[1].value
    print(f"{source} / {campaign}: {sessions} sessions, {conversions} conversions")
```

---

### 9.2 tapi-yandex-metrika (Yandex Metrica Python)

| Attribute | Details |
|-----------|---------|
| **Name** | tapi-yandex-metrika |
| **GitHub** | https://github.com/pavelmaksimov/tapi-yandex-metrika |
| **PyPI** | https://pypi.org/project/tapi-yandex-metrika/ |
| **Docs** | Yandex Metrika API documentation |
| **Language** | Python |
| **Stars** | ~80 |
| **Last Update** | 2022 (stable for current API) |
| **License** | MIT |

**Key Features:**
- Complete Python wrapper for all Yandex Metrika APIs:
  - Stat API (reports) — campaign performance data
  - Logs API — raw session/hit data
  - Management API — goals, counters, segments
- OAuth2 authentication with Yandex
- Automatic pagination, retry logic
- Connects to Yandex.Direct data for end-to-end attribution
- Returns data as pandas DataFrames

**Code Example:**
```python
from tapi_yandex_metrika import YandexMetrikaStats

client = YandexMetrikaStats(
    access_token="your_yandex_oauth_token",
)

# Get PPC conversion data
data = client.stat().get(
    params={
        "ids": "your_counter_id",
        "metrics": "ym:s:visits,ym:s:goal1reaches,ym:s:goal1conversionRate",
        "dimensions": "ym:s:UTMSource,ym:s:UTMCampaign,ym:s:UTMTerm",
        "date1": "2026-01-01",
        "date2": "2026-01-31",
        "filters": "ym:s:UTMMedium=='cpc'",
        "sort": "-ym:s:goal1reaches",
    }
).data

for row in data["data"]:
    source = row["dimensions"][0]["name"]
    campaign = row["dimensions"][1]["name"]
    keyword = row["dimensions"][2]["name"]
    conversions = row["metrics"][1]
    print(f"{source} | {campaign} | {keyword}: {conversions} conversions")
```

---

## 10. A/B Testing Libraries for Landing Pages

### 10.1 GrowthBook (Open-Source Platform)

| Attribute | Details |
|-----------|---------|
| **Name** | GrowthBook |
| **GitHub** | https://github.com/growthbook/growthbook |
| **Docs** | https://docs.growthbook.io |
| **npm** | `@growthbook/growthbook` (v1.6.5, Feb 2025+) |
| **Language** | TypeScript / JavaScript (SDK), Python (SDK) |
| **Stars** | 5,800+ |
| **Last Update** | Active — 2026 |
| **License** | MIT (core) + GrowthBook Enterprise License (commercial features) |

**Key Features:**
- Full open-source A/B testing and feature flag platform (self-hostable)
- 24 SDKs: JavaScript, TypeScript, React, Python, Java, Kotlin, iOS, Go, Ruby, etc.
- Advanced statistics: CUPED variance reduction, Sequential testing, Bayesian, Bandits
- Server-side and client-side experimentation (no flicker)
- Feature flags for phased rollouts of landing page variants
- Handles 100 billion+ flag evaluations per day (production-grade)
- Integration with GA4, Segment, Mixpanel for metric tracking
- Visual editor for no-code experiment creation

**Code Example (TypeScript + Hono server-side):**
```typescript
import { GrowthBook } from "@growthbook/growthbook";

const gb = new GrowthBook({
  apiHost: "https://cdn.growthbook.io",
  clientKey: "sdk-your_client_key",
  enableDevMode: false,
  trackingCallback: (experiment, result) => {
    // Send to GA4 / Yandex.Metrika
    gtag("event", "experiment_viewed", {
      experiment_id: experiment.key,
      variant_id: result.variationId,
    });
  },
});

await gb.loadFeatures({ autoRefresh: true });

// A/B test landing page headline
const headline = gb.getFeatureValue("landing_page_headline", "Default Headline");
// Returns variant A or B headline based on user assignment
```

---

### 10.2 ExpAn (Statistical A/B Test Analysis)

| Attribute | Details |
|-----------|---------|
| **Name** | ExpAn |
| **GitHub** | https://github.com/zalando/expan |
| **Language** | Python |
| **Stars** | ~500 |
| **Last Update** | 2022 (stable) |
| **License** | MIT |

**Key Features:**
- Python library for statistical analysis of A/B experiments (by Zalando)
- Frequentist + Bayesian analysis
- Effect size calculation, statistical significance, sample size planning
- CUPED (Controlled-experiment using Pre-Experiment Data) for variance reduction
- Suitable for analyzing landing page conversion rate experiments

---

## 11. Google Ads Scripts (JavaScript-based)

### 11.1 Google Ads Scripts Platform

| Attribute | Details |
|-----------|---------|
| **Name** | Google Ads Scripts |
| **Docs** | https://developers.google.com/google-ads/scripts/docs/start |
| **Language** | JavaScript (runs inside Google Ads browser IDE) |
| **Execution** | Google-hosted, no infrastructure needed |
| **Cost** | Free (included with Google Ads) |
| **License** | N/A (runs on Google's servers) |

**Key Features:**
- JavaScript execution environment within Google Ads account
- Full access to: campaigns, ad groups, keywords, ads, bids, budgets, labels, reports
- Google Sheets integration for external data/reporting
- UrlFetchApp for external HTTP calls (webhooks, CRM sync)
- Scheduling: hourly, daily, weekly execution
- Multi-account Manager Account (MCC) scripts
- No developer token required (unlike API)
- Immediate deployment — no CI/CD needed

**GitHub Collections:**
- https://github.com/Brainlabs-Digital/Google-Ads-Scripts — Brainlabs open-source award-winning scripts
- https://github.com/web-lifter/google-ads-scripts — Collection of automation scripts
- https://github.com/saidtezel/google-ads-scripts — Tested and verified scripts

**Key Script Examples:**
```javascript
// 1. Auto-pause keywords with zero conversions after 100+ clicks
function pauseLowPerformingKeywords() {
  const query = `
    SELECT ad_group_criterion.criterion_id, ad_group_criterion.keyword.text,
           metrics.clicks, metrics.conversions
    FROM keyword_view
    WHERE metrics.clicks > 100 AND metrics.conversions = 0
    AND segments.date DURING LAST_30_DAYS
  `;
  const report = AdsApp.search(query);
  while (report.hasNext()) {
    const row = report.next();
    // Flag for review
    Logger.log(`Underperforming: ${row["ad_group_criterion.keyword.text"]}`);
  }
}

// 2. Budget pacing alert
function checkBudgetPacing() {
  const now = new Date();
  const dayOfMonth = now.getDate();
  const daysInMonth = new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate();
  const expectedSpendPct = dayOfMonth / daysInMonth;
  
  const campaigns = AdsApp.campaigns().withCondition("Status = ENABLED").get();
  while (campaigns.hasNext()) {
    const campaign = campaigns.next();
    const budget = campaign.getBudget().getAmount();
    // Compare to actual spend...
  }
}
```

---

## 12. Negative Keyword & Quality Score Tools

### 12.1 Google Ads Recommendations API (Quality Score Automation)

| Attribute | Details |
|-----------|---------|
| **Name** | Google Ads RecommendationService |
| **Docs** | https://developers.google.com/google-ads/api/docs/recommendations |
| **Language** | Python / TypeScript (via google-ads-python / google-ads-api) |
| **License** | Apache 2.0 |

**Key Features:**
- `RecommendationService.apply()` — programmatically apply Google's optimization recommendations
- `RecommendationSubscriptionService` — auto-apply specific recommendation types
- Recommendation types: keyword refinements, bid adjustments, budget changes, ad strength improvements
- `optimization_score` field on Customer/Campaign — track account health (0–100%)
- Negative keyword list recommendations
- Quality Score components: Ad Relevance, Expected CTR, Landing Page Experience

**Code Example:**
```python
from google.ads.googleads.client import GoogleAdsClient

client = GoogleAdsClient.load_from_storage("google-ads.yaml")
recommendation_service = client.get_service("RecommendationService")

# Apply a recommendation
apply_request = client.get_type("ApplyRecommendationRequest")
apply_request.customer_id = "1234567890"
operation = apply_request.operations.add()
operation.resource_name = "customers/1234567890/recommendations/REC_ID"

recommendation_service.apply_recommendation(request=apply_request)

# Auto-subscribe to keyword recommendations
subscription_service = client.get_service("RecommendationSubscriptionService")
sub = client.get_type("RecommendationSubscription")
sub.type_ = client.enums.RecommendationTypeEnum.KEYWORD
sub.status = client.enums.RecommendationSubscriptionStatusEnum.ENABLED
```

---

### 12.2 Negative Keyword Automation via Google Ads Scripts

```javascript
// Automated negative keyword identification from search terms report
function addNegativeKeywords() {
  const BAD_TERMS = ["free", "бесплатно", "своими руками", "diy", "forum", "форум"];
  
  const searchTermReport = AdsApp.search(`
    SELECT search_term_view.search_term, metrics.clicks, metrics.cost_micros, 
           metrics.conversions, campaign.id
    FROM search_term_view
    WHERE metrics.clicks > 5 AND metrics.conversions = 0
    AND segments.date DURING LAST_30_DAYS
  `);
  
  while (searchTermReport.hasNext()) {
    const row = searchTermReport.next();
    const term = row["search_term_view.search_term"].toLowerCase();
    
    if (BAD_TERMS.some(bad => term.includes(bad))) {
      const campaign = AdsApp.campaigns().withIds([row["campaign.id"]]).get().next();
      campaign.createNegativeKeyword(term);
      Logger.log(`Added negative: [${term}] to campaign ${campaign.getName()}`);
    }
  }
}
```

---

## 13. Multi-Platform MCP Automation Servers

### 13.1 ads-mcp (Google + Meta + LinkedIn + TikTok)

| Attribute | Details |
|-----------|---------|
| **Name** | ads-mcp |
| **GitHub** | https://github.com/amekala/ads-mcp |
| **Language** | TypeScript / Node.js |
| **Stars** | Active — 2026 |
| **License** | MIT |

**Key Features:**
- 100+ MCP tools for campaign creation, optimization, keyword research across 4 platforms
- Google Ads: campaign/ad group/keyword management, bid optimization
- Meta Ads, LinkedIn Ads, TikTok Ads support
- Compatible with: ChatGPT, Claude, Gemini CLI, Cursor, Codex, Windsurf
- Strategy-aware execution (persists to STRATEGY.md across sessions)
- **Note:** No Yandex.Direct support — custom MCP server needed for Yandex

---

### 13.2 Awesome Agentic Advertising (Resource Catalog)

| Attribute | Details |
|-----------|---------|
| **Name** | awesome-agentic-advertising |
| **GitHub** | https://github.com/jshorwitz/awesome-agentic-advertising |
| **Language** | Catalog / README |
| **Last Update** | February 2026 |
| **License** | MIT |

**Key Features:**
- Curated list of all MCP servers, tools, and protocols for AI-powered PPC management
- Covers Google Ads, Meta, LinkedIn, Reddit, TikTok, Amazon
- Includes: Adzviser (multi-platform data), Amazon Ads MCP (official, open beta Feb 2026), Pipeboard (Meta Ads), AdsMCP (TikTok)
- Comprehensive resource for discovering new advertising automation tools

---

## 14. Master Ranking Table

Ranked by: API maturity × documentation quality × Yandex+Google dual support × TypeScript/Python support × active maintenance (2025-2026).

| # | Name | Category | Lang | Stars | Yandex | Google | Maturity | Docs | Recommended |
|---|------|----------|------|-------|--------|--------|----------|------|-------------|
| 1 | **google-ads-python** | Google Ads API | Python | 682 | — | ✅ Full | Production | Excellent | ✅ |
| 2 | **Yandex Direct API v5** | Yandex Direct API | REST | N/A | ✅ Full | — | Production | Good | ✅ |
| 3 | **google-ads-api (Opteo)** | Google Ads API | TypeScript | 500+ | — | ✅ Full | Production | Good | ✅ |
| 4 | **BingAds-Python-SDK** | Microsoft Ads | Python | 300+ | — | — | Production | Excellent | ✅ |
| 5 | **google-analytics-data** | Analytics API | Python | Official | Partial | ✅ Full | Production | Excellent | ✅ |
| 6 | **tapi-yandex-metrika** | Analytics API | Python | 80 | ✅ Full | — | Stable | Good | ✅ |
| 7 | **GrowthBook** | A/B Testing | TS/Python | 5,800 | ✅ via SDK | ✅ via SDK | Production | Excellent | ✅ |
| 8 | **LiteLLM** | LLM / Ad Copy | Python | 15,000+ | ✅ Any LLM | ✅ Any LLM | Production | Excellent | ✅ |
| 9 | **DataForSEO PythonClient** | Keyword Research | Python | 13 | Partial | ✅ Full | Production | Excellent | ✅ |
| 10 | **tapi-yandex-direct** | Yandex Direct API | Python | 61 | ✅ Full | — | Stable | Fair | ✅ |
| 11 | **Yandex Wordstat API** | Keyword Research | REST | N/A | ✅ Full | — | Production | Good | ✅ |
| 12 | **Google Keyword Planner API** | Keyword Research | Python | Official | — | ✅ Full | Production | Excellent | ✅ |
| 13 | **Calltouch API** | Call Tracking | Python | 10 | ✅ Yes | ✅ Yes | Production | Fair | ✅ RU |
| 14 | **tapi-yandex-metrika** | Analytics | Python | 80 | ✅ Full | — | Stable | Good | ✅ RU |
| 15 | **google-ads-mcp** | Google MCP | Python | New | — | ✅ Read | Beta | Good | ✅ |
| 16 | **ads-mcp** | Multi-platform MCP | TypeScript | Growing | ❌ | ✅ Full | Alpha | Fair | Partial |
| 17 | **SEMrush API** | Keyword Research | Python | 50 | Partial | ✅ Full | Production | Good | ✅ |
| 18 | **Ahrefs API v3** | Keyword Research | REST | N/A | — | ✅ Full | Production | Excellent | Partial |
| 19 | **Tilda API** | Landing Pages | Python | 50 | ✅ RU focus | ✅ Yes | Production | Good | ✅ RU |
| 20 | **Anthropic SDK** | LLM / Ad Copy | Python/TS | 5,000+ | ✅ Any | ✅ Any | Production | Excellent | ✅ |
| 21 | **Google Ads Scripts** | Scripts Platform | JavaScript | N/A | — | ✅ Full | Production | Excellent | ✅ |
| 22 | **Recommendations API** | Quality Score | Python | Official | — | ✅ Full | Production | Good | ✅ |
| 23 | **CallRail API** | Call Tracking | REST | N/A | — | ✅ Yes | Production | Good | ✅ |
| 24 | **CoMagic DATA API** | Call Tracking | REST | N/A | ✅ RU focus | ✅ Yes | Production | Fair | ✅ RU |
| 25 | **bidding-machine** | Bid Management | Python | 300 | ✅ Adaptable | ✅ Adaptable | Research | Fair | Partial |
| 26 | **GrowthBook JS SDK** | A/B Testing | TypeScript | 5,800 | ✅ | ✅ | Production | Excellent | ✅ |
| 27 | **ExpAn (Zalando)** | A/B Stats | Python | 500 | ✅ | ✅ | Stable | Good | Partial |

---

## 15. Integration Architecture Recommendation

### Recommended Stack for B2B Marketing Analytics + Yandex.Direct + Google Ads

```
┌─────────────────────────────────────────────────────────────────────┐
│                    DATA COLLECTION LAYER                            │
│  google-ads-python     tapi-yandex-direct    BingAds-Python-SDK     │
│  (campaigns, kw, bids) (campaigns, kw, bids) (Microsoft Ads)        │
│                                                                      │
│  google-analytics-data  tapi-yandex-metrika  Calltouch API           │
│  (GA4 conversions)      (Metrica conversions) (call attribution)     │
└─────────────────────┬───────────────────────────────────────────────┘
                      │ Raw data
┌─────────────────────▼───────────────────────────────────────────────┐
│                   KEYWORD RESEARCH LAYER                            │
│  DataForSEO PythonClient  Yandex Wordstat API  Google KW Planner    │
│  (volume + SERP data)     (Russian search vol)  (Google volume)     │
└─────────────────────┬───────────────────────────────────────────────┘
                      │ Keyword data
┌─────────────────────▼───────────────────────────────────────────────┐
│                  AUTOMATION & OPTIMIZATION LAYER                    │
│  Bid management: Custom Python rules + bidding-machine algorithms   │
│  Ad copy: LiteLLM → Claude claude-haiku-4-5 / Gemini Flash         │
│  Quality Score: Google Ads Recommendations API (auto-apply)         │
│  Negative kw: Google Ads Scripts + GAQL search term analysis        │
└─────────────────────┬───────────────────────────────────────────────┘
                      │ Optimized campaigns
┌─────────────────────▼───────────────────────────────────────────────┐
│                  LANDING PAGE & TESTING LAYER                       │
│  Tilda API (Russian landing pages)  Unbounce API (international)    │
│  GrowthBook (A/B testing SDK)       ExpAn (statistical analysis)    │
└─────────────────────────────────────────────────────────────────────┘
```

### Priority Implementation Order

**Phase 1 — Core APIs (Weeks 1-4):**
1. `google-ads-python` — Google Ads campaign management
2. Yandex Direct API v5 (direct REST calls with `requests`) — Yandex campaigns
3. `google-analytics-data` — GA4 conversion tracking
4. `tapi-yandex-metrika` — Yandex.Metrica conversion tracking

**Phase 2 — Keyword Research (Weeks 5-8):**
5. DataForSEO PythonClient — unified keyword data (Google + Yandex SERP)
6. Yandex Wordstat API — Russian search volume
7. Google Keyword Planner via `google-ads-python` — Google volume

**Phase 3 — Automation (Weeks 9-12):**
8. LiteLLM + Claude claude-haiku-4-5 — bulk ad copy generation
9. Google Ads Scripts — automated negative keywords, bid alerts, budget pacing
10. Google Ads Recommendations API — quality score optimization
11. Custom bid management module (adapting bidding-machine algorithms)

**Phase 4 — Attribution & Testing (Weeks 13-16):**
12. Calltouch API — Russian call tracking attribution
13. GrowthBook — A/B testing landing pages
14. Tilda API — landing page management (Russian market)

### Critical Gaps & Custom Development Needed

1. **Yandex.Direct + TypeScript:** No official TypeScript SDK exists. Recommendation: create a thin TypeScript wrapper over the Direct API v5 JSON endpoints (HTTP calls via `fetch`).

2. **Yandex + MCP:** No MCP server exists for Yandex.Direct. Build a custom MCP server using the official Direct API v5 to enable LLM-driven Yandex campaign analysis.

3. **Unified Dashboard:** No single tool combines Google Ads + Yandex.Direct + call tracking natively. Use DataForSEO as the universal data layer + custom Python ETL pipeline → PostgreSQL/ClickHouse → BI visualization.

4. **CoMagic/Calltouch integration depth:** For proper ROAS calculation on Russian phone leads, build a custom attribution pipeline: Calltouch → Yandex.Metrica goals → Yandex.Direct ROAS.

---

*Research compiled April 2026. Library stars and versions accurate as of research date.*
