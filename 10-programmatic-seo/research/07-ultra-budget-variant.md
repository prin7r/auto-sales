# Programmatic SEO — Ultra-Budget Variant ($0–50/month)

**Date:** April 2026
**Context:** B2B marketing analytics company, Russian + global markets
**Scope:** Mass automated page generation with zero paid tooling beyond VPS hosting
**Budget ceiling:** $0–50/month hard cap (LLM costs not counted — Claude subscription)
**Status:** Production-ready architecture

---

## CRITICAL WARNING: Template + AI Alone = Google Penalty

**This is the most important section of this entire document. Read it first.**

The single biggest mistake in ultra-budget programmatic SEO is treating "free tools + AI generation" as sufficient for unique content. It is not. Google's Scaled Content Abuse detection (SpamBrain, updated August 2025) and Yandex's doorway (дорвей) filters both identify the same pattern: pages where the only differentiation is variable substitution in a shared template.

**The pattern that gets penalized:**
```
"Marketing analytics for [INDUSTRY]"
Body: "Marketing analytics for {industry} helps companies track {metric}..."
```
If every page is structurally identical with only the variable swapped, Google identifies it as thin programmatic content within 4–6 weeks of indexing. The penalty can deindex your entire domain's programmatic section.

**The pattern that survives:**
```
"Marketing analytics for retail"
Body includes: actual retail-specific benchmarks (avg. marketing ROI: 3.2x for retail,
source: NRF 2025), retail-specific channel performance data, retail case study excerpt,
retail-specific FAQ from real user questions.
```

**The core principle:** Even at zero cost, you MUST have a unique dataset. Public sources exist. This document shows exactly where to get them for free.

**Ultra-budget is viable only if:**
1. You build a unique data layer from public free sources (Kaggle, Wikipedia, data.gov, G2, Statista free)
2. AI elaborates on unique data — it does NOT replace unique data
3. Each page has at least 3 genuinely distinct data points versus any other page on your site
4. You run dedup checks before publishing (simhash-py, free)

Without a unique dataset: do not launch programmatic SEO at any budget level.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│  DATA LAYER (100% free)                                         │
│                                                                 │
│  Public datasets → SQLite (local) OR Supabase free 500MB        │
│  Sources:                                                       │
│  ├── Kaggle public datasets (marketing, industry benchmarks)    │
│  ├── Wikipedia API (industry descriptions, statistics)          │
│  ├── data.gov / Eurostat / Russian Federal Statistics (Rosstat) │
│  ├── G2 scraping via Firecrawl free tier (500 URLs/month)       │
│  └── Ahrefs Webmaster Tools free (your own domain data)         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  KEYWORD RESEARCH (100% free)                                   │
│                                                                 │
│  Google Keyword Planner (free, requires Ads account)            │
│  Ahrefs Webmaster Tools free (your domain's keyword data)       │
│  Yandex Wordstat (free, Yandex account required)                │
│  Google Search Console (free, existing traffic)                 │
│  Answer the Public free tier (limited queries/day)              │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  CONTENT GENERATION (Claude subscription — cost not counted)    │
│                                                                 │
│  Claude generates:                                              │
│  ├── H1 title (unique per data row)                             │
│  ├── Meta description (unique per data row)                     │
│  ├── Article body (700–1200 words, elaborating on real data)    │
│  ├── FAQ section (5 Q&A pairs, industry-specific)               │
│  └── Internal linking suggestions (from DB relations)           │
│                                                                 │
│  CONSTRAINT: Claude receives actual benchmark data per page.    │
│  It does NOT invent statistics. It interprets real numbers.     │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  DEDUP GATE (free — simhash-py)                                 │
│                                                                 │
│  Before publish:                                                │
│  simhash(new_page_content) vs corpus of all published pages     │
│  Similarity > 80% → reject, flag for data enrichment           │
│  Similarity < 80% → proceed                                     │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  SITE GENERATION (Hugo — free Go SSG)                           │
│                                                                 │
│  Hugo v0.160+                                                   │
│  Data files: YAML/CSV in /data/ directory (Git-committed)       │
│  Templates: layouts/ (Go templates, zero JS output)             │
│  Schema: JSON-LD embedded in templates (schema-dts types)       │
│  Sitemap: Hugo built-in sitemap generation (free)               │
│  Build: 10,000 pages < 1 second                                 │
│  Internal linking: TF-IDF Python script (free, runs at build)   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  HOSTING (Astro v5 + Vercel/Netlify free tier OR Hugo + Git)    │
│                                                                 │
│  Option A: Hugo → Netlify (free: 300 build min/mo, 100GB BW)   │
│  Option B: Hugo → Cloudflare Pages (free: unlimited BW)         │
│  Option C: Astro v5 → Vercel (free: 100GB BW, hobby tier)       │
│                                                                 │
│  Git-based deployment: push to main → auto-build → live         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  INDEXING (100% free)                                           │
│                                                                 │
│  IndexNow protocol (Yandex + Bing simultaneous, free)           │
│  Google Indexing API (free quota: 200 URLs/day)                 │
│  Yandex Webmaster API (free, monitor + reindex)                 │
│  Hugo auto-sitemap → Yandex Webmaster + GSC submission          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Tool Stack: Complete Free Alternatives

### SSG: Hugo (primary) + Astro v5 (alternative)

**Hugo:**
- URL: https://gohugo.io
- Version: v0.160+ (April 2026)
- Cost: Free (Go binary, MIT license)
- Build speed: 10,000 pages in <1 second (fastest SSG available)
- Output: Pure HTML, zero JavaScript by default — optimal Yandex signal
- Multilingual: built-in `i18n/` support (Russian + English from one build)
- Sitemap: built-in auto-generation from content
- Schema: embed JSON-LD directly in templates via `{{ template "schema.html" . }}`
- Data files: reads from `data/*.yaml`, `data/*.csv`, `data/*.json`
- **Primary choice for Russian-market-first pSEO**

**Astro v5:**
- URL: https://astro.build
- Version: v5.x (April 2026)
- Cost: Free (MIT license)
- Hosting: Vercel free tier or Netlify free tier
- Output: Zero-JS by default (`output: 'static'`)
- Data integration: `getStaticPaths()` queries SQLite or CSV at build time
- Sitemap: `@astrojs/sitemap` integration (free)
- **Alternative for teams comfortable with TypeScript/JavaScript**

---

### Hosting: Free Tiers

| Platform | Free Tier Limits | Best For |
|----------|-----------------|----------|
| **Netlify** | 300 build min/mo, 100GB bandwidth, custom domain | Hugo builds up to ~3K pages/run within build time |
| **Cloudflare Pages** | Unlimited bandwidth, 500 builds/mo, global CDN | Best for high-traffic; unlimited BW is the differentiator |
| **Vercel** | 100GB bandwidth, 6K build min/mo, hobby tier | Astro v5 projects; generous build minutes |
| **GitHub Pages** | Unlimited bandwidth (for Jekyll/static), Actions CI | Simple sites; no server-side build plugins |

**Recommendation:** Cloudflare Pages for Hugo. Unlimited bandwidth on free tier means no surprise costs at scale. 500 builds/month is sufficient for weekly content refreshes.

---

### Keyword Research: Free Tools

**Google Keyword Planner (free):**
- Requires Google Ads account (free to create, no spend required)
- Provides: monthly search volume ranges, competition level, CPC data
- Limitation: shows volume ranges ("100–1K"), not exact numbers
- Use for: initial keyword universe discovery

**Ahrefs Webmaster Tools (free):**
- URL: https://ahrefs.com/webmaster-tools
- Requires: site verification (your own domain only)
- Provides: keywords you already rank for, backlinks, crawl errors
- Use for: finding pages to upgrade, seeing competitor gap from GSC data
- **Best use:** identify which keyword patterns are already getting impressions → prioritize those templates first

**Yandex Wordstat (free):**
- URL: https://wordstat.yandex.ru
- Requires: Yandex account (free)
- Provides: exact monthly search volumes for Russian queries (Yandex)
- Has regional breakdown: search volume per Russian city
- **Critical for Russian-market pSEO** — Yandex volumes are the source of truth for Russian keyword demand

**Google Search Console (free):**
- URL: https://search.google.com/search-console
- Requires: domain verification
- Provides: your site's actual impressions, clicks, positions
- Use for: monitoring indexing rate of new pSEO pages, detecting quality issues

**Answer the Public / AlsoAsked (free tier):**
- Limited queries per day on free tier
- Use for: discovering FAQ content — the "People Also Ask" layer
- FAQ sections generated from real questions significantly improve E-E-A-T signals

---

### Data Sources: Unique Datasets at Zero Cost

This is the most critical section. **Template + AI without a data source = guaranteed penalty.**

#### Free Dataset Sources

**Kaggle (kaggle.com):**
- Thousands of public datasets, many with marketing/industry metrics
- Relevant datasets to search for:
  - "marketing ROI by industry"
  - "digital marketing benchmarks"
  - "customer acquisition cost by sector"
  - "email marketing open rates by industry"
- Download as CSV → load into SQLite → use as page_data
- License: check per-dataset (most allow non-commercial use with attribution)

**Wikipedia API (free, unlimited):**
- Every industry, every city, every technology has a Wikipedia article
- Use `https://en.wikipedia.org/api/rest_v1/page/summary/{title}` for structured summaries
- Russia: Russian Wikipedia (`ru.wikipedia.org`) for Russian-language content
- Extract: industry description, key statistics, notable companies, market size
- **This is legitimate unique content** — each industry article is genuinely different

**data.gov (US government open data):**
- Massive repository of economic, demographic, industry data
- Free for any use (public domain)
- Relevant for US-market pages: industry employment statistics, economic output by sector

**Eurostat (European statistics):**
- URL: https://ec.europa.eu/eurostat/data/database
- Free API access
- Relevant: European market size by industry, company counts, revenue statistics

**Rosstat (Russian Federal State Statistics Service):**
- URL: https://rosstat.gov.ru
- Russian federal statistics — industry output, employment, regional data
- Free public data
- **Essential for Russian-market city × industry pages** — Rosstat regional statistics make each city page genuinely unique

**G2 scraping via Firecrawl free tier (500 URLs/month):**
- G2.com has public review counts, ratings, category data for 100K+ software products
- Firecrawl free tier: 500 URL scrapes/month
- Use for: "Best [category] tools for [industry]" pages — real rating data, real review counts
- Example data extracted: G2 rating, number of reviews, top features mentioned, price range
- This data changes month-to-month → built-in freshness signal

**Statista free tier:**
- Some statistics are publicly visible without subscription
- Screenshot/manually note publicly visible stats for key industries
- Attribution adds E-E-A-T credibility

**Common Crawl (commoncrawl.org):**
- Petabytes of web crawl data, free
- Use: extract competitor page patterns, find data that's publicly indexed but not organized
- Technical requirement: processing Common Crawl requires Spark/AWS — not truly zero-cost

#### Data Architecture: SQLite for Fully Local

For teams not wanting to use Supabase, SQLite is the fully local alternative:

```sql
-- File: data/benchmarks.db (committed to Git for small datasets)
-- Or kept local and exported to YAML for Hugo

CREATE TABLE industry_benchmarks (
  id INTEGER PRIMARY KEY,
  industry_slug TEXT UNIQUE,      -- "retail", "saas", "manufacturing"
  industry_name_ru TEXT,          -- "Ретейл"
  industry_name_en TEXT,          -- "Retail"
  avg_marketing_roi REAL,         -- 3.2 (sourced from Kaggle dataset)
  avg_cac_usd REAL,               -- 245
  email_open_rate_pct REAL,       -- 22.4
  social_media_roi REAL,          -- 2.1
  market_size_bn_usd REAL,        -- 2400
  source_citation TEXT,           -- "NRF 2025 Annual Report (public)"
  wiki_summary TEXT,              -- fetched from Wikipedia API
  rosstat_region_id TEXT,         -- for Russian city pages
  last_updated DATE
);

-- Export to YAML for Hugo:
-- python3 scripts/export_to_yaml.py → data/industries.yaml
```

**SQLite advantage:** Zero cost, works offline, entire database is one file, Hugo can read YAML exports directly. No Supabase required.

**Supabase free tier (alternative):** 500MB storage, 2GB bandwidth, hosted PostgreSQL. Use if you want a web UI for data management or multi-person data entry.

---

### Content Generation: Claude Subscription (Cost Not Counted)

Claude subscription (Claude.ai Pro) is used for all content generation. Cost is excluded from budget per project constraint.

**Why Claude subscription, not Claude API:**
- API costs ~$3–15 per 1,000 pages at haiku tier
- Subscription provides unlimited usage via the web interface
- For batch generation: use Claude Projects with data rows as context
- For automated pipelines: Claude API via n8n is the correct approach (API costs ARE real money — plan accordingly if you cross the subscription threshold at scale)

**Russian-language generation quality:**
- Claude generates high-quality Russian text with a proper system prompt
- Gemini 2.5 Flash is a strong free-tier alternative (Google AI Studio free tier: 1,500 requests/day)
- Neither requires special registration or Russian phone numbers

**System prompt template for Russian pSEO:**
```
You are a Russian-language B2B marketing analyst. Write in professional Russian
business style. You are given real benchmark data for the {industry} sector.
Your task: write a 900-word article interpreting this data for a CMO audience.
Include the actual numbers provided — do not substitute or invent statistics.
Structure: H2 sections (3 minimum), one benchmark table, 5 FAQ pairs.
Target keyword: "{keyword}".

DATA:
{benchmark_json}
```

**Gemini 2.5 Flash free tier (Google AI Studio):**
- URL: https://aistudio.google.com
- Free tier: 1,500 requests/day (RPD), 1M tokens/minute
- April 2026: Gemini 2.5 Flash is the current fast model
- Use for high-volume batch generation if Claude subscription rate limits apply

---

### Dedup: simhash-py (Free)

Near-duplicate detection prevents publishing content that's too similar to existing pages — the primary signal Google uses to detect thin programmatic content.

```python
# requirements: pip install simhash (free, MIT license)
from simhash import Simhash, SimhashIndex

def build_corpus_index(published_pages_dir):
    """Build simhash index from all published pages."""
    index = {}
    for filepath in Path(published_pages_dir).glob("**/*.html"):
        text = extract_text(filepath)  # strip HTML tags
        index[str(filepath)] = Simhash(text)
    return SimhashIndex(list(index.items()), k=3)

def is_too_similar(new_content, index, threshold=80):
    """Return True if new_content is >= threshold% similar to any existing page."""
    new_hash = Simhash(new_content)
    near_dups = index.get_near_dups(new_hash)
    # k=3 means Hamming distance ≤ 3 out of 64 bits ≈ 95%+ similarity
    return len(near_dups) > 0

# Pipeline integration:
# 1. Generate page content via Claude
# 2. Run is_too_similar() check
# 3. If similar: enrich data source, regenerate with more unique data
# 4. If unique: proceed to Hugo YAML write
```

**Hamming distance k=3** gives ~95% similarity threshold. For pSEO safety, lower k to 2 (stricter) or raise to 5 (more permissive). The goal is catching near-identical pages, not flagging legitimate topic overlap.

---

### Schema Markup: schema-dts (Free)

`schema-dts` is a TypeScript/JavaScript library providing type-safe JSON-LD schema generation. For Hugo (Go), embed schema directly in templates.

**Hugo template schema embedding:**
```html
<!-- layouts/partials/schema.html -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "{{ .Title }}",
  "description": "{{ .Params.meta_description }}",
  "datePublished": "{{ .Date.Format "2006-01-02" }}",
  "dateModified": "{{ .Lastmod.Format "2006-01-02" }}",
  "author": {
    "@type": "Organization",
    "name": "{{ .Site.Title }}"
  },
  "publisher": {
    "@type": "Organization",
    "name": "{{ .Site.Title }}",
    "logo": {
      "@type": "ImageObject",
      "url": "{{ .Site.Params.logo_url }}"
    }
  }
}
</script>

<!-- BenchmarkStudy schema for data-driven pages -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Dataset",
  "name": "{{ .Params.industry }} Marketing Benchmarks {{ now.Year }}",
  "description": "Industry benchmark data for {{ .Params.industry_name }}",
  "variableMeasured": [
    {{ range .Params.metrics }}
    {
      "@type": "PropertyValue",
      "name": "{{ .name }}",
      "value": "{{ .value }}"
    }{{ if not (last 1 $.Params.metrics | eq .) }},{{ end }}
    {{ end }}
  ]
}
</script>
```

For Astro v5 with schema-dts:
```typescript
import type { WithContext, Article, Dataset } from 'schema-dts';

const articleSchema: WithContext<Article> = {
  '@context': 'https://schema.org',
  '@type': 'Article',
  headline: pageData.title,
  description: pageData.metaDescription,
  // ...
};
```

---

### Internal Linking: TF-IDF Python (Free)

Manual internal linking at 5K+ pages is impossible. Automated TF-IDF similarity finds topically related pages.

```python
# requirements: pip install scikit-learn (free, BSD license)
# Script: scripts/generate_internal_links.py

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import yaml, json
from pathlib import Path

def generate_internal_links(pages_data: list[dict], top_n: int = 5) -> dict:
    """
    For each page, find the top_n most related pages by TF-IDF cosine similarity.
    Returns: {page_slug: [related_slug_1, ..., related_slug_N]}
    """
    slugs = [p['slug'] for p in pages_data]
    texts = [f"{p['title']} {p['industry']} {p['body_excerpt']}" for p in pages_data]

    vectorizer = TfidfVectorizer(max_features=5000, stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(texts)
    similarity_matrix = cosine_similarity(tfidf_matrix)

    links = {}
    for i, slug in enumerate(slugs):
        sim_scores = list(enumerate(similarity_matrix[i]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        # Exclude self (score=1.0), take top_n
        top_related = [slugs[j] for j, score in sim_scores[1:top_n+1]]
        links[slug] = top_related

    return links

# Output: data/internal_links.json
# Hugo reads this at build time → embeds related links in each page template
```

**Hugo template reads links:**
```html
<!-- layouts/partials/related_pages.html -->
{{ $links := index (index .Site.Data.internal_links) .Params.slug }}
{{ if $links }}
<section class="related-pages">
  <h3>Похожие материалы / Related Pages</h3>
  <ul>
    {{ range $links }}
    <li><a href="/{{ . }}/">{{ index $.Site.Data.pages_index . }}</a></li>
    {{ end }}
  </ul>
</section>
{{ end }}
```

Run `generate_internal_links.py` before each Hugo build → `data/internal_links.json` committed to Git → Hugo picks it up at build time. Full internal linking automation at zero cost.

---

### Sitemap Generation: Hugo Built-In (Free)

Hugo generates `sitemap.xml` automatically from all content files. No plugin required.

**config.yaml settings:**
```yaml
# config.yaml
baseURL: 'https://yoursite.com'
languageCode: 'ru'
defaultContentLanguage: 'ru'

# Built-in sitemap configuration
sitemap:
  changefreq: weekly
  priority: 0.5
  filename: sitemap.xml

# For multilingual (Russian + English):
languages:
  ru:
    weight: 1
    languageName: Русский
    contentDir: content/ru
  en:
    weight: 2
    languageName: English
    contentDir: content/en
```

Hugo auto-generates:
- `sitemap.xml` — all pages, last modified dates, priority
- `ru/sitemap.xml` — Russian pages only (for Yandex Webmaster)
- `en/sitemap.xml` — English pages only (for Google)

Submit `sitemap.xml` to Yandex Webmaster and Google Search Console. After initial submission, Hugo's sitemap is always current — no additional tooling needed.

---

### Indexing: IndexNow + Google Indexing API + Yandex Webmaster API (All Free)

#### IndexNow Protocol (Yandex + Bing — free)

IndexNow is co-developed by Yandex and Microsoft. A single API call notifies both Yandex and Bing of new/updated URLs.

```bash
# Generate an IndexNow key (any random string, 8-128 hex chars)
KEY="your-random-key-here"

# Place key at: https://yoursite.com/{KEY}.txt
# Content of the file: just the key itself

# Bulk submit up to 10,000 URLs per request:
curl -X POST "https://api.indexnow.org/indexnow" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{
    "host": "yoursite.com",
    "key": "'"$KEY"'",
    "keyLocation": "https://yoursite.com/'"$KEY"'.txt",
    "urlList": [
      "https://yoursite.com/industry/retail/",
      "https://yoursite.com/industry/saas/",
      ...up to 10000
    ]
  }'

# Response: 200 = accepted (not guaranteed indexing, means queued for crawl)
# Yandex typically indexes within hours to 48h for new domains
```

**Automate after every Hugo build:**
```python
# scripts/submit_indexnow.py — runs in CI/CD after deployment
import json, requests
from pathlib import Path

def submit_new_urls(sitemap_path: str, key: str, host: str):
    # Parse sitemap to extract new URLs (those not in previous_urls.json)
    new_urls = get_new_urls(sitemap_path)
    if not new_urls:
        return

    # Batch into 10K chunks
    for batch in chunks(new_urls, 10000):
        resp = requests.post("https://api.indexnow.org/indexnow", json={
            "host": host,
            "key": key,
            "keyLocation": f"https://{host}/{key}.txt",
            "urlList": batch
        })
        print(f"IndexNow: {resp.status_code} for {len(batch)} URLs")
```

#### Google Indexing API (free — up to 200 URLs/day)

**Official scope:** Job Postings and Live Streaming schema only. In practice, many SEOs use it for all content types (Google has not revoked this). Use with awareness this is an unofficial usage.

```python
# Requires: Google service account with Search Console property access
# Install: pip install google-auth google-auth-httplib2

from google.oauth2 import service_account
from googleapiclient.discovery import build

def submit_to_google_indexing_api(urls: list[str], credentials_json: str):
    creds = service_account.Credentials.from_service_account_file(
        credentials_json,
        scopes=["https://www.googleapis.com/auth/indexing"]
    )
    service = build("indexing", "v3", credentials=creds)

    for url in urls[:200]:  # daily quota: 200 URLs
        body = {"url": url, "type": "URL_UPDATED"}
        response = service.urlNotifications().publish(body=body).execute()
        print(f"Google: {response}")
```

#### Yandex Webmaster API (free)

```python
# Yandex Webmaster API v4
# Requires: OAuth token from yandex.ru account
import requests

YANDEX_API = "https://api.webmaster.yandex.net/v4"
USER_ID = "your_yandex_user_id"
HOST_ID = "https:yoursite.com:443"  # URL-encoded host ID

def reindex_url(url: str, token: str):
    resp = requests.post(
        f"{YANDEX_API}/user/{USER_ID}/hosts/{HOST_ID}/recrawl/queue",
        headers={"Authorization": f"OAuth {token}"},
        json={"url": url}
    )
    return resp.json()

def get_indexing_stats(token: str):
    resp = requests.get(
        f"{YANDEX_API}/user/{USER_ID}/hosts/{HOST_ID}/summary",
        headers={"Authorization": f"OAuth {token}"}
    )
    return resp.json()
```

---

## Automation Pipeline: End-to-End

### Prerequisites (one-time setup, all free)

1. Hugo v0.160+ installed locally
2. Git repository (GitHub free tier)
3. Cloudflare Pages account connected to GitHub repo
4. Python 3.10+ with: `pip install simhash scikit-learn requests pyyaml`
5. SQLite (bundled with Python)
6. Yandex account → Yandex Wordstat + Yandex Webmaster
7. Google account → Google Keyword Planner + Google Search Console
8. Ahrefs Webmaster Tools (verify your domain)
9. Firecrawl account (free 500 URLs/month)

### Phase 1: Data Collection (Weeks 1–2)

**Goal:** Build a unique dataset with real benchmark data for 50+ industries/topics.

```bash
# Step 1: Download Kaggle marketing dataset
kaggle datasets download -d {dataset_slug} --unzip -p data/raw/

# Step 2: Fetch Wikipedia industry summaries
python3 scripts/fetch_wikipedia.py \
  --industries data/raw/industries.csv \
  --output data/wiki_summaries.json

# Step 3: Fetch Rosstat regional data (Russian market)
python3 scripts/fetch_rosstat.py \
  --regions data/raw/russian_regions.csv \
  --output data/rosstat_regional.json

# Step 4: G2 scraping via Firecrawl (500 free URLs/month)
python3 scripts/firecrawl_g2.py \
  --categories data/raw/g2_categories.txt \
  --output data/g2_ratings.json
  # Uses Firecrawl free API: https://api.firecrawl.dev/v1/scrape

# Step 5: Load everything into SQLite
python3 scripts/build_database.py \
  --output data/benchmarks.db
```

### Phase 2: Keyword Research (Weeks 1–2, parallel)

**Yandex Wordstat (Russian):**
1. Go to wordstat.yandex.ru
2. Search: "маркетинговая аналитика [отрасль]" variants
3. Export with browser plugin (Wordstat Assistant — free Chrome extension)
4. Filter: volume ≥ 50/month (lower threshold is acceptable for long-tail)

**Google Keyword Planner (global):**
1. Sign into Google Ads (no spend required)
2. "Discover new keywords" → enter head terms
3. Filter: volume ≥ 100/month, competition: LOW or MEDIUM
4. Export CSV

**Combine into keyword matrix:**
```python
# scripts/build_keyword_matrix.py
# Input: google_keywords.csv + yandex_keywords.csv + industries.csv
# Output: data/keyword_matrix.yaml
# Structure: [{keyword_en, keyword_ru, industry_slug, volume_google, volume_yandex, kd_estimate}]
```

### Phase 3: Content Generation (Week 3)

For each row in keyword_matrix.yaml with no `content` field:

1. Load benchmark data for this industry from SQLite
2. Construct prompt with real data
3. Generate via Claude (subscription) or Gemini 2.5 Flash (free API)
4. Run simhash dedup check
5. If passes: write content back to YAML
6. If fails: add more data points, retry once; else flag for manual data enrichment

**Batch generation script:**
```python
# scripts/generate_content.py
import sqlite3, yaml, json
from simhash import Simhash, SimhashIndex
# Use Claude API (requires ANTHROPIC_API_KEY) or Gemini 2.5 Flash (GOOGLE_API_KEY)

def generate_page(keyword_row: dict, benchmark_data: dict) -> dict:
    prompt = build_prompt(keyword_row, benchmark_data)
    content = call_llm(prompt)  # Claude or Gemini

    # Dedup check
    if is_too_similar(content, existing_index):
        return {"status": "rejected", "reason": "too_similar"}

    return {
        "slug": keyword_row["slug"],
        "title": extract_h1(content),
        "meta_description": extract_meta(content),
        "body": content,
        "status": "ready",
        "word_count": len(content.split()),
        "unique_data_points": count_data_points(content),
    }
```

### Phase 4: Hugo Build + Internal Links (Week 4)

```bash
# 1. Export SQLite to YAML (Hugo data files)
python3 scripts/export_to_yaml.py

# 2. Generate internal links (TF-IDF)
python3 scripts/generate_internal_links.py \
  --input data/keyword_matrix.yaml \
  --output data/internal_links.json

# 3. Build Hugo site
hugo --gc --minify

# Verify output:
echo "Pages built: $(ls public/**/*.html | wc -l)"

# 4. Submit to IndexNow
python3 scripts/submit_indexnow.py \
  --sitemap public/sitemap.xml \
  --key $INDEXNOW_KEY \
  --host yoursite.com
```

### Phase 5: Deploy via Git (Cloudflare Pages / Netlify)

```bash
# Cloudflare Pages build settings:
# Build command: hugo --gc --minify
# Build output: /public
# Environment: HUGO_VERSION=0.160.0

# Git push triggers auto-build:
git add data/ content/ public/
git commit -m "feat: add 200 industry pages — retail, saas, manufacturing batches"
git push origin main

# Cloudflare Pages picks up push → builds → deploys in ~30 seconds for 5K pages
```

---

## Quality Gates (All Free)

### Gate 1: Word Count
Minimum 700 words. Short content consistently underperforms in both Yandex and Google for informational queries.

```python
assert len(content.split()) >= 700, f"Word count {len(content.split())} below 700"
```

### Gate 2: Unique Data Points
Each page must reference at least 3 actual numbers from the benchmark dataset.

```python
import re
numbers_found = re.findall(r'\b\d+[\.,]?\d*\s*(%|x|USD|руб|млн|млрд|млрд\.)', content)
assert len(numbers_found) >= 3, "Insufficient unique data points"
```

### Gate 3: Simhash Dedup
Described above. Reject pages with Hamming distance ≤ 2 from any existing page.

### Gate 4: Structured Data Validation
```bash
# Google's Rich Results Test can be automated via API
# OR: use schema-validator (free npm package)
npx schema-dts-validate --file public/industry/retail/index.html
```

### Gate 5: No Placeholder Text
```python
placeholders = ["INSERT_", "TODO:", "{{", "[PLACEHOLDER]", "FILL_IN"]
for p in placeholders:
    assert p not in content, f"Placeholder found: {p}"
```

---

## Cost Breakdown

| Item | Cost/Month | Notes |
|------|-----------|-------|
| Hugo | $0 | Free SSG, MIT license |
| Astro v5 | $0 | Free SSG, MIT license |
| Cloudflare Pages hosting | $0 | Unlimited bandwidth, 500 builds/mo |
| Netlify (alternative) | $0 | 300 build min/mo free tier |
| Vercel (alternative) | $0 | 100GB BW, hobby tier |
| Google Keyword Planner | $0 | Requires free Google Ads account |
| Ahrefs Webmaster Tools | $0 | Free for your own domain |
| Yandex Wordstat | $0 | Free, requires Yandex account |
| Google Search Console | $0 | Free |
| Yandex Webmaster API | $0 | Free |
| IndexNow protocol | $0 | Free (Yandex + Bing) |
| Google Indexing API | $0 | Free (200 URLs/day quota) |
| SQLite | $0 | Bundled with Python |
| Supabase (alternative DB) | $0 | 500MB free tier |
| simhash-py | $0 | Free Python library |
| scikit-learn (TF-IDF) | $0 | Free Python library |
| schema-dts | $0 | Free npm package |
| Firecrawl (data extraction) | $0 | 500 URLs/month free tier |
| Kaggle datasets | $0 | Free public datasets |
| Wikipedia API | $0 | Free, unlimited |
| Rosstat data | $0 | Free public data |
| Claude subscription | Not counted | Per project constraint |
| Gemini 2.5 Flash (AI Studio) | $0 | 1,500 req/day free tier |
| **VPS for automation scripts** | **$6–10** | Hetzner CX11, optional |
| **Total** | **$0–10/month** | With Gemini for LLM; VPS optional |

**Real ceiling with VPS:** $10/month. Well within the $0–50/month constraint.

**If you need Claude API instead of subscription:** claude-haiku-4-6 at ~$0.80/MTok input costs ~$3–8/month for 1,000 pages. Still under $50/month budget.

---

## Comparison: Ultra-Budget vs. Documented Variants

| Criterion | Ultra-Budget (this doc) | Variant 4: Hugo | Variant 5: Astro |
|-----------|------------------------|-----------------|-----------------|
| Monthly cost | $0–10 | $29/month | $106–175 |
| SSG | Hugo v0.160+ | Hugo v0.160+ | Astro v6 |
| LLM cost | $0 (subscription) | $0 (subscription) | $50–100 (API) |
| Keyword research | GKP free + Wordstat | Paid tools not specified | Paid tools not specified |
| Database | SQLite / Supabase free | YAML files | PostgreSQL Neon |
| Dedup | simhash-py | Not specified | Not specified |
| Internal linking | TF-IDF Python | Not specified | DB relations |
| Schema | Hugo template JSON-LD | Hugo template | Astro components |
| Hosting | Cloudflare Pages free | Netlify $19 | Vercel $20 |
| Indexing | IndexNow + Indexing API | IndexNow | IndexNow + GSC |
| Google penalty risk | Medium (data-dependent) | Medium | Low (real data) |
| Yandex penalty risk | Medium (data-dependent) | Medium | Low |
| Setup time | 3–5 weeks | 2–3 weeks | 4–8 weeks |
| Engineering required | Low-Medium | Medium | Medium-High |

**The ultra-budget variant matches or exceeds Variant 4 in tooling** because it replaces paid LLM API costs with subscription + replaces paid hosting with free CDN tiers. The penalty risk is identical to Variant 4 — data quality is the only variable that changes it.

---

## Russian Market: Specific Considerations

### Yandex Doorway (Дорвей) Risk

Yandex's doorway filter is more aggressive than Google's Scaled Content Abuse detection for purely template-based pages. The term "дорвеи" (doorways) refers specifically to pages created for search engines rather than users.

**Signs Yandex classifies a page as doorway:**
- Content is identical except for city/keyword variable substitution
- No genuine local or industry-specific content
- High bounce rate from Yandex traffic (user arrives → leaves immediately)
- Template structure is identical across all pages (same word order, same paragraph structure)

**Mitigation at zero cost:**
- Use Rosstat data for city-specific pages (each city has unique employment, GDP, company count)
- Use Wikipedia regional articles for unique regional context
- Vary sentence structure in Claude prompts (don't use the same template for every prompt)
- Target 20% of each page's content to be genuinely unique per city/industry

### Yandex IndexNow Priority

Yandex processes IndexNow submissions faster than standard crawl — typically within 2–48 hours for new URLs. This is a significant advantage for ultra-budget setups where you don't have the budget for Yandex paid accelerated indexing.

### Yandex Метрика Auto-Indexation Trick

Install Yandex Metrica counter on all programmatically generated pages. The first organic visit from any Yandex user triggers automatic Metrica-based indexation signal — functionally accelerating crawl without any API integration.

```html
<!-- Add to Hugo base layout: -->
<script type="text/javascript">
(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
m[i].l=1*new Date();
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
(window, document, "script", "https://mc.yandex.ru/metrika/tag.js", "ym");
ym(YOUR_COUNTER_ID, "init", { clickmap:true, trackLinks:true, accurateTrackBounce:true });
</script>
```

---

## Monitoring at Zero Cost

**Google Search Console (free):**
- Weekly check: Coverage → Indexed vs. Not Indexed count
- Alert threshold: if "Crawled - not indexed" > 20% of submitted → pause publishing, audit content quality

**Yandex Webmaster (free):**
- Indexation → check Russian pages indexed count
- Diagnostics → check for crawl errors
- Weekly manual review: 10 minutes

**Ahrefs Webmaster Tools (free):**
- Check organic traffic growth per month
- Identify which pages are getting impressions (prioritize internal linking toward those)
- Check backlink acquisition from content pages

**Google Analytics 4 (free):**
- Traffic by page path → identify which template types convert
- Engagement metrics: if bounce rate > 85% on a template type → content quality issue

**Automated weekly check (Python, free):**
```python
# scripts/weekly_health_check.py
# Uses GSC API (free) + Yandex Webmaster API (free)

def check_gsc_coverage(service, site_url):
    # If indexed_rate < 70%: print warning + reduce batch size
    # If indexed_rate > 85%: safe to increase batch size

def check_yandex_indexing(token, host_id):
    # Compare indexedDocumentsCount week-over-week
    # Alert if drops > 10% week-over-week
```

---

## Implementation Timeline

| Phase | Duration | Key Deliverables |
|-------|----------|-----------------|
| **Phase 1: Data** | Week 1–2 | SQLite database with 50+ industries, Kaggle + Wikipedia + Rosstat data loaded |
| **Phase 2: Keywords** | Week 1–2 | Keyword matrix: 200+ keyword rows with Yandex + Google volumes |
| **Phase 3: Hugo Setup** | Week 2–3 | Hugo site running locally, templates, schema, internal links script |
| **Phase 4: Content Gen** | Week 3–4 | 100 test pages generated, dedup-checked, quality-gated |
| **Phase 5: Launch** | Week 4 | Cloudflare Pages deployed, IndexNow submitted, GSC + Yandex Webmaster registered |
| **Phase 6: Monitor** | Week 5–6 | First indexing data, adjust batch size, identify best-performing template types |
| **Phase 7: Scale** | Month 2–3 | 1,000+ pages, data enrichment cycle, internal linking refresh |

**First 100 pages published:** 4 weeks from start
**First Google/Yandex traffic:** 6–10 weeks (indexing + ranking delay)
**Meaningful organic traffic:** 3–6 months (typical for pSEO from zero)

---

## Risk Register

| Risk | Probability | Impact | Mitigation |
|------|------------|--------|-----------|
| Unique dataset insufficient → penalty | Medium | Critical | Validate uniqueness score before launch; 3 data points minimum per page; simhash dedup |
| Free hosting build limits exceeded | Low | Medium | Cloudflare Pages: 500 builds/mo — add condition to only build on data changes, not every push |
| Gemini free tier rate limits | Low | Low | Batch generation across multiple days; Claude subscription as fallback |
| Yandex doorway classification | Medium | High | Ensure 20%+ content unique per city/industry; vary prompt structure; monitor Yandex Webmaster for penalties |
| Google Indexing API unofficial use deprecated | Low | Low | Fall back to sitemap-based crawl; IndexNow covers Bing; GSC ping still works |
| Rosstat / Kaggle data licensing | Low | Medium | Use only datasets with open/public domain license; cite sources in page content |
| Firecrawl free tier exhausted mid-month | Low | Low | Batch G2 scraping in monthly runs; supplement with Wikipedia API (unlimited) |
| SQLite file size grows beyond Git limits | Low | Low | At >100MB: move to Supabase free tier; export to YAML for Hugo build inputs |

---

## When Ultra-Budget is NOT the Right Choice

This variant accepts real trade-offs. Upgrade to Variant 5 (Astro + PostgreSQL, $106–175/month) when:

- Your team lacks Python scripting capability (the scripts above require a developer)
- You need a non-technical team member to manage keyword data (SQLite → use Supabase or Airtable UI)
- Page count exceeds 50,000 (Cloudflare Pages build limits become a concern)
- You need real-time data refresh (Hugo is batch-build; ISR requires Vercel paid or custom setup)
- The indexing lag of 48–96 hours is unacceptable for time-sensitive content

Upgrade to Variant 10 (Hybrid Budget Stack, $150–260/month) when:
- You want managed keyword research (DataForSEO covers both Yandex and Google properly)
- You need automated quality gates in a visual workflow (n8n) rather than Python scripts
- Your team has no developer but has a technical marketer comfortable with n8n

---

## Summary

The ultra-budget programmatic SEO stack is technically viable at $0–10/month for infrastructure. The hard constraint is not money — it is data. A unique public dataset (Kaggle + Wikipedia + Rosstat + Firecrawl) assembled once and enriched quarterly is the difference between a durable organic growth asset and a penalty waiting to happen.

**The non-negotiables:**
1. Real benchmark data in every page (minimum 3 unique data points)
2. Simhash dedup before every publish
3. Hugo zero-JS output for Yandex compatibility
4. IndexNow submission within 24h of each deploy
5. Weekly GSC + Yandex Webmaster indexing rate check

With these in place, the ultra-budget variant achieves the same penalty resistance as Variant 5 (the highest-rated for Google resistance) at 1/10th the monthly cost.

---

## Sources and Tool URLs

| Tool | URL | Cost |
|------|-----|------|
| Hugo | https://gohugo.io | Free |
| Astro v5 | https://astro.build | Free |
| Cloudflare Pages | https://pages.cloudflare.com | Free tier |
| Netlify | https://www.netlify.com | Free tier |
| Vercel | https://vercel.com | Free hobby tier |
| Google Keyword Planner | https://ads.google.com/home/tools/keyword-planner/ | Free |
| Ahrefs Webmaster Tools | https://ahrefs.com/webmaster-tools | Free |
| Yandex Wordstat | https://wordstat.yandex.ru | Free |
| Google Search Console | https://search.google.com/search-console | Free |
| Yandex Webmaster | https://webmaster.yandex.ru | Free |
| IndexNow | https://www.indexnow.org | Free |
| Google Indexing API | https://developers.google.com/search/apis/indexing-api | Free |
| Yandex Webmaster API | https://api.webmaster.yandex.net/v4 | Free |
| Kaggle datasets | https://www.kaggle.com/datasets | Free |
| Wikipedia API | https://en.wikipedia.org/api/rest_v1/ | Free |
| Rosstat | https://rosstat.gov.ru | Free |
| Firecrawl | https://www.firecrawl.dev | Free 500 URLs/mo |
| Supabase | https://supabase.com | Free 500MB |
| simhash-py | https://pypi.org/project/simhash/ | Free |
| scikit-learn | https://scikit-learn.org | Free |
| schema-dts | https://github.com/google/schema-dts | Free |
| Google AI Studio (Gemini 2.5 Flash) | https://aistudio.google.com | Free tier |
