# Local SEO Automation: Libraries, SDKs & Code-Level Tools

**Scope:** Programmatic tools for fully automated local SEO management across Google Business Profile, Yandex Business, 2GIS  
**Audience:** B2B marketing analytics company — TypeScript / Python stack  
**Date:** April 2026

---

## Rankings Summary

| Tier | Criteria |
|------|----------|
| **Tier 1 — Production-grade** | Official vendor SDK, actively maintained, Russian platform support or critical for Google/GBP automation |
| **Tier 2 — Solid Third-party** | Well-maintained, widely used, good docs; covers gaps in official SDKs |
| **Tier 3 — Niche / Utility** | Useful for specific tasks, may be less maintained |

---

## Category 1: Google Business Profile (GBP) API

### 1. `@googleapis/mybusinessbusinessinformation` (Official)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@googleapis/mybusinessbusinessinformation |
| **GitHub** | https://github.com/googleapis/google-api-nodejs-client/tree/main/src/apis/mybusinessbusinessinformation |
| **Language** | TypeScript / Node.js |
| **Popularity** | 4,721 weekly npm downloads; v8.0.1 (updated daily) |
| **Last Update** | April 2026 (active) |
| **License** | Apache-2.0 |

**Key Features:**
- Manages GBP locations: create, update, read business info
- Attribute management (hours, services, accessibility)
- Category and chain management
- Part of the official Google APIs Node.js client

**Install:**
```bash
npm install @googleapis/mybusinessbusinessinformation
```

**Code Example:**
```typescript
import { mybusinessbusinessinformation } from '@googleapis/mybusinessbusinessinformation';
import { google } from 'googleapis';

const oauth2Client = new google.auth.OAuth2(CLIENT_ID, CLIENT_SECRET, REDIRECT_URI);
oauth2Client.setCredentials({ refresh_token: REFRESH_TOKEN });

const businessInfo = mybusinessbusinessinformation({ version: 'v1', auth: oauth2Client });

// List all locations for an account
const res = await businessInfo.accounts.locations.list({
  parent: `accounts/${accountId}`,
  readMask: 'name,title,phoneNumbers,websiteUri,regularHours',
});
console.log(res.data.locations);
```

**Tier: 1** — Only official TypeScript SDK for GBP business information management.

---

### 2. `@googleapis/mybusinessaccountmanagement` (Official)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@googleapis/mybusinessaccountmanagement |
| **GitHub** | https://github.com/googleapis/google-api-nodejs-client |
| **Language** | TypeScript / Node.js |
| **Popularity** | 2,018 weekly npm downloads; v7.0.1 |
| **Last Update** | Active (2026) |
| **License** | Apache-2.0 |

**Key Features:**
- Account and location access management
- Multi-location ownership verification
- Admin and manager role assignment
- Required companion to the business information API

**Install:**
```bash
npm install @googleapis/mybusinessaccountmanagement
```

**Code Example:**
```typescript
import { mybusinessaccountmanagement } from '@googleapis/mybusinessaccountmanagement';

const accountMgmt = mybusinessaccountmanagement({ version: 'v1', auth: oauth2Client });

// List all accounts the authenticated user manages
const accounts = await accountMgmt.accounts.list();
accounts.data.accounts?.forEach(acct => {
  console.log(acct.name, acct.accountName, acct.type);
});
```

**Tier: 1** — Required to enumerate accounts before calling business information APIs.

---

### 3. Google My Business Samples (Official Reference)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/google/google-my-business-samples |
| **Language** | Python (37.5%), Java (33.8%), C# (16.7%), PHP (12%) |
| **Stars** | 141 |
| **Last Update** | February 13, 2026 (archived — final state) |
| **License** | Apache-2.0 |

**Key Features:**
- Complete working samples for all GBP APIs
- Python samples cover authentication, location CRUD, reviews, posts
- Official reference for API v4 and v1 patterns

**Note:** Archived in February 2026. Code remains valid as reference. Use alongside current npm packages.

**Python authentication example:**
```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials(
    token=None,
    refresh_token=REFRESH_TOKEN,
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    token_uri='https://oauth2.googleapis.com/token',
    scopes=['https://www.googleapis.com/auth/business.manage']
)

service = build('mybusinessbusinessinformation', 'v1', credentials=creds)
locations = service.accounts().locations().list(
    parent=f'accounts/{account_id}',
    readMask='name,title'
).execute()
```

**Tier: 1** — Essential reference for Python implementation.

---

### 4. GBP Reviews MCP Server (`gbp-review-agent`)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/satheeshds/gbp-review-agent |
| **Language** | TypeScript (94.2%), JavaScript (5.8%) |
| **Stars** | 1 |
| **Last Update** | December 3, 2025 |
| **License** | MIT |

**Key Features:**
- MCP server enabling AI assistants to manage GBP reviews
- LLM-powered automated review reply generation
- OAuth 2.0 authentication to GBP API
- Rate limiting and structured logging built-in
- Tools: `list_locations`, `get_reviews`, `generate_reply`, `post_reply`

**Note:** The GBP My Business v4 API endpoint (`mybusiness.googleapis.com/v4`) is deprecated. Use `mybusinessreviews.googleapis.com/v1` for review management in production.

**Code Example (GBP review fetch + AI reply — v4 reference, migrate to v1 for production):**
```typescript
// Fetch reviews
async function getReviews(accessToken: string, accountId: string, locationId: string) {
  const url = `https://mybusiness.googleapis.com/v4/accounts/${accountId}/locations/${locationId}/reviews`;
  const res = await fetch(url, {
    headers: { Authorization: `Bearer ${accessToken}` }
  });
  return res.json();
}

// Reply to a review
async function replyToReview(accessToken: string, reviewName: string, replyText: string) {
  await fetch(`https://mybusiness.googleapis.com/v4/${reviewName}/reply`, {
    method: 'PUT',
    headers: { Authorization: `Bearer ${accessToken}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ comment: replyText }),
  });
}
```

**Tier: 2** — Good reference architecture for AI-powered review management.

---

## Category 2: Google Maps Platform APIs

### 5. `@googlemaps/google-maps-services-js` (Official)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@googlemaps/google-maps-services-js |
| **GitHub** | https://github.com/googlemaps/google-maps-services-js |
| **Language** | TypeScript / Node.js |
| **Stars** | 3,000+ |
| **Last Update** | Active (2025) |
| **License** | Apache-2.0 |

**Key Features:**
- Server-side Node.js client for 8 Google Maps Web Services
- Geocoding, Reverse Geocoding, Places (legacy), Directions, Distance Matrix
- TypeScript types included; Axios-based HTTP
- Promise + async/await support

**Install:**
```bash
npm install @googlemaps/google-maps-services-js
```

**Code Example:**
```typescript
import { Client, PlacesNearbyRanking } from '@googlemaps/google-maps-services-js';

const client = new Client({});

// Geocode an address
const geoRes = await client.geocode({
  params: { address: 'Москва, Красная площадь', key: process.env.MAPS_API_KEY! }
});
const { lat, lng } = geoRes.data.results[0].geometry.location;

// Find nearby businesses
const nearbyRes = await client.placesNearby({
  params: {
    location: { lat, lng },
    radius: 1000,
    type: 'restaurant',
    key: process.env.MAPS_API_KEY!,
    rankby: PlacesNearbyRanking.prominence,
  }
});
console.log(nearbyRes.data.results.map(r => r.name));
```

**Tier: 1** — Standard server-side SDK for Google Maps Platform.

---

### 6. `@googlemaps/places` (Official — Places API New)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@googlemaps/places |
| **GitHub** | https://github.com/googleapis/nodejs-places |
| **Language** | TypeScript / Node.js |
| **Popularity** | v2.4.0, published ~April 2026 |
| **License** | Apache-2.0 |

**Key Features:**
- Client for the new Places API (v1) — more detailed than legacy
- Supports: Place Details, Nearby Search (new), Text Search (new)
- Returns richer fields: reviews, photos, opening hours, accessibility
- Required for `searchNearby` and `searchText` endpoints

**Install:**
```bash
npm install @googlemaps/places
```

**Code Example:**
```typescript
import { PlacesClient } from '@googlemaps/places';

const client = new PlacesClient({ apiKey: process.env.MAPS_API_KEY });

const response = await client.searchNearby({
  includedTypes: ['restaurant'],
  maxResultCount: 10,
  locationRestriction: {
    circle: {
      center: { latitude: 55.7558, longitude: 37.6173 }, // Moscow
      radius: 1000.0
    }
  }
});

for (const place of response.places ?? []) {
  console.log(place.displayName?.text, place.formattedAddress, place.rating);
}
```

**Tier: 1** — Use this for new Place searches; richer data than legacy Places.

---

## Category 3: Yandex Business & Maps APIs

### 7. Yandex Business API PHP Library (`yandex-business-api`)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/promopult/yandex-business-api |
| **Language** | PHP |
| **Stars** | 4 |
| **Last Update** | July 8, 2025 |
| **License** | Unlicense (public domain) |

**Key Features:**
- PSR-18 HTTP client; wraps official Yandex.Business API
- Campaign management, business profile CRUD
- 20 releases; actively maintained through 2025

**Note:** PHP only. For TypeScript/Python projects, use the REST API directly (documented at yandex.ru/dev/business-api/).

**PHP Example:**
```php
$client = new \Promopult\YandexBusinessApi\Client(
    new \Promopult\YandexBusinessApi\Config(getenv('__ACCESS_TOKEN__')),
    new \GuzzleHttp\Client()
);
// List campaigns
$campaigns = $client->campaignList();
```

**Python equivalent (direct REST):**
```python
import httpx

headers = {"Authorization": f"Bearer {ACCESS_TOKEN}"}
r = httpx.get("https://api.business.yandex.net/3.0/companies", headers=headers)
businesses = r.json()
```

**Tier: 2** — PHP reference; for Python/TS, call the REST API directly.

---

### 8. Yandex Maps GeoSearch API (HTTP)

| Field | Value |
|-------|-------|
| **URL** | https://yandex.com/maps-api/docs/geosearch-api |
| **Docs** | https://yandex.com/maps-api/products/geosearch-api |
| **Language** | HTTP REST (any language) |
| **Free Tier** | 25,000 requests/day |
| **License** | Commercial (free tier available) |

**Key Features:**
- Search 13M+ organizations in Russia, CIS, Turkey
- Filter by name, address, phone, service type, location
- Returns business hours, contacts, activity type, coordinates
- Updated daily; 95% data accuracy

**Code Example (Python):**
```python
import httpx

params = {
    "text": "автосервис",         # search query
    "type": "biz",                 # business search mode
    "lang": "ru_RU",
    "ll": "37.6173,55.7558",      # lon,lat of Moscow center
    "spn": "0.5,0.5",             # search radius
    "results": 10,
    "apikey": YANDEX_MAPS_API_KEY,
}
r = httpx.get("https://search-maps.yandex.ru/v1/", params=params)
businesses = r.json()["features"]
for biz in businesses:
    print(biz["properties"]["name"], biz["properties"]["CompanyMetaData"]["address"])
```

**Tier: 1** — Primary tool for Yandex local business data in Russia/CIS.

---

### 9. Yandex Geocoder API (HTTP + JS)

| Field | Value |
|-------|-------|
| **URL** | https://yandex.com/maps-api/docs/geocoder-api |
| **Language** | HTTP REST, JavaScript |
| **Free Tier** | 25,000 requests/day |
| **License** | Commercial (free tier available) |

**Key Features:**
- Forward geocoding: address → coordinates
- Reverse geocoding: coordinates → address
- Language support: Russian, English, Ukrainian, Turkish
- Returns administrative hierarchy, postal codes, precision level

**Code Example (Python):**
```python
import httpx

r = httpx.get("https://geocode-maps.yandex.ru/1.x/", params={
    "geocode": "Москва, Тверская улица, 1",
    "format": "json",
    "apikey": YANDEX_GEOCODER_KEY,
})
data = r.json()
coords = data["response"]["GeoObjectCollection"]["featureMember"][0] \
    ["GeoObject"]["Point"]["pos"]  # "lon lat"
```

**Tier: 1** — Essential for Russian address geocoding.

---

### 10. Yandex Webmaster API (`yandex-webmaster-api` Python)

| Field | Value |
|-------|-------|
| **URL** | https://pypi.org/project/yandex-webmaster-api/ |
| **GitHub** | https://github.com/yandex/webmaster.api |
| **Language** | Python |
| **License** | MIT |
| **Last Update** | 2024 |

**Key Features:**
- Query analytics (search queries, impressions, CTR)
- Indexing history and status
- Site verification and management
- IndexNow protocol support for instant re-indexing notifications

**Install:**
```bash
pip install yandex-webmaster-api
```

**Code Example:**
```python
from yandex_webmaster import YandexWebmaster

wm = YandexWebmaster(token=YANDEX_OAUTH_TOKEN)
user = wm.get_user_info()
host_id = wm.get_hosts()[0]["host_id"]

# Get top search queries
queries = wm.get_query_analytics(
    host_id=host_id,
    date_from="2026-01-01",
    date_to="2026-04-01",
    limit=50,
)
for q in queries["queries"]:
    print(q["query"], q["clicks"], q["impressions"])
```

**Tier: 2** — Key for Yandex organic SEO monitoring and indexing automation.

---

## Category 4: 2GIS APIs

### 11. 2GIS MapGL JS API (`@2gis/mapgl`)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@2gis/mapgl |
| **Docs** | https://docs.2gis.com/en/mapgl |
| **Language** | TypeScript / JavaScript |
| **Last Update** | Active (2025–2026) |
| **License** | Proprietary (free tier available) |

**Key Features:**
- Embed interactive 3D 2GIS maps in web apps
- Mark branch/office locations on the map
- React integration supported
- Style customization, route visualization
- Companion packages: `@2gis/mapgl-gltf` (3D models), `@2gis/mapgl-terra-draw` (drawing tools)

**Install:**
```bash
npm install @2gis/mapgl
```

**Code Example (TypeScript + React):**
```typescript
import { load } from '@2gis/mapgl';

const mapglAPI = await load();

const map = new mapglAPI.Map('map-container', {
  center: [37.6173, 55.7558],  // Moscow [lon, lat]
  zoom: 12,
  key: process.env.TWOGIS_API_KEY,
});

// Add a marker for a business location
const marker = new mapglAPI.Marker(map, {
  coordinates: [37.6173, 55.7558],
  label: { text: 'Our Office', relativeAnchor: [0.5, 1] },
});
```

**Tier: 1** — Official SDK for 2GIS map embedding; essential for Russian market.

---

### 12. 2GIS Search/Catalog API (HTTP)

| Field | Value |
|-------|-------|
| **URL** | https://dev.2gis.com/api |
| **Docs** | https://docs.2gis.com |
| **Language** | HTTP REST (any language) |
| **Free Tier** | Trial key available |
| **License** | Commercial |

**Key Features:**
- Search 2GIS business directory (organizations)
- Direct + reverse geocoding, auto-suggestions
- CRM/e-commerce integration for address validation
- Daily data updates; 95% accuracy across Russia/CIS
- On-premises deployment option for closed environments

**Code Example (Python):**
```python
import httpx

r = httpx.get("https://catalog.api.2gis.com/3.0/items", params={
    "q": "кафе",
    "point": "37.6173,55.7558",
    "radius": 1000,
    "type": "branch",
    "key": TWOGIS_API_KEY,
    "fields": "items.contact_groups,items.schedule,items.reviews,items.rubrics",
})
items = r.json()["result"]["items"]
for item in items:
    print(item["name"], item.get("address_name"))
```

**Tier: 1** — Only programmatic way to query 2GIS business data.

---

### 13. `python-2gis`

| Field | Value |
|-------|-------|
| **URL** | https://github.com/svartalf/python-2gis |
| **Docs** | https://python-2gis.readthedocs.io/ |
| **Language** | Python |
| **Stars** | 20 |
| **Last Update** | February 17, 2021 |
| **License** | BSD-3-Clause |

**Key Features:**
- Python wrapper for 2GIS API (v1.3)
- Project and city list retrieval
- Simple API key-based auth

**Note:** Last updated 2021. For production use, prefer direct REST API calls (Category 4 item 12). Useful as reference for API response structures.

```python
import dgis
client = dgis.API('YOUR_2GIS_API_KEY')
cities = client.city_list(project_id=11)
```

**Tier: 3** — Outdated wrapper; use direct API.

---

## Category 5: Rank Tracking & SERP APIs

### 14. DataForSEO TypeScript Client (Official)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/dataforseo/TypeScriptClient |
| **npm** | `dataforseo-client` |
| **Language** | TypeScript |
| **Stars** | 33 |
| **Last Update** | March 2024 |
| **License** | MIT |

**Key Features:**
- 12 API sections: SERP, Business Data, Keywords, Backlinks, OnPage, Domain Analytics, etc.
- **Business Data API:** GBP info, GMB updates, Google Reviews extraction
- **SERP API:** Local Pack results, Maps results, organic rankings
- Live (synchronous) and Task-based (async) modes
- Local rank tracking with location codes (city/ZIP level)

**Install:**
```bash
npm install dataforseo-client
```

**Code Example (Local Pack tracking):**
```typescript
import * as dfs from 'dataforseo-client';

const authFetch = createAuthenticatedFetch(USERNAME, PASSWORD);
const serpApi = new dfs.SerpApi("https://api.dataforseo.com", { fetch: authFetch });

// Get Google Local Pack results for a keyword + city
const task = new dfs.SerpGoogleLocalPackLiveAdvancedRequestInfo();
task.keyword = "автосервис";
task.location_name = "Moscow,Russia";
task.language_name = "Russian";

const resp = await serpApi.googleLocalPackLiveAdvanced([task]);
const localResults = resp.tasks?.[0]?.result?.[0]?.items ?? [];
localResults.forEach(item => console.log(item.title, item.rating, item.address));
```

**Tier: 1** — Best-in-class for local SERP data; supports Yandex SERP too.

---

### 15. DataForSEO Python Client (Official)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/dataforseo/PythonClient |
| **PyPI** | `dataforseo-client` |
| **Language** | Python |
| **Stars** | 44 |
| **Last Update** | Active (2025) |
| **License** | MIT |

**Key Features:**
- Same 12 API sections as TypeScript client
- Business Data API includes Google My Business Info/Reviews endpoints
- Filter reviews by rating, date; sort by relevance
- Yandex Business data endpoints (beta)

**Install:**
```bash
pip install dataforseo-client
```

**Code Example (Fetch Google Reviews):**
```python
from dataforseo_client import configuration, api_client
from dataforseo_client.api.business_data_api import BusinessDataApi
from dataforseo_client.models import BusinessDataGoogleReviewsTaskPostRequestInfo

cfg = configuration.Configuration(username=USERNAME, password=PASSWORD)
with api_client.ApiClient(cfg) as client:
    api = BusinessDataApi(client)
    task = BusinessDataGoogleReviewsTaskPostRequestInfo(
        keyword="My Business Name",
        location_name="Moscow,Russia",
        language_name="Russian",
        depth=100,
        filters=[["rating.value", "<=", 3]],  # fetch negative reviews
    )
    response = api.google_reviews_task_post([task])
    print(response.tasks[0].id)
```

**Tier: 1** — Complement to TypeScript client for Python pipelines.

---

### 16. SerpApi (Google Maps + Local Pack)

| Field | Value |
|-------|-------|
| **URL** | https://serpapi.com/ |
| **GitHub** | https://github.com/serpapi/google-maps-scraper |
| **Language** | Python, Node.js, Ruby, Java, Go, PHP |
| **Free Tier** | 100 searches/month |
| **License** | Commercial |

**Key Features:**
- `engine=google_maps`: extract local business listings from Google Maps
- `engine=google_local`: Local Pack results from organic SERP
- Review scraping, business info extraction
- `ll` parameter for precise geo-targeting (lat/lon + zoom)
- Manages proxies and CAPTCHAs automatically

**Install:**
```bash
pip install serpapi
```

**Code Example (Python — Local Map Search):**
```python
from serpapi import GoogleSearch

results = GoogleSearch({
    "engine": "google_maps",
    "q": "автосервис",
    "ll": "@55.7558,37.6173,14z",  # Moscow center, zoom 14
    "hl": "ru",
    "gl": "ru",
    "api_key": SERPAPI_KEY,
}).get_dict()

for biz in results.get("local_results", []):
    print(biz["title"], biz.get("rating"), biz.get("address"))
```

**Tier: 1** — Easiest way to scrape local pack + Maps results without proxy management.

---

### 17. Oxylabs Local Pack Scraper API

| Field | Value |
|-------|-------|
| **URL** | https://oxylabs.io/products/scraper-api/serp/google/local-pack |
| **Docs** | https://developers.oxylabs.io/scraping-solutions/web-scraper-api |
| **Language** | Python, Node.js, cURL |
| **License** | Commercial |

**Key Features:**
- Dedicated Google Local Pack endpoint
- `geo_location` parameter for city-level targeting
- Returns structured JSON: business name, rating, address, phone
- Scheduler for automated periodic scraping
- Also supports Yandex SERP scraping

**Code Example (Python):**
```python
import requests

payload = {
    "source": "google_search",
    "query": "автосервис Москва",
    "geo_location": "Moscow,Russia",
    "parse": True,
    "context": [{"key": "results_language", "value": "ru"}]
}

resp = requests.post(
    "https://realtime.oxylabs.io/v1/queries",
    auth=(OXYLABS_USER, OXYLABS_PASS),
    json=payload
)
local_pack = resp.json()["results"][0]["content"]["local_pack"]
```

**Tier: 2** — Good enterprise alternative; especially useful for Yandex SERP.

---

### 18. Local Falcon MCP (`@local-falcon/mcp`)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/local-falcon/mcp |
| **npm** | `@local-falcon/mcp` |
| **Language** | TypeScript |
| **Stars** | 16 |
| **Last Update** | March 30, 2026 |
| **License** | MIT |

**Key Features:**
- 37 MCP tools for geo-grid rank tracking
- Campaign management, competitor analysis, Falcon Guard monitoring
- Interactive geo-grid heatmap with Google Maps
- OAuth 2.1 with PKCE; AI-agent compatible (Claude, ChatGPT, Gemini)
- Wraps Local Falcon's local SEO rank tracking SaaS

**Install:**
```bash
npm install @local-falcon/mcp
```

**Code Example (Claude Desktop config):**
```json
{
  "mcpServers": {
    "local-falcon": {
      "command": "node",
      "args": ["./node_modules/@local-falcon/mcp/dist/index.js"],
      "env": { "LOCAL_FALCON_API_KEY": "your-api-key" }
    }
  }
}
```

**Tier: 2** — Best option for geo-grid local rank tracking via AI agent.

---

## Category 6: Citation Management APIs

### 19. BrightLocal API

| Field | Value |
|-------|-------|
| **URL** | https://www.brightlocal.com/local-seo-apis/ |
| **Docs** | https://apidocs.brightlocal.com/ |
| **Language** | REST/JSON; PHP wrapper provided |
| **License** | Commercial (API credits model) |

**Key Features:**
- Review monitoring across 80+ directories (Google, Yelp, Facebook, TripAdvisor)
- Citation Tracker: find, audit, and manage NAP citations
- Google My Business reporting
- Rank Checker: organic + local + mobile results for Google and Bing
- Offsite SEO analysis
- Batch API mode for multi-location agencies

**Code Example (Python — fetch reviews by business URL):**
```python
import requests

r = requests.post(
    "https://tools.brightlocal.com/seo-tools/api/v4/reviews/search",
    data={
        "api-key": BRIGHTLOCAL_KEY,
        "profile-url": "https://maps.google.com/?cid=1234567890",
        "country": "RUS",
    }
)
reviews = r.json()
```

**Tier: 2** — Best citation + review monitoring API with widest directory coverage.

---

### 20. Yext Knowledge Graph API (`@yext/api`)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@yext/api |
| **GitHub** | https://github.com/yext/yext-api-ts |
| **Docs** | https://developer.yext.com/docs/ |
| **Language** | TypeScript / JavaScript |
| **Stars** | 0 (archived Jan 2024) |
| **License** | BSD-3-Clause |

**Key Features:**
- Programmatic control of Yext Knowledge Graph (business entity data)
- Push data to 200+ directory publishers (Google, Yelp, Apple Maps, Bing)
- Listings management API: get/update listing status per publisher
- Entity CRUD for multi-location businesses

**Note:** The npm SDK is archived. Yext now recommends using their REST API directly via the Hitchhikers developer portal (hitchhikers.yext.com).

**Code Example:**
```typescript
// Direct REST API (current approach)
const res = await fetch(
  `https://api.yextapis.com/v2/accounts/me/entities/LOCATION_ID?api_key=${YEXT_KEY}&v=20231201`,
  {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      meta: { entityType: 'location' },
      name: 'Updated Business Name',
      address: { line1: '123 Main St', city: 'Moscow', countryCode: 'RU' },
    })
  }
);
```

**Tier: 2** — Best for automated distribution to 200+ listing sites globally.

---

## Category 7: Schema / Structured Data Generators

### 21. `schema-dts` (Google Official — TypeScript)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/schema-dts |
| **GitHub** | https://github.com/google/schema-dts |
| **Language** | TypeScript |
| **Stars** | 1,200+ |
| **Last Update** | Active (2025) |
| **License** | Apache-2.0 |

**Key Features:**
- TypeScript type definitions for ALL Schema.org vocabulary (1,400+ types)
- Full discriminated union types for autocomplete and type checking
- `LocalBusiness`, `Restaurant`, `AutoRepair`, `MedicalBusiness`, etc.
- Zero runtime cost — types only
- Companion: `schema-dts-gen` for custom Schema.org versions

**Install:**
```bash
npm install --save-dev schema-dts
```

**Code Example (Local Business JSON-LD):**
```typescript
import type { LocalBusiness, WithContext } from 'schema-dts';

const schema: WithContext<LocalBusiness> = {
  '@context': 'https://schema.org',
  '@type': 'AutoRepair',
  name: 'Автосервис Мотор',
  address: {
    '@type': 'PostalAddress',
    streetAddress: 'ул. Тверская, 1',
    addressLocality: 'Москва',
    postalCode: '125009',
    addressCountry: 'RU',
  },
  telephone: '+7-495-000-0000',
  openingHoursSpecification: [{
    '@type': 'OpeningHoursSpecification',
    dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
    opens: '09:00',
    closes: '18:00',
  }],
  geo: {
    '@type': 'GeoCoordinates',
    latitude: 55.7558,
    longitude: 37.6173,
  },
  aggregateRating: {
    '@type': 'AggregateRating',
    ratingValue: '4.7',
    reviewCount: '320',
  },
};

// Inject into HTML <head>
const script = `<script type="application/ld+json">${JSON.stringify(schema)}</script>`;
```

**Tier: 1** — Only officially maintained type-safe Schema.org library for TypeScript.

---

### 22. `react-schemaorg` (Google Official — React)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/react-schemaorg |
| **GitHub** | https://github.com/google/react-schemaorg |
| **Language** | TypeScript / React |
| **License** | Apache-2.0 |

**Key Features:**
- `<JsonLd>` component for embedding Schema.org in React apps
- Uses `schema-dts` types for full type safety
- Supports `react-helmet` and Next.js `next/head`

**Code Example:**
```tsx
import { JsonLd } from 'react-schemaorg';
import type { LocalBusiness } from 'schema-dts';

export function BusinessSchema() {
  return (
    <JsonLd<LocalBusiness>
      item={{
        '@context': 'https://schema.org',
        '@type': 'LocalBusiness',
        name: 'My Business',
        address: { '@type': 'PostalAddress', addressLocality: 'Moscow' },
      }}
    />
  );
}
```

**Tier: 2** — Use alongside schema-dts for React/Next.js SEO pages.

---

## Category 8: NAP Data Extraction & Address Parsing

### 23. `libpostal` (C with multi-language bindings)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/openvenues/libpostal |
| **Language** | C; bindings: Python (`pypostal`), Node.js (`node-postal`), Go, Java, Ruby, PHP |
| **Stars** | 4,800+ |
| **Last Update** | Ongoing (MIT) |
| **License** | MIT |

**Key Features:**
- Probabilistic NLP address parser trained on 1+ billion addresses
- 99.45% accuracy on held-out test data
- Normalizes addresses across 60+ languages including Russian
- Two modes: parse (label components) and expand (normalize variants)
- Used by Mapzen, Foursquare, OpenStreetMap contributors

**Install (Python):**
```bash
pip install postal  # requires libpostal C library installed first
```

**Code Example (Python):**
```python
from postal.parser import parse_address
from postal.expand import expand_address

# Parse Russian address into components
components = parse_address('ул. Тверская, д. 1, Москва, 125009')
# → [('тверская', 'road'), ('1', 'house_number'), ('москва', 'city'), ('125009', 'postcode')]

# Normalize address variants
normalized = expand_address('ул. Тверская, 1')
# → ['улица тверская 1', 'улица тверская дом 1', ...]
```

**Tier: 1** — Best open-source address normalizer for Russian/CIS addresses. Required for NAP consistency validation.

---

### 24. `usaddress` (Python — US Address Parsing)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/datamade/usaddress |
| **Language** | Python |
| **Stars** | 1,600+ |
| **Last Update** | Active (MIT, 2025) |
| **License** | MIT |

**Key Features:**
- CRF-based parser for unstructured US address strings
- `parse()`: returns labeled components
- `tag()`: returns merged OrderedDict with address type
- REST API available via Parserator

**Note:** US-only. For Russian addresses, use libpostal.

**Code Example:**
```python
import usaddress

addr = '123 Main St. Suite 100 Chicago, IL'
tagged, address_type = usaddress.tag(addr)
# tagged = OrderedDict([('AddressNumber', '123'), ('StreetName', 'Main'), ...])
```

**Tier: 3** — US-only; use libpostal for Russian market.

---

## Category 9: Geocoding Libraries

### 25. `node-geocoder`

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/node-geocoder |
| **GitHub** | https://github.com/nchaulet/node-geocoder |
| **Language** | TypeScript / Node.js |
| **Stars** | 955+ |
| **Last Update** | Active |
| **License** | MIT |

**Key Features:**
- 20+ geocoding providers in one interface: Google, OSM/Nominatim, HERE, Mapbox, Bing, Yandex
- Forward and reverse geocoding
- Batch processing
- Custom HTTP client support for proxies

**Install:**
```bash
npm install node-geocoder
```

**Code Example:**
```typescript
import NodeGeocoder from 'node-geocoder';

// Yandex geocoding for Russian addresses
const geocoder = NodeGeocoder({ provider: 'yandex', apiKey: YANDEX_KEY });
const [result] = await geocoder.geocode('Москва, Тверская улица, 1');
console.log(result.latitude, result.longitude, result.city, result.country);

// Reverse geocoding
const [address] = await geocoder.reverse({ lat: 55.7558, lon: 37.6173 });
console.log(address.formattedAddress);
```

**Tier: 1** — Multi-provider geocoder with Yandex support is critical for Russia.

---

### 26. `@mapbox/mapbox-sdk`

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@mapbox/mapbox-sdk |
| **GitHub** | https://github.com/mapbox/mapbox-sdk-js |
| **Language** | TypeScript / Node.js / Browser |
| **Stars** | 761 |
| **Last Update** | Active |
| **License** | BSD-3-Clause |

**Key Features:**
- Geocoding (forward + reverse) via Mapbox Search API
- Navigation, Isochrone, Map Matching services
- Proximity bias for local-first results
- Works in Node.js, browser, and React Native
- Upload progress, request cancellation

**Install:**
```bash
npm install @mapbox/mapbox-sdk
```

**Code Example:**
```typescript
import mbxGeocoding from '@mapbox/mapbox-sdk/services/geocoding';

const geocodingClient = mbxGeocoding({ accessToken: MAPBOX_TOKEN });

const res = await geocodingClient.forwardGeocode({
  query: 'Красная площадь, Москва',
  proximity: [37.6173, 55.7558], // bias towards Moscow
  limit: 5,
}).send();

const features = res.body.features;
console.log(features[0].place_name, features[0].geometry.coordinates);
```

**Tier: 2** — Better for international geocoding; Mapbox covers Russia reasonably well.

---

## Category 10: Review Response Generation (LLM-based)

### 27. Anthropic Claude API (via `@anthropic-ai/sdk`)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/@anthropic-ai/sdk |
| **Docs** | https://docs.anthropic.com/en/api/ |
| **Language** | TypeScript / Python |
| **License** | Commercial |

**Key Features:**
- Generate contextual, personalized review responses
- Multi-language output (Russian, English, etc.)
- Streaming responses for real-time preview
- Tool use / structured output for review sentiment extraction
- Claude Haiku 4.5 (fast, cheap) ideal for high-volume review responses

**Code Example (TypeScript — automated review reply):**
```typescript
import Anthropic from '@anthropic-ai/sdk';

const client = new Anthropic();

async function generateReviewReply(review: {
  text: string;
  rating: number;
  authorName: string;
  businessName: string;
}): Promise<string> {
  const msg = await client.messages.create({
    model: 'claude-haiku-4-5',
    messages: [{
      role: 'user',
      content: `Ты менеджер по работе с клиентами компании "${review.businessName}".
Напиши профессиональный ответ на отзыв клиента ${review.authorName} (оценка: ${review.rating}/5):

"${review.text}"

Ответ должен быть:
- Персональным (упомяни имя клиента)
- Кратким (2-3 предложения)
- На русском языке
- Благодарным при высокой оценке / Извиняющимся и конструктивным при низкой`
    }]
  });
  return (msg.content[0] as { text: string }).text;
}
```

**Tier: 1** — Best for Russian-language review response generation.

---

### 28. OpenAI SDK (`openai` npm / PyPI)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/openai |
| **Docs** | https://platform.openai.com/docs |
| **Language** | TypeScript / Python |
| **License** | Commercial |

**Key Features:**
- `gpt-4o-mini` for fast, cost-effective review response generation (verify current model version at platform.openai.com)
- Structured output mode for sentiment classification + reply
- Batch API for processing 1,000s of reviews cost-effectively
- Function calling for extracting NAP data from unstructured text

**Code Example (Python — batch review analysis + response):**
```python
from openai import OpenAI

client = OpenAI()

def analyze_and_reply(review_text: str, business_name: str) -> dict:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[{
            "role": "system",
            "content": "Анализируй отзывы и генерируй ответы на русском языке. Возвращай JSON."
        }, {
            "role": "user",
            "content": f"""
Бизнес: {business_name}
Отзыв: {review_text}

Верни JSON: {{
  "sentiment": "positive|neutral|negative",
  "issues": ["список проблем если есть"],
  "reply": "готовый ответ на отзыв"
}}"""
        }]
    )
    return json.loads(resp.choices[0].message.content)
```

**Tier: 2** — Alternative to Claude; Batch API is cost-effective for large volumes.

---

## Category 11: Local Directory Submission APIs

### 29. Yext Publisher API (REST)

| Field | Value |
|-------|-------|
| **URL** | https://developer.yext.com/docs/publisher-listings-api/ |
| **Docs** | https://hitchhikers.yext.com/docs/managementapis/listings/ |
| **Language** | HTTP REST (any language) |
| **License** | Commercial |

**Key Features:**
- Push business data to 200+ directory publishers in one call
- Supported publishers: Google, Apple Maps, Bing, Yelp, Facebook, and 195 more
- Suppresses duplicate listings automatically
- Real-time sync — updates appear in minutes
- Publisher status monitoring per location

**Code Example (Python):**
```python
import httpx

# Update a business listing across all publishers
r = httpx.put(
    f"https://api.yextapis.com/v2/accounts/me/entities/{LOCATION_ID}",
    params={"api_key": YEXT_KEY, "v": "20240101"},
    json={
        "meta": {"entityType": "location"},
        "name": "Автосервис Мотор",
        "address": {
            "line1": "ул. Тверская, 1",
            "city": "Москва",
            "countryCode": "RU",
        },
        "mainPhone": "+74950000000",
        "websiteUrl": {"url": "https://mysite.ru"},
    }
)
print(r.json())
```

**Tier: 2** — Best for global directory distribution; Russian coverage is partial.

---

## Category 12: Reputation Monitoring Libraries

### 30. Birdeye API (REST)

| Field | Value |
|-------|-------|
| **URL** | https://developers.birdeye.com |
| **Docs** | https://docs.birdeye.so/docs/monitoring |
| **Language** | REST/JSON (any language) |
| **License** | Commercial |

**Key Features:**
- Monitor reviews across Google, Facebook, Yelp, and 200+ sites
- Automated review request via API (customer check-in)
- Review response automation workflows
- Sentiment analysis and reputation scoring
- Multi-location dashboard

**Code Example (Python — send review request):**
```python
import requests

r = requests.post(
    "https://api.birdeye.com/resources/v1/review/lastsent",
    headers={
        "api_key": BIRDEYE_KEY,
        "Content-Type": "application/json"
    },
    json={
        "businessId": BUSINESS_ID,
        "customer": {
            "firstName": "Иван",
            "lastName": "Петров",
            "email": "ivan@example.com",
            "phone": "+79001234567"
        },
        "type": "sms"
    }
)
```

**Tier: 2** — Strong for reputation monitoring; limited Russian-specific platforms.

---

## Category 13: Bright Data Yandex SERP API

### 31. `luminati-io/yandex-api` (Bright Data)

| Field | Value |
|-------|-------|
| **URL** | https://github.com/luminati-io/yandex-api |
| **Language** | Python |
| **Stars** | 3 |
| **Last Update** | January 29, 2025 |
| **License** | Not specified |

**Key Features:**
- Scrapes Yandex Search Results Pages with enterprise reliability
- Free Python tool (Playwright + BeautifulSoup) for small scale
- Bright Data SERP API for high-volume production use
- Parameters: pagination, language, device type, localization, time range

**Code Example (Python — Bright Data SERP API):**
```python
import requests

payload = {
    "zone": BRIGHT_DATA_ZONE,
    "url": "https://www.yandex.ru/search/?text=автосервис+Москва&lr=213",
    "format": "raw"
}
r = requests.post(
    "https://api.brightdata.com/request",
    headers={"Authorization": f"Bearer {BRIGHT_DATA_TOKEN}", "Content-Type": "application/json"},
    json=payload
)
# Parse Yandex HTML with BeautifulSoup
```

**Tier: 2** — Key for Yandex SERP rank tracking; no official Yandex rank tracking API exists.

---

## Bonus: Supporting Libraries & Utilities

### 32. `jsonld` (npm — JSON-LD Processing)

| Field | Value |
|-------|-------|
| **URL** | https://www.npmjs.com/package/jsonld |
| **Language** | JavaScript / Node.js |
| **License** | BSD-3-Clause |

JSON-LD processor and API. Used to expand, compact, and validate JSON-LD structured data. Useful for validating schema.org markup before injection.

```bash
npm install jsonld
```

---

### 33. Apify Google Maps Scraper Actor

| Field | Value |
|-------|-------|
| **URL** | https://apify.com/compass/crawler-google-places |
| **Language** | JavaScript / TypeScript (Apify platform) |
| **License** | Commercial (free tier: 500 results) |

Managed actor on Apify cloud. Extracts Google Maps business data including reviews, photos, contact info. Version 1.0.0 released October 2025. Useful for bulk competitor analysis.

```typescript
import { ApifyClient } from 'apify-client';
const client = new ApifyClient({ token: APIFY_TOKEN });
const run = await client.actor('compass/crawler-google-places').call({
  searchStringsArray: ['автосервис'],
  locationQuery: 'Москва, Россия',
  maxCrawledPlacesPerSearch: 100,
  language: 'ru',
});
const dataset = await client.dataset(run.defaultDatasetId).listItems();
```

---

## Quick Reference: Technology Stack by Use Case

| Use Case | Recommended Stack |
|----------|-------------------|
| **GBP listing management** | `@googleapis/mybusinessbusinessinformation` + `@googleapis/mybusinessaccountmanagement` |
| **GBP reviews fetch + reply** | Direct REST API (`mybusinessreviews.googleapis.com/v1`) + Claude Haiku |
| **Yandex business data** | Yandex GeoSearch API (HTTP) + `node-geocoder` (Yandex provider) |
| **2GIS map embedding** | `@2gis/mapgl` + 2GIS Catalog API |
| **Local SERP rank tracking** | DataForSEO TS/Python Client (Local Pack endpoint) |
| **Yandex rank tracking** | Bright Data Yandex SERP API or Oxylabs |
| **Citation management** | BrightLocal API + Yext Publisher API |
| **Russian address parsing** | `libpostal` (pypostal / node-postal) |
| **Schema.org injection** | `schema-dts` + `react-schemaorg` |
| **Review response automation** | Claude Haiku 4.5 (Russian) or GPT-4o-mini |
| **Geo-grid rank tracking** | Local Falcon MCP (`@local-falcon/mcp`) |
| **Bulk competitor analysis** | SerpApi Google Maps engine or Apify actor |
| **Directory submission** | Yext Publisher API |
| **Reputation monitoring** | BrightLocal API + Birdeye API |

---

## Ranking by Criteria

### API Reliability (Top Tier)
1. `@googleapis/mybusiness*` — Official Google, SLA-backed
2. DataForSEO TypeScript/Python Client — 99.9% uptime, production-grade
3. SerpApi — Established, handles infrastructure complexity
4. Yandex GeoSearch / Geocoder API — Official Yandex, 25K free/day

### Russian Platform Support (Top Tier)
1. Yandex GeoSearch API — 13M Russian organizations database
2. Yandex Geocoder API — Russian address normalization
3. 2GIS MapGL + Catalog API — Russia/CIS exclusive; highest local accuracy
4. `node-geocoder` (Yandex provider) — Multi-provider with Yandex backend
5. DataForSEO — Has Yandex SERP endpoints (beta)
6. `libpostal` — Russian address parsing (60+ languages)

### Automation Depth (Top Tier)
1. DataForSEO — Broadest SEO data: SERP, GMB, reviews, backlinks, keywords
2. BrightLocal API — Full citation + review + rank automation
3. GBP official APIs — Full CRUD on Google Business Profile
4. Local Falcon MCP — 37 tools for AI-driven rank tracking
5. Yext Publisher API — One-call distribution to 200+ directories

---

*Sources: official GitHub repositories, npm/PyPI packages, vendor documentation, and live web search (April 2026).*
