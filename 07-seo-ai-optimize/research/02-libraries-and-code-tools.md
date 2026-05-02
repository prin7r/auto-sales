# SEO + AI Content Optimization: Libraries, SDKs & Code Tools

**Research date:** 2026-04-16  
**Context:** B2B marketing analytics company, TypeScript/Python stack  
**Scope:** Fully automated SEO + AI content optimization for Google and Yandex  

---

## Ranking Criteria

Each tool is ranked on:
- **API Quality (AQ):** 1–5 — documentation, endpoints, reliability
- **Yandex Support (YS):** 1–5 — native Yandex integration depth
- **Documentation (D):** 1–5 — completeness, examples, SDK coverage

---

## Category 1: SEO Data APIs

### 1. DataForSEO API — Official Python Client

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/dataforseo/PythonClient |
| **Language** | Python |
| **Stars** | ~550 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- SERP data for Google, Bing, Yandex, Baidu
- Keyword data (search volume, CPC, competition) via Google Ads API
- Keywords for Site, Keyword Ideas, Related Keywords
- Domain Analytics, Backlinks, On-Page audits
- Content Analysis API for NLP/entity extraction
- DataForSEO Labs for historical keyword data
- REST-based, JSON responses, sandbox environment

**Code example:**
```python
from dataforseo_client import ApiClient, Configuration, KeywordsDataApi

config = Configuration()
config.username = "your_login"
config.password = "your_password"

with ApiClient(config) as api_client:
    api = KeywordsDataApi(api_client)
    tasks = [{
        "keywords": ["b2b analytics", "marketing automation"],
        "location_code": 2643743,  # UK
        "language_code": "en"
    }]
    result = api.google_ads_search_volume_task_post(tasks)
```

**Notes:** Most complete SERP + keyword API with Yandex SERP support. Preferred for programmatic SEO pipelines. Sandbox mode for development. Paid, per-call pricing.

---

### 2. Ahrefs Python SDK (Official)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/ahrefs/ahrefs-python |
| **Language** | Python |
| **Stars** | ~400 |
| **Last Update** | 2025 (API v3, Oct 2025) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 2 / 5 |

**Features:**
- Auto-generated from OpenAPI spec, fully typed
- Site Explorer: backlinks, organic keywords, domain rating, traffic
- Keywords Explorer: keyword difficulty, search volume, SERP overview
- Site Audit, Rank Tracker, Brand Radar
- Batch Analysis for bulk domain/URL checks
- 105 API methods across all major endpoints

**Code example:**
```python
import ahrefs_api

config = ahrefs_api.Configuration(access_token="YOUR_TOKEN")
with ahrefs_api.ApiClient(config) as client:
    site_explorer = ahrefs_api.SiteExplorerApi(client)
    result = site_explorer.get_organic_keywords(
        target="example.com",
        select=["keyword", "volume", "position"],
        limit=100
    )
    for kw in result.keywords:
        print(kw.keyword, kw.volume)
```

**Notes:** Best-in-class backlink and keyword data. No native Yandex support. Python 3.11+ required.

---

### 3. SEMrush API — Python Wrapper

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/storerjeremy/python-semrush |
| **Language** | Python |
| **Stars** | ~120 |
| **Last Update** | 2023 (community; API still current) |
| **License** | MIT |
| **AQ / YS / D** | 4 / 3 / 3 |

**Features:**
- Domain analytics (organic/paid keywords, traffic)
- Keyword research (overview, related keywords, broad match)
- Backlink audit data
- Competitor domain analysis
- CPC and competition data

**Code example:**
```python
from python_semrush.semrush import SemrushClient

client = SemrushClient(key="YOUR_API_KEY")

# Domain organic keywords
result = client.domain_organic(
    domain="competitor.com",
    database="us"
)

# Keyword overview
kw_data = client.keyword_overview(
    phrase="b2b analytics software",
    database="us"
)
```

**Notes:** Wrapper is unmaintained for v4 POST requests — use requests + official API docs directly for new code. SEMrush has Yandex database (`database="ru"`).

**Direct API example (recommended):**
```python
import requests

url = "https://api.semrush.com/"
params = {
    "type": "phrase_organic",
    "key": "YOUR_API_KEY",
    "phrase": "b2b аналитика",
    "database": "ru",
    "export_columns": "Ph,Nq,Po,Ur"
}
response = requests.get(url, params=params)
```

---

### 4. Serpstat SDK

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/SerpstatGlobal/serpstat-sdk |
| **Language** | PHP (official); Python via REST |
| **Stars** | ~40 |
| **Last Update** | 2024 |
| **License** | MIT |
| **AQ / YS / D** | 4 / 5 / 4 |

**Features:**
- Keyword analytics for Google and Yandex (both RU and international)
- Domain keyword analysis, competitor research
- SERP analysis, keyword difficulty
- Backlink analytics
- API v4, JSON responses

**Code example (Python via REST):**
```python
import requests

url = "https://api.serpstat.com/v4"
payload = {
    "id": "1",
    "method": "SerpstatKeywordProcedure.getKeywordsInfo",
    "params": {
        "keywords": ["b2b маркетинг", "аналитика продаж"],
        "se": "g_ru",  # Google Russia; use "ya_ru" for Yandex
        "token": "YOUR_TOKEN"
    }
}
response = requests.post(url, json=payload)
data = response.json()
```

**Notes:** Strong Yandex support (`ya_ru` database). Good for Russian market keyword research. Official PHP SDK; Python users call REST directly.

---

### 5. SerpAPI — Python Client

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/serpapi/serpapi-python |
| **Language** | Python |
| **Stars** | ~800 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 5 / 5 |

**Features:**
- Real-time SERP scraping: Google, Bing, Yandex, Baidu, Yahoo, DuckDuckGo
- Google Maps, Shopping, Images, News, Jobs, Trends
- Yandex SERP: organic results, ads, knowledge panel
- Structured JSON output, no CAPTCHA handling needed
- Location targeting, device emulation

**Code example:**
```python
from serpapi import GoogleSearch, YandexSearch

# Google SERP
search = GoogleSearch({
    "q": "b2b analytics software",
    "location": "United States",
    "api_key": "YOUR_API_KEY"
})
results = search.get_dict()

# Yandex SERP
yandex = YandexSearch({
    "text": "b2b аналитика",
    "yandex_domain": "yandex.ru",
    "api_key": "YOUR_API_KEY"
})
yandex_results = yandex.get_dict()
```

**Notes:** Best for real-time SERP data across both Google and Yandex. Paid API, 250 free searches/month. Handles anti-bot measures server-side.

---

### 6. Keys.so API

| Field | Value |
|-------|-------|
| **GitHub** | — (REST API only) |
| **Docs** | https://apidoc.keys.so/ |
| **Language** | REST API (any language) |
| **Stars** | N/A |
| **Last Update** | 2025 (active) |
| **License** | Commercial |
| **AQ / YS / D** | 4 / 5 / 3 |

**Features:**
- Largest Yandex keyword database (Yandex Wordstat-based)
- Domain dashboard: all keywords for a domain in Yandex
- Keyword clustering and competitor analysis for Russian market
- AI answers tracking (new 2025 feature)
- Rate limit: 10 req/10s

**Code example:**
```python
import requests

API_KEY = "YOUR_KEY"
BASE_URL = "https://api.keys.so"

def get_domain_keywords(domain: str, region: str = "msk"):
    response = requests.get(
        f"{BASE_URL}/report/simple/domain_dashboard",
        params={"base": region, "domain": domain, "token": API_KEY}
    )
    return response.json()

# Get Yandex keyword rankings for a domain
data = get_domain_keywords("competitor.ru", region="msk")
```

**Notes:** De-facto standard for Yandex keyword competitive intelligence in Russia. No GitHub SDK — use requests directly. Essential for Yandex SEO automation.

---

### 7. Moz API — Python Integration

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/seomoz/SEOmozAPISamples (archived) |
| **Language** | Python |
| **Stars** | ~300 |
| **Last Update** | 2023 (API active) |
| **License** | MIT |
| **AQ / YS / D** | 4 / 1 / 4 |

**Features:**
- Domain Authority and Page Authority metrics
- Backlink data: anchor text, referring domains, link equity
- Keyword metrics: search volume, difficulty
- SERP analysis
- 2,500 free requests/month

**Code example:**
```python
import requests
from requests.auth import HTTPBasicAuth

MOZ_ACCESS_ID = "your_access_id"
MOZ_SECRET_KEY = "your_secret_key"

response = requests.get(
    "https://lsapi.seomoz.com/v2/url_metrics",
    auth=HTTPBasicAuth(MOZ_ACCESS_ID, MOZ_SECRET_KEY),
    json={
        "targets": ["https://example.com"],
        "select": ["domain_authority", "page_authority", "spam_score"]
    }
)
metrics = response.json()
```

**Notes:** Google-focused only, no Yandex. Good for DA/PA checks in link-building workflows.

---

### 8. SE Ranking API

| Field | Value |
|-------|-------|
| **GitHub** | — (REST API only) |
| **Docs** | https://seranking.com/api |
| **Language** | REST API |
| **Stars** | N/A |
| **Last Update** | 2025 (active) |
| **License** | Commercial |
| **AQ / YS / D** | 4 / 4 / 4 |

**Features:**
- Keyword research: volume, difficulty, CPC, seasonal trends
- SERP API: on-demand Google SERP collection
- Position tracking with daily updates
- Competitor movement tracking
- Raw HTML SERP dumps available

**Code example:**
```python
import requests

headers = {"Authorization": "Token YOUR_API_TOKEN"}

# Submit keyword research task
response = requests.post(
    "https://api.seranking.com/research/us/keywords-overview/",
    headers=headers,
    json={"keywords": ["b2b analytics", "marketing automation"]}
)
task_id = response.json()["task_id"]

# Fetch results
result = requests.get(
    f"https://api.seranking.com/research/tasks/{task_id}/",
    headers=headers
)
```

**Notes:** Strong keyword tracking + SERP API combo. Has Yandex rank tracking (Russian cities). 14-day trial + 100K free credits.

---

## Category 2: SERP Scraping Libraries

### 9. Scrapy — Web Crawling Framework

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/scrapy/scrapy |
| **Language** | Python |
| **Stars** | ~53,000 |
| **Last Update** | 2025 (active) |
| **License** | BSD-3 |
| **AQ / YS / D** | 5 / 5 / 5 |

**Features:**
- Async crawling engine (Twisted-based)
- CSS/XPath selectors, item pipelines
- Built-in robots.txt compliance
- Middleware for proxies, user agents, rate limiting
- Export to JSON, CSV, XML
- Integration with advertools for SEO crawls

**Code example:**
```python
import scrapy

class SeoSpider(scrapy.Spider):
    name = "seo_audit"
    start_urls = ["https://example.com"]

    def parse(self, response):
        yield {
            "url": response.url,
            "title": response.css("title::text").get(),
            "meta_desc": response.css(
                'meta[name="description"]::attr(content)'
            ).get(),
            "h1": response.css("h1::text").getall(),
            "canonical": response.css(
                'link[rel="canonical"]::attr(href)'
            ).get(),
            "status": response.status,
        }
        # Follow internal links
        for href in response.css("a::attr(href)"):
            yield response.follow(href, self.parse)
```

**Notes:** Foundation of Python SEO crawling. Use with scrapy-playwright for JS-rendered pages.

---

### 10. advertools — SEO Analytics Library

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/eliasdabbas/advertools |
| **Language** | Python |
| **Stars** | ~1,500 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 3 / 5 |

**Features:**
- Async SEO crawler (Scrapy-based), extracts all SEO signals
- Sitemap parser and robots.txt tester
- Log file analysis
- SEM keyword combination tools
- SERP analysis utilities
- Google Search Console data helpers
- Crawl analytics: images, links, redirects

**Code example:**
```python
import advertools as adv

# Crawl a site and extract SEO signals
adv.crawl(
    "https://example.com",
    output_file="crawl_output.jl",
    follow_links=True,
    custom_settings={
        "CONCURRENT_REQUESTS": 5,
        "DOWNLOAD_DELAY": 0.5
    }
)

# Parse sitemap
sitemap_df = adv.sitemap_to_df("https://example.com/sitemap.xml")

# Check robots.txt
robots = adv.robotstxt_to_df("https://example.com/robots.txt")

# SEO element summary from crawl
import pandas as pd
crawl_df = pd.read_json("crawl_output.jl", lines=True)
```

**Notes:** Best Python library specifically built for SEO tasks. Handles sitemaps, robots.txt, crawl analytics natively.

---

### 11. BeautifulSoup4 + Requests

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/waylan/beautifulsoup |
| **Language** | Python |
| **Stars** | ~8,000 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 4 / 5 / 5 |

**Features:**
- HTML/XML parsing with CSS and XPath selectors
- Extract title, meta tags, canonical, Open Graph, JSON-LD
- Works with any HTTP client
- Fast for static HTML scraping

**Code example:**
```python
import requests
from bs4 import BeautifulSoup

def extract_seo_metadata(url: str) -> dict:
    response = requests.get(url, headers={"User-Agent": "SEO-Bot/1.0"})
    soup = BeautifulSoup(response.text, "lxml")

    return {
        "url": url,
        "title": soup.find("title").get_text(strip=True) if soup.find("title") else None,
        "meta_description": (
            soup.find("meta", attrs={"name": "description"}) or {}
        ).get("content"),
        "canonical": (
            soup.find("link", rel="canonical") or {}
        ).get("href"),
        "h1": [h.get_text(strip=True) for h in soup.find_all("h1")],
        "h2": [h.get_text(strip=True) for h in soup.find_all("h2")],
        "og_title": (
            soup.find("meta", property="og:title") or {}
        ).get("content"),
        "json_ld": [
            s.get_text() for s in soup.find_all("script", type="application/ld+json")
        ],
    }
```

**Notes:** Essential building block. For JS-rendered pages, use Playwright first, then pass HTML to BeautifulSoup.

---

## Category 3: Keyword Research (Programmatic)

### 12. Yandex Wordstat API — Python Client

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/gty77663/YandexWordstatAPI |
| **PyPI** | YandexWordstatAPI |
| **Language** | Python |
| **Stars** | ~50 |
| **Last Update** | 2023 |
| **License** | MIT |
| **AQ / YS / D** | 3 / 5 / 3 |

**Features:**
- Access Yandex Wordstat via Direct API (OAuth2)
- Retrieve left and right column keyword suggestions
- Get search volume stats per region
- Batch keyword processing

**Code example:**
```python
from YandexWordstatAPI import YandexWordstatAPI

client = YandexWordstatAPI(token="YOUR_OAUTH_TOKEN")

# Create report for keywords
report_id = client.create_report(
    phrases=[{"Phrase": "b2b аналитика"}],
    geo_id=[213]  # Moscow
)

# Get results
report = client.get_report(report_id)
for keyword in report["SearchedWith"]:
    print(keyword["Phrase"], keyword["Shows"])
```

**Notes:** Direct access to Yandex Wordstat data. Requires Yandex Direct account. Essential for Russian market.

---

### 13. sentence-transformers — Semantic Keyword Clustering

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/huggingface/sentence-transformers |
| **Language** | Python |
| **Stars** | ~16,000 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 5 / 5 |

**Features:**
- 15,000+ pre-trained models on HuggingFace
- Multilingual models including Russian
- Semantic similarity, clustering, semantic search
- Integration with FAISS, Annoy, ChromaDB
- Used for keyword clustering by search intent

**Code example:**
```python
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
import numpy as np

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

keywords = [
    "b2b аналитика продаж", "аналитика для бизнеса",
    "crm система для b2b", "управление клиентами b2b",
    "автоматизация маркетинга", "маркетинг автоматизация"
]

# Generate embeddings
embeddings = model.encode(keywords)

# Cluster by semantic intent
n_clusters = 3
kmeans = KMeans(n_clusters=n_clusters, random_state=42)
labels = kmeans.fit_predict(embeddings)

for kw, label in zip(keywords, labels):
    print(f"Cluster {label}: {kw}")
```

**Notes:** Best-in-class for multilingual keyword clustering. Use `paraphrase-multilingual-MiniLM-L12-v2` or `multilingual-e5-large` for Russian + English.

---

## Category 4: LLM APIs for Content Generation

### 14. Anthropic Python SDK — Claude API

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/anthropics/anthropic-sdk-python |
| **Language** | Python |
| **Stars** | ~3,500 |
| **Last Update** | 2025 (active, weekly releases) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 3 / 5 |

**Features:**
- Sync and async API access
- Streaming (SSE) support
- Tool/function calling
- Vision/multimodal (images, PDFs)
- Files API for document processing
- Token counting utilities
- AWS Bedrock and Vertex AI support

**Code example:**
```python
import anthropic

client = anthropic.Anthropic(api_key="YOUR_API_KEY")

def generate_seo_article(keyword: str, outline: list[str]) -> str:
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=(
            "You are an expert B2B marketing content writer. "
            "Write SEO-optimized articles with natural keyword placement."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"Write a comprehensive article targeting the keyword: '{keyword}'\n"
                f"Structure: {outline}\n"
                "Requirements: 1500+ words, include LSI keywords, "
                "professional B2B tone, actionable insights."
            )
        }]
    )
    return message.content[0].text

article = generate_seo_article(
    "b2b marketing analytics",
    ["Introduction", "Key Metrics", "Implementation", "ROI Measurement", "Conclusion"]
)
```

**Notes:** Best quality for long-form SEO content. Haiku model for bulk generation at lower cost.

---

### 15. OpenAI Python SDK

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/openai/openai-python |
| **Language** | Python |
| **Stars** | ~24,000 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 2 / 5 |

**Features:**
- GPT-4o, GPT-4.1, o1, o3 model access
- Streaming, async, function calling
- Assistants API with threads
- Embeddings for semantic search
- Batch API for bulk content generation (50% cost reduction)
- Structured outputs (JSON schema enforcement)

**Code example:**
```python
from openai import OpenAI

client = OpenAI(api_key="YOUR_API_KEY")

# Bulk article generation using Batch API
import json

tasks = []
for keyword in ["b2b analytics", "sales automation", "marketing ROI"]:
    tasks.append({
        "custom_id": f"article-{keyword.replace(' ', '-')}",
        "method": "POST",
        "url": "/v1/chat/completions",
        "body": {
            "model": "gpt-4.1-mini",
            "messages": [
                {"role": "system", "content": "You are an SEO content expert."},
                {"role": "user", "content": f"Write a 1000-word article about: {keyword}"}
            ]
        }
    })

# Submit batch
batch_file = client.files.create(
    file=("\n".join(json.dumps(t) for t in tasks)).encode(),
    purpose="batch"
)
batch = client.batches.create(
    input_file_id=batch_file.id,
    endpoint="/v1/chat/completions",
    completion_window="24h"
)
```

**Notes:** Batch API ideal for bulk content generation at 50% cost savings. Structured outputs ensure consistent JSON article schemas.

---

### 16. Gemini 2.5 Flash Python SDK (Google AI)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/google-gemini/generative-ai-python |
| **PyPI** | google-genai |
| **Language** | Python |
| **Stars** | ~1,500 |
| **Last Update** | 2025 (active) |
| **License** | Apache-2.0 |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- Gemini 2.5 Flash — ultra-low cost, strong Russian language support
- Long context window (1M tokens)
- Async API support, streaming
- Function calling, structured JSON output
- LangChain integration available
- No Russian data residency constraints (data processed via Google Cloud)

**Code example:**
```python
from google import genai

client = genai.Client(api_key="YOUR_GOOGLE_AI_KEY")

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=(
        "Ты эксперт по B2B маркетингу. Напиши SEO-оптимизированную статью "
        "о B2B аналитике продаж. Целевой запрос: 'аналитика продаж для бизнеса'. "
        "Длина: 1200 слов. Включи LSI ключи, FAQ-блок, ответ на вопрос в первых 50 словах."
    )
)
print(response.text)
```

> **Channel constraint (April 2026):** This channel does not use Russian LLMs. Gemini 2.5 Flash is the preferred budget option for Russian-language content volume; Claude Sonnet is used for quality-critical Russian content.

---

### 17. Claude SDK for Russian-Language Content (Anthropic)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/anthropics/anthropic-sdk-python |
| **PyPI** | anthropic |
| **Language** | Python, TypeScript |
| **Stars** | ~3,000 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- Claude Sonnet — high-quality multilingual content including Russian
- Claude Haiku — budget tier for high-volume Russian content generation
- Streaming, async support
- Structured output (tool use / JSON mode)
- LangChain integration (langchain-anthropic)
- Data processed via Anthropic (US); no Russian data residency

**Code example:**
```python
import anthropic

client = anthropic.Anthropic(api_key="YOUR_ANTHROPIC_KEY")

message = client.messages.create(
    model="claude-sonnet-4-6",
    messages=[
        {
            "role": "user",
            "content": (
                "Напиши SEO-оптимизированную статью о B2B аналитике продаж. "
                "Целевой запрос: 'аналитика продаж для бизнеса'. "
                "Длина: 1200 слов. Включи LSI ключи, FAQ-блок, начни с прямого ответа на запрос."
            )
        }
    ]
)
print(message.content[0].text)
```

**Notes:** Claude produces high-quality Russian prose suitable for Yandex behavioral signal requirements. For ultra-budget Russian content volume, prefer Gemini 2.5 Flash (lower cost per token). For quality-critical content requiring nuanced Russian B2B register, use Claude Sonnet.

---

### 18. LangChain — LLM Orchestration Framework

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/langchain-ai/langchain |
| **Language** | Python, TypeScript |
| **Stars** | ~100,000 |
| **Last Update** | 2025 (active, weekly) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- Chains and agents for multi-step LLM pipelines
- Native integrations: Claude, OpenAI, Gemini, and 50+ other providers
- RAG (Retrieval-Augmented Generation) pipelines
- Document loaders for web, PDF, databases
- Vector store integrations (Chroma, Pinecone, Weaviate)
- LangGraph for stateful agent workflows

**Code example:**
```python
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

llm = ChatAnthropic(model="claude-sonnet-4-6")

# SEO content pipeline
seo_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an SEO content expert for B2B marketing."),
    ("human", "Write a {word_count}-word article for keyword: {keyword}.\n"
               "Include: {requirements}")
])

article_chain = seo_prompt | llm | StrOutputParser()

result = article_chain.invoke({
    "keyword": "b2b marketing analytics",
    "word_count": 1500,
    "requirements": "LSI keywords, FAQ section, CTA, meta description"
})
```

**Notes:** Standard framework for production LLM pipelines. Use LangGraph for complex multi-agent SEO workflows.

---

## Category 5: Content Optimization APIs

### 19. SurferSEO API

| Field | Value |
|-------|-------|
| **GitHub** | — (REST API, no official SDK) |
| **Docs** | https://docs.surferseo.com/ |
| **Language** | REST API |
| **Stars** | N/A |
| **Last Update** | 2025 (active) |
| **License** | Commercial |
| **AQ / YS / D** | 4 / 2 / 3 |

**Features:**
- Content Editor scores and keyword recommendations
- NLP content analysis: term usage, density, structure
- SERP analysis for top-ranking pages
- Keyword tracking over time
- Automation of content audits at scale
- WordPress and Google Docs integrations

**Code example:**
```python
import requests

SURFER_API_KEY = "YOUR_API_KEY"
BASE_URL = "https://api.surferseo.com/v1"

headers = {"Authorization": f"Bearer {SURFER_API_KEY}"}

# Create content editor document
response = requests.post(
    f"{BASE_URL}/content-editors",
    headers=headers,
    json={
        "keyword": "b2b marketing analytics",
        "language": "en",
        "location": "United States"
    }
)
doc_id = response.json()["id"]

# Get optimization score and recommendations
score_response = requests.get(
    f"{BASE_URL}/content-editors/{doc_id}/score",
    headers=headers
)
print(score_response.json())
```

**Notes:** API access requires Business+ plan. Best for content scoring pipeline integration. Limited Yandex support.

---

## Category 6: CMS Publishing APIs

### 20. WordPress REST API — Python Client

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/myles/python-wp |
| **Language** | Python |
| **Stars** | ~200 |
| **Last Update** | 2024 |
| **License** | MIT |
| **AQ / YS / D** | 4 / 5 / 4 |

**Features:**
- Full CRUD for posts, pages, categories, tags, media
- Application Password authentication
- Custom post types support
- Bulk content publishing
- SEO plugin metadata support (Yoast/Rank Math via REST)

**Code example:**
```python
import requests
from base64 import b64encode

WP_URL = "https://yoursite.ru/wp-json/wp/v2"
credentials = b64encode(b"admin:your-application-password").decode("ascii")
headers = {"Authorization": f"Basic {credentials}"}

def publish_article(title: str, content: str, categories: list[int], tags: list[int]):
    response = requests.post(
        f"{WP_URL}/posts",
        headers=headers,
        json={
            "title": title,
            "content": content,
            "status": "publish",
            "categories": categories,
            "tags": tags,
            "meta": {
                "_yoast_wpseo_metadesc": "Your meta description here"
            }
        }
    )
    return response.json()

# TypeScript alternative: node-wpapi
# npm install wpapi
```

**TypeScript alternative:**
```typescript
import WPAPI from "wpapi";

const wp = new WPAPI({
  endpoint: "https://yoursite.ru/wp-json",
  username: "admin",
  password: "application-password"
});

const post = await wp.posts().create({
  title: "B2B Marketing Analytics Guide",
  content: articleContent,
  status: "publish"
});
```

**Notes:** Use Application Passwords (built into WP 5.6+). node-wpapi (GitHub: WP-API/node-wpapi, ~3,500 stars) is the TypeScript/JS equivalent.

---

## Category 7: Yandex Ecosystem APIs

### 21. Yandex Webmaster API SDK

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/slava-basko/yandex-api-webmaster |
| **Language** | PHP (official); Python via REST |
| **Stars** | ~30 |
| **Last Update** | 2024 |
| **License** | MIT |
| **AQ / YS / D** | 3 / 5 / 3 |

**Features:**
- Site search performance data (similar to GSC)
- Crawl error monitoring
- Sitemap submission
- URL indexing status
- Search analytics by query and page

**Code example (Python):**
```python
import requests

TOKEN = "YOUR_YANDEX_OAUTH_TOKEN"
BASE_URL = "https://api.webmaster.yandex.net/v4"
headers = {"Authorization": f"OAuth {TOKEN}"}

def get_hosts():
    """Get list of verified sites in Yandex Webmaster"""
    return requests.get(f"{BASE_URL}/user/hosts", headers=headers).json()

def get_search_queries(host_id: str, date_from: str, date_to: str):
    """Get search analytics from Yandex Webmaster"""
    return requests.get(
        f"{BASE_URL}/user/hosts/{host_id}/search-queries/popular/",
        headers=headers,
        params={
            "date_from": date_from,
            "date_to": date_to,
            "query_indicator": "SHOWS,CLICKS,CTR,POSITION"
        }
    ).json()

# Get OAuth token via Yandex ID
# https://oauth.yandex.ru/authorize?response_type=token&client_id=YOUR_CLIENT_ID
```

**Notes:** Essential Yandex equivalent of Google Search Console API. OAuth 2.0 auth. Rate limits apply.

---

### 22. GPT-5-mini via OpenAI SDK

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/openai/openai-python |
| **Language** | Python |
| **Stars** | ~25,000 |
| **Last Update** | 2025 (active) |
| **License** | Apache-2.0 |
| **AQ / YS / D** | 5 / 3 / 5 |

**Features:**
- GPT-5-mini — fast, cost-effective, good Russian language support
- Drop-in replacement for any OpenAI-SDK-based tooling
- Standard chat completions, structured output, streaming
- Suitable for bulk meta generation, slug generation, content at scale

**Code example:**
```python
from openai import OpenAI

client = OpenAI(api_key="YOUR_OPENAI_KEY")

response = client.chat.completions.create(
    model="gpt-5-mini",
    messages=[
        {"role": "system", "content": "Ты SEO-копирайтер для B2B сайтов. Пиши на русском языке."},
        {"role": "user", "content": "Напиши SEO-статью об аналитике продаж, 1000 слов, LSI ключи включены."}
    ]
)
print(response.choices[0].message.content)
```

**Notes:** Useful for bulk Russian-language SEO content generation at low cost. For higher quality, use Claude Sonnet. For budget volume, use Gemini 2.5 Flash.

---

## Category 8: Google Ecosystem APIs

### 23. Google API Python Client — Search Console

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/googleapis/google-api-python-client |
| **Language** | Python |
| **Stars** | ~8,700 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 1 / 5 |

**Features:**
- Official Google APIs client (100+ APIs)
- Search Console: query analytics, sitemaps, URL inspection
- Google Indexing API for rapid URL submission
- OAuth 2.0 service account support

**Code example:**
```python
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]

credentials = service_account.Credentials.from_service_account_file(
    "service-account.json", scopes=SCOPES
)
service = build("searchconsole", "v1", credentials=credentials)

# Query analytics
response = service.searchanalytics().query(
    siteUrl="https://yoursite.com/",
    body={
        "startDate": "2026-01-01",
        "endDate": "2026-04-01",
        "dimensions": ["query", "page"],
        "rowLimit": 1000
    }
).execute()

for row in response.get("rows", []):
    print(row["keys"], row["clicks"], row["impressions"], row["position"])
```

**Notes:** Use `google-searchconsole` wrapper (github.com/joshcarty/google-searchconsole, ~800 stars) for pandas DataFrames directly.

---

## Category 9: Site Structure & Technical SEO

### 24. Sitemap Generation — python-sitemap-generator

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/r0yfire/python-sitemap-generator |
| **Language** | Python |
| **Stars** | ~150 |
| **Last Update** | 2023 |
| **License** | MIT |
| **AQ / YS / D** | 3 / 5 / 3 |

**Features:**
- XML sitemap generation with sitemap index support
- Handles large sitemaps (50,000+ URLs per file)
- Priority and changefreq settings per URL

**Code example:**
```python
from sitemap_generator import SitemapGenerator

gen = SitemapGenerator(
    base_url="https://yoursite.com",
    output_path="./sitemaps/"
)

urls = [
    {"loc": "/blog/b2b-analytics", "priority": 0.8, "changefreq": "weekly"},
    {"loc": "/blog/marketing-automation", "priority": 0.7, "changefreq": "monthly"},
]

for url in urls:
    gen.add_url(**url)

gen.write()  # Generates sitemap.xml + sitemap-index.xml
```

**Notes:** For Django/FastAPI projects, use `asgi-sitemaps` (github.com/florimondmanca/asgi-sitemaps). For parsing/fetching sitemaps, use `ultimate-sitemap-parser` (github.com/GateNLP/ultimate-sitemap-parser).

---

### 25. schema-dts — JSON-LD TypeScript Types (Google)

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/google/schema-dts |
| **Language** | TypeScript |
| **Stars** | ~1,500 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- Complete TypeScript types for all Schema.org vocabulary
- JSON-LD generation with full type safety
- Auto-generated from Schema.org specification
- CLI tool `schema-dts-gen` for custom schema versions

**Code example:**
```typescript
import { Article, BreadcrumbList, WithContext } from "schema-dts";

const articleSchema: WithContext<Article> = {
  "@context": "https://schema.org",
  "@type": "Article",
  headline: "B2B Marketing Analytics: Complete Guide",
  description: "Learn how to implement marketing analytics for B2B companies",
  author: {
    "@type": "Organization",
    name: "Acme Analytics"
  },
  datePublished: "2026-04-16",
  dateModified: "2026-04-16",
  publisher: {
    "@type": "Organization",
    name: "Acme Analytics",
    logo: {
      "@type": "ImageObject",
      url: "https://acme.com/logo.png"
    }
  }
};

// Output as JSON-LD script tag
const jsonLd = JSON.stringify(articleSchema, null, 2);
```

**Python equivalent:**
```python
# pyld: JSON-LD processor for Python
# github.com/digitalbazaar/pyld
from pyld import jsonld

doc = {
    "@context": "https://schema.org/",
    "@type": "Article",
    "headline": "B2B Marketing Analytics Guide",
    "author": {"@type": "Organization", "name": "Acme"}
}
expanded = jsonld.expand(doc)
```

---

### 26. Lighthouse CI — Automated SEO Auditing

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/GoogleChrome/lighthouse |
| **Language** | JavaScript/Node.js |
| **Stars** | ~28,000 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 2 / 5 |

**Features:**
- Performance, SEO, Accessibility, Best Practices audits
- Core Web Vitals measurement (LCP, CLS, FID/INP)
- Runs in CI/CD (GitHub Actions)
- JSON/HTML report output
- Programmatic Node.js API
- Scores 0–100 per category

**Code example:**
```javascript
// npm install lighthouse
import lighthouse from "lighthouse";
import * as chromeLauncher from "chrome-launcher";

async function auditPage(url) {
  const chrome = await chromeLauncher.launch({ chromeFlags: ["--headless"] });
  
  const result = await lighthouse(url, {
    port: chrome.port,
    output: "json",
    onlyCategories: ["performance", "seo", "accessibility"]
  });
  
  const { categories } = result.lhr;
  console.log("SEO Score:", categories.seo.score * 100);
  console.log("Performance:", categories.performance.score * 100);
  
  await chrome.kill();
  return result.lhr;
}

auditPage("https://yoursite.com/blog/b2b-analytics");
```

**GitHub Actions integration:**
```yaml
- name: Lighthouse Audit
  uses: treosh/lighthouse-ci-action@v12
  with:
    urls: "https://yoursite.com"
    uploadArtifacts: true
    temporaryPublicStorage: true
```

---

### 27. Playwright — Headless Browser for Rendering Checks

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/microsoft/playwright |
| **Language** | Python, TypeScript, Java, C# |
| **Stars** | ~68,000 |
| **Last Update** | 2025 (active) |
| **License** | Apache 2.0 |
| **AQ / YS / D** | 5 / 5 / 5 |

**Features:**
- Chromium, Firefox, WebKit support
- Headless and headed mode
- Network interception, HAR recording
- Screenshot/PDF generation
- JavaScript execution in page context
- Mobile device emulation
- Google and Yandex rendering checks

**Code example:**
```python
from playwright.async_api import async_playwright
import asyncio

async def check_seo_rendering(url: str) -> dict:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Check how Googlebot renders the page
        await page.set_extra_http_headers({
            "User-Agent": "Googlebot/2.1 (+http://www.google.com/bot.html)"
        })
        await page.goto(url, wait_until="networkidle")
        
        # Extract SEO elements from rendered HTML
        title = await page.title()
        meta_desc = await page.get_attribute(
            'meta[name="description"]', "content"
        )
        h1 = await page.inner_text("h1")
        
        # Check canonical
        canonical = await page.get_attribute('link[rel="canonical"]', "href")
        
        await browser.close()
        return {"title": title, "meta_desc": meta_desc, "h1": h1, "canonical": canonical}

result = asyncio.run(check_seo_rendering("https://yoursite.com"))
```

---

## Category 10: Content Quality & NLP Analysis

### 28. textstat — Readability Scoring

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/textstat/textstat |
| **Language** | Python |
| **Stars** | ~1,200 |
| **Last Update** | 2025 (active) |
| **License** | MIT |
| **AQ / YS / D** | 4 / 3 / 5 |

**Features:**
- Flesch Reading Ease, Flesch-Kincaid Grade Level
- Gunning Fog, SMOG, Coleman-Liau
- Automated Readability Index (ARI)
- Dale-Chall Readability Score
- Multilingual support (set language for syllable calculation)

**Code example:**
```python
import textstat

article = """B2B marketing analytics enables data-driven decision making.
Modern companies leverage advanced metrics to optimize their sales pipelines.
This comprehensive guide explores key performance indicators and measurement strategies."""

# Core metrics for SEO content
score = textstat.flesch_reading_ease(article)
grade = textstat.flesch_kincaid_grade(article)
fog = textstat.gunning_fog(article)

print(f"Flesch Reading Ease: {score:.1f} (60-70 = Standard)")
print(f"FK Grade Level: {grade:.1f} (target: 7-9 for B2B)")
print(f"Gunning Fog: {fog:.1f}")

# Overall reading level
level = textstat.text_standard(article, float_output=False)
print(f"Overall Level: {level}")
```

**Notes:** No Russian language support natively. For Russian readability, use custom Flesch adaptation or Automated Readability Index.

---

### 29. spaCy — Industrial NLP for SEO

| Field | Value |
|-------|-------|
| **GitHub** | https://github.com/explosion/spaCy |
| **Language** | Python |
| **Stars** | ~31,000 |
| **Last Update** | 2025 (v3.8, May 2025) |
| **License** | MIT |
| **AQ / YS / D** | 5 / 4 / 5 |

**Features:**
- Named Entity Recognition (NER): persons, orgs, locations
- Part-of-speech tagging, dependency parsing
- 70+ language models including Russian (`ru_core_news_lg`)
- Entity linking, text classification
- Custom model training
- Fast: Cython-optimized

**Code example:**
```python
import spacy

# Load Russian model for Yandex-targeting content
nlp = spacy.load("ru_core_news_lg")

def extract_seo_entities(text: str) -> dict:
    doc = nlp(text)
    
    entities = {}
    for ent in doc.ents:
        if ent.label_ not in entities:
            entities[ent.label_] = []
        entities[ent.label_].append(ent.text)
    
    # Key phrases (noun chunks)
    noun_phrases = [chunk.text for chunk in doc.noun_chunks]
    
    return {
        "entities": entities,
        "key_phrases": noun_phrases,
        "sentence_count": len(list(doc.sents))
    }

# Analyze article for Yandex entity optimization
result = extract_seo_entities("Компания Яндекс разработала систему аналитики для B2B рынка")
# Returns: entities={ORG: ['Яндекс'], ...}, key_phrases=[...]
```

**Notes:** `ru_core_news_lg` model for Russian content. Entity analysis critical for Yandex's E-E-A-T evaluation.

---

## Summary Ranking Table

| # | Tool | Category | AQ | YS | D | Best For |
|---|------|----------|----|----|---|----------|
| 1 | DataForSEO API | SEO Data API | 5 | 4 | 5 | Full SERP + keyword pipeline |
| 2 | SerpAPI Python | SERP Scraping | 5 | 5 | 5 | Real-time Yandex + Google SERP |
| 3 | Ahrefs Python SDK | SEO Data API | 5 | 2 | 5 | Backlinks + keyword research |
| 4 | LangChain | LLM Framework | 5 | 4 | 5 | Multi-LLM content pipelines |
| 5 | Claude SDK (Anthropic) | Content Gen | 5 | 3 | 5 | High-quality article generation |
| 6 | OpenAI SDK | Content Gen | 5 | 2 | 5 | Bulk content (Batch API) |
| 7 | Gemini 2.5 Flash SDK | Content Gen RU | 5 | 3 | 5 | Budget Russian-language SEO content |
| 8 | Claude SDK (Anthropic) | Content Gen RU/EN | 5 | 2 | 5 | High-quality multilingual content |
| 9 | Serpstat API | SEO Data API | 4 | 5 | 4 | Yandex keyword research |
| 10 | Keys.so API | Yandex Keywords | 4 | 5 | 3 | Russian market competitive intel |
| 11 | sentence-transformers | NLP/Clustering | 5 | 5 | 5 | Multilingual keyword clustering |
| 12 | spaCy | NLP/Content | 5 | 4 | 5 | Russian entity extraction |
| 13 | Playwright | Headless Browser | 5 | 5 | 5 | JS rendering SEO checks |
| 14 | advertools | SEO Crawling | 5 | 3 | 5 | Python SEO audits |
| 15 | Scrapy | Web Crawling | 5 | 5 | 5 | Large-scale crawling |
| 16 | Lighthouse CI | Technical SEO | 5 | 2 | 5 | Core Web Vitals auditing |
| 17 | SEMrush API | SEO Data API | 4 | 3 | 3 | Competitor analysis |
| 18 | Google API Client | GSC | 5 | 1 | 5 | Google Search Console data |
| 19 | Yandex Webmaster API | YWM | 3 | 5 | 3 | Yandex search analytics |
| 20 | schema-dts (Google) | Structured Data | 5 | 4 | 5 | TypeScript JSON-LD generation |
| 21 | WordPress API Client | CMS Publishing | 4 | 5 | 4 | Automated content publishing |
| 22 | SE Ranking API | SEO Tracking | 4 | 4 | 4 | Rank tracking + SERP data |
| 23 | textstat | Readability | 4 | 3 | 5 | Content quality scoring |
| 24 | Yandex Wordstat API | Keyword Research | 3 | 5 | 3 | Yandex search volumes |
| 25 | BeautifulSoup4 | HTML Parsing | 4 | 5 | 5 | Meta extraction |
| 26 | Moz API | Domain Authority | 4 | 1 | 4 | DA/PA checks |
| 27 | SurferSEO API | Content Scoring | 4 | 2 | 3 | Content gap analysis |
| 28 | python-sitemap-gen | Sitemap | 3 | 5 | 3 | Sitemap XML generation |
| 29 | GPT-5-mini (OpenAI SDK) | LLM Content | 5 | 3 | 5 | Budget Russian-language content |

---

## Recommended Stack for B2B SEO Automation (Yandex + Google)

### Core Data Pipeline
```
DataForSEO API          → SERP data (Google + Yandex)
SerpAPI                 → Real-time SERP scraping
Serpstat API            → Yandex keyword research
Keys.so API             → Russian competitive intelligence
Yandex Webmaster API    → Yandex search analytics
Google Search Console   → Google search analytics
```

### Content Generation
```
LangChain               → Orchestration layer
Claude API (Anthropic)  → High-quality English + Russian articles
Gemini 2.5 Flash        → Budget Russian-language content at volume
GPT-5-mini              → Budget alternative for bulk content
```
> Note: This channel uses Western LLMs only (no YandexGPT, no GigaChat).

### Technical SEO
```
Playwright              → JS rendering checks
advertools              → SEO site crawling
Scrapy                  → Large-scale crawling
Lighthouse CI           → Performance auditing
```

### NLP & Optimization
```
sentence-transformers   → Multilingual keyword clustering
spaCy (ru_core_news_lg) → Russian entity analysis
textstat                → Readability scoring
schema-dts              → TypeScript JSON-LD
```

### Publishing
```
WordPress REST API       → Automated publishing
Yandex Webmaster API    → Sitemap + indexing submission
Google Indexing API     → Rapid Google indexing
```

---

*Sources: GitHub repositories, official API documentation, PyPI package pages. Stars approximate as of April 2026.*
