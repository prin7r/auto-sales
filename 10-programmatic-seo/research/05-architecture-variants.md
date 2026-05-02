# Programmatic SEO — 10 Architecture Variants

**Context:** B2B marketing analytics company, Russian + global markets  
**Date:** April 2026  
**Scope:** Mass automated page generation targeting long-tail search traffic on Yandex + Google

---

## Variant 1: Minimal — Google Sheets + WordPress AI Factory (n8n)

### Description
The simplest viable pSEO stack. A Google Sheet acts as the keyword database; n8n reads rows, generates content via AI, and publishes directly to WordPress. Zero infrastructure beyond a WordPress site and an n8n instance.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  DATA LAYER                                                 │
│  Google Sheets                                              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Row | Keyword         | Industry  | Status          │   │
│  │ 1   | marketing ROI  | retail    | pending         │   │
│  │ 2   | analytics tool | SaaS      | published       │   │
│  │ ...                                                 │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                    │ (read pending rows)
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  n8n WORKFLOW (scheduled: 4× per day)                       │
│                                                             │
│  1. Read pending rows from Sheets                           │
│  2. Split in batches (N=5 per run)                         │
│  3. AI model (gpt-4.1-mini / claude-haiku-4-6) → generate:  │
│     - H1 title                                              │
│     - Meta description (155 chars)                          │
│     - Article body (HTML, 800–1200 words)                   │
│     - FAQ section (5 Q&A pairs)                             │
│  4. DALL-E 3 / gpt-image-1 → featured image                 │
│  5. WordPress REST API → Create Post (status: publish)      │
│  6. Sheets → Update row status = "published"                │
│  7. Slack → "Published: [title]"                            │
└─────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  WordPress (hosted on VPS or WP Engine)                     │
│  Rank Math / Yoast SEO plugin                               │
│  Published pages visible to Yandex + Google bots            │
└─────────────────────────────────────────────────────────────┘
                    │
                    ▼
         Google Search Console +
         Yandex Webmaster Tools
         (manual sitemap submission)
```

### Technology Stack
- Google Sheets (keyword database + status tracker)
- n8n (self-hosted or cloud)
- OpenAI gpt-4.1-mini or Claude claude-haiku-4-6 (content generation — 2026 cost-optimized models)
- DALL-E 3 / gpt-image-1 (image generation)
- WordPress REST API (page publishing)
- Rank Math / Yoast SEO (on-page SEO automation)
- Slack (notifications)
- Yandex Webmaster Tools + Google Search Console (manual submission)

### Data Flow
1. Human populates Google Sheet: keyword, industry, page_type, target_word_count
2. n8n reads 5 "pending" rows per run (4× daily = 20 pages/day)
3. AI model generates full page content per keyword
4. DALL-E generates featured image
5. WordPress API creates post as "published" with SEO fields populated
6. Sheets row status updated to "published"
7. Human manually submits sitemap update to GSC + Yandex monthly

### Automation Level
- **Content generation:** 100%
- **Publishing:** 100%
- **Indexing:** 10% (manual sitemap submission)
- **Monitoring:** 0%
- **Internal linking:** 0%
- **Overall: ~55% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| WordPress hosting (WP Engine Starter) | $30 |
| n8n Cloud | $20 |
| AI API (gpt-4.1-mini or claude-haiku-4-6, 200 pages/month) | $15–40 |
| DALL-E 3 / gpt-image-1 images | $10–20 |
| Rank Math Pro | $9 |
| **Total** | **$84–119/month** |

### Complexity
- **Setup time:** 1–2 days
- **Difficulty:** Low — template workflow available on n8n marketplace
- **Maintenance:** 1–2 hours/week (adding keywords to Sheets)

### Pros
- Fastest path from zero to published pSEO pages
- Google Sheets is accessible to non-technical team
- WordPress is Yandex-compatible (server-rendered HTML)
- 200+ pages/month achievable at low cost
- Clear audit trail in Sheets

### Cons
- No automated indexing (manual sitemap submission to Yandex/Google)
- No automated internal linking
- No schema markup
- Content quality depends entirely on prompt quality
- No rank tracking or performance monitoring
- Risk of Google Scaled Content Abuse penalty if content is thin
- **Yandex doorway risk:** Yandex penalizes city/keyword template pages that swap only variable names without unique local content — pages must have genuinely distinct data per city/keyword combination

### Best Suited For
Bootstrapped B2B companies, initial pSEO experiment (50–500 pages), teams with no engineering resources, validating keyword patterns before investing in infrastructure.

---

## Variant 2: Starter — SEOmatic SaaS + WordPress

### Description
Use SEOmatic.ai as a dedicated pSEO platform to handle template management, AI content generation, and WordPress publishing. Adds automated sitemap submission and IndexNow for faster Yandex + Google indexing.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  SEOmatic.ai PLATFORM                                       │
│                                                             │
│  Template Designer                                          │
│  Variables: {{INDUSTRY}}, {{LOCATION}}, {{CHANNEL}}         │
│  → Connects to data source (Google Sheets / Airtable)       │
│                                                             │
│  AI Content Engine                                          │
│  → Fills template variables with AI-generated content       │
│  → Unique text per combination (anti-duplicate)             │
│                                                             │
│  Publishing Pipeline                                        │
│  → WordPress REST API push (batch: 500 pages/run)           │
│  → Auto-sitemap update on publish                           │
│  → IndexNow submission (Yandex + Bing simultaneous)         │
│                                                             │
│  Analytics Dashboard                                        │
│  → Track impressions, clicks, conversions per page          │
└─────────────────────────────────────────────────────────────┘
         │                         │
         ▼                         ▼
   WordPress                 IndexNow API
   (page host)               (Yandex + Bing
                             instant indexing)
         │
         ▼
   Google Search Console
   (manual verification + monitoring)
```

### Technology Stack
- SEOmatic.ai ($49–149/month) — all-in-one pSEO platform
- Google Sheets or Airtable (data source)
- WordPress (CMS, server-rendered for Yandex compatibility)
- IndexNow API (instant submission to Yandex + Bing on publish)
- Google Search Console (monitoring, manual)
- Yandex Webmaster Tools (monitoring, manual)

### Data Flow
1. Human defines keyword matrix: head_term × modifier matrix (e.g., 200 industries × "marketing analytics")
2. SEOmatic reads data source, generates one page per row
3. AI fills template with unique content per combination
4. Pages pushed to WordPress via REST API
5. SEOmatic auto-updates sitemap, triggers IndexNow for each new URL
6. Yandex and Bing receive instant notification of new pages
7. Google: relies on standard sitemap crawl (Google not in IndexNow for Russian market — handled separately)

### Automation Level
- **Content generation:** 95%
- **Publishing:** 100%
- **Indexing (Yandex/Bing):** 90% via IndexNow
- **Indexing (Google):** 40% (sitemap auto-updated, crawl schedule depends on Google)
- **Monitoring:** 30% (SEOmatic dashboard, but no alerts)
- **Overall: ~70% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| SEOmatic.ai (Scale) | $149 |
| WordPress hosting | $30 |
| Airtable (Pro) | $20 |
| **Total** | **$199/month** |

### Complexity
- **Setup time:** 3–5 days
- **Difficulty:** Low — SaaS, no coding required
- **Maintenance:** 2–3 hours/week (keyword matrix management)

### Pros
- End-to-end pSEO in one platform
- IndexNow integration = faster Yandex indexing (critical for Russian market)
- White-label agency option
- Built-in analytics dashboard for page performance
- Supports multiple CMS platforms

### Cons
- $149/month before WordPress hosting
- Content quality depends on SEOmatic's AI quality
- Less customizable than custom-built solution
- No automated rank tracking or SERP monitoring
- Limited internal linking automation

### Best Suited For
Agencies with multiple clients needing pSEO, B2B companies wanting managed pSEO without engineering, 500–5,000 page targets.

---

## Variant 3: Intermediate — Next.js Static Site + Airtable Database + n8n Publisher

### Description
Modern developer-first pSEO stack. Next.js generates static pages at build time from Airtable data. n8n orchestrates content generation (AI fills Airtable records) and triggers site rebuilds. Fast, SEO-optimized, Yandex-compatible (full HTML output).

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│  CONTENT PIPELINE (n8n)                                        │
│                                                                │
│  Weekly: Keyword Expansion Job                                 │
│  Semrush API → New long-tail keywords found                    │
│       │                                                        │
│  Claude AI → Generate page content per keyword:               │
│  - title, meta_description                                     │
│  - body_html (1000–1500 words, structured H2/H3)               │
│  - faq_json (5 Q&A pairs, schema-ready)                        │
│  - internal_links (3 related URLs from existing sitemap)       │
│       │                                                        │
│  Airtable API → Create record in "Pages" table                 │
│       │                                                        │
│  Vercel Deploy Hook → Trigger Next.js rebuild                  │
└────────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────────────────────┐
│  NEXT.JS SITE (hosted on Vercel)                               │
│                                                                │
│  // app/[industry]/[keyword]/page.tsx                          │
│  generateStaticParams() ── reads all Airtable records          │
│                                                                │
│  For each record → generates:                                  │
│  - Static HTML page (pre-rendered, perfect for Yandex)         │
│  - Meta tags (title, description, canonical, og)               │
│  - JSON-LD schema (Article + FAQ schema)                        │
│  - Sitemap entry (auto-generated via next-sitemap)             │
│  - Internal links (from faq_json and related records)          │
└────────────────────────────────────────────────────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
   Google Search          Yandex Webmaster
   Console                Tools
   (GSC API →             (IndexNow via
   indexing monitor)      Vercel plugin)
          │
          ▼
   n8n: Weekly GSC API check
   → Alert if indexing rate < 70%
   → Pause publishing if penalty detected
```

### Technology Stack
- **SSG:** Next.js v16 (App Router, `generateStaticParams`)
- **Database:** Airtable (keyword matrix, content records, page status)
- **AI:** Claude API (claude-sonnet-4-6) for content generation
- **Keyword research:** Semrush API or DataForSEO API
- **Hosting:** Vercel (global CDN, instant deploys)
- **Orchestration:** n8n (content pipeline, monitoring)
- **Indexing:** next-sitemap + IndexNow (Yandex/Bing) + GSC Indexing API (Google)
- **Schema:** JSON-LD manually templated in Next.js components
- **Monitoring:** GSC API + n8n alerts

### Data Flow
1. Human defines keyword matrix: `industries[] × head_terms[] = N pages`
2. n8n weekly job: Semrush API finds new long-tail variations → feeds Airtable
3. n8n: For each new Airtable record → Claude generates full content → writes back to Airtable
4. n8n triggers Vercel deploy hook → Next.js rebuilds all static pages from Airtable data
5. New pages published at `example.com/[industry]/[keyword]/`
6. next-sitemap auto-updates sitemap.xml
7. Vercel IndexNow plugin submits new URLs to Yandex + Bing automatically
8. n8n weekly: GSC API checks indexing coverage → alerts if <70% indexed

### Automation Level
- **Content generation:** 90%
- **Publishing:** 100%
- **Indexing (Yandex/Bing):** 95%
- **Indexing (Google):** 70%
- **Monitoring:** 80%
- **Internal linking:** 60% (automated from related records)
- **Schema markup:** 100% (templated in Next.js components)
- **Overall: ~83% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Vercel Pro | $20 |
| Airtable Pro | $20 |
| n8n cloud | $20 |
| Claude API (500 pages) | $50–100 |
| Semrush (Guru) | $229 |
| **Total** | **$339–389/month** |

### Complexity
- **Setup time:** 2–4 weeks
- **Difficulty:** Medium — requires Next.js development knowledge
- **Maintenance:** 2–3 hours/week

### Pros
- Next.js static HTML is perfectly Yandex-compatible
- Vercel gives enterprise CDN performance at startup cost
- Airtable is non-technical-friendly for keyword management
- IndexNow plugin handles Yandex submission automatically
- Schema markup is baked into every page via template
- ISR enables page updates without full rebuild

### Cons
- Requires Next.js developer for initial setup
- Vercel rebuild time grows with page count (10K pages ≈ 15–30 min)
- Semrush at $229/month is expensive for small teams
- Airtable row limits on lower plans

### Best Suited For
B2B SaaS companies with a front-end developer, 500–50,000 page targets, needing Yandex + Google dual indexing, wanting modern tech stack.

---

## Variant 4: Russian-Market-First — Hugo + Yandex Webmaster + IndexNow Pipeline

### Description
Hugo static site generator (fastest possible build — 10K pages in <1 second) with data-driven page generation from CSV/YAML. Optimized specifically for Yandex crawlability and Russian-language content. Minimal JavaScript for maximum Yandex ranking.

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│  DATA SOURCES                                                  │
│                                                                │
│  data/industries.yaml    data/cities.yaml    data/topics.yaml  │
│  (200 industries)        (100 RU cities)     (50 topics)       │
└───────────────────────────┬────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│  n8n CONTENT GENERATION (weekly)                               │
│                                                                │
│  For each YAML row (empty content field):                      │
│  → Claude API or Gemini 2.5 Flash API                          │
│    → Generate Russian-language content:                         │
│       - заголовок H1 (Russian)                                 │
│       - мета-описание (Russian, 150 chars)                     │
│       - тело статьи (Russian, 800 words)                       │
│       - блок FAQ (Russian, 5 вопросов)                         │
│  → Write content back to YAML file                             │
│  → Git commit → GitHub push → Netlify/VPS deploy trigger        │
└────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌────────────────────────────────────────────────────────────────┐
│  HUGO BUILD                                                    │
│                                                                │
│  layouts/industry/single.html  (Russian template)             │
│  data/ ───────────────────────► content/ pages                 │
│  (YAML data files)             (generated HTML)               │
│                                                                │
│  10,000 pages built in <1 second                               │
│  Pure HTML — zero JavaScript                                   │
│  Built-in multilingual support (ru/en)                         │
│  Auto-generated sitemap.xml (Russian + English sitemaps)       │
└────────────────────────────────────────────────────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
    Yandex Webmaster       Google Search
    IndexNow API           Console Sitemap
    (instant indexing)     (standard crawl)
          │
          ▼
    n8n: Yandex.Metrica API
    → Monitor organic traffic per page type
    → Alert if traffic drop >20%
```

### Technology Stack
- **SSG:** Hugo v0.160+ (Go-based, fastest available)
- **Data:** YAML/CSV files (committed to Git)
- **Russian AI:** Claude API or Gemini 2.5 Flash for Russian-language content (both produce high-quality Russian with proper system prompts)
- **Orchestration:** n8n (content generation, Git commit, deploy trigger)
- **Hosting:** Netlify (free tier) or VPS (Nginx)
- **Indexing:** Yandex IndexNow API + Yandex Webmaster API
- **Analytics:** Yandex.Metrica (primary) + Google Analytics 4

### Data Flow
1. Human defines keyword matrix as YAML files in `data/` directory
2. n8n weekly: reads YAML rows with empty `content` field
3. Claude API / Gemini 2.5 Flash generates Russian-language page content
4. n8n writes content back to YAML files, commits to Git
5. Git push triggers Netlify deploy hook → Hugo builds all pages in <1 second
6. Netlify plugin or n8n HTTP node submits new URLs to Yandex IndexNow API
7. Yandex crawls new pages within hours (IndexNow = priority queue)
8. n8n monitors Yandex.Metrica: if traffic drops → alert

### Automation Level
- **Content generation:** 85% (AI + human prompt engineering)
- **Publishing:** 100% (Git → auto-deploy)
- **Indexing (Yandex):** 95%
- **Indexing (Google):** 50% (standard sitemap)
- **Monitoring:** 70%
- **Overall: ~80% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Netlify (Pro, for build minutes) | $19 |
| n8n self-hosted (VPS) | $10 |
| Claude API subscription (Russian + EN content) | $0 (subscription) |
| **Total** | **$29/month** |

### Complexity
- **Setup time:** 2–3 weeks (Hugo templates + data structure design)
- **Difficulty:** Medium — Hugo templating language (Go templates) has learning curve
- **Maintenance:** 1–2 hours/week

### Pros
- Hugo builds 10K pages in <1 second — fastest SSG available
- Zero JavaScript = maximum Yandex compatibility
- Documented 1M+ page cases — extreme scalability
- Claude and Gemini 2.5 Flash produce high-quality Russian content with appropriate system prompts
- Git-based workflow = full version history and rollback
- Very low cost

### Cons
- Hugo's Go template language has a steep learning curve
- YAML-based data management doesn't scale well beyond 10K rows
- No built-in CMS — non-technical team members cannot manage data
- English content requires separate site or multilingual Hugo setup
- **Yandex doorway risk is highest here:** city/industry variable-swap pages without genuine localized content are flagged as "дорвеи" — each generated page must have unique, non-templated content blocks

### Best Suited For
Russian-market-focused B2B companies, 1,000–1,000,000 page targets, technical team with Go/Hugo experience, prioritizing Yandex indexing speed over CMS convenience.

---

## Variant 5: Data-Rich — Astro + PostgreSQL + Real Benchmark Data

### Description
Enterprise-quality pSEO where each page contains genuine unique data from a PostgreSQL database — industry benchmarks, average metrics, comparison tables — not just AI-generated text. Addresses Google's Scaled Content Abuse detection by having truly unique data per page.

### Architecture Diagram

```
┌────────────────────────────────────────────────────────────────┐
│  DATA ENRICHMENT LAYER                                         │
│                                                                │
│  Internal data sources:                                        │
│  ├── Anonymized customer benchmark data (aggregated)           │
│  ├── Industry survey results                                   │
│  └── Public market research (Statista, G2, Gartner)            │
│                              │                                 │
│                              ▼                                 │
│  PostgreSQL Database                                           │
│  Table: page_data                                              │
│  ┌──────────────┬──────────┬───────────────┬────────────────┐  │
│  │ industry     │ metric   │ avg_value     │ benchmark_data │  │
│  │ retail       │ roi      │ 3.2x          │ {...json}      │  │
│  │ saas         │ cac      │ $245          │ {...json}      │  │
│  └──────────────┴──────────┴───────────────┴────────────────┘  │
└───────────────────────────────┬────────────────────────────────┘
                                │
                                ▼
┌────────────────────────────────────────────────────────────────┐
│  ASTRO SSG (zero JS by default)                                │
│                                                                │
│  src/pages/[industry]/[metric]/index.astro                     │
│                                                                │
│  getStaticPaths() → SQL query: SELECT * FROM page_data         │
│  For each row → render static page with:                        │
│  ├── Real benchmark table (unique per industry)                 │
│  ├── AI-generated analysis (Claude API, called at build time)  │
│  ├── Comparison chart (Recharts, rendered as static SVG)       │
│  ├── Related pages (internal links, from DB relations)          │
│  ├── JSON-LD schema (BenchmarkStudy + Article)                  │
│  └── FAQ section (AI-generated, unique per page)               │
│                                                                │
│  Build: 10K pages in ~60–90 seconds                            │
│  Output: Pure HTML — zero client JS                             │
└────────────────────────────────────────────────────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
     Vercel (CDN)         IndexNow API
     + CDN cache          (Yandex + Bing)
          │
          ▼
    n8n: Weekly GSC + Yandex
    Webmaster monitoring
    → Index rate → alert
    → Traffic trend → alert
```

### Technology Stack
- **SSG:** Astro v6 (zero JS, perfect for Yandex, fastest JS-based SSG)
- **Database:** PostgreSQL (Neon serverless, free tier)
- **AI at build time:** Claude API (content analysis, unique per page)
- **Data enrichment:** Manual data entry + web scraping (Firecrawl / Apify)
- **Hosting:** Vercel (global CDN)
- **Orchestration:** n8n (data enrichment jobs, monitoring)
- **Indexing:** IndexNow (Yandex+Bing) + GSC Indexing API
- **Schema:** JSON-LD in Astro components (BenchmarkStudy, Article, FAQ)

### Data Flow
1. Human team collects/aggregates benchmark data into PostgreSQL (quarterly updates)
2. n8n weekly: scrapes public data sources (Statista, G2 reviews) → enriches PostgreSQL
3. At build time: Astro `getStaticPaths()` fetches all rows from PostgreSQL
4. For each row: unique benchmark table rendered + Claude API generates analysis commentary
5. Full site rebuilds weekly (triggered by n8n after data enrichment)
6. Vercel IndexNow plugin submits all new/changed pages to Yandex + Bing
7. n8n weekly: checks GSC + Yandex Webmaster indexing rates, alerts if <70%

### Automation Level
- **Data collection:** 40% (mix of manual + scraping)
- **Content generation:** 85% (AI analysis + templated data tables)
- **Publishing:** 100%
- **Indexing:** 90%
- **Monitoring:** 80%
- **Schema markup:** 100%
- **Overall: ~80% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Vercel Pro | $20 |
| Neon PostgreSQL (free tier initially) | $0–19 |
| Claude API (build-time calls, 500 pages) | $50–100 |
| n8n cloud | $20 |
| Firecrawl (data enrichment) | $16 |
| **Total** | **$106–175/month** |

### Complexity
- **Setup time:** 4–8 weeks (data architecture + Astro development + data collection)
- **Difficulty:** High — requires full-stack developer + data strategy
- **Maintenance:** 4–6 hours/week (data quality management)

### Pros
- Highest content quality — real unique data per page
- Most resistant to Google Scaled Content Abuse penalties
- Zero JS = excellent Yandex ranking signals
- Benchmark data creates genuine user value and backlink attraction
- Schema markup enables rich results (Google) and structured display (Yandex)

### Cons
- Data collection is the bottleneck — hard to automate fully
- Requires developer expertise (Astro + PostgreSQL)
- Quarterly data refresh needed to keep pages current
- Higher upfront investment in data architecture

### Best Suited For
B2B analytics companies with proprietary benchmark data or access to unique industry datasets, 500–50,000 page targets, teams where content quality is a competitive moat.

---

## Variant 6: Multi-Language — Webflow + Whalesync + AI Translation Pipeline

### Description
Webflow as the no-code CMS with Whalesync for Airtable→Webflow data synchronization. n8n adds a translation layer: Russian pages are auto-generated from English originals via AI translation + localization, enabling simultaneous Yandex + Google coverage.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  AIRTABLE (Master Database)                                     │
│                                                                 │
│  Pages table:                                                   │
│  keyword_en | keyword_ru | content_en | content_ru | status    │
│                                                                 │
│  n8n Job (weekly):                                              │
│  1. Find rows where content_ru is empty                         │
│  2. Claude API: translate + localize content_en to Russian      │
│     (not just translate — adapt for Russian B2B context)        │
│  3. Write content_ru back to Airtable                           │
└────────────────────────┬────────────────────────────────────────┘
                         │ Whalesync (real-time sync)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  WEBFLOW CMS                                                    │
│                                                                 │
│  Collection: Analytics Pages (EN)                               │
│  → Published at: example.com/analytics/[keyword]               │
│                                                                 │
│  Collection: Analytics Pages (RU)                               │
│  → Published at: example.ru/analytics/[keyword]                │
│     OR subdomain: ru.example.com/analytics/[keyword]           │
│     OR directory: example.com/ru/analytics/[keyword]            │
│                                                                 │
│  hreflang tags auto-generated by Webflow                        │
│  Sitemap: separate EN + RU sitemaps                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
              ┌──────────┴──────────┐
              ▼                     ▼
       Google Search          Yandex Webmaster
       Console                IndexNow API
       (EN + RU sitemaps)     (RU pages priority)
              │
              ▼
       n8n: GSC + Yandex
       performance monitoring
       → Alert on indexing drops
```

### Technology Stack
- **CMS:** Webflow ($23–39/month) — visual CMS, server-rendered
- **Data sync:** Whalesync (Airtable ↔ Webflow, real-time)
- **Database:** Airtable (master keyword + content database)
- **AI translation:** Claude API (Russian localization, not just translation)
- **Orchestration:** n8n (translation jobs, monitoring)
- **Indexing:** Webflow native sitemap + IndexNow via n8n HTTP node

### Data Flow
1. Human enters English keywords/content into Airtable
2. n8n detects empty Russian content → Claude localizes to Russian
3. Whalesync syncs Airtable records to Webflow CMS collections (real-time)
4. Webflow publishes new pages automatically (both EN and RU)
5. n8n submits new Russian page URLs to Yandex IndexNow API
6. Webflow auto-generates English sitemap for Google
7. Russian sitemap manually submitted to Yandex Webmaster initially; then automatic via IndexNow

### Automation Level
- **Content generation (EN):** 70% (AI draft + human edit)
- **Localization (RU):** 85% (AI translation + occasional human review)
- **Publishing:** 100% (Whalesync + Webflow auto-publish)
- **Indexing:** 80%
- **Monitoring:** 60%
- **Overall: ~78% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Webflow CMS ($23/mo × 2 sites) | $46 |
| Whalesync (Starter) | $99 |
| Airtable Pro | $20 |
| n8n cloud | $20 |
| Claude API (localization) | $30–60 |
| **Total** | **$215–245/month** |

### Complexity
- **Setup time:** 2–4 weeks
- **Difficulty:** Medium — Webflow learning curve + Whalesync configuration
- **Maintenance:** 3–4 hours/week (content quality oversight)

### Pros
- Webflow is non-developer-friendly for ongoing CMS management
- Simultaneous Yandex (RU) + Google (EN) targeting
- hreflang properly implemented (avoids duplicate content penalties)
- Whalesync eliminates manual data entry
- Webflow server-renders pages (Yandex-compatible)

### Cons
- Webflow CMS has page limits on lower plans
- Russian localization quality depends on Claude's knowledge of Russian B2B context
- Two separate CMS setups to maintain
- Whalesync is an additional cost + dependency

### Best Suited For
B2B companies targeting both Russian and international markets, non-technical marketing teams wanting visual CMS, 200–5,000 page targets per language.

---

## Variant 7: High-Scale — Custom Node.js Service + PostgreSQL + ISR

### Description
Custom-built pSEO engine: a Node.js service manages content generation, a PostgreSQL database stores all page data, and Next.js ISR (Incremental Static Regeneration) serves pages without rebuilds. Can handle 100K+ pages efficiently.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  PSEO ENGINE SERVICE (Node.js, runs on VPS)                      │
│                                                                  │
│  src/                                                            │
│  ├── keyword-discovery.ts   (DataForSEO API → new keyword sets)  │
│  ├── content-generator.ts   (Claude API → page content)          │
│  ├── quality-gate.ts        (word count, unique data check)      │
│  ├── indexing-submitter.ts  (IndexNow + GSC Indexing API)        │
│  ├── monitoring.ts          (GSC API → index rate tracking)      │
│  └── scheduler.ts           (APScheduler-equivalent, cron)       │
│                                                                  │
│  PostgreSQL                                                      │
│  Tables: keywords, pages, indexing_log, performance_data         │
│                                                                  │
│  Quality Gate Rules:                                             │
│  ✓ Word count >= 600                                             │
│  ✓ Unique data fields populated (not template-only)              │
│  ✓ Title uniqueness check (no duplicate H1s)                     │
│  ✓ Meta description length 120–155 chars                         │
│  ✗ Fail → queue for human review                                 │
└─────────────────────────────┬────────────────────────────────────┘
                              │ (reads page_data for rendering)
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│  NEXT.JS APP (ISR — Incremental Static Regeneration)             │
│                                                                  │
│  app/[slug]/page.tsx                                             │
│  → On first request: generates page from PostgreSQL data         │
│  → Caches as static HTML for subsequent requests                 │
│  → Revalidates every 24h (fetches updated data from DB)          │
│  → No full rebuild required — scales to 1M+ pages               │
│                                                                  │
│  Each page includes:                                             │
│  ├── Pre-rendered HTML (Yandex/Google friendly)                  │
│  ├── JSON-LD schema (Article + FAQ + BreadcrumbList)             │
│  ├── Internal links (DB query for related pages)                 │
│  ├── Dynamic sitemap (generated on request, cached)              │
│  └── Open Graph + Twitter Card meta                              │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **SSG/SSR:** Next.js v16 with ISR (no full rebuild for new pages)
- **Database:** PostgreSQL (managed, e.g., Supabase)
- **AI:** Claude API (claude-sonnet-4-6 for content generation)
- **Keyword research:** DataForSEO API
- **Custom service:** Node.js + TypeScript (runs on cron schedule)
- **Hosting:** Vercel (for Next.js) + VPS (for pSEO engine service)
- **Indexing:** IndexNow API + Google Indexing API
- **Monitoring:** GSC API + n8n alert layer

### Data Flow
1. Cron (daily): keyword-discovery.ts queries DataForSEO for new long-tail variations
2. quality-gate.ts validates keyword set against existing pages (no duplicates)
3. content-generator.ts generates page content via Claude API; writes to PostgreSQL
4. Quality gate validates content before marking as "ready"
5. indexing-submitter.ts submits new page URLs to IndexNow (Yandex/Bing) + Google Indexing API
6. Next.js ISR: page is served on first request → cached → revalidates daily from PostgreSQL
7. monitoring.ts weekly: queries GSC API for coverage data → alerts if indexing drops

### Automation Level
- **Keyword discovery:** 90%
- **Content generation:** 90%
- **Quality control:** 80% (automated gates + human review queue)
- **Publishing:** 100% (ISR = on-demand)
- **Indexing:** 90%
- **Monitoring:** 90%
- **Overall: ~90% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Vercel Pro | $20 |
| Supabase PostgreSQL (Pro) | $25 |
| VPS for pSEO engine (Hetzner CX11) | $5 |
| Claude API (1000 pages/month) | $100–200 |
| DataForSEO API | $50–100 |
| **Total** | **$200–350/month** |

### Complexity
- **Setup time:** 6–10 weeks
- **Difficulty:** High — requires full-stack TypeScript engineer
- **Maintenance:** 4–6 hours/week

### Pros
- ISR eliminates rebuild bottleneck — scales to 1M+ pages
- Quality gate prevents thin content from being published
- Full audit trail in PostgreSQL
- Automated keyword discovery reduces manual research work
- Best-in-class automation level short of pure AI agents

### Cons
- Significant engineering investment
- DataForSEO API adds ongoing cost
- ISR caching behavior requires careful configuration
- Complex dependency management

### Best Suited For
B2B companies with dedicated engineering team, 10K–500K page targets, wanting full automation with quality control, long-term pSEO investment.

---

## Variant 8: AI Agent Autonomous — Keytomic / Gracker AI Class

### Description
Deploy a purpose-built autonomous pSEO AI agent that independently discovers opportunities, generates content, publishes pages, monitors rankings, and self-optimizes. Human sets domain and audience; agent executes everything.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│  HUMAN INPUT (one-time setup)                                   │
│  "Company: B2B marketing analytics"                             │
│  "Target: CMOs and marketing directors in Russian + global"     │
│  "Domain: example.com"                                          │
│  "Goal: 10K organic visits/month within 6 months"              │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│  AUTONOMOUS pSEO AGENT (Keytomic.com or Gracker.ai)             │
│                                                                 │
│  Perception Layer:                                              │
│  ├── Crawls competitor sites → maps content gaps                │
│  ├── Queries keyword APIs → finds long-tail opportunities       │
│  ├── Monitors SERP → detects ranking changes                    │
│  └── Monitors Google Updates → adapts strategy                  │
│                                                                 │
│  Content Factory:                                               │
│  ├── Generates page templates per content type                  │
│  ├── Fills with AI content (multiple LLMs)                      │
│  ├── Applies internal linking graph automatically               │
│  ├── Generates schema markup automatically                      │
│  └── Manages content refresh schedule                           │
│                                                                 │
│  Publishing & Indexing:                                         │
│  ├── Pushes to connected CMS (WordPress/Webflow)                │
│  ├── Triggers IndexNow submissions                              │
│  └── Submits to GSC Indexing API                                │
│                                                                 │
│  Monitoring & Optimization:                                     │
│  ├── Tracks ranking per page                                    │
│  ├── Detects underperforming pages → refreshes content          │
│  ├── Reports weekly to human                                    │
│  └── Self-adjusts publishing rate based on indexing success     │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- Keytomic ($99/month) or Gracker AI (custom) — autonomous pSEO agent
- Connected CMS: WordPress (Yandex-compatible) or Webflow
- Platform handles all API integrations internally
- Weekly human review of agent report

### Data Flow
1. Human configures agent with domain, audience, goals
2. Agent autonomously discovers keyword opportunities
3. Agent generates content, optimizes for on-page SEO
4. Agent publishes to CMS and triggers indexing
5. Agent monitors rankings and refreshes underperforming pages
6. Weekly human review: approve/adjust strategy based on agent report

### Automation Level
- **Everything:** 85–95%
- **Human involvement:** Initial setup + weekly strategy review
- **Overall: ~92% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Keytomic ($99) or Gracker AI (custom) | $99–500 |
| WordPress hosting | $30 |
| **Total** | **$129–530/month** |

### Complexity
- **Setup time:** 1–3 days
- **Difficulty:** Low — SaaS configuration
- **Maintenance:** 30 min/week (weekly report review)

### Pros
- Minimum human involvement
- Agent learns from performance and self-optimizes
- Fastest time to first pages (days, not weeks)
- GEO optimization built in (AI search citation visibility)
- No engineering resources needed

### Cons
- Less control over content quality
- "Black box" — limited visibility into decisions
- May not understand Russian market nuances
- Yandex compatibility not guaranteed by all platforms
- Vendor lock-in risk

### Best Suited For
Non-technical founders, time-constrained teams, initial market validation, companies willing to trade control for speed.

---

## Variant 9: Enterprise Multi-Site — Headless CMS + CDN + Full Content Ops

### Description
Enterprise architecture for managing 50K+ pages across multiple languages (Russian + English) with a headless CMS (Contentful or Sanity), a Next.js frontend layer, and a full content operations pipeline with human QA gates.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  CONTENT OPERATIONS                                              │
│                                                                  │
│  Content Strategy Team                                           │
│  → Defines keyword matrix in Contentful (structured content)     │
│  → Reviews AI drafts (5–10% sample review rate)                 │
│  → Manages content taxonomy + internal linking rules             │
│                                                                  │
│  n8n Pipeline (daily):                                           │
│  ├── DataForSEO: new keyword opportunities → Contentful draft    │
│  ├── Claude: content generation → writes to Contentful          │
│  ├── Quality gate: unique fields, word count, topic relevance    │
│  ├── Human review queue (Contentful "Review" status)             │
│  └── Auto-publish approved content                               │
└──────────────────────────────────────────┬───────────────────────┘
                                           │ Contentful API
                                           ▼
┌──────────────────────────────────────────────────────────────────┐
│  NEXT.JS FRONTEND (multi-locale)                                 │
│                                                                  │
│  /ru/[category]/[keyword] → Russian Yandex-targeted pages        │
│  /en/[category]/[keyword] → English Google-targeted pages        │
│                                                                  │
│  ISR: revalidate = 3600 (1 hour)                                 │
│  → Contentful Webhooks trigger ISR revalidation on content update │
│                                                                  │
│  Edge CDN: Vercel Edge Network                                   │
│  → Global CDN for EN; Moscow CDN edge for RU (Vercel Russia)     │
└──────────────────────────────────────────────────────────────────┘
                    │
          ┌─────────┴──────────┐
          ▼                    ▼
   Google Search          Yandex Webmaster
   Console (EN)           (RU) + IndexNow
          │
          ▼
   Looker Studio
   (unified performance dashboard)
   → GSC data + Yandex.Metrica data
```

### Technology Stack
- **Headless CMS:** Contentful (Team plan, $300/month) or Sanity (growth plan)
- **Frontend:** Next.js v16, multi-locale, ISR
- **AI:** Claude API (content generation at scale)
- **Keyword research:** DataForSEO API
- **CDN:** Vercel Edge + Russia CDN
- **Pipeline:** n8n (orchestration)
- **Analytics:** Google Looker Studio + Yandex.Metrica
- **Indexing:** GSC Indexing API + Yandex IndexNow + Yandex Webmaster API

### Data Flow
1. n8n daily: DataForSEO keyword discovery → creates draft records in Contentful
2. Claude API fills content fields in Contentful via Content Management API
3. Quality gate automated: word count, uniqueness, field completeness
4. 90% of content auto-approved → status: "Published"
5. 10% flagged for human review → status: "Review"
6. Contentful webhook → triggers Next.js ISR revalidation for specific pages
7. IndexNow plugin submits changed pages to Yandex
8. Monthly: Looker Studio report combining GSC + Metrica data

### Automation Level
- **Keyword discovery:** 90%
- **Content generation:** 90%
- **QA:** 80% automated + 10% human sample
- **Publishing:** 95%
- **Indexing:** 90%
- **Monitoring:** 85%
- **Overall: ~88% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| Contentful Team | $300 |
| Vercel Pro | $20 |
| DataForSEO | $100 |
| Claude API (2000 pages) | $200–400 |
| n8n Pro | $50 |
| **Total** | **$670–870/month** |

### Complexity
- **Setup time:** 8–16 weeks
- **Difficulty:** Very High — requires CMS architect + frontend engineer + content strategist
- **Maintenance:** 8–12 hours/week (content ops team)

### Pros
- Scales to 500K+ pages without architectural changes
- Contentful provides structured content model with validation
- Multi-locale built-in (Russian + English as first-class citizens)
- ISR handles traffic spikes without rebuilds
- Content ops process enables quality at scale

### Cons
- High cost ($670–870/month tooling alone)
- Requires content operations team
- Long implementation timeline
- Contentful's Russian CDN requires additional configuration

### Best Suited For
Enterprise B2B companies, 50K–500K page targets, existing content team, $1M+ annual content budget, operating as a market leader in their space.

---

## Variant 10: Hybrid Budget — n8n + WordPress + DataForSEO + Quality Gate

### Description
The most practical balanced architecture for a growing B2B analytics company. Combines the best of no-code (n8n) and purpose-built tools (DataForSEO for research, WordPress for Yandex compatibility) with an automated quality gate that prevents thin content from publishing.

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────┐
│  KEYWORD DISCOVERY (weekly, n8n)                                  │
│                                                                   │
│  DataForSEO API → find keywords with:                             │
│  ├── Search volume ≥ 100/month (Yandex OR Google)                 │
│  ├── Keyword Difficulty ≤ 40 (winnable for new pages)             │
│  └── Pattern match: "marketing [modifier] [qualifier]"            │
│                │                                                  │
│                ▼                                                  │
│  Google Sheets: append new keywords to "Pending" tab              │
│  Slack: "47 new keyword opportunities found"                      │
└─────────────────────────────────────┬────────────────────────────┘
                                      │
                                      ▼
┌──────────────────────────────────────────────────────────────────┐
│  CONTENT GENERATION + QUALITY GATE (n8n, daily)                   │
│                                                                   │
│  Read 10 pending keywords per run                                 │
│  → Claude API: generate page content                              │
│  → Quality Gate check (Code Node):                                │
│     ✓ word_count >= 700                                           │
│     ✓ unique_data_points >= 3 (stats/examples/tables)             │
│     ✓ title NOT in existing_slugs (no duplicates)                 │
│     ✓ meta_description length 120–155                             │
│     ✗ FAIL → status = "review" → Slack alert                     │
│     ✓ PASS → continue                                             │
│  → Schema generator (Code Node): JSON-LD Article + FAQ            │
│  → Internal link selector: top 3 related pages from Sheets DB     │
│  → WordPress REST API: Create post (published)                    │
│  → Sheets: status = "published" + timestamp                       │
│  → IndexNow: submit new URL to Yandex + Bing                      │
└─────────────────────────────────────┬────────────────────────────┘
                                      │
                                      ▼
┌──────────────────────────────────────────────────────────────────┐
│  MONITORING (weekly, n8n)                                         │
│                                                                   │
│  GSC API: check indexing coverage                                 │
│  → IF indexed_rate < 70% → PAUSE publishing + Slack alert        │
│  → IF indexed_rate >= 70% → double batch size next week           │
│                                                                   │
│  Yandex Webmaster API: check Russian indexing                     │
│  → Log indexing rate per page type to Sheets                      │
│                                                                   │
│  DataForSEO Rank Tracker: weekly SERP position per page           │
│  → Top 10 ranking pages → Slack "Quick Wins" report              │
│  → Pages outside top 50 → queue for content refresh              │
└──────────────────────────────────────────────────────────────────┘
```

### Technology Stack
- **Orchestration:** n8n (self-hosted on VPS)
- **CMS:** WordPress (server-rendered, Yandex-compatible)
- **AI:** Claude API (claude-sonnet-4-6)
- **Keyword research:** DataForSEO API
- **Data management:** Google Sheets (pages database + status tracking)
- **Indexing:** IndexNow API (Yandex + Bing) via n8n HTTP node
- **Monitoring:** GSC API + Yandex Webmaster API + DataForSEO Rank Tracker
- **Alerts:** Slack

### Data Flow
1. Weekly: DataForSEO keyword discovery → 40–60 new opportunities → Sheets
2. Daily: n8n reads 10 pending keywords → Claude generates content → quality gate
3. Pages passing quality gate → WordPress publish + IndexNow submission
4. Pages failing quality gate → flagged in Sheets + Slack alert (human review)
5. Weekly: GSC API checks indexing rate → auto-adjusts publishing speed
6. Weekly: Rank tracking → surfaces top performers and underperformers
7. Monthly: Content refresh queue populated for pages outside top 50

### Automation Level
- **Keyword discovery:** 90%
- **Content generation:** 90%
- **Quality control:** 75% (automated gate + 10% human review on flagged)
- **Publishing:** 100%
- **Indexing:** 90%
- **Monitoring + alerting:** 90%
- **Content refresh:** 50% (automated detection, human-triggered refresh)
- **Overall: ~84% automated**

### Cost Estimate (Monthly)
| Item | Cost |
|------|------|
| n8n self-hosted (VPS $10) | $10 |
| WordPress hosting | $30 |
| Claude API (300 pages/month) | $60–120 |
| DataForSEO API | $50–100 |
| **Total** | **$150–260/month** |

### Complexity
- **Setup time:** 2–4 weeks
- **Difficulty:** Medium — n8n configuration + WordPress setup + API credentials
- **Maintenance:** 2–3 hours/week

### Pros
- Automated quality gate prevents Scaled Content Abuse penalties
- Progressive scaling: indexing success rate drives publishing volume
- DataForSEO covers both Yandex and Google keyword data
- IndexNow covers Yandex + Bing simultaneously
- Modular: can upgrade individual components as needed
- Best cost/automation ratio in this comparison

### Cons
- n8n self-hosted requires some maintenance
- WordPress plugin management (updates, security)
- DataForSEO adds ongoing cost
- No automated internal linking (manual setup needed)
- Google Indexing API requires site verification + special access

### Best Suited For
B2B companies with 1 technical marketer or junior engineer, $15K–$50K/month revenue to invest in organic growth, targeting 500–5,000 pages, operating in Russian + global markets simultaneously.

---

## Summary Comparison Matrix

| Variant | Automation % | Monthly Cost | Setup Time | Pages/Month | Best For |
|---------|-------------|--------------|------------|-------------|----------|
| 1. Sheets + WP + n8n | 55% | $84–119 | 1–2 days | 200–600 | First pSEO experiment |
| 2. SEOmatic SaaS | 70% | $199 | 3–5 days | 500–2000 | No-code agencies |
| 3. Next.js + Airtable | 83% | $339–389 | 2–4 weeks | 100–1000 | Developer-led teams |
| 4. Hugo + Yandex-first | 80% | $49–79 | 2–3 weeks | 1000–100K | Russian market focus |
| 5. Astro + Real Data | 80% | $106–175 | 4–8 weeks | 200–2000 | Unique data advantage |
| 6. Webflow + Multilingual | 78% | $215–245 | 2–4 weeks | 200–2000 | Dual-language teams |
| 7. Custom Node.js + ISR | 90% | $200–350 | 6–10 weeks | 1000–50K | Engineering teams |
| 8. Autonomous AI Agent | 92% | $129–530 | 1–3 days | 500–5000 | Non-technical founders |
| 9. Enterprise Headless | 88% | $670–870 | 8–16 weeks | 5000–50K | Enterprise content ops |
| 10. Hybrid Budget Stack | 84% | $150–260 | 2–4 weeks | 300–3000 | Growing B2B companies |
