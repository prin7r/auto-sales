# LinkedIn Automation: Libraries, SDKs, APIs & Code-Level Tools

**Research Date:** April 2026  
**Context:** B2B marketing analytics company building custom programmatic LinkedIn outreach  
**Scope:** Code-level tools only — libraries, SDKs, APIs (not SaaS dashboards)

---

## Executive Summary

As of April 2026, the LinkedIn automation tooling landscape has undergone major shifts:

- **Proxycurl (Nubela) shut down** in January 2026 after LinkedIn filed a federal lawsuit; all Proxycurl API calls are dead
- **LinkedIn made its private API harder to access** — the `tomquirk/linkedin-api` repo went private; forks now maintain the approach
- **Playwright-based scrapers** face increasingly aggressive fingerprinting; `patchright` and `camoufox` are the current frontrunners for bypass
- **MCP-server pattern** has emerged (2025–2026) as a way to give AI agents direct LinkedIn access
- **Official LinkedIn APIs** remain extremely restricted — only Marketing API for ads, no official messaging API for programmatic outreach

**Safety ranking guidance:**
- 🟢 LOW ban risk — official APIs, commercial enrichment APIs
- 🟡 MEDIUM risk — cookie-based scrapers, stealth browsers with proper rate limits
- 🔴 HIGH risk — headless bots without stealth, bulk automation, cloud IPs

---

## Category 1: LinkedIn Unofficial API Libraries

### 1. `tomquirk/linkedin-api` (Python — Voyager API)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/tomquirk/linkedin-api (repo went private late 2025; see forks) |
| **PyPI** | https://pypi.org/project/linkedin-api/ |
| **Language** | Python |
| **Stars** | ~6,000+ (pre-private) |
| **Last Update** | Repo went private ~late 2025; active forks maintained |
| **License** | MIT |
| **Ban Risk** | 🔴 HIGH (uses real account credentials) |

**What it does:** Wraps LinkedIn's internal Voyager API (the REST API that linkedin.com itself uses). No official token needed — authenticates with username/password via cookie session. Gives access to profile search, messaging, connection invitations, company data, job listings.

**Key features:**
- Profile search and retrieval
- Send/read messages and InMails
- Connection request management
- Company and job search
- Get profile connections

**Code example:**
```python
from linkedin_api import Linkedin

# Authenticate with LinkedIn credentials
api = Linkedin('your@email.com', 'your_password')

# Get a profile
profile = api.get_profile('williamhgates')
print(profile['firstName'], profile['lastName'])

# Search for people
results = api.search_people('data engineer', limit=10)

# Send a message
api.send_message(
    message_body="Hi! I'd love to connect.",
    recipients=['urn:li:fs_miniProfile:ACoAAAXXX']
)

# Get connections
connections = api.get_profile_connections('ACoAAAXXX', max_results=100)
```

**Active forks to use instead:**
- https://github.com/nsandman/linkedin-api
- https://github.com/EseToni/open-linkedin-api

---

### 2. `EseToni/open-linkedin-api` (Python — Community Maintained Voyager Fork)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/EseToni/open-linkedin-api |
| **Language** | Python |
| **Stars** | 80 |
| **Last Update** | March 2025 |
| **License** | MIT |
| **Ban Risk** | 🔴 HIGH |

**What it does:** Open-source, community-driven fork explicitly created to replace `tomquirk/linkedin-api` after it went private. Provides programmatic access to LinkedIn's Voyager API via web scraping and HTTP interception. No browser automation — pure HTTP calls with session cookies.

**Key features:**
- Cookie-based authentication
- Profile search and retrieval
- Messaging and connection requests
- Company data access
- No official API tokens required

**Code example:**
```python
from open_linkedin_api import Linkedin

api = Linkedin('user@example.com', 'password')

# Get profile
profile = api.get_profile('satyanadella')
contact_info = api.get_profile_contact_info('satyanadella')

# Get connections
connections = api.get_profile_connections('profile_id')

# Search
people = api.search_people('VP Engineering', limit=20)
```

---

### 3. `eilonmore/linkedin-private-api` (TypeScript/Node.js)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/eilonmore/linkedin-private-api |
| **npm** | https://www.npmjs.com/package/linkedin-private-api |
| **Language** | TypeScript |
| **Stars** | 291 |
| **Last Update** | March 2023 (unmaintained) |
| **License** | MIT |
| **Ban Risk** | 🔴 HIGH |

**What it does:** TypeScript wrapper for LinkedIn's private API. No tokens needed — uses username/password authentication. Provides typed interfaces for all LinkedIn entities with paginated "scroller" support.

**Key features:**
- Full TypeScript type safety
- Paginated result scrollers for large datasets
- Job, company, and people search
- Connection invitation management
- Messaging and conversations
- Profile management

**Code example:**
```typescript
import { Client } from 'linkedin-private-api';

const client = new Client();

await client.login.userPass({
  username: 'user@email.com',
  password: 'password'
});

// Search for people
const peopleScroller = await client.search.searchPeople({
  keywords: 'software engineer'
});
const people = await peopleScroller.scrollNext();

// Send connection invitation
await client.invitation.sendInvitation({
  profileId: 'ACoAAAXXXXXX',
  trackingId: '...'
});

// Get conversations
const conversations = await client.message.getConversations();
```

**Note:** Last updated March 2023 — unmaintained. Consider using `EseToni/open-linkedin-api` for active maintenance. Do NOT use `linkauto` as a replacement — it was last updated November 2021 (even more stale).

---

### 4. `stanvanrooy/linkauto` (Python — Async Voyager Wrapper) ⚠️ ABANDONED

> **Status:** Abandoned since November 2021 — do NOT use. LinkedIn's Voyager API has changed significantly. Use `EseToni/open-linkedin-api` instead.

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/stanvanrooy/linkauto |
| **Language** | Python |
| **Stars** | 15 |
| **Last Update** | November 2021 |
| **License** | MIT |
| **Ban Risk** | 🔴 HIGH |

**What it does:** Async Python wrapper for LinkedIn's private API. Small, minimal library focused on async/await patterns for high-throughput automation. **Included for historical reference only — not usable in 2026.**

**Code example:**
```python
import asyncio
from linkauto import LinkedIn

async def main():
    linkedin = LinkedIn()
    await linkedin.login('email@example.com', 'password')
    
    profile = await linkedin.get_profile('username')
    connections = await linkedin.get_connections()
    await linkedin.send_message('profile_id', 'Hello!')

asyncio.run(main())
```

---

## Category 2: LinkedIn Scraping Libraries (Playwright/Puppeteer-based)

### 5. `joeyism/linkedin_scraper` (Python — Async Playwright)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/joeyism/linkedin_scraper |
| **Language** | Python |
| **Stars** | 4,000 |
| **Last Update** | February 2025 |
| **License** | Apache 2.0 |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** Async LinkedIn scraper built with Playwright. Extracts profiles, companies, and jobs. Uses Pydantic for structured data output. Underwent full rewrite from Selenium to Playwright in v3.0.

**Key features:**
- Person profile scraping (name, headline, experience, education, skills)
- Company page extraction
- Job listing scraping with requirements
- Async/await architecture
- Pydantic models for type-safe output
- Session file management (avoids repeated logins)

**Code example:**
```python
import asyncio
from linkedin_scraper import BrowserManager, PersonScraper

async def main():
    async with BrowserManager(headless=False) as browser:
        await browser.load_session("session.json")
        
        scraper = PersonScraper(browser.page)
        person = await scraper.scrape("https://linkedin.com/in/williamhgates/")
        
        print(f"Name: {person.name}")
        print(f"Headline: {person.headline}")
        for exp in person.experiences:
            print(f"  {exp.title} at {exp.company}")

asyncio.run(main())
```

---

### 6. `spinlud/py-linkedin-jobs-scraper` (Python — Headless Browser)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/spinlud/py-linkedin-jobs-scraper |
| **Language** | Python |
| **Stars** | 470 |
| **Last Update** | March 2025 |
| **License** | MIT |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** Scrapes public LinkedIn job listings using a headless browser. Event-based architecture, supports concurrent workers, multiple filter types, both authenticated and anonymous modes.

**Key features:**
- Concurrent scraping with configurable workers
- Rich filter system (date, type, experience, salary, remote)
- Both anonymous and authenticated modes
- Event-driven result callbacks
- Rate limiting via `slow_mo` parameter

**Code example:**
```python
from linkedin_jobs_scraper import LinkedinScraper
from linkedin_jobs_scraper.events import Events, EventData
from linkedin_jobs_scraper.query import Query, QueryOptions
from linkedin_jobs_scraper.filters import RelevanceFilters, TimeFilters, TypeFilters

scraper = LinkedinScraper(
    chrome_executable_path=None,
    headless=True,
    max_workers=1,
    slow_mo=0.5
)

def on_data(data: EventData):
    print(f"[{data.company}] {data.title} - {data.place}")

scraper.on(Events.DATA, on_data)

queries = [
    Query(
        query='Data Engineer',
        options=QueryOptions(
            locations=['San Francisco, CA'],
            apply_link=True,
            limit=20,
            filters=QueryOptions(
                time=TimeFilters.MONTH,
                type=[TypeFilters.FULL_TIME]
            )
        )
    )
]
scraper.run(queries)
```

---

### 7. `cullenwatson/StaffSpy` (Python — LinkedIn Employee Scraper)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/cullenwatson/StaffSpy |
| **Language** | Python |
| **Stars** | 244 |
| **Last Update** | January 2025 |
| **License** | WTFPL |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** Scrapes LinkedIn to extract company employee data including profiles, skills, experiences, education, and contact info. Returns results as Pandas DataFrames.

**Key features:**
- Search staff by company name + search term + location
- Fetch extra profile data (all experiences, schools, skills)
- Export to CSV via pandas
- Session file support for persistent login

**Code example:**
```python
from staffspy import LinkedInAccount

account = LinkedInAccount(
    session_file="session.pkl",
    log_level=1
)

staff = account.scrape_staff(
    company_name="stripe",
    search_term="software engineer",
    location="san francisco",
    extra_profile_data=True,
    max_results=100
)

staff.to_csv("stripe_engineers.csv", index=False)
print(staff[['name', 'title', 'location', 'linkedin_url']].head())
```

---

### 8. `speedyapply/JobSpy` (Python — Multi-Platform Job Scraper)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/speedyapply/JobSpy |
| **PyPI** | https://pypi.org/project/python-jobspy/ |
| **Language** | Python |
| **Stars** | 3,200 |
| **Last Update** | March 2025 |
| **License** | MIT |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** Aggregates job listings from LinkedIn, Indeed, Glassdoor, Google, ZipRecruiter, and more concurrently. Returns pandas DataFrames.

**Code example:**
```python
from jobspy import scrape_jobs

jobs = scrape_jobs(
    site_name=["linkedin", "indeed", "glassdoor"],
    search_term="data engineer",
    location="New York, NY",
    results_wanted=50,
    hours_old=72,
    country_indeed='USA',
    proxies=["http://user:pass@proxy1:port"]
)

jobs.to_csv("jobs.csv", index=False)
print(f"Found {len(jobs)} jobs")
```

---

### 9. `dchrastil/ScrapedIn` (Python — No-Auth Scraper)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/dchrastil/ScrapedIn |
| **Language** | Python |
| **Stars** | ~300 |
| **Last Update** | 2023 |
| **License** | MIT |
| **Ban Risk** | 🟢 LOW (public data only) |

**What it does:** Scrapes LinkedIn without API restrictions using Google cached pages and publicly accessible data. No login required. Oriented toward OSINT/reconnaissance use cases.

---

## Category 3: LinkedIn Official Marketing API SDKs

### 10. `linkedin-developers/linkedin-api-python-client` (Official Python SDK)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/linkedin-developers/linkedin-api-python-client |
| **Language** | Python |
| **Stars** | 251 |
| **Last Update** | November 2023 |
| **License** | MIT |
| **Ban Risk** | 🟢 NONE (official) |

**What it does:** Official LinkedIn Python client for the Marketing API (REST.li protocol). Handles OAuth 2.0 authentication, proper headers, parameter encoding, and versioned API support. Covers Ads Management, Campaign creation, UGC posts, and profile data — but NOT programmatic messaging.

**Key features:**
- OAuth 2.0 (2-legged and 3-legged)
- REST.li protocol v2.0 abstraction
- TypeScript type safety (Python version)
- Versioned API support
- Automatic query tunneling

**Code example:**
```python
from linkedin_api.clients.restli.client import RestliClient

restli_client = RestliClient()

# Get current user info (requires 3-legged OAuth token)
response = restli_client.get(
    resource_path="/userinfo",
    access_token=YOUR_ACCESS_TOKEN
)
print(response.entity)

# Create a UGC post
ugc_post = restli_client.create(
    resource_path="/ugcPosts",
    entity={
        "author": "urn:li:person:{person_id}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": "Excited to share our latest insights!"
                },
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        }
    },
    access_token=YOUR_ACCESS_TOKEN
)
```

---

### 11. `linkedin-developers/linkedin-api-js-client` (Official JavaScript SDK)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/linkedin-developers/linkedin-api-js-client |
| **npm** | `linkedin-api-client` |
| **Language** | TypeScript/JavaScript |
| **Stars** | 126 |
| **Last Update** | March 2023 |
| **License** | MIT |
| **Ban Risk** | 🟢 NONE (official) |

**What it does:** Official LinkedIn JavaScript/TypeScript client for the Marketing API. Built with Axios, handles REST.li protocol complexity, supports versioned APIs.

**Code example:**
```javascript
const { RestliClient } = require('linkedin-api-client');

const client = new RestliClient();

// Get profile info
const response = await client.get({
  resourcePath: '/me',
  accessToken: process.env.LINKEDIN_ACCESS_TOKEN
});
console.log(response.data);

// Create sponsored content campaign
const campaign = await client.create({
  resourcePath: '/adCampaignsV2',
  entity: {
    account: 'urn:li:sponsoredAccount:12345',
    name: 'Q2 Outreach Campaign',
    status: 'ACTIVE',
    type: 'SPONSORED_UPDATES'
  },
  accessToken: process.env.LINKEDIN_ACCESS_TOKEN
});
```

---

## Category 4: Profile Enrichment APIs

### 12. People Data Labs (PDL) — Python SDK

| Field | Value |
|-------|-------|
| **Website** | https://www.peopledatalabs.com |
| **GitHub** | https://github.com/peopledatalabs/peopledatalabs-python |
| **Docs** | https://docs.peopledatalabs.com |
| **Language** | Python, Node.js, Go, Ruby |
| **Stars (SDK)** | 36 |
| **Last Update** | January 2025 |
| **License** | Commercial (free tier: 100 lookups/month) |
| **Ban Risk** | 🟢 NONE (API, not scraping) |

**What it does:** 700M+ person records database. Enriches profiles by email, phone, LinkedIn URL, or name. Returns work history, education, social profiles, and contact info. Legal compliance built in — data sourced from public records.

**Pricing:** Free (100/mo) → Pro ($98/mo for 350 credits) → Enterprise (custom)

**Key features:**
- Person enrichment by LinkedIn URL, email, phone, or name
- Company enrichment (1,000+ employee data points)
- Bulk enrichment API
- Elasticsearch/SQL query interface
- Job change signals (hiring / left company)

**Code example:**
```python
from peopledatalabs import PDLPY

client = PDLPY(api_key="YOUR_PDL_API_KEY")

# Enrich by LinkedIn URL
result = client.person.enrichment(
    profile="linkedin.com/in/satyanadella",
    pretty=True
)

if result.ok:
    data = result.json()
    print(f"Name: {data['full_name']}")
    print(f"Email: {data.get('work_email')}")
    print(f"Company: {data['job_company_name']}")
    print(f"Title: {data['job_title']}")
else:
    print(f"Error {result.status_code}: {result.text}")

# Bulk enrichment
bulk = client.person.bulk({
    "requests": [
        {"params": {"profile": "linkedin.com/in/user1"}},
        {"params": {"profile": "linkedin.com/in/user2"}}
    ]
})
```

---

### 13. LinkdAPI — Python/Node/Go SDK

| Field | Value |
|-------|-------|
| **Website** | https://linkdapi.com |
| **GitHub (Python)** | https://github.com/linkdAPI/linkdapi-SDK |
| **GitHub (Node)** | https://github.com/linkdAPI/linkdapi-node-sdk |
| **GitHub (Go)** | https://github.com/linkdAPI/linkdapi-go-sdk |
| **Language** | Python, Node.js, Go |
| **Stars** | 32 (Python SDK) |
| **Last Update** | April 2026 |
| **License** | MIT SDK; Commercial API |
| **Ban Risk** | 🟢 NONE (API, uses zero fake accounts) |

**What it does:** Post-Proxycurl alternative. LinkedIn-focused B2B data API with 50+ endpoints. Notable claim: uses **zero LinkedIn accounts** (public data only), making it legally cleaner than scraping-based services.

**Key features:**
- Profile overview, full experience, education
- Company information and employee lists
- Async/await support (up to 40x faster for batch)
- Connection pooling + automatic retry with exponential backoff
- Full type hints

**Code example:**
```python
from linkdapi import LinkdAPI

client = LinkdAPI("your_api_key")

# Get profile overview
profile = client.get_profile_overview("satyanadella")
print(f"Name: {profile['data']['fullName']}")
print(f"Headline: {profile['data']['headline']}")

# Get company info
company = client.get_company_info(name="microsoft")
print(f"Employees: {company['data']['employeeCount']}")

# Async batch enrichment
import asyncio
from linkdapi import AsyncLinkdAPI

async def batch_enrich(profiles):
    async with AsyncLinkdAPI("your_api_key") as client:
        tasks = [client.get_profile_overview(p) for p in profiles]
        return await asyncio.gather(*tasks)
```

---

### 14. Bright Data LinkedIn Dataset API

| Field | Value |
|-------|-------|
| **Website** | https://brightdata.com/products/datasets/linkedin |
| **Docs** | https://docs.brightdata.com/datasets/scrapers/linkedin/introduction |
| **GitHub (samples)** | https://github.com/luminati-io/LinkedIn-Scraper |
| **Language** | REST API (Python/Node examples provided) |
| **Ban Risk** | 🟢 NONE (managed service) |

**What it does:** Enterprise-grade LinkedIn data API. Handles proxy rotation, CAPTCHA, and parsing. Send a LinkedIn URL, get structured JSON. 880M+ records. GDPR/CCPA compliant.

**Available data:** Profiles, companies, jobs, posts, salary data, employee lists

**Code example:**
```python
import requests

# Trigger a scrape
response = requests.post(
    'https://api.brightdata.com/datasets/v3/trigger',
    headers={
        'Authorization': f'Bearer {BRIGHTDATA_TOKEN}',
        'Content-Type': 'application/json'
    },
    json={
        'dataset_id': 'gd_lyy3tktm25m4avu764',
        'url': 'https://www.linkedin.com/in/satyanadella/'
    }
)
snapshot_id = response.json()['snapshot_id']

# Poll for results
result = requests.get(
    f'https://api.brightdata.com/datasets/v3/snapshot/{snapshot_id}',
    headers={'Authorization': f'Bearer {BRIGHTDATA_TOKEN}'}
)
print(result.json())
```

---

## Category 5: Browser Automation Frameworks for LinkedIn

### 15. Playwright (Official — Microsoft)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/microsoft/playwright |
| **Language** | Python, Node.js, Java, .NET |
| **Stars** | 72,000+ |
| **Last Update** | Active (weekly releases) |
| **License** | Apache 2.0 |
| **Ban Risk** | 🔴 HIGH without stealth plugins |

**What it does:** Modern browser automation that controls Chromium, Firefox, and WebKit. More capable than Selenium for LinkedIn because it handles dynamic content natively. Requires stealth patches (patchright or camoufox) for LinkedIn.

**Code example (with session persistence):**
```python
from playwright.sync_api import sync_playwright
import json

def save_session(context, path="linkedin_session.json"):
    storage = context.storage_state()
    with open(path, 'w') as f:
        json.dump(storage, f)

def load_session(browser, path="linkedin_session.json"):
    return browser.new_context(storage_state=path)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    
    # First run: login and save session
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://www.linkedin.com/login")
    page.fill('#username', 'your@email.com')
    page.fill('#password', 'password')
    page.click('[data-litms-control-urn="login-submit"]')
    page.wait_for_url("**/feed/**")
    save_session(context)
    
    # Subsequent runs: load saved session
    context = load_session(browser)
    page = context.new_page()
    page.goto("https://www.linkedin.com/in/satyanadella/")
    name = page.locator('h1').first.text_content()
    print(f"Profile: {name}")
```

---

### 16. Crawlee (Node.js/TypeScript — Apify)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/apify/crawlee |
| **Language** | TypeScript/JavaScript |
| **Stars** | 22,800 |
| **Last Update** | February 2026 |
| **License** | Apache 2.0 |
| **Ban Risk** | 🟡 MEDIUM (built-in proxy rotation and human-like behavior) |

**What it does:** Production-grade web scraping framework for Node.js. Includes built-in proxy rotation, session management, request queue, and auto-scaling. Supports Playwright, Puppeteer, Cheerio. LinkedIn-safe when combined with stealth plugins and residential proxies.

**Key features:**
- Persistent request queue (breadth/depth-first)
- Built-in proxy rotation + session pool
- TypeScript-first with full type safety
- Playwright, Puppeteer, Cheerio, raw HTTP support
- Auto-scaling with system resources

**Code example:**
```typescript
import { PlaywrightCrawler, ProxyConfiguration } from 'crawlee';

const proxyConfiguration = new ProxyConfiguration({
    proxyUrls: ['http://user:pass@proxy1:port', 'http://user:pass@proxy2:port']
});

const crawler = new PlaywrightCrawler({
    proxyConfiguration,
    launchContext: {
        launchOptions: { headless: true }
    },
    async requestHandler({ page, request, log }) {
        await page.goto('https://www.linkedin.com/in/satyanadella/');
        
        const name = await page.locator('h1').first().textContent();
        const headline = await page.locator('.text-body-medium').first().textContent();
        
        log.info(`Profile: ${name} — ${headline}`);
        await Dataset.pushData({ name, headline, url: request.url });
    }
});

await crawler.run(['https://www.linkedin.com/in/satyanadella/']);
```

---

## Category 6: Anti-Detection Browser Libraries

### 17. Patchright (Python/Node.js — Undetected Playwright)

| Field | Value |
|-------|-------|
| **GitHub (Python)** | https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python |
| **GitHub (Node)** | https://github.com/Kaliiiiiiiiii-Vinyzu/patchright |
| **PyPI** | https://pypi.org/project/patchright/ |
| **Language** | Python, Node.js |
| **Stars** | 1,300 (Python) |
| **Last Update** | December 2024 |
| **License** | Apache 2.0 |
| **Ban Risk** | 🟡 MEDIUM (significant stealth vs plain Playwright) |

**What it does:** Drop-in Playwright replacement that patches Chromium to bypass bot detection. Avoids `Runtime.enable` leaks (the main vector LinkedIn uses to detect Playwright), hides automation flags, and passes Cloudflare, Kasada, DataDome, and Fingerprint.com checks. **Now used by the linkedin-mcp-server project** after LinkedIn blocked plain Playwright.

**Key patches:**
- Removes `--enable-automation` Chrome flag
- Adds `--disable-blink-features=AutomationControlled`
- Avoids `Runtime.enable` by using isolated execution contexts
- Handles closed shadow DOM elements

**Code example:**
```python
from patchright.sync_api import sync_playwright

with sync_playwright() as p:
    # Use Google Chrome (not Chromium) for best results
    browser = p.chromium.launch(
        channel="chrome",
        headless=False  # LinkedIn detects headless mode
    )
    
    context = browser.new_context(
        viewport={"width": 1280, "height": 720},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..."
    )
    
    page = context.new_page()
    page.goto("https://www.linkedin.com/in/satyanadella/")
    
    # LinkedIn-specific: wait for dynamic content
    page.wait_for_selector('h1', timeout=10000)
    name = page.locator('h1').first.text_content()
    print(f"Name: {name}")
    
    browser.close()
```

---

### 18. Camoufox (Python — Anti-Detect Firefox)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/daijro/camoufox |
| **Language** | Python |
| **Stars** | 7,300 |
| **Last Update** | Active (resumed after maintenance gap) |
| **License** | Mozilla Public License |
| **Ban Risk** | 🟡 MEDIUM (best-in-class Firefox fingerprint spoofing) |

**What it does:** Custom Firefox build with C++-level fingerprint spoofing. Unlike JavaScript-based stealth plugins, patches happen at the browser engine level, making them nearly impossible to detect. Built on research from Tor Project and Arkenfox. Uses BrowserForge for realistic fingerprint generation.

**Key features:**
- C++-level fingerprint injection (not JS-based)
- Realistic device distribution (5% Linux, proportional GPU/resolution stats)
- WebGL, WebRTC, geolocation spoofing
- Human-like mouse movement algorithms
- Playwright-compatible API
- GeoIP + proxy support

**Code example:**
```python
from camoufox.sync_api import Camoufox

with Camoufox(
    headless=False,  # Use False for LinkedIn — detects headless Firefox
    geoip=True,
    proxy={"server": "http://user:pass@proxy:port"}
) as browser:
    page = browser.new_page()
    
    # Load saved session cookies
    page.context.add_cookies([
        {"name": "li_at", "value": "YOUR_LI_AT_COOKIE", "domain": ".linkedin.com", "path": "/"}
    ])
    
    page.goto("https://www.linkedin.com/in/satyanadella/")
    page.wait_for_selector('h1')
    
    name = page.locator('h1').first.text_content()
    headline = page.locator('.text-body-medium').first.text_content()
    print(f"{name} — {headline}")
```

---

### 19. `berstend/puppeteer-extra-plugin-stealth` (Node.js)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/berstend/puppeteer-extra/tree/master/packages/puppeteer-extra-plugin-stealth |
| **npm** | `puppeteer-extra-plugin-stealth` |
| **Language** | JavaScript/TypeScript |
| **Stars (monorepo)** | 7,300 |
| **Last Update** | March 2023 |
| **License** | MIT |
| **Ban Risk** | 🟡 MEDIUM (but LinkedIn has partially defeated this) |

**What it does:** Plugin for puppeteer-extra that applies multiple bot-detection evasion patches. Modifies UA, navigator.webdriver, plugins list, WebGL, and timezone. **Note:** LinkedIn has developed partial countermeasures against this specific plugin. Use Patchright or Camoufox for better LinkedIn results.

**Code example:**
```javascript
const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
const RecaptchaPlugin = require('puppeteer-extra-plugin-recaptcha');

puppeteer.use(StealthPlugin());

const browser = await puppeteer.launch({ headless: 'new' });
const page = await browser.newPage();

// Set viewport and user agent
await page.setViewport({ width: 1280, height: 800 });

// Load LinkedIn session cookie
await page.setCookie({
    name: 'li_at',
    value: 'YOUR_LI_AT_COOKIE_VALUE',
    domain: '.linkedin.com'
});

await page.goto('https://www.linkedin.com/in/satyanadella/');
await page.waitForSelector('h1');

const name = await page.$eval('h1', el => el.textContent.trim());
console.log(name);
await browser.close();
```

---

### 20. `ultrafunkamsterdam/undetected-chromedriver` (Python — Selenium)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/ultrafunkamsterdam/undetected-chromedriver |
| **PyPI** | `undetected-chromedriver` |
| **Language** | Python |
| **Stars** | 12,500 |
| **Last Update** | September 2023 (lower activity) |
| **License** | GNU GPLv3 |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** Custom Selenium ChromeDriver patch that automatically downloads and patches the driver binary to bypass bot detection. Zero-config — just replace `webdriver.Chrome()` with `uc.Chrome()`.

**Key features:**
- Automatic driver download and patching
- Compatible with Brave and other Chromium browsers
- Custom profile support
- DevTools Protocol (CDP) events
- Python 3.6+

**Code example:**
```python
import undetected_chromedriver as uc
import time, random

options = uc.ChromeOptions()
options.user_data_dir = "/tmp/linkedin_profile"

driver = uc.Chrome(options=options, version_main=124)

# Load saved session
driver.get("https://www.linkedin.com")
driver.add_cookie({"name": "li_at", "value": "YOUR_LI_AT_VALUE"})
driver.refresh()

time.sleep(random.uniform(2, 4))

# Navigate to a profile
driver.get("https://www.linkedin.com/in/satyanadella/")
time.sleep(random.uniform(1, 3))

name = driver.find_element("css selector", "h1").text
print(f"Name: {name}")
driver.quit()
```

---

## Category 7: LinkedIn Message Automation Libraries & Frameworks

### 21. `eracle/OpenOutreach` (Python — Full Lead-Gen Platform)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/eracle/OpenOutreach |
| **Language** | Python |
| **Stars** | 1,400 |
| **Last Update** | April 2026 |
| **License** | GNU GPLv3 |
| **Ban Risk** | 🟡 MEDIUM (stealth browser + rate limiting built in) |

**What it does:** Self-hosted, open-source B2B lead generation platform. Provide product description + target market, and the AI autonomously finds, qualifies, and reaches out to prospects on LinkedIn. Uses Playwright with anti-detection + LinkedIn's Voyager API + Bayesian ML to learn ideal customer profiles.

**Stack:** Python, Playwright, Django (CRM), Gaussian Process Regressor (ML), SQLite, Docker

**Key features:**
- AI-generated search queries to find prospects
- Bayesian ML learns ideal customer profile over time
- Stealth browser automation
- Multi-turn AI follow-up conversations
- Built-in Django CRM
- Docker one-command deploy

**Quick start:**
```bash
docker run --pull always -it -p 5900:5900 -p 6080:6080 \
  -v ~/.openoutreach/data:/app/data \
  ghcr.io/eracle/openoutreach:latest
```

---

### 22. Unipile API — LinkedIn Messaging SDK

| Field | Value |
|-------|-------|
| **Website** | https://www.unipile.com |
| **GitHub (Node SDK)** | https://github.com/unipile/unipile-node-sdk |
| **Language** | Node.js (SDK); REST API for all languages |
| **Pricing** | From €49/mo (10 connected accounts) |
| **Ban Risk** | 🟡 MEDIUM (managed account pooling; still uses real accounts) |

**What it does:** Commercial API that abstracts LinkedIn messaging behind a unified multi-channel API (LinkedIn + Email + WhatsApp). Enables programmatic sending of LinkedIn invitations, messages, InMails, and inbox synchronization. Designed for SaaS products embedding LinkedIn outreach features.

**Key features:**
- Send invitations with/without note
- Automated follow-up sequences
- InMail sending (for Sales Navigator accounts)
- Inbox sync (read messages programmatically)
- Profile data retrieval
- Multi-channel (LinkedIn + email + WhatsApp in one API)

**Code example:**
```javascript
const { UnipileClient } = require('unipile-node-sdk');

const client = new UnipileClient({
    token: process.env.UNIPILE_TOKEN,
    dsn: process.env.UNIPILE_DSN
});

// Connect a LinkedIn account
const account = await client.account.connect({
    provider: 'LINKEDIN',
    username: 'user@email.com',
    password: 'password'
});

// Send a connection invitation
await client.messaging.sendInvitation({
    account_id: account.id,
    linkedin_member_urn: 'urn:li:member:123456',
    message: 'Hi! I noticed your work in B2B analytics...'
});

// Read inbox
const messages = await client.messaging.getAllMessages({
    account_id: account.id,
    limit: 50
});
```

---

### 23. `stickerdaniel/linkedin-mcp-server` (Python — MCP/AI Agent Integration)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/stickerdaniel/linkedin-mcp-server |
| **Language** | Python |
| **Stars** | 1,600 |
| **Last Update** | April 2026 |
| **License** | Apache 2.0 |
| **Ban Risk** | 🟡 MEDIUM |

**What it does:** MCP (Model Context Protocol) server that gives AI assistants (Claude, GPT-4, etc.) direct access to LinkedIn. Uses Patchright for anti-detection browser control. Migrated from plain Playwright to Patchright after LinkedIn's late-2025 crackdown.

**Key features:**
- Profile extraction (experience, education, skills, certifications)
- Company info and job search
- Message inbox access
- stdio and HTTP transport modes
- Docker deployment

**Integration with Claude:**
```json
{
  "mcpServers": {
    "linkedin": {
      "command": "uvx",
      "args": ["linkedin-scraper-mcp@latest"],
      "env": {
        "UV_HTTP_TIMEOUT": "300",
        "LINKEDIN_COOKIE": "your_li_at_cookie_value"
      }
    }
  }
}
```

---

## Category 8: Proxy Management for LinkedIn Scraping

### 24. Oxylabs Residential Proxies + Python SDK

| Field | Value |
|-------|-------|
| **Website** | https://oxylabs.io |
| **GitHub** | https://github.com/oxylabs/integration-python-requests |
| **Language** | Python, Node.js |
| **Ban Risk** | 🟢 LOW (residential IPs appear as real users) |

**What it does:** 100M+ residential and ISP proxies with automatic rotation. Essential for LinkedIn scraping at scale — datacenter IPs get blocked immediately. Provides Python integration examples.

**Code example:**
```python
import requests

proxies = {
    "http": "http://user:pass@pr.oxylabs.io:7777",
    "https": "http://user:pass@pr.oxylabs.io:7777"
}

# Use with any LinkedIn scraping session
session = requests.Session()
session.proxies.update(proxies)

# For Playwright with Oxylabs
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
        proxy={
            "server": "http://pr.oxylabs.io:7777",
            "username": "your_user",
            "password": "your_pass"
        }
    )
    page = browser.new_page()
    page.goto("https://www.linkedin.com/in/satyanadella/")
```

---

### 25. `scrapy-plugins/scrapy-rotating-proxies` (Python)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/scrapy-plugins/scrapy-rotating-proxies |
| **Language** | Python |
| **Stars** | ~1,200 |
| **License** | MIT |
| **Ban Risk** | 🟡 MEDIUM (depends on proxy quality) |

**What it does:** Scrapy middleware that rotates proxies and retries failed requests. Tracks proxy health and bans dead proxies automatically. Use with residential proxy lists for LinkedIn scraping via Scrapy.

**Code example:**
```python
# settings.py
DOWNLOADER_MIDDLEWARES = {
    'scrapy_rotating_proxies.middlewares.RotatingProxyMiddleware': 610,
    'scrapy_rotating_proxies.middlewares.BanDetectionMiddleware': 620,
}

ROTATING_PROXY_LIST = [
    'http://user:pass@residential1:port',
    'http://user:pass@residential2:port',
]

ROTATING_PROXY_PAGE_RETRY_TIMES = 5
```

---

## Category 9: LinkedIn Cookie / Session Management Tools

### 26. `davefano/ext-linkedin-cookie-grabber` (Chrome Extension)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/davefano/ext-linkedin-cookie-grabber |
| **Language** | JavaScript (Chrome Extension) |
| **Ban Risk** | 🟢 LOW (extraction only, not automation) |

**What it does:** Chrome extension that extracts the `li_at` session cookie from LinkedIn for use in automation scripts. Simplifies the workflow of exporting session credentials.

**li_at cookie usage pattern:**
```python
# Method 1: Direct cookie injection (Playwright)
page.context.add_cookies([{
    "name": "li_at",
    "value": "AQEDAQUFBQUfEfEBAAABh...",  # Your li_at value
    "domain": ".linkedin.com",
    "path": "/",
    "secure": True,
    "httpOnly": True
}])
page.goto("https://www.linkedin.com/feed/")

# Method 2: Selenium cookie injection
driver.get("https://www.linkedin.com")
driver.add_cookie({
    "name": "li_at",
    "value": "AQEDAQUFBQUfEfEBAAABh...",
    "domain": ".linkedin.com"
})
driver.refresh()
```

**Important:** One `li_at` cookie = one active session. Multiple simultaneous uses of the same cookie will cause LinkedIn to invalidate it.

---

## Category 10: Open Source LinkedIn Bots on GitHub

### 27. `browser-use/browser-use` (Python — AI Browser Agent)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/browser-use/browser-use |
| **Language** | Python |
| **Stars** | 50,000+ |
| **Last Update** | Active (2026) |
| **License** | MIT |
| **Ban Risk** | 🟡 MEDIUM (AI-driven means less repetitive patterns) |

**What it does:** AI-powered browser agent that accepts natural language instructions and executes them via Playwright. Integrates with Claude, GPT-4, Gemini. Can be instructed to log in to LinkedIn, navigate, extract data, and send messages using natural language.

**Code example:**
```python
import asyncio
from browser_use import Agent
from langchain_anthropic import ChatAnthropic

async def linkedin_outreach():
    agent = Agent(
        task="""
        1. Go to LinkedIn and log in using the saved session
        2. Search for 'VP of Marketing at SaaS companies in New York'
        3. For each result (up to 5), extract: name, title, company, LinkedIn URL
        4. Return the data as JSON
        """,
        llm=ChatAnthropic(model="claude-sonnet-4-6"),  # claude-sonnet-4-6 (current as of 2026)
    )
    result = await agent.run()
    print(result)

asyncio.run(linkedin_outreach())
```

---

### 28. `joeygoesgrey/Linkedln-Automation-Framework` (Python — Selenium)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/joeygoesgrey/linkedln-bot |
| **Language** | Python |
| **Stars** | ~200 |
| **Last Update** | 2025 |
| **License** | MIT |
| **Ban Risk** | 🔴 HIGH |

**What it does:** LinkedIn automation using human-like Selenium automation for posting, scheduling content, tagging people, attaching media, and AI-powered engagement loops. Requires OpenAI/Gemini keys for content generation.

---

### 29. `VishwaGauravIn/linkedin-jobs-api` (Node.js — Public Job Data)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/VishwaGauravIn/linkedin-jobs-api |
| **npm** | `linkedin-jobs-api` |
| **Language** | JavaScript |
| **Stars** | 301 |
| **Last Update** | June 2022 |
| **License** | Apache 2.0 |
| **Ban Risk** | 🟢 LOW (public job data only) |

**What it does:** Node.js package for fetching LinkedIn job listings (public data only, no auth required). Fast, minimal, lightweight.

**Code example:**
```javascript
const linkedIn = require('linkedin-jobs-api');

const jobs = await linkedIn.query({
    keyword: 'data engineer',
    location: 'United States',
    dateSincePosted: 'past week',
    jobType: 'full time',
    remoteFilter: 'remote',
    salary: '100000',
    experienceLevel: 'mid-senior level',
    limit: '25'
});

console.log(jobs);
// Returns: [{ position, company, location, date, salary, jobUrl }]
```

---

### 30. `scrapin-io/linkedin-api` (Python/Commercial — Real-time Scraper API)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/scrapin-io/linkedin-api |
| **Website** | https://scrapin.io |
| **Language** | Python (SDK) + REST API |
| **Ban Risk** | 🟢 LOW (managed service) |

**What it does:** Commercial LinkedIn scraper API for real-time profile and company data extraction. No cookies required. Simple REST API or Python SDK. Can reach private profiles (with some data redacted).

**Code example:**
```python
import requests

# Get a LinkedIn profile
response = requests.get(
    'https://api.scrapin.io/enrichment/profile',
    params={
        'apikey': 'YOUR_SCRAPIN_API_KEY',
        'linkedInUrl': 'https://www.linkedin.com/in/satyanadella/'
    }
)

profile = response.json()
print(f"Name: {profile['person']['firstName']} {profile['person']['lastName']}")
print(f"Title: {profile['person']['headline']}")
print(f"Company: {profile['company']['name']}")
```

---

## Comparative Rankings

### By Safety / Ban Risk

| Rank | Tool | Risk | Reason |
|------|------|------|---------|
| 1 | Official LinkedIn APIs (tools 10, 11) | 🟢 None | Official, no ToS violation |
| 2 | PDL / LinkdAPI / Bright Data (12, 13, 14) | 🟢 None | Managed enrichment, no account needed |
| 3 | ScrapIn.io (30) | 🟢 None | Managed service |
| 4 | Camoufox (18) + Oxylabs proxy | 🟡 Low-Med | C++-level stealth + residential IPs |
| 5 | Patchright (17) + residential proxy | 🟡 Medium | Good stealth, Chromium-based |
| 6 | StaffSpy / linkedin_scraper (7, 5) | 🟡 Medium | Session-based, rate limits needed |
| 7 | Crawlee (16) + stealth plugins | 🟡 Medium | Framework handles rate limiting |
| 8 | undetected-chromedriver (20) | 🟡 Medium | Last updated 2023 |
| 9 | tomquirk/linkedin-api forks (1, 2) | 🔴 High | Uses real account, Voyager |
| 10 | eilonmore/linkedin-private-api (3) | 🔴 High | Unmaintained, uses real account |
| 11 | Bulk bots without stealth (28) | 🔴 Very High | Obvious automation patterns |

---

### By Maintenance / Freshness (April 2026)

| Status | Tools |
|--------|-------|
| **Actively maintained** | Crawlee, browser-use, patchright, camoufox, OpenOutreach, linkedin-mcp-server, LinkdAPI SDK, JobSpy, linkedin_scraper, PDL SDK |
| **Mostly maintained** | StaffSpy, py-linkedin-jobs-scraper, open-linkedin-api, puppeteer-extra-stealth |
| **Stale (2022–2023)** | eilonmore/linkedin-private-api, linkedin-jobs-api (node), undetected-chromedriver |
| **Dead/Shutdown** | Proxycurl/Nubela (shut down Jan 2026) |

---

### By Use Case

| Use Case | Recommended Tools |
|----------|------------------|
| **Enrich a list of LinkedIn URLs (B2B)** | PDL (#12), LinkdAPI (#13), Bright Data (#14), ScrapIn (#30) |
| **Programmatic messaging / outreach sequences** | Unipile API (#22), OpenOutreach (#21) |
| **Scrape employee lists from a company** | StaffSpy (#7), Crawlee + Camoufox (#16+18) |
| **Search profiles programmatically** | tomquirk forks (#1, #2) — high risk but comprehensive |
| **Job data aggregation** | JobSpy (#8), VishwaGauravIn/linkedin-jobs-api (#29) |
| **AI agent controlling LinkedIn** | browser-use (#27), linkedin-mcp-server (#23) |
| **Production-scale scraping infrastructure** | Crawlee (#16) + Camoufox (#18) + Oxylabs (#24) |
| **Official API integration (ads/posts)** | LinkedIn official SDKs (#10, #11) |

---

## Key 2026 Considerations

1. **Proxycurl is dead.** Shut down January 2026. Migrate to PDL, LinkdAPI, or Bright Data.

2. **tomquirk/linkedin-api went private.** Use `EseToni/open-linkedin-api` or `nsandman/linkedin-api` forks.

3. **Plain Playwright gets detected.** LinkedIn's bot detection now catches standard Playwright signatures. Use Patchright or Camoufox.

4. **li_at cookie approach is viable but fragile.** One session per cookie. LinkedIn may require 2FA re-verification after unusual activity.

5. **Rate limits that work:** Max 15-20 connection requests/day, 50 profile views/day, 100 messages/week. Randomize timing — never fire at regular intervals.

6. **Cloud IPs are flagged.** Always use residential proxies (Oxylabs, Bright Data) for any account-based automation. Datacenter IPs trigger immediate detection.

7. **Legal landscape:** US courts ruled scraping public LinkedIn data is legal (hiQ Labs ruling), but scraping behind login remains gray area. Official enrichment APIs (PDL, LinkdAPI) are legally cleaner.

---

## Sources

- [GitHub Topics: linkedin-api](https://github.com/topics/linkedin-api)
- [GitHub Topics: linkedin-automation](https://github.com/topics/linkedin-automation)
- [Awesome LinkedIn Scrapers](https://github.com/The-Web-Scraping-Playbook/awesome-linkedin-scrapers)
- [tomquirk/linkedin-api](https://github.com/tomquirk/linkedin-api)
- [eilonmore/linkedin-private-api](https://github.com/eilonmore/linkedin-private-api)
- [EseToni/open-linkedin-api](https://github.com/EseToni/open-linkedin-api)
- [joeyism/linkedin_scraper](https://github.com/joeyism/linkedin_scraper)
- [spinlud/py-linkedin-jobs-scraper](https://github.com/spinlud/py-linkedin-jobs-scraper)
- [cullenwatson/StaffSpy](https://github.com/cullenwatson/StaffSpy)
- [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy)
- [eracle/OpenOutreach](https://github.com/eracle/OpenOutreach)
- [stickerdaniel/linkedin-mcp-server](https://github.com/stickerdaniel/linkedin-mcp-server)
- [linkedin-developers/linkedin-api-python-client](https://github.com/linkedin-developers/linkedin-api-python-client)
- [linkedin-developers/linkedin-api-js-client](https://github.com/linkedin-developers/linkedin-api-js-client)
- [Kaliiiiiiiiii-Vinyzu/patchright-python](https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python)
- [daijro/camoufox](https://github.com/daijro/camoufox)
- [berstend/puppeteer-extra stealth plugin](https://github.com/berstend/puppeteer-extra/tree/master/packages/puppeteer-extra-plugin-stealth)
- [ultrafunkamsterdam/undetected-chromedriver](https://github.com/ultrafunkamsterdam/undetected-chromedriver)
- [apify/crawlee](https://github.com/apify/crawlee)
- [browser-use/browser-use](https://github.com/browser-use/browser-use)
- [VishwaGauravIn/linkedin-jobs-api](https://github.com/VishwaGauravIn/linkedin-jobs-api)
- [linkdAPI/linkdapi-SDK](https://github.com/linkdAPI/linkdapi-SDK)
- [peopledatalabs/peopledatalabs-python](https://github.com/peopledatalabs/peopledatalabs-python)
- [luminati-io/LinkedIn-Scraper](https://github.com/luminati-io/LinkedIn-Scraper)
- [unipile/unipile-node-sdk](https://github.com/unipile/unipile-node-sdk)
- [People Data Labs Docs](https://docs.peopledatalabs.com)
- [Proxycurl Alternatives 2026 — Bright Data Blog](https://brightdata.com/blog/web-data/proxycurl-alternatives)
- [Best LinkedIn API Alternatives 2026](https://www.outx.ai/blog/linkedin-api-alternatives-2026)
- [LinkedIn Automation Safety Guide 2026](https://getsales.io/blog/linkedin-automation-safety-guide-2026/)
