# Signal-Based Outreach: Libraries, SDKs & Code-Level Tools

**Company Context:** B2B marketing analytics — tactical/strategic marketing services and reports  
**Primary Market:** Russia | **Secondary Market:** Global  
**Report Date:** April 2026  
**Research Scope:** 30+ developer libraries, SDKs, and APIs for fully automated, signal-driven B2B outreach pipelines in TypeScript and Python

---

## Table of Contents

1. [Company Data APIs](#1-company-data-apis)
2. [Technographic APIs](#2-technographic-apis)
3. [Website Visitor Tracking APIs](#3-website-visitor-tracking-apis)
4. [News & Event Monitoring Libraries](#4-news--event-monitoring-libraries)
5. [Social Listening Libraries](#5-social-listening-libraries)
6. [Web Scraping for Signal Detection](#6-web-scraping-for-signal-detection)
7. [Data Enrichment APIs](#7-data-enrichment-apis)
8. [Job Board Scraping Libraries (Hiring Signals)](#8-job-board-scraping-libraries-hiring-signals)
9. [Webhook & Event Processing Libraries](#9-webhook--event-processing-libraries)
10. [NLP Libraries for Signal Extraction](#10-nlp-libraries-for-signal-extraction)
11. [Russian Business Registry APIs](#11-russian-business-registry-apis)
12. [Change Detection Libraries](#12-change-detection-libraries)
13. [Rankings: Data Quality × Freshness × API Reliability](#13-rankings-data-quality--freshness--api-reliability)
14. [Recommended Architecture for Marketing Analytics Company](#14-recommended-architecture)

---

## 1. Company Data APIs

### 1.1 Crunchbase API (Official)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://data.crunchbase.com/docs/using-the-api |
| **Language** | Language-agnostic REST; Python unofficial SDK |
| **GitHub** | https://github.com/FahadNoor/py_crunchbase (Python client) |
| **Stars** | ~100 (py_crunchbase) |
| **Last Update** | Active — v4 API current as of 2026 |
| **License** | Official API: commercial; py_crunchbase: MIT |
| **Pricing** | Fundamentals / Insights / Predictions tiers; free tier very limited |

**Key Features:**
- REST base URL: `https://api.crunchbase.com/v4/data/`
- Search API for organizations, people, funding rounds, acquisitions
- Funding round events (Series A/B/C, seed, IPO) — prime buying signals
- Autocomplete, Deleted Entities, and Entities APIs
- Data Dictionary with all field definitions

**Code Example (Python — py_crunchbase):**
```python
from py_crunchbase import PyCrunchbase

cb = PyCrunchbase(api_key="YOUR_KEY")

# Search for recently funded companies in Russia
results = cb.search_organizations(
    predicates=[
        {"field_id": "location_identifiers", "operator_id": "includes", "values": ["Russia"]},
        {"field_id": "last_funding_type", "operator_id": "includes", "values": ["series_a", "series_b"]},
    ],
    field_ids=["identifier", "short_description", "funding_total", "last_funding_at"],
)
for org in results:
    print(org.identifier.value, org.last_funding_at)
```

**Signal use cases:** New funding rounds → trigger outreach to CFO/CMO; acquisitions → trigger competitor displacement plays.

---

### 1.2 PitchBook API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://pitchbook.com/help/PitchBook-api |
| **Language** | Language-agnostic REST (JSON) |
| **GitHub** | No official SDK; community Postman collection available |
| **Stars** | N/A |
| **Last Update** | v2 actively maintained 2025–2026 |
| **License** | Commercial — enterprise subscription required |
| **Pricing** | Enterprise only; embedded in PitchBook subscription |

**Key Features:**
- Entities: deals, investors, funds, people, limited partners, service providers
- Real-time data access (Direct Access add-on)
- Ideal for CRM enrichment on enterprise targets
- Funding round details including investor names and valuations
- RESTful, JSON, system-agnostic

**Code Example (Python — raw REST):**
```python
import requests

headers = {"Authorization": f"Bearer {PITCHBOOK_TOKEN}"}
resp = requests.get(
    "https://api.pitchbook.com/v2/companies",
    headers=headers,
    params={"location": "Russia", "lastFundingType": "seriesA", "limit": 25},
)
companies = resp.json()["data"]
for c in companies:
    print(c["companyName"], c["lastFundingDate"], c["totalRaised"])
```

**Signal use cases:** Private-market funding events 4–6 weeks before they hit Crunchbase; investor network mapping.

---

### 1.3 SPARK-Interfax API (Python Client)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://spark-interfax.com/about/ |
| **Language** | Python |
| **GitHub** | https://github.com/finec-mgimo/interfax-client |
| **Stars** | ~20 |
| **Last Update** | 2023 (client); SPARK service updated daily |
| **License** | MIT (client); commercial (SPARK API) |
| **Pricing** | Commercial subscription; enterprise plans |

**Key Features:**
- 16 million+ Russian and CIS company records
- 60,000 new records added daily from Federal Tax Service (FNS)
- Company financials, ownership structure, court cases, tender history
- Risk scoring and counterparty reliability assessment

**Code Example:**
```python
from interfax_client import SparkClient

client = SparkClient(login="YOUR_LOGIN", password="YOUR_PASSWORD")

# Get company details by INN
company = client.get_company_by_inn("7707083893")
print(company["ShortName"], company["Status"], company["Revenue"])

# Search recently registered companies in a sector
new_cos = client.search_companies(
    region_code="77",  # Moscow
    activity_code="73.11",  # advertising agencies
    registration_date_from="2025-01-01",
)
```

**Signal use cases:** New company registrations in target sectors; companies with recent court judgments (distress buying signal); tender activity.

---

### 1.4 Kontur.Focus API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://focus.kontur.ru/site/api |
| **Language** | REST (JSON); no official SDK |
| **GitHub** | No official client; REST-only |
| **Stars** | N/A |
| **Last Update** | Active — updated 2024–2025 |
| **License** | Commercial |
| **Pricing** | Commercial subscription from Kontur/SKB |

**Key Features:**
- Counterparty verification across 20+ official sources
- Account-blocking risk assessment (Bank of Russia methodology per 115-FZ)
- Financial risk scoring models
- Automatic checks on entire client/supplier base
- Auto-check integration with 1C, Bitrix24, Pyrus
- Compliance module for AML/KYC workflows

**Code Example (Python — raw REST):**
```python
import requests

BASE = "https://focus-api.kontur.ru/api3"
KEY = "YOUR_API_KEY"

def get_company(inn: str) -> dict:
    resp = requests.get(
        f"{BASE}/req",
        params={"key": KEY, "inn": inn},
    )
    resp.raise_for_status()
    return resp.json()[0]

company = get_company("7707083893")
print(company.get("focus-short", {}).get("status"))
print(company.get("focus-short", {}).get("bankruptcyProbabilityClass"))
```

**Signal use cases:** Triggered risk re-check when supplier/client changes legal status; bankruptcy probability change → upsell opportunity for advisory services.

---

## 2. Technographic APIs

### 2.1 BuiltWith API (TypeScript/Node SDK)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://api.builtwith.com/ |
| **Language** | TypeScript (primary), also CLI |
| **GitHub** | https://github.com/zcaceres/builtwith-api |
| **Stars** | ~50 |
| **Last Update** | 2024–2025 (active) |
| **License** | MIT (SDK); commercial (API key) |
| **Pricing** | From $295/month; Basic, Standard, Premium tiers |

**Key Features:**
- 13 API methods including domain lookup, technology recommendations, IP-to-domain
- E-commerce site filtering by product category
- Tech stack history — detect when companies switch platforms
- Bulk domain lookup for list enrichment
- MCP server built-in — works with Claude Code agents

**Code Example (TypeScript):**
```typescript
import BuiltWith from "builtwith-api";

const bw = new BuiltWith({ apiKey: process.env.BUILTWITH_KEY! });

// Get technology stack for a domain
const result = await bw.lookup("target-company.ru");
const technologies = result.Results[0].Result.Paths.flatMap(p => p.Technologies);

// Detect if they use a competitor product
const usesCompetitor = technologies.some(t => t.Name === "Google Analytics 4");
if (usesCompetitor) {
  console.log("Target uses GA4 — pitch our analytics migration service");
}
```

**Signal use cases:** Prospect switches from GA4 to Mixpanel → reach out about analytics consulting; company adds Salesforce → enrich CRM with competitor data.

---

### 2.2 Wappalyzer (Open-Source + API)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://www.wappalyzer.com/api/ |
| **Language** | JavaScript/Node (core); Python wrappers available |
| **GitHub** | https://github.com/Lissy93/wapalyzer (community fork) |
| **Stars** | ~500 (community fork); original had 12k+ before deletion |
| **Last Update** | Community fork active 2024–2025 |
| **License** | MIT (open-source core) |
| **Pricing** | SaaS API: from $99/month; self-hostable for free |

**Key Features:**
- Detects 1,500+ technologies: CMS, frameworks, analytics, CRM, ERP, advertising
- Inspects HTTP headers, HTML, JavaScript variables, meta tags, cookies
- Self-hostable via Docker for unlimited lookups
- Python wrapper: `pip install python-Wappalyzer`
- Live API also available for SaaS usage

**Code Example (Python — python-Wappalyzer):**
```python
from Wappalyzer import Wappalyzer, WebPage

wappalyzer = Wappalyzer.latest()
webpage = WebPage.new_from_url("https://target-company.ru")
technologies = wappalyzer.analyze_with_categories(webpage)

# Find CRM signals
crm_tools = {k: v for k, v in technologies.items() if "CRM" in v}
print("CRM stack:", crm_tools)
```

**Signal use cases:** Detect outdated marketing stack → propose modernization; detect enterprise tools (Salesforce, HubSpot) → qualify as high-value prospect.

---

### 2.3 SimilarTech / Similarweb API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://developers.similarweb.com/ |
| **Language** | REST; Python wrapper available |
| **GitHub** | https://github.com/danwagnerco/similarweb |
| **Stars** | ~50 |
| **Last Update** | Active (Similarweb updates continuously) |
| **License** | Commercial |
| **Pricing** | Enterprise; Essentials plan from ~$333/month |

**Key Features:**
- Technology adoption tracking across 100M+ websites
- Competitor technology discovery
- Web traffic trends alongside tech stack data
- Tracks 2,800+ SDKs daily across millions of apps
- Batch API for large-scale extraction

**Code Example (Python):**
```python
import requests

API_KEY = "YOUR_KEY"

def get_site_technologies(domain: str) -> list:
    resp = requests.get(
        f"https://api.similarweb.com/v1/website/{domain}/technographics/technologies",
        params={"api_key": API_KEY},
    )
    return resp.json().get("technologies", [])

techs = get_site_technologies("competitor.ru")
for t in techs:
    print(t["name"], t["category"])
```

**Signal use cases:** Detect which ad platforms competitors use; identify prospects who recently added analytics tools.

---

## 3. Website Visitor Tracking APIs

### 3.1 Clearbit Reveal API (HubSpot)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://clearbit.com/docs |
| **Language** | Node.js (npm: `clearbit`), TypeScript-compatible |
| **GitHub** | https://github.com/clearbit/clearbit-node |
| **Stars** | ~500 |
| **Last Update** | Active (now part of HubSpot) |
| **License** | Commercial; npm package MIT |
| **Pricing** | HubSpot Marketing Hub required; standalone pricing varies |

**Key Features:**
- IP-to-company resolution: de-anonymizes website visitors
- 100+ firmographic and technographic attributes per company
- Real-time JavaScript tag (client-side) + server-side API
- Visitor Report for high-intent account identification
- Visitor roles and seniority data (buying group insights)
- Integration with Optimizely, Google Optimize for personalization

**Code Example (TypeScript):**
```typescript
import Clearbit from "clearbit";

const client = new Clearbit({ key: process.env.CLEARBIT_SECRET_KEY });

// Reveal company from IP address (server-side)
async function identifyVisitor(ipAddress: string) {
  const { company } = await client.Reveal.find({ ip: ipAddress });
  if (company) {
    console.log(`Visitor from: ${company.name} (${company.domain})`);
    console.log(`Industry: ${company.category.industry}`);
    console.log(`Employees: ${company.metrics.employees}`);
    // Trigger outreach if high-fit ICP
    if (company.metrics.employees > 200 && company.category.industry === "Marketing") {
      await triggerOutreach(company);
    }
  }
}
```

**Signal use cases:** Real-time ICP visitor alerts to Slack; personalize landing pages by company; score anonymous traffic for SDR prioritization.

---

### 3.2 Leadfeeder / Dealfront API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.leadfeeder.com/api/ |
| **Language** | REST (JSON); no official typed SDK |
| **GitHub** | N/A (REST only; Pipedream has prebuilt TypeScript actions) |
| **Stars** | N/A |
| **Last Update** | Active; IP-Enrich API added 2024 |
| **License** | Commercial |
| **Pricing** | From $99/month (Lite); Premium from $139/month |

**Key Features:**
- Identifies B2B companies visiting your website via IP reverse lookup
- Webhooks for real-time visitor push notifications
- IP-Enrich API v1: enrich any IP in your own pipeline
- JSON API 1.0 convention; Bearer token auth
- Webhook management API (create/delete/list webhooks via code)

**Code Example (TypeScript — webhook receiver):**
```typescript
import express from "express";

const app = express();
app.use(express.json());

app.post("/leadfeeder-webhook", async (req, res) => {
  const { data } = req.body;
  for (const visit of data) {
    const company = visit.attributes;
    console.log(`New visit: ${company.name} (${company.website})`);
    console.log(`Industry: ${company.industry}, Employees: ${company.employee_count}`);
    
    // Route to CRM if ICP match
    if (company.employee_count > 50) {
      await pushToCRM(company);
    }
  }
  res.sendStatus(200);
});
```

**Code Example (IP-Enrich API):**
```typescript
const resp = await fetch(
  `https://api.leadfeeder.com/connectors/ip_enrich?ip=8.8.8.8`,
  { headers: { Authorization: `Bearer ${LEADFEEDER_TOKEN}` } }
);
const data = await resp.json();
console.log(data.company_name, data.domain);
```

---

## 4. News & Event Monitoring Libraries

### 4.1 rss-parser (Node.js / TypeScript)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://www.npmjs.com/package/rss-parser |
| **Language** | TypeScript/JavaScript |
| **GitHub** | https://github.com/rbren/rss-parser |
| **Stars** | ~1,400 |
| **Last Update** | Active 2024–2025 |
| **License** | MIT |
| **Pricing** | Free |

**Key Features:**
- Parses RSS, Atom feeds; custom fields via TypeScript generics
- Works in Node.js and browser
- Handles malformed XML gracefully
- Stream-based parsing for large feeds
- Zero dependencies

**Code Example (TypeScript):**
```typescript
import Parser from "rss-parser";

interface FundingItem {
  title: string;
  link: string;
  pubDate: string;
  contentSnippet: string;
}

const parser = new Parser<{}, FundingItem>();

async function monitorFundingNews() {
  const keywords = ["привлекла инвестиции", "раунд финансирования", "series a", "funding round"];
  const feeds = [
    "https://techcrunch.com/feed/",
    "https://vc.ru/rss",
    "https://rb.ru/rss/",
  ];

  for (const url of feeds) {
    const feed = await parser.parseURL(url);
    for (const item of feed.items) {
      const text = (item.title + " " + item.contentSnippet).toLowerCase();
      if (keywords.some(kw => text.includes(kw))) {
        console.log("SIGNAL:", item.title, item.link);
        await triggerOutreach(item);
      }
    }
  }
}
```

---

### 4.2 Feedsmith (TypeScript — all-in-one)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://feedsmith.dev/ |
| **Language** | TypeScript (built from ground up) |
| **GitHub** | https://github.com/macieklamberski/feedsmith |
| **Stars** | ~400 (fast-growing, launched 2025) |
| **Last Update** | Active 2025 |
| **License** | MIT |
| **Pricing** | Free |

**Key Features:**
- Supports RSS 0.9x/1.0/2.0, Atom, RDF, JSON Feed, OPML
- Complete TypeScript types for every format and namespace
- Supports Podcast, Media, iTunes, Dublin Core namespaces
- 2,000+ tests, 99% code coverage
- Smart namespace normalization (e.g., `<dc:creator>` → `dc.creator`)

**Code Example (TypeScript):**
```typescript
import { parseFeed } from "feedsmith";

const xml = await fetch("https://vc.ru/rss").then(r => r.text());
const feed = parseFeed(xml);

for (const entry of feed.entries ?? []) {
  console.log(entry.title?.value, entry.published);
}
```

---

### 4.3 ts-newsapi (TypeScript NewsAPI client)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://newsapi.org/docs |
| **Language** | TypeScript |
| **GitHub** | https://github.com/isolomak/ts-newsapi |
| **Stars** | ~100 |
| **Last Update** | 2024 |
| **License** | MIT |
| **Pricing** | NewsAPI: Free (100 req/day dev), $449/month (business) |

**Key Features:**
- 100% TypeScript with full type coverage
- Access 80,000+ news sources worldwide
- Search by keyword, source, language, date range
- `/everything` endpoint for signal keyword monitoring
- Python counterpart: `newsapi-python` (~700 stars)

**Code Example (TypeScript):**
```typescript
import NewsAPI from "ts-newsapi";

const client = new NewsAPI(process.env.NEWS_API_KEY!);

// Monitor for company funding signals
const { articles } = await client.getEverything({
  q: '"series A" OR "raised funding" OR "привлекла раунд"',
  language: "ru",
  sortBy: "publishedAt",
  from: new Date(Date.now() - 86400000).toISOString(), // last 24h
});

for (const article of articles) {
  await processSignal({
    type: "funding_news",
    title: article.title,
    url: article.url,
    publishedAt: article.publishedAt,
    source: article.source.name,
  });
}
```

---

## 5. Social Listening Libraries

### 5.1 node-twitter-api-v2 (TypeScript / X API)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://github.com/PLhery/node-twitter-api-v2 |
| **Language** | TypeScript/Node.js |
| **GitHub** | https://github.com/plhery/node-twitter-api-v2 |
| **Stars** | ~3,500 |
| **Last Update** | Active 2025 |
| **License** | Apache-2.0 |
| **Pricing** | X API: Free (limited), Basic $100/month, Pro $5,000/month |

**Key Features:**
- Full X API v1.1 and v2 support with strong TypeScript typing
- Streaming API with auto-reconnect on errors
- Filtered stream: track keywords, hashtags, users in real time
- Search recent tweets (7 days) and full archive (Academic/Pro)
- Pagination helpers, media upload, DM support

**Code Example (TypeScript — Filtered Stream for B2B signals):**
```typescript
import { TwitterApi } from "twitter-api-v2";

const client = new TwitterApi({
  appKey: process.env.X_APP_KEY!,
  appSecret: process.env.X_APP_SECRET!,
  accessToken: process.env.X_ACCESS_TOKEN!,
  accessSecret: process.env.X_ACCESS_SECRET!,
});

// Set streaming rules for B2B signals
const rwClient = client.readWrite;
await rwClient.v2.updateStreamRules({
  add: [
    { value: '"marketing analytics" OR "маркетинговая аналитика" -is:retweet lang:ru', tag: "ru_marketing" },
    { value: '"looking for" "marketing agency" -is:retweet lang:en', tag: "en_agency_intent" },
  ],
});

// Connect to stream and process signals
const stream = await rwClient.v2.searchStream({
  "tweet.fields": ["author_id", "created_at", "entities"],
  "user.fields": ["name", "username", "description", "public_metrics"],
  expansions: ["author_id"],
});

stream.on("data", async (tweet) => {
  const author = tweet.includes?.users?.[0];
  console.log(`Signal: ${author?.name} (@${author?.username}): ${tweet.data.text}`);
  await scoreAndRoute(tweet);
});
```

---

### 5.2 PRAW (Python Reddit API Wrapper)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://praw.readthedocs.io/ |
| **Language** | Python |
| **GitHub** | https://github.com/praw-dev/praw |
| **Stars** | ~3,500 |
| **Last Update** | Active 2025 (Python 3.9+) |
| **License** | BSD-2-Clause |
| **Pricing** | Reddit API: Free tier 100 req/min; paid tiers for higher volume |

**Key Features:**
- Full Reddit API coverage: subreddits, posts, comments, users
- Streaming submission/comment feeds per subreddit
- Async variant: `asyncpraw` for high-throughput pipelines
- OAuth2 authentication
- Search across all Reddit posts

**Code Example (Python — monitoring for B2B intent):**
```python
import praw
import asyncio

reddit = praw.Reddit(
    client_id="YOUR_CLIENT_ID",
    client_secret="YOUR_SECRET",
    user_agent="signal-monitor/1.0",
)

SIGNAL_KEYWORDS = [
    "looking for marketing agency", "recommend analytics tool",
    "best b2b marketing", "our CMO wants",
]

def monitor_subreddits():
    subreddits = reddit.subreddit("marketing+analytics+b2b+startups")
    for submission in subreddits.stream.submissions(skip_existing=True):
        text = (submission.title + " " + (submission.selftext or "")).lower()
        for kw in SIGNAL_KEYWORDS:
            if kw in text:
                print(f"INTENT SIGNAL: r/{submission.subreddit} — {submission.title}")
                print(f"URL: {submission.url}")
                route_to_crm(submission)
                break

monitor_subreddits()
```

---

### 5.3 Obsei (Python — multi-channel social listening)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://github.com/obsei/obsei |
| **Language** | Python |
| **GitHub** | https://github.com/obsei/obsei |
| **Stars** | ~1,100 |
| **Last Update** | 2023–2024 (mostly stable) |
| **License** | Apache-2.0 |
| **Pricing** | Free and open-source |

**Key Features:**
- Unified pipeline: Observe → Analyze → Inform
- Sources: Twitter, Reddit, YouTube, App Store, Google Play, Amazon, news, websites
- Analyzers: sentiment (VADER + transformer), NLI-based classification, PII detection, translation
- Sinks: Slack, Jira, email, CSV, Elasticsearch, custom HTTP
- Low-code configuration via YAML

**Code Example (Python):**
```python
from obsei.source.twitter_source import TwitterSource, TwitterSourceConfig
from obsei.analyzer.classification_analyzer import ClassificationAnalyzerConfig, ZeroShotClassificationAnalyzer
from obsei.sink.slack_sink import SlackSink, SlackSinkConfig

# Source: monitor Twitter for brand mentions
source_config = TwitterSourceConfig(
    keywords=["маркетинговая аналитика", "B2B маркетинг", "marketing analytics"],
    lookup_period="1h",
    tweet_fields=["author_id", "created_at"],
)
source = TwitterSource()

# Analyzer: classify as buying intent vs. chatter
analyzer_config = ClassificationAnalyzerConfig(
    labels=["buying intent", "complaint", "general discussion", "news"],
)
analyzer = ZeroShotClassificationAnalyzer(
    model_name_or_path="facebook/bart-large-mnli",
)

# Sink: send high-intent signals to Slack
sink_config = SlackSinkConfig(slack_token="xoxb-...", channel_id="C0SIGNALS")
sink = SlackSink()

# Run pipeline
texts = source.lookup(source_config)
analyzed = analyzer.analyze_input(texts, analyzer_config)
sink.send_data(analyzed, sink_config)
```

---

## 6. Web Scraping for Signal Detection

### 6.1 Crawlee (TypeScript — Apify)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://crawlee.dev/js |
| **Language** | TypeScript/JavaScript (also Python port) |
| **GitHub** | https://github.com/apify/crawlee |
| **Stars** | ~16,000 |
| **Last Update** | Active 2025–2026 |
| **License** | Apache-2.0 |
| **Pricing** | Free (self-hosted); Apify cloud from $49/month |

**Key Features:**
- Supports Puppeteer, Playwright, Cheerio, JSDOM, raw HTTP
- Auto proxy rotation, session management, anti-bot fingerprinting
- Request queue, key-value store, dataset output
- TypeScript-first with full type safety
- Headful and headless modes

**Code Example (TypeScript — scrape job postings for hiring signals):**
```typescript
import { PlaywrightCrawler, Dataset } from "crawlee";

const crawler = new PlaywrightCrawler({
  async requestHandler({ page, request, enqueueLinks }) {
    const jobs = await page.$$eval(".job-listing", els =>
      els.map(el => ({
        title: el.querySelector(".job-title")?.textContent?.trim(),
        company: el.querySelector(".company-name")?.textContent?.trim(),
        location: el.querySelector(".location")?.textContent?.trim(),
        postedAt: el.querySelector(".date")?.getAttribute("datetime"),
      }))
    );

    // Filter for CMO/VP Marketing hires → expansion signal
    const signals = jobs.filter(j =>
      j.title?.match(/\b(CMO|VP Marketing|Head of Marketing|Chief Marketing)\b/i)
    );

    await Dataset.pushData(signals);
  },
  maxRequestsPerCrawl: 500,
});

await crawler.run(["https://hh.ru/search/vacancy?text=CMO&area=1"]);
const { items } = await Dataset.getData();
console.log(`Found ${items.length} hiring signals`);
```

---

### 6.2 Scrapy (Python)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.scrapy.org/ |
| **Language** | Python (3.10+) |
| **GitHub** | https://github.com/scrapy/scrapy |
| **Stars** | ~53,000 |
| **Last Update** | Active 2025 |
| **License** | BSD-3-Clause |
| **Pricing** | Free |

**Key Features:**
- Production-grade spider framework with middleware pipeline
- XPath and CSS selectors; automatic request deduplication
- Item pipelines for signal processing and storage
- Scrapy-playwright integration for JS-heavy sites
- Distributed crawling via Scrapyd or Zyte
- Built-in HTTP caching, rate limiting, proxy rotation

**Code Example (Python — news scraper for funding signals):**
```python
import scrapy

class FundingNewsSpider(scrapy.Spider):
    name = "funding_signals"
    start_urls = ["https://vc.ru/funding", "https://rb.ru/tag/investicii/"]

    def parse(self, response):
        for article in response.css("article.content-feed__item"):
            title = article.css("h2.content-feed__item-title::text").get("")
            url = article.css("a.content-feed__item-link::attr(href)").get()
            date = article.css("time::attr(datetime)").get()

            if any(kw in title.lower() for kw in ["раунд", "инвестиции", "финансирование"]):
                yield {
                    "type": "funding_signal",
                    "title": title,
                    "url": response.urljoin(url),
                    "date": date,
                }
        # Follow pagination
        next_page = response.css("a.pagination__next::attr(href)").get()
        if next_page:
            yield response.follow(next_page, self.parse)
```

---

### 6.3 Playwright (TypeScript / Microsoft)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://playwright.dev/ |
| **Language** | TypeScript, Python, Java, .NET |
| **GitHub** | https://github.com/microsoft/playwright |
| **Stars** | ~70,000+ |
| **Last Update** | Active 2025–2026 |
| **License** | Apache-2.0 |
| **Pricing** | Free |

**Key Features:**
- Cross-browser: Chromium, Firefox, WebKit with single API
- Auto-waiting: no need for explicit sleeps
- Network interception, request/response mocking
- 20M+ npm downloads; backed by Microsoft
- Stealth via `playwright-extra` + stealth plugin

**Code Example (TypeScript — monitor competitor pricing pages):**
```typescript
import { chromium } from "playwright";

async function checkCompetitorPricing(url: string) {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  
  await page.goto(url, { waitUntil: "networkidle" });
  
  const pricing = await page.evaluate(() => {
    const tiers = document.querySelectorAll(".pricing-card");
    return Array.from(tiers).map(card => ({
      name: card.querySelector("h3")?.textContent?.trim(),
      price: card.querySelector(".price")?.textContent?.trim(),
      features: Array.from(card.querySelectorAll("li")).map(li => li.textContent?.trim()),
    }));
  });

  await browser.close();
  return pricing;
}
```

---

### 6.4 Firecrawl (TypeScript/Python — AI-native scraping)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.firecrawl.dev/ |
| **Language** | TypeScript, Python, Go, Rust |
| **GitHub** | https://github.com/firecrawl/firecrawl |
| **Stars** | ~100,000 |
| **Last Update** | Active 2025–2026 |
| **License** | AGPL-3.0 (core); MIT (SDKs) |
| **Pricing** | Free tier (500 credits); Hobby $16/month; Pro $83/month |

**Key Features:**
- Converts any webpage to clean Markdown for LLM processing
- Structured data extraction via AI (JSON schema output)
- Full site crawl with URL mapping
- Web search integration
- Self-hostable (AGPL) or SaaS

**Code Example (TypeScript — extract structured company data):**
```typescript
import FirecrawlApp from "@mendable/firecrawl-js";
import { z } from "zod";

const app = new FirecrawlApp({ apiKey: process.env.FIRECRAWL_KEY });

const CompanySchema = z.object({
  name: z.string(),
  founded: z.number().optional(),
  employees: z.string().optional(),
  technologies: z.array(z.string()).optional(),
  recentNews: z.array(z.string()).optional(),
});

const result = await app.scrapeUrl("https://target-company.ru/about", {
  formats: ["extract"],
  extract: { schema: CompanySchema },
});

console.log(result.extract); // Structured company profile
```

---

## 7. Data Enrichment APIs

### 7.1 People Data Labs API (JS/TypeScript + Python)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.peopledatalabs.com/ |
| **Language** | TypeScript/JS, Python (official SDKs) |
| **GitHub (JS)** | https://github.com/peopledatalabs/peopledatalabs-js |
| **GitHub (Py)** | https://github.com/peopledatalabs/peopledatalabs-python |
| **Stars** | ~150 (JS), ~200 (Python) |
| **Last Update** | Active 2025 |
| **License** | MIT (SDKs); commercial (API) |
| **Pricing** | From $98/month; pay-per-record options |

**Key Features:**
- Person enrichment: email → full professional profile
- Company enrichment: domain → firmographics + tech stack
- Bulk enrichment (up to 100 records/call)
- SQL and Elasticsearch-based search
- 3B+ person records, 100M+ company records
- Job change tracking

**Code Example (TypeScript):**
```typescript
import PDLJS from "peopledatalabs";

const pdl = new PDLJS({ apiKey: process.env.PDL_API_KEY! });

// Enrich a company by domain
const company = await pdl.company.enrichment({
  website: "target-company.ru",
  fields: ["name", "industry", "size", "founded", "linkedin_url", "technologies"],
  pretty: true,
});

console.log(company.name, company.industry, company.size);

// Find decision-makers at target company
const people = await pdl.person.search.sql({
  searchQuery: `
    SELECT * FROM person
    WHERE job_company_website = 'target-company.ru'
    AND job_title_role IN ('marketing', 'cmo', 'vp')
    LIMIT 10
  `,
  size: 10,
});

for (const person of people.data) {
  console.log(person.full_name, person.job_title, person.work_email);
}
```

---

### 7.2 Clearbit Enrichment API

(Part of the Clearbit suite — covered under Section 3.1. Enrichment API separate from Reveal.)

**Additional enrichment features:**
- Person enrichment: email → LinkedIn, title, seniority, social profiles
- Company enrichment: domain → 100+ attributes
- Prospector API: generate lead lists by ICP filters
- Combined enrichment (person + company in one call)

```typescript
const { person, company } = await client.Enrichment.find({
  email: "cmo@target.ru",
  given_name: "Иван",
  family_name: "Петров",
});
```

---

### 7.3 Apollo.io API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.apollo.io/ |
| **Language** | REST; language-agnostic |
| **GitHub** | https://github.com/apolloio |
| **Stars** | N/A (no official SDK) |
| **Last Update** | Active 2025–2026 |
| **License** | Commercial |
| **Pricing** | Free (50 credits/month); Basic $49/month; Professional $79/month |

**Key Features:**
- 275M+ people, 73M+ companies
- Person + company enrichment (single and bulk)
- Waterfall email and phone enrichment
- Intent data integration
- Sequence triggering via API
- Funding data, job changes, technology data

**Code Example (TypeScript):**
```typescript
const resp = await fetch("https://api.apollo.io/api/v1/organizations/enrich", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-Api-Key": process.env.APOLLO_KEY!,
  },
  body: JSON.stringify({ domain: "target-company.ru" }),
});

const { organization } = await resp.json();
console.log(organization.name, organization.industry, organization.annual_revenue);

// Also: trigger a sequence
await fetch("https://api.apollo.io/api/v1/emailer_campaigns/add_contact_ids", {
  method: "POST",
  headers: { "X-Api-Key": process.env.APOLLO_KEY! },
  body: JSON.stringify({ contact_ids: [contactId], emailer_campaign_id: sequenceId }),
});
```

---

### 7.4 Lusha API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.lusha.com/ |
| **Language** | REST (JSON); no official typed SDK |
| **GitHub** | N/A |
| **Stars** | N/A |
| **Last Update** | Active 2025 |
| **License** | Commercial |
| **Pricing** | Pro $29/month; Premium $51/month; Scale (custom) |

**Key Features:**
- Person enrichment: name + company → direct phone + email
- Company enrichment: domain → full firmographic profile
- Intent signals data (Lusha Signals)
- Bulk enrichment for CRM
- Lookalike prospecting
- GDPR-compliant European data coverage

**Code Example (Python):**
```python
import requests

BASE = "https://api.lusha.com/v2"
HEADERS = {"api_key": "YOUR_LUSHA_KEY"}

def enrich_person(first_name: str, last_name: str, company_domain: str) -> dict:
    resp = requests.get(
        f"{BASE}/person",
        headers=HEADERS,
        params={
            "firstName": first_name,
            "lastName": last_name,
            "company": company_domain,
        },
    )
    return resp.json()

result = enrich_person("Иван", "Петров", "target-company.ru")
print(result.get("email"), result.get("phone_numbers"))
```

---

### 7.5 Hunter.io API

| Attribute | Detail |
|---|---|
| **Docs URL** | https://hunter.io/api |
| **Language** | JS/Node (npm: `node-emailhunter`); Python wrappers |
| **GitHub** | https://github.com/b4dnewz/node-emailhunter |
| **Stars** | ~200 |
| **Last Update** | 2023–2024 |
| **License** | MIT (SDK); commercial (API) |
| **Pricing** | Free (25 searches/month); Starter $49/month; Growth $99/month |

**Key Features:**
- Domain search: all emails at a company
- Email finder: name + domain → email
- Email verification
- Combined enrichment: email → person + company profile
- LinkedIn handle enrichment

**Code Example (TypeScript):**
```typescript
import EmailHunter from "node-emailhunter";

const hunter = new EmailHunter(process.env.HUNTER_KEY!);

// Find CMO email at target company
const result = await hunter.emailFinder({
  domain: "target-company.ru",
  first_name: "Дмитрий",
  last_name: "Иванов",
});

console.log(result.data.email, result.data.score); // score = deliverability 0–100

// Verify existing email
const verification = await hunter.emailVerifier({ email: "cmo@target-company.ru" });
console.log(verification.data.status); // "valid" | "invalid" | "risky"
```

---

## 8. Job Board Scraping Libraries (Hiring Signals)

### 8.1 JobSpy / python-jobspy

| Attribute | Detail |
|---|---|
| **Docs URL** | https://pypi.org/project/python-jobspy/ |
| **Language** | Python |
| **GitHub** | https://github.com/speedyapply/JobSpy |
| **Stars** | ~15,000 |
| **Last Update** | Active 2025 (v1.1.82+) |
| **License** | MIT |
| **Pricing** | Free |

**Key Features:**
- Scrapes LinkedIn, Indeed, Glassdoor, Google Jobs, ZipRecruiter, Bayt, Naukri simultaneously
- Returns: company, title, location, salary, description, posted date
- Concurrent scraping with rate-limit handling
- REST API wrapper available (Dockerized)
- MCP server available for agent integration

**Code Example (Python — detect CMO hires as buying signal):**
```python
from jobspy import scrape_jobs
import pandas as pd

# Scrape for senior marketing leadership hires
jobs = scrape_jobs(
    site_name=["linkedin", "indeed", "glassdoor"],
    search_term="CMO OR 'VP Marketing' OR 'Head of Marketing'",
    location="Russia",
    results_wanted=200,
    hours_old=48,  # only last 48h
    country_indeed="russia",
)

# Filter for companies with no current marketing leadership → immediate outreach signal
df = pd.DataFrame(jobs)
expansion_signals = df[
    df["title"].str.contains(r"\b(CMO|VP Marketing|Chief Marketing|Head of Marketing)\b", 
                              case=False, na=False)
]

print(f"Found {len(expansion_signals)} hiring signals:")
for _, row in expansion_signals.iterrows():
    print(f"  {row['company']} is hiring {row['title']} in {row['location']}")
    # → trigger outreach to existing contacts at this company
```

---

### 8.2 job-board-scraper (Python — Greenhouse/Lever/Ashby)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://github.com/adgramigna/job-board-scraper |
| **Language** | Python |
| **GitHub** | https://github.com/adgramigna/job-board-scraper |
| **Stars** | ~200 |
| **Last Update** | 2024 |
| **License** | MIT |
| **Pricing** | Free |

**Key Features:**
- Scrapes Greenhouse, Lever, Ashby, Rippling ATS job boards
- No login required (public job pages)
- Extracts: job title, department, location, posted date
- CSV/JSON output

**Code Example (Python):**
```python
from job_board_scraper import GreenhouseScraper

scraper = GreenhouseScraper()

# Monitor a list of target companies for key hires
target_companies = ["company-a", "company-b", "company-c"]

for company_slug in target_companies:
    jobs = scraper.scrape(company_slug)
    marketing_jobs = [j for j in jobs if "marketing" in j["department"].lower()]
    if marketing_jobs:
        print(f"{company_slug}: hiring {len(marketing_jobs)} marketing roles")
        trigger_account_signal(company_slug, marketing_jobs)
```

---

## 9. Webhook & Event Processing Libraries

### 9.1 Inngest (TypeScript — Event-Driven Workflows)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://www.inngest.com/docs |
| **Language** | TypeScript, Python, Go, Kotlin |
| **GitHub** | https://github.com/inngest/inngest-js |
| **Stars** | ~3,500 |
| **Last Update** | Active 2025–2026 |
| **License** | Server-Side Public License (SSPL) |
| **Pricing** | Free (200k steps/month); Basic $20/month; Pro $50/month |

**Key Features:**
- Durable step functions: auto-retry, sleep/wait, branching
- Event-driven: any webhook or API event can trigger workflows
- Built-in Dev Server with visual step debugger
- Zero infrastructure: works on serverless (Vercel, Netlify, Cloudflare)
- AI workflow support (LLM calls as durable steps)
- 2025: Checkpointing for near-zero inter-step latency

**Code Example (TypeScript — signal-triggered enrichment pipeline):**
```typescript
import { Inngest } from "inngest";

const inngest = new Inngest({ id: "signal-processor" });

export const processFundingSignal = inngest.createFunction(
  { id: "process-funding-signal", retries: 3 },
  { event: "signal/funding.detected" },
  async ({ event, step }) => {
    const { company_name, domain, funding_amount } = event.data;

    // Step 1: Enrich company data
    const enriched = await step.run("enrich-company", async () => {
      const pdl = new PDLJS({ apiKey: process.env.PDL_KEY });
      return pdl.company.enrichment({ website: domain });
    });

    // Step 2: Find decision makers
    const contacts = await step.run("find-contacts", async () => {
      return findDecisionMakers(domain, ["CMO", "VP Marketing", "Marketing Director"]);
    });

    // Step 3: Wait 24h before outreach (let signal mature)
    await step.sleep("wait-before-outreach", "24h");

    // Step 4: Trigger personalized sequence
    await step.run("trigger-sequence", async () => {
      for (const contact of contacts) {
        await triggerEmailSequence(contact, {
          template: "funding_congratulations",
          variables: { company: company_name, amount: funding_amount },
        });
      }
    });
  }
);
```

---

### 9.2 Hookdeck (Webhook Infrastructure)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://hookdeck.com/docs |
| **Language** | TypeScript, Python, Go SDKs |
| **GitHub** | https://github.com/hookdeck/outpost |
| **Stars** | ~800 (Outpost) |
| **Last Update** | Active 2025 |
| **License** | MIT (Outpost); commercial (SaaS) |
| **Pricing** | Free (10k events/month); Developer $25/month; Production $100/month |

**Key Features:**
- Reliable webhook ingestion with automatic retries
- Rate limiting, request buffering, fan-out delivery
- Request transformation (JS-based)
- Event filtering and routing
- Full audit log with replay
- MCP server for agent integration

**Code Example (TypeScript — receive Clearbit webhook):**
```typescript
import { Hookdeck } from "@hookdeck/sdk";

const hookdeck = new Hookdeck({ token: process.env.HOOKDECK_TOKEN });

// Create a connection for Clearbit Reveal webhooks
await hookdeck.connections.create({
  name: "clearbit-reveal",
  source: { name: "clearbit" },
  destination: {
    name: "signal-processor",
    url: "https://your-app.com/signals/visitor",
    cli_path: "/signals/visitor", // for local dev
  },
  rules: [
    // Filter: only forward high-fit visitors
    {
      type: "filter",
      body: { $and: [{ "company.employees": { $gt: 50 } }] },
    },
  ],
});
```

---

### 9.3 Temporal TypeScript SDK

| Attribute | Detail |
|---|---|
| **Docs URL** | https://docs.temporal.io/develop/typescript |
| **Language** | TypeScript (also Python, Go, Java, .NET) |
| **GitHub** | https://github.com/temporalio/sdk-typescript |
| **Stars** | ~1,500 |
| **Last Update** | Active 2025–2026 (Node 20/22/24 supported) |
| **License** | MIT |
| **Pricing** | Self-hosted: free; Temporal Cloud: usage-based |

**Key Features:**
- Durable execution: workflows survive crashes and reboots
- Signals and queries for real-time workflow interaction
- Long-running workflows (days/weeks) for drip sequences
- Saga pattern for distributed transactions
- Temporal Nexus: cross-service workflow composition (GA 2025)

**Code Example (TypeScript — durable outreach sequence):**
```typescript
import { proxyActivities, sleep, defineSignal, setHandler } from "@temporalapp/sdk";

const { sendEmail, checkReply, enrichContact } = proxyActivities<typeof activities>({
  startToCloseTimeout: "30s",
});

export const stopSignal = defineSignal<[{ reason: string }]>("stop");

export async function outreachSequenceWorkflow(contact: Contact) {
  let stopped = false;
  setHandler(stopSignal, ({ reason }) => {
    stopped = true;
    console.log(`Stopping outreach for ${contact.email}: ${reason}`);
  });

  const enriched = await enrichContact(contact.email);
  
  // Email 1: Congratulations on funding
  if (!stopped) {
    await sendEmail({ to: contact.email, template: "funding_intro", data: enriched });
    await sleep("3d"); // wait 3 days
  }

  // Email 2: Value proposition
  if (!stopped && !(await checkReply(contact.email))) {
    await sendEmail({ to: contact.email, template: "value_prop", data: enriched });
    await sleep("5d");
  }

  // Email 3: Case study
  if (!stopped && !(await checkReply(contact.email))) {
    await sendEmail({ to: contact.email, template: "case_study", data: enriched });
  }
}
```

---

## 10. NLP Libraries for Signal Extraction

### 10.1 spaCy (Python — Industrial NLP)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://spacy.io/ |
| **Language** | Python |
| **GitHub** | https://github.com/explosion/spaCy |
| **Stars** | ~32,000 |
| **Last Update** | Active 2025 (v3.8+) |
| **License** | MIT |
| **Pricing** | Free; Prodigy annotation tool ($390 one-time) |

**Key Features:**
- Industrial-strength NER, POS tagging, dependency parsing
- Russian model: `ru_core_news_md` (download separately)
- Transformer integration via `spacy-transformers`
- Custom text categorizer for intent classification
- `spacy-llm` for LLM-powered NLP pipelines
- Fast, production-ready

**Code Example (Python — extract company names and funding signals from news):**
```python
import spacy
from spacy.matcher import PhraseMatcher

nlp = spacy.load("ru_core_news_md")

# Phrases indicating funding events
FUNDING_PHRASES = [
    "привлекла инвестиции", "раунд финансирования", 
    "получила финансирование", "закрыла раунд",
    "инвестировали в", "вложили в",
]

matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(p) for p in FUNDING_PHRASES]
matcher.add("FUNDING_SIGNAL", patterns)

def extract_signals(text: str) -> list[dict]:
    doc = nlp(text)
    matches = matcher(doc)
    signals = []
    
    for match_id, start, end in matches:
        span = doc[start:end]
        # Extract nearby ORG entities as the funded company
        context = doc[max(0, start-10):min(len(doc), end+10)]
        orgs = [ent.text for ent in context.ents if ent.label_ == "ORG"]
        signals.append({
            "signal_phrase": span.text,
            "companies": orgs,
            "context": context.text,
        })
    
    return signals

article = "Компания Яндекс привлекла инвестиции в размере 500 млн рублей..."
print(extract_signals(article))
```

---

### 10.2 Hugging Face Transformers (Python)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://huggingface.co/docs/transformers |
| **Language** | Python (also JS/TypeScript via `@xenova/transformers`) |
| **GitHub** | https://github.com/huggingface/transformers |
| **Stars** | ~150,000 |
| **Last Update** | Active 2025–2026 |
| **License** | Apache-2.0 |
| **Pricing** | Free (library); Inference API paid tiers |

**Key Features:**
- 1M+ pretrained models on HF Hub
- Zero-shot classification for intent without labeled data
- Multi-language support (including Russian with mBERT, XLM-R)
- Pipeline abstraction for quick integration
- Fine-tuning support on proprietary signal data

**Code Example (Python — zero-shot intent classification):**
```python
from transformers import pipeline

classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli",  # or "joeddav/xlm-roberta-large-xnli" for multilingual
)

# Classify news headlines as buying signals
candidate_labels = [
    "company looking for marketing services",
    "company raised funding",
    "company hiring marketing team",
    "irrelevant news",
]

texts = [
    "Стартап из Москвы привлёк $3M для развития маркетинга",
    "Технологическая компания ищет подрядчика по digital-маркетингу",
    "Обновление продукта в следующем квартале",
]

for text in texts:
    result = classifier(text, candidate_labels=candidate_labels, multi_label=False)
    top_label = result["labels"][0]
    score = result["scores"][0]
    
    if top_label != "irrelevant news" and score > 0.7:
        print(f"SIGNAL ({score:.0%}): {top_label}")
        print(f"Text: {text}\n")
```

---

## 11. Russian Business Registry APIs

### 11.1 SPARK-Interfax Python Client

(Covered in Section 1.3 — primary Russian company data API for B2B signal detection.)

---

### 11.2 Kontur.Focus API

(Covered in Section 1.4 — counterparty verification and risk signals for Russian market.)

---

### 11.3 EGRUL Open Data (alephcommons/ru-egrul)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://github.com/alephcommons/ru-egrul |
| **Language** | Python |
| **GitHub** | https://github.com/alephcommons/ru-egrul |
| **Stars** | ~200 |
| **Last Update** | 2024 |
| **License** | MIT |
| **Pricing** | Free (uses public FNS data dumps) |

**Key Features:**
- Parses official EGRUL/EGRIP XML dumps from Federal Tax Service
- Two parsing methods: full XML parse + fast indexed lookup
- Company name, INN, OGRN, legal address, director, registration date
- Used by OpenSanctions for Russia sanctions screening
- Bulk processing of entire registry (10M+ entities)

**Code Example (Python):**
```python
from ru_egrul import EgrulParser

parser = EgrulParser("path/to/egrul_dump/")

# Find all companies registered in 2025 in a target sector
new_companies = parser.search(
    okved_code="73.11",  # advertising agencies
    registration_year=2025,
    region="77",  # Moscow
)

for company in new_companies:
    print(company["name"], company["inn"], company["registered_at"])
    # New registrations in target sector → warm outreach opportunity
```

---

### 11.4 RusProfile Community Wrappers

| Attribute | Detail |
|---|---|
| **Docs URL** | https://rusprofile.ru |
| **Language** | Python, gRPC |
| **GitHub** | https://github.com/DmitriiKumancev/rusprofile-wrapper |
| **Stars** | ~30 |
| **Last Update** | 2023–2024 |
| **License** | MIT |
| **Pricing** | Free (scraping); RusProfile has no official API |

**Key Features:**
- Scrapes company data: INN, OGRN, director, founders, financials
- gRPC interface with HTTP-to-gRPC gateway
- Gets data unavailable in EGRUL: revenue, profitability ratings
- Extracts court cases, licenses, procurement contracts

**Code Example (Python):**
```python
from rusprofile_wrapper import RusprofileClient

client = RusprofileClient()

company = client.get_by_inn("7707083893")
print(company.name, company.revenue_last_year, company.profit_margin)

# Recent revenue growth → upsell signal
if company.revenue_growth_pct > 30:
    print(f"HIGH GROWTH SIGNAL: {company.name} grew {company.revenue_growth_pct}% YoY")
```

---

### 11.5 API Russia (EGRUL/FNS aggregator)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://api-russia.org/ |
| **Language** | REST; language-agnostic |
| **GitHub** | N/A |
| **Stars** | N/A |
| **Last Update** | Active |
| **License** | Commercial |
| **Pricing** | Subscription-based |

**Key Features:**
- Aggregates FNS, FTS, Rosstat, court data
- INN/OGRN lookup with real-time data
- Mass enrichment via API
- Useful alternative when SPARK-Interfax is too expensive

---

## 12. Change Detection Libraries

### 12.1 changedetection.io (Python)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://changedetection.io/ |
| **Language** | Python |
| **GitHub** | https://github.com/dgtlmoon/changedetection.io |
| **Stars** | ~22,000 |
| **Last Update** | Active 2025 |
| **License** | Apache-2.0 |
| **Pricing** | Free (self-hosted); SaaS from $8.99/month |

**Key Features:**
- Monitor any web page for content changes
- Browser automation steps (login, click, fill forms) before check
- JSONPath / jq filters for API response monitoring
- Notification integrations: Slack, email, Telegram, custom webhooks (via Apprise)
- Restock and price change detection
- XPath/CSS/JSON diff
- REST API for programmatic monitoring setup

**Code Example (Python — monitor competitor pricing page):**
```python
import requests

BASE_URL = "http://localhost:5000"  # self-hosted instance
API_KEY = "YOUR_CD_API_KEY"

# Add a watch for competitor pricing changes
watch = requests.post(
    f"{BASE_URL}/api/v1/watch",
    headers={"x-api-key": API_KEY},
    json={
        "url": "https://competitor.ru/pricing",
        "tag": "competitor_pricing",
        "notification_urls": ["slack://your-webhook"],
        "filters": {
            "css_filter": ".pricing-table",
        },
    },
)

print(f"Watch created: {watch.json()['uuid']}")

# List all watches and their change status
watches = requests.get(f"{BASE_URL}/api/v1/watch", headers={"x-api-key": API_KEY})
for uuid, data in watches.json().items():
    if data.get("last_changed"):
        print(f"CHANGE DETECTED: {data['url']} changed at {data['last_changed']}")
```

**Signal use cases:** Competitor removes a plan tier → pricing repositioning signal; prospect adds "We're hiring" banner → growth signal; job page changes → track team expansion.

---

### 12.2 Scrapling (Python — adaptive scraping)

| Attribute | Detail |
|---|---|
| **Docs URL** | https://github.com/D4Vinci/Scrapling |
| **Language** | Python |
| **GitHub** | https://github.com/D4Vinci/Scrapling |
| **Stars** | ~6,000 |
| **Last Update** | Active 2025 |
| **License** | BSD-3-Clause |
| **Pricing** | Free |

**Key Features:**
- Adaptive selectors that survive page layout changes
- Handles both static and JS-rendered pages
- Anti-detection built-in
- Faster than Scrapy for single-request extractions

---

## 13. Rankings: Data Quality × Freshness × API Reliability

### Tier 1 — Production-grade, High Signal Value

| Rank | Library/API | Signal Type | Data Quality | Freshness | API Reliability | Best For |
|---|---|---|---|---|---|---|
| 1 | **Crunchbase API** | Funding events | ★★★★★ | Daily (within 24h) | ★★★★★ | Global funding signals |
| 2 | **SPARK-Interfax** | Russian company events | ★★★★★ | Daily (FNS) | ★★★★★ | Russian market ICP qualification |
| 3 | **People Data Labs** | Person + company enrichment | ★★★★★ | Monthly refresh | ★★★★★ | Lead enrichment pipeline |
| 4 | **Clearbit Reveal** | Website visitors | ★★★★★ | Real-time | ★★★★★ | High-intent visitor ID |
| 5 | **Kontur.Focus** | Russian risk signals | ★★★★★ | Real-time | ★★★★★ | Russian counterparty compliance |

### Tier 2 — Strong Signal Quality, Some Limitations

| Rank | Library/API | Signal Type | Data Quality | Freshness | Notes |
|---|---|---|---|---|---|
| 6 | **Apollo.io API** | Multi-signal enrichment | ★★★★ | Varies | Affordable entry point |
| 7 | **BuiltWith API (TS)** | Tech stack changes | ★★★★ | Weekly | TypeScript SDK is excellent |
| 8 | **JobSpy** | Hiring signals | ★★★★ | Real-time scrape | Free; scraping risk |
| 9 | **Leadfeeder API** | Site visitors | ★★★★ | Real-time | Webhook-first design |
| 10 | **PitchBook API** | Private funding | ★★★★★ | Days ahead | Very expensive |
| 11 | **Inngest** | Workflow orchestration | ★★★★★ | N/A | Best for durable signal pipelines |
| 12 | **Temporal SDK** | Workflow orchestration | ★★★★★ | N/A | Enterprise reliability |
| 13 | **Lusha API** | Contact enrichment | ★★★ | Monthly | Good EU coverage |

### Tier 3 — Open-Source / Community

| Rank | Library/API | Signal Type | Notes |
|---|---|---|---|
| 14 | **node-twitter-api-v2** | Social signals | X API pricing barrier |
| 15 | **PRAW** | Reddit intent | Free; lower signal density |
| 16 | **rss-parser / Feedsmith** | News signals | Free; requires signal filtering logic |
| 17 | **Crawlee** | Custom scraping | Excellent for custom sources |
| 18 | **Playwright** | Web automation | Foundation for any scraper |
| 19 | **Firecrawl** | AI-native scraping | Best for LLM-powered extraction |
| 20 | **spaCy** | NLP / entity extraction | Foundation for signal NLP |
| 21 | **HF Transformers** | Intent classification | Zero-shot = no labeled data needed |
| 22 | **changedetection.io** | Website changes | Excellent for competitor monitoring |
| 23 | **Obsei** | Multi-channel listening | Good pipeline abstraction |
| 24 | **ts-newsapi** | News monitoring | Simple; 80k sources |
| 25 | **EGRUL/ru-egrul** | Russian registry | Free public data |
| 26 | **RusProfile wrappers** | Russian company data | Community-maintained |
| 27 | **Hookdeck** | Webhook infra | Reliable event delivery |
| 28 | **JobSpy REST API** | Hiring data | Dockerized; MCP-ready |
| 29 | **Hunter.io** | Email finding | Good for contact discovery |
| 30 | **Scrapy** | General scraping | 53k stars; battle-tested |

---

## 14. Recommended Architecture

### Minimal Viable Signal Stack (TypeScript + Python)

```
┌─────────────────────────────────────────────────────────────────┐
│                     SIGNAL INGESTION LAYER                       │
│                                                                   │
│  Crunchbase API → funding events                                  │
│  SPARK-Interfax → Russian company events                          │
│  Leadfeeder/Clearbit → website visitor signals                    │
│  JobSpy → hiring signals (LinkedIn, hh.ru)                        │
│  rss-parser/Feedsmith → news feeds (vc.ru, rb.ru, TechCrunch)    │
│  node-twitter-api-v2 → social mentions                            │
│  changedetection.io → competitor/prospect website changes         │
└───────────────────┬─────────────────────────────────────────────┘
                    │ events
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SIGNAL PROCESSING LAYER                        │
│                                                                   │
│  Hookdeck → reliable webhook delivery / fan-out                  │
│  HF Transformers / spaCy → NLP classification                    │
│  Inngest → durable step functions (enrich → score → route)       │
└───────────────────┬─────────────────────────────────────────────┘
                    │ qualified signals
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ENRICHMENT LAYER                               │
│                                                                   │
│  People Data Labs → person + company firmographics               │
│  Kontur.Focus → Russian company risk score                        │
│  BuiltWith → tech stack enrichment                                │
│  Hunter.io → email discovery                                      │
└───────────────────┬─────────────────────────────────────────────┘
                    │ enriched leads
                    ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OUTREACH EXECUTION                             │
│                                                                   │
│  Apollo.io API → sequence trigger                                 │
│  Temporal SDK → durable multi-touch drip (days/weeks)            │
│  n8n (self-hosted) → low-code automation glue                    │
└─────────────────────────────────────────────────────────────────┘
```

### Russian Market Priority Stack

For B2B marketing analytics targeting Russian companies specifically:

1. **SPARK-Interfax** — primary source: funding, new registrations, financial changes
2. **Kontur.Focus** — risk signals and compliance events
3. **ru-egrul** — free baseline: new company registrations in target OKVEDs
4. **hh.ru scraping via Crawlee** — CMO/VP Marketing hires as buying signals
5. **vc.ru/rb.ru RSS** — Russian tech funding news via Feedsmith
6. **Obsei** — Russian social listening (VK, Telegram channels if needed)
7. **spaCy ru_core_news_md** — NER on Russian news text

### Estimated Monthly Cost for Minimal Stack

| Tool | Tier | Cost/month |
|---|---|---|
| Crunchbase API | Fundamentals | ~$500 |
| SPARK-Interfax | Starter | ~$300 |
| Leadfeeder | Lite | $99 |
| People Data Labs | Starter | $98 |
| Inngest | Developer | $20 |
| Hookdeck | Developer | $25 |
| NewsAPI | Business | $449 |
| BuiltWith | Basic | $295 |
| **Total** | | **~$1,786/month** |

Open-source tools (spaCy, Crawlee, changedetection.io, JobSpy, PRAW, Feedsmith, Playwright, rss-parser) — **$0**.

---

*Research compiled April 2026. All GitHub stars and pricing are approximate and subject to change.*
