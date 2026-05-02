# SEO Automation Templates & Workflow Catalog
**Context:** B2B marketing analytics company — AI-powered SEO content pipelines for Google and Yandex  
**Date:** April 2026  
**Scope:** n8n, Make.com, GitHub repos, process engine automations

---

## Executive Summary

There are 9,000+ automation workflows on n8n.io alone as of April 2026. This report catalogs 16 fully verified templates across all critical SEO pipeline categories: content generation, keyword research, technical audit, backlink monitoring, SERP tracking, schema markup, internal linking, and publishing. All templates support Google; Yandex coverage is available via the Bright Data MCP multi-engine search workflow (workflow 4820) and via custom HTTP nodes targeting the Yandex Webmaster API.

---

## Workflow Index

| # | Name | Platform | Category | Complexity |
|---|------|----------|----------|------------|
| 1 | Automated SEO Content Engine (Claude + Scrapeless) | n8n | Content generation + competitor research | High |
| 2 | Multi-Agent SEO Blog Writing for E-Commerce | n8n | Content generation + internal linking | High |
| 3 | Automate SEO-Optimized WordPress Posts (AI + Google Sheets) | n8n | WordPress publishing | Medium |
| 4 | Comprehensive SEO Keyword Research (OpenAI + DataForSEO → NocoDB) | n8n | Keyword research + content brief | High |
| 5 | Automate SEO Keyword & SERP Analysis (DataForSEO + Google Sheets) | n8n | Keyword research + SERP monitoring | Medium |
| 6 | Comprehensive SEO Audit (GPT-4 Specialists + GSC + PageSpeed) | n8n | Technical SEO audit | High |
| 7 | Technical SEO Audits (GPT-4o-mini + Multi-Format Reporting) | n8n | Technical SEO audit | Medium |
| 8 | Automate WordPress SEO Optimization (GPT-5 nano + Yoast SEO) | n8n | On-page SEO optimization | Low |
| 9 | Automate Weekly SEO Reports (Google Search Console → Email) | n8n | SERP monitoring + reporting | Low |
| 10 | Backlink Monitoring Automation (Google Sheets + DataForSEO) | n8n | Backlink monitoring | Medium |
| 11 | Audit & Generate JSON-LD Schema Markup (GPT-4.1-mini + Gmail) | n8n | Schema markup generation | Medium |
| 12 | Search Google, Bing, Yandex & Extract Results (Bright Data + Gemini) | n8n | SERP monitoring — Google + Yandex | Medium |
| 13 | WordPress Blog Automation (AI SEO Content + Images + Scheduling) | n8n | WordPress publishing pipeline | High |
| 14 | Make.com — SEO Content Automation (Claude + Perplexity → WordPress) | Make.com | Content generation + publishing | Medium |
| 15 | Make.com — PAA Keyword Research (GSC + Semrush + People Also Ask) | Make.com | Keyword research + PAA discovery | Medium |
| 16 | Make.com — DataForSEO Keyword Research Scenario | Make.com | Keyword research | Medium |

---

## Detailed Workflow Documentation

---

### 1. Automated SEO Content Engine with Claude AI, Scrapeless & Competitor Analysis

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/5985-automated-seo-content-engine-with-claude-ai-scrapeless-and-competitor-analysis/  
**Category:** AI Content Generation + Competitor Research  
**Complexity:** High  
**Estimated Setup Time:** 4–6 hours  

**Target Use Case:** International SaaS, e-commerce, or content-heavy B2B sites needing targeted search traffic through AI-written articles based on live competitor data — without manual research.

**Step-by-Step Description:**

```
Phase 1 — Topic Discovery (Keyword Research)
  [1] Trigger (manual or schedule)
  [2] Scrapeless Google Trends API → pull long-tail keywords from seed keyword
  [3] AI Agent (Claude) → analyze trend strength, assign priority tiers P0–P3
  [4] Group & sort keywords by priority
  [5] Store keyword list in Google Sheets

Phase 2 — Competitor Research
  [6] For each P0–P2 keyword → Scrapeless Deep SerpAPI → Google Search
  [7] Extract top 3 organic result URLs
  [8] Scrapeless web crawler → fetch full article content as clean Markdown
  [9] Structure competitor data for comparison

Phase 3 — AI Content Generation
  [10] Merge competitor Markdown + trend data → Claude AI prompt
  [11] Claude generates structured SEO blog article
  [12] Store in Supabase or Google Sheets
  [13] Optional: publish to WordPress / CMS
```

**Connected Tools:**
- Scrapeless (Google Trends, Deep SerpAPI, web crawler)
- Claude AI (Anthropic) — article writing and prioritization
- Google Sheets — keyword and content storage
- Supabase — optional long-term storage
- WordPress — optional publishing endpoint

**Architecture Diagram:**
```
Seed Keyword
    │
    ▼
[Scrapeless: Google Trends] ──── Long-tail keywords
    │
    ▼
[Claude AI: Prioritize P0–P3] ──── Keyword tiers → Google Sheets
    │
    ▼
[Scrapeless: Google SERP] ──── Top 3 URLs per keyword
    │
    ▼
[Scrapeless: Web Crawler] ──── Competitor article Markdown
    │
    ▼
[Claude AI: Write Article] ──── SEO blog post
    │
    ▼
[Supabase / Google Sheets / WordPress]
```

**Notes for B2B analytics context:** Works well for thought-leadership and product-comparison content. Replace seed keyword with B2B analytics terms (e.g., "marketing attribution software", "B2B funnel analytics"). Add Yandex SERP step using Bright Data MCP for Russian-market variant.

---

### 2. Multi-Agent SEO Optimized Blog Writing System with Hyperlinks for E-Commerce

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/8654-multi-agent-seo-optimized-blog-writing-system-with-hyperlinks-for-e-commmerce/  
**Also available at:** https://growwstacks.com/workflows/multi-agent-seo-optimized-blog-writing-system-with-hyperlinks-for-e-commmerce  
**Category:** AI Content Generation + Internal Linking  
**Complexity:** High  
**Estimated Setup Time:** 5–8 hours  

**Target Use Case:** E-commerce and B2B companies with extensive site catalogs needing scalable blog production with automatic internal link insertion. Reported +15% weekly impression growth on real sites.

**Step-by-Step Description:**

```
[1] Trigger: manual or scheduled, accepts topic/keyword as input
[2] Research Agent → gathers topic background, competitor insights
[3] Outline Agent → creates structured H2/H3 outline
[4] Writing Agent → drafts full article based on outline
[5] Internal Link Agent → scans existing site URLs, finds best matches
        per topic, inserts SEO-optimized anchor text
[6] Editor Agent → proofreads, adjusts tone, checks SEO density
[7] AI Image prompt generation → generates image brief
[8] Image generation → DALL-E / other
[9] WordPress node → publishes draft with image, categories, tags
[10] Google Sheets → logs article ID, URL, status
```

**Connected Tools:**
- OpenAI (multi-agent orchestration: research, outline, write, edit)
- WordPress REST API (publishing)
- DALL-E (featured image generation)
- Google Sheets (content calendar logging)
- n8n AI Agent nodes (orchestration)

**Architecture Diagram:**
```
Topic Input
    │
    ▼
[Research Agent] → [Outline Agent] → [Writing Agent]
                                           │
                                           ▼
                               [Internal Link Agent]
                               (scans site URLs → inserts anchors)
                                           │
                                           ▼
                               [Editor Agent] → [Image Agent]
                                           │
                                           ▼
                          [WordPress Publish] + [Sheets Log]
```

**Notes for B2B analytics context:** Set the internal link agent's URL list to your site's service pages and blog archive. Particularly effective for B2B where internal linking between use-case pages drives conversion.

---

### 3. Automate SEO-Optimized WordPress Posts with AI & Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3085-automate-seo-optimized-wordpress-posts-with-ai-and-google-sheets/  
**Category:** WordPress Publishing Pipeline  
**Complexity:** Medium  
**Estimated Setup Time:** 2–3 hours  

**Target Use Case:** Teams maintaining a content calendar in Google Sheets who want zero-touch publishing to WordPress with AI-generated articles, images, and meta tags.

**Step-by-Step Description:**

```
[1] Manual Trigger → user clicks "Test workflow"
[2] Google Sheets node → reads row: ID POST, PROMPT, TITLE, URL, METATITLE, METADESCRIPTION
[3] DeepSeek / OpenRouter → Generate Article (2,000+ words)
[4] OpenRouter → Generate Title (H1)
[5] OpenAI DALL-E / image node → Generate featured image
[6] WordPress node → Add Draft post with article body
[7] WordPress node → Upload image to Media Library
[8] WordPress node → Set featured image on post
[9] SEO Expert AI node → Generate meta title + meta description
[10] WordPress node → Update post with meta tags
[11] Google Sheets → Write back: post URL, status
```

**Connected Tools:**
- Google Sheets (content queue)
- DeepSeek R1 / OpenRouter (article generation)
- OpenAI DALL-E (image generation)
- WordPress REST API (draft creation, media upload, meta update)

**Architecture Diagram:**
```
Google Sheets (content queue)
    │
    ▼
[AI: Generate Article] → [AI: Generate Title]
    │
    ▼
[Image Generation: DALL-E]
    │
    ▼
[WordPress: Add Draft] → [WordPress: Upload Image] → [WordPress: Set Image]
    │
    ▼
[AI: SEO Expert → meta title + description]
    │
    ▼
[WordPress: Update Meta] → [Google Sheets: Log Result]
```

---

### 4. Comprehensive SEO Keyword Research with OpenAI & DataForSEO Analytics to NocoDB

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3908-comprehensive-seo-keyword-research-with-openai-and-dataforseo-analytics-to-nocodb/  
**Also see (GitHub):** https://github.com/philrox/n8n-workflows/tree/main/AI-Powered%20SEO%20Keyword%20Research%20Automation  
**DataForSEO official guide:** https://dataforseo.com/help-center/automate-keyword-research-with-n8n-and-dataforseo  
**Category:** Keyword Research + Content Brief Generation  
**Complexity:** High  
**Estimated Setup Time:** 4–6 hours  

**Target Use Case:** Content marketers and SEO specialists needing data-driven keyword strategies with full content briefs, competitor analysis, and Slack notifications — all without manual tool-switching.

**Step-by-Step Description:**

```
[1] Webhook trigger from NocoDB (new row = new research request)
[2] Set Relevant Fields node → extract topic, target URL, language
[3] Slack: Start Notification → "Research started for [topic]"
[4] NocoDB: Update Status → "In Progress"
[5] OpenAI: Topic Expansion → generate 15–20 related keyword variants
[6] Format JSON → prepare URLs for competitor check
[7] Split Primary Keywords → parallel processing
[8] DataForSEO: Search Volume & CPC → per keyword
[9] DataForSEO: Keyword Difficulty → per keyword
[10] Aggregate & merge keyword metrics
[11] Split Competitor URLs → parallel processing
[12] DataForSEO: Keyword Ranking per URL → competitor positions
[13] OpenAI: Competitor Analysis → extract topical gaps, angles
[14] Aggregate and merge all data
[15] OpenAI: Final Keyword Strategy → ranked keyword list + content brief
[16] NocoDB: Write Content Brief → structured brief row
[17] NocoDB: Update Status → "Complete"
[18] Slack: Send Completion Notification with brief link
```

**Connected Tools:**
- NocoDB (trigger and storage — open-source Airtable alternative)
- OpenAI (topic expansion, competitor analysis, final strategy)
- DataForSEO API (search volume, CPC, keyword difficulty, competitor rankings)
- Slack (notifications)

**Architecture Diagram:**
```
NocoDB Webhook (new topic)
    │
    ▼
[Slack: Notify Start] → [NocoDB: Status = In Progress]
    │
    ▼
[OpenAI: Topic Expansion] → 15–20 keyword variants
    │
    ├──► [DataForSEO: Volume + CPC] (parallel per keyword)
    ├──► [DataForSEO: Keyword Difficulty] (parallel)
    └──► [DataForSEO: Competitor Rankings] (parallel per URL)
    │
    ▼
[Aggregate metrics]
    │
    ▼
[OpenAI: Competitor Analysis] → gaps + angles
    │
    ▼
[OpenAI: Final Strategy + Content Brief]
    │
    ▼
[NocoDB: Write Brief] → [Slack: Notify Complete]
```

---

### 5. Automate SEO Keyword & SERP Analysis with DataForSEO and Google Sheets

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/10137-automate-seo-keyword-and-serp-analysis-with-dataforseo-and-google-sheets/  
**Related:** https://n8n.io/workflows/4277-automated-seo-keyword-and-serp-analysis-with-dataforseo-for-high-converting-content/  
**Category:** Keyword Research + SERP Analysis  
**Complexity:** Medium  
**Estimated Setup Time:** 1–2 hours  

**Target Use Case:** SEO agencies and growth teams needing a lightweight, no-code DataForSEO dashboard in Google Sheets with historical tracking and optional alerts.

**Step-by-Step Description:**

```
[1] Trigger: manual click or schedule (daily/weekly)
[2] Read keyword list from Google Sheets (or hardcoded input)
[3] Choose DataForSEO operator:
        - keywords_data: search volume, CPC, competition
        - serp: SERP positions for each keyword
        - competitors: domains dominating target queries
[4] DataForSEO API call → fetch data
[5] Data normalization → clean, structured metrics
[6] Google Sheets: auto-create sheet if not exists
[7] Google Sheets: append results row (keyword, rank, domain, date)
[8] Optional: OpenAI → generate content brief or topic clusters
[9] Optional: Slack/Gmail alert → weekly keyword opportunity digest
```

**Connected Tools:**
- DataForSEO API (keywords_data, serp, competitors endpoints)
- Google Sheets (historical data storage)
- OpenAI (optional content brief generation)
- Slack / Gmail (optional weekly alerts)

**Architecture Diagram:**
```
Schedule / Manual Trigger
    │
    ▼
[Google Sheets: Read Keywords]
    │
    ▼
[DataForSEO API] ──── Choose operator:
    ├── keywords_data (volume, CPC)
    ├── serp (rankings)
    └── competitors (domain analysis)
    │
    ▼
[Normalize Data]
    │
    ▼
[Google Sheets: Append Results]
    │
    ▼
[Optional: OpenAI → Content Brief]
    │
    ▼
[Optional: Slack/Gmail Alert]
```

---

### 6. Comprehensive SEO Audit with GPT-4 Specialists (Analytics + Search Console + PageSpeed)

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/6540-comprehensive-seo-audit-with-gpt-4-specialists-using-analytics-search-console-and-pagespeed/  
**Category:** Technical SEO Audit (Full-Stack)  
**Complexity:** High  
**Estimated Setup Time:** 6–10 hours (OAuth setup for GA4 + GSC)  

**Target Use Case:** Monthly automated SEO health check covering performance, traffic trends, Core Web Vitals, and technical issues. Aggregates four data sources into one strategic report.

**Step-by-Step Description:**

```
[1] Schedule Trigger → monthly (or on-demand)
[2] Parallel data fetch:
        ├── Google Analytics 4 → traffic, sessions, bounce rate, conversions
        ├── Google Search Console → impressions, clicks, CTR, avg position
        ├── Google PageSpeed Insights → Core Web Vitals (LCP, CLS, FID/INP)
        └── Live homepage crawl → title tag, meta description, H1, links, hreflang
[3] AI Specialist Agents (each specializes in one domain):
        ├── Analytics Agent (GPT-4) → traffic analysis + anomalies
        ├── Performance Agent (GPT-4) → Core Web Vitals recommendations
        └── Technical SEO Agent (GPT-4) → on-page + crawl issues
[4] Final Synthesis Agent (GPT-4) → combines all specialist reports
        → generates single strategic action plan
[5] Google Sheets → save all individual + final reports
[6] Optional: email or Slack delivery of final report
```

**Connected Tools:**
- Google Analytics 4 (OAuth2)
- Google Search Console (OAuth2)
- Google PageSpeed Insights API (free, no auth)
- OpenAI GPT-4 (multi-specialist AI agents)
- Google Sheets (report storage)

**Architecture Diagram:**
```
Monthly Schedule
    │
    ▼
[GA4 fetch] [GSC fetch] [PageSpeed fetch] [Homepage crawl]
    │              │              │                │
    └──────────────┴──────────────┴────────────────┘
                            │
                            ▼
        [Analytics Agent] [Performance Agent] [Technical SEO Agent]
                            │
                            ▼
                  [Synthesis Agent: Strategic Report]
                            │
                            ▼
               [Google Sheets] + [Email/Slack]
```

---

### 7. Technical SEO Audits with GPT-4o-mini & Multi-Format Reporting

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/9296-technical-seo-audits-with-gpt-4o-mini-and-multi-format-reporting-sheetsemail/  
**Category:** Technical SEO Audit (URL-level)  
**Complexity:** Medium  
**Estimated Setup Time:** 1–2 hours  
**Cost:** ~€0.01 per 20 URLs analyzed  

**Target Use Case:** Agencies auditing client sites or SEOs needing a fast, cheap per-URL technical audit covering meta tags, headings, hreflang, Open Graph, links, and duplicate content.

**Step-by-Step Description:**

```
[1] Trigger: manual click or webhook (URL passed as parameter)
[2] Input: domain name (e.g., example.com) — no https:// needed
[3] Fetch sitemap.xml → extract all URLs
[4] For each URL:
        ├── HTTP fetch page HTML
        ├── GPT-4o-mini: audit meta title, meta description
        ├── GPT-4o-mini: audit heading hierarchy (H1–H4)
        ├── GPT-4o-mini: check hreflang tags
        ├── GPT-4o-mini: check Open Graph tags
        ├── GPT-4o-mini: check internal/external links
        └── GPT-4o-mini: flag potential duplicate content
[5] Group results: Critical Issues / Recommendations / Best Practices
[6] Generate HTML audit report
[7] Output options (configurable):
        ├── HTML report (view in browser)
        ├── Google Sheets export
        └── Email delivery
```

**Connected Tools:**
- OpenAI GPT-4o-mini (AI diagnostics)
- Google Sheets API (optional export)
- Gmail / SMTP (optional email delivery)
- HTTP Request node (page fetching)

**Architecture Diagram:**
```
Domain Input
    │
    ▼
[Fetch sitemap.xml] → URL list
    │
    ▼ (per URL)
[HTTP: Fetch Page HTML]
    │
    ▼
[GPT-4o-mini: Audit]
    ├── Meta tags
    ├── Headings
    ├── hreflang
    ├── Open Graph
    ├── Links
    └── Duplicate content
    │
    ▼
[Group: Critical / Recommendations / Best Practices]
    │
    ▼
[HTML Report] → [Google Sheets] → [Email]
```

---

### 8. Automate WordPress SEO Optimization with GPT-5 nano + Yoast SEO

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/8423-automate-wordpress-seo-optimization-with-gpt-5-nano-yoast-seo/  
**Category:** On-Page SEO Optimization  
**Complexity:** Low  
**Estimated Setup Time:** 1 hour  

**Target Use Case:** Agencies or site owners who need to bulk-optimize existing WordPress post metadata (titles + meta descriptions) using AI, without paying for SaaS SEO tools.

**Step-by-Step Description:**

```
[1] Trigger: manual or schedule
[2] WordPress API → fetch list of published posts/pages
[3] For each post:
        ├── OpenAI GPT-5-nano: generate optimized meta title (≤60 chars)
        └── OpenAI GPT-5-nano: generate meta description (≤160 chars)
[4] WordPress REST API → update Yoast SEO fields on each post
[5] Google Sheets → log (URL, old title, new title, old meta, new meta)
[6] Gmail/SMTP → send HTML summary report
```

**Connected Tools:**
- WordPress REST API + Yoast SEO plugin (metadata fields)
- OpenAI GPT-5-nano (title + meta generation)
- Google Sheets (change log)
- Gmail / SMTP (email report)

**Architecture Diagram:**
```
Trigger
    │
    ▼
[WordPress API: Fetch Posts]
    │
    ▼ (per post)
[GPT-5-nano: Title] + [GPT-5-nano: Meta Description]
    │
    ▼
[WordPress: Update Yoast SEO Fields]
    │
    ▼
[Google Sheets: Log] → [Gmail: HTML Report]
```

---

### 9. Automate Weekly SEO Reports from Google Search Console to Email

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3712-automate-weekly-seo-reports-from-google-search-console-to-email/  
**Related:** https://n8n.io/workflows/7203-weekly-google-search-console-seo-pulse-organic-and-brand-vs-non-brand-performance/  
**Category:** SERP Monitoring + Reporting  
**Complexity:** Low  
**Estimated Setup Time:** 45 minutes  

**Target Use Case:** Marketing teams needing zero-effort weekly SEO health check — clicks, impressions, CTR, and average position — delivered to the inbox every Monday.

**Step-by-Step Description:**

```
[1] Schedule Trigger → every Monday at 08:00
[2] Google Search Console API → fetch last 7 days of data:
        - Total clicks
        - Total impressions
        - Average CTR
        - Average position
        - Top 10 queries (by clicks)
        - Top 10 pages (by clicks)
[3] Data formatting → build HTML email table
[4] Optional: AI node → add summary insights ("Position for X dropped 3 spots")
[5] Gmail / SMTP → send formatted weekly report
[6] Optional: Google Sheets → append weekly row for trend tracking
```

**Connected Tools:**
- Google Search Console API (OAuth2)
- Gmail / SMTP (report delivery)
- Google Sheets (optional trend storage)
- OpenAI (optional AI summary)

**Architecture Diagram:**
```
Weekly Schedule (Mon 08:00)
    │
    ▼
[GSC API: Last 7 days data]
    │
    ▼
[Format: HTML report table]
    │
    ▼
[Optional: AI Summary Insights]
    │
    ▼
[Gmail: Send Weekly Report]
    │
    ▼
[Google Sheets: Append Weekly Row]
```

**Extension:** Add brand vs. non-brand segmentation using workflow 7203 for deeper analysis.

---

### 10. Backlink Monitoring Automation with Google Sheets + DataForSEO

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3685-backlink-monitoring-automation-with-google-sheets-dataforseo/  
**Related (broken backlinks + Asana):** https://n8n.io/workflows/13689-track-broken-backlinks-with-dataforseo-log-to-google-sheets-and-create-asana-tasks/  
**Related (Ahrefs):** https://n8n.io/workflows/8757-track-website-traffic-and-backlinks-with-ahref-api-and-google-sheets/  
**DataForSEO official guide:** https://dataforseo.com/help-center/lost-backlink-monitoring-automation-by-mykolas-bartkus  
**Category:** Backlink Monitoring  
**Complexity:** Medium  
**Estimated Setup Time:** 2–3 hours  

**Target Use Case:** SEO teams tracking earned backlinks — whether they remain live, dofollow, or have been lost — without paying for enterprise link monitoring SaaS.

**Step-by-Step Description:**

```
Google Sheet format required:
    Column A: Backlink URL (page containing your backlink)
    Column B: Landing Page (your target page URL)
    Column C: Status (auto-filled: Live / Lost / Nofollow)

[1] Trigger: manual click or schedule (daily/weekly)
[2] Google Sheets → read all rows (backlink URL + landing page pairs)
[3] For each row:
        ├── Extract domain from backlink URL
        ├── DataForSEO On-Page API → initiate backlink check
        ├── Wait node → allow API to process (30–60s)
        ├── DataForSEO API → retrieve link check result
        └── Evaluate result:
                - Link found + dofollow → "Live"
                - Link found + nofollow → "Nofollow"
                - Link not found → "Lost"
[4] Google Sheets → update Status column for each row
[5] Optional: Email/Slack alert for any "Lost" backlinks found
```

**Connected Tools:**
- Google Sheets (backlink registry)
- DataForSEO On-Page API (link status check)
- Gmail / Slack (optional alerts for lost links)

**Architecture Diagram:**
```
Google Sheets (backlink list)
    │
    ▼
[For each row: domain extract]
    │
    ▼
[DataForSEO: Initiate check] → [Wait] → [DataForSEO: Retrieve result]
    │
    ▼
[Evaluate: Live / Nofollow / Lost]
    │
    ▼
[Google Sheets: Update Status]
    │
    ▼
[Optional: Alert on Lost links]
```

---

### 11. Audit & Generate JSON-LD Schema Markup for SEO with GPT-4.1-mini + Gmail

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/3980-audit-and-generate-json-ld-schema-markup-for-seo-with-gpt-41-mini-gmail/  
**Category:** Schema Markup Generation  
**Complexity:** Medium  
**Estimated Setup Time:** 2 hours  

**Target Use Case:** Site owners and developers who need automated schema markup audit and correct JSON-LD generation for rich snippets — FAQPage, Article, Organization, BreadcrumbList, etc.

**Step-by-Step Description:**

```
[1] Trigger: manual or webhook (URL input)
[2] HTTP Request → fetch target page HTML
[3] Parse existing JSON-LD blocks from <script type="application/ld+json">
[4] GPT-4.1-mini:
        - Audit existing schema: missing fields, incorrect types, deprecated props
        - Identify applicable schema types for page content:
          Article, FAQPage, BreadcrumbList, Organization, Product, etc.
[5] GPT-4.1-mini → generate corrected/new JSON-LD blocks
[6] Validate against schema.org spec (property check)
[7] Build step-by-step implementation guide
[8] Gmail → email report with:
        - Current schema issues found
        - New JSON-LD code blocks (copy-paste ready)
        - Implementation instructions
[9] Optional: push directly to CMS via API
```

**Connected Tools:**
- HTTP Request node (page HTML fetch)
- OpenAI GPT-4.1-mini (schema audit and generation)
- Gmail (report delivery)
- WordPress REST API / CMS API (optional auto-injection)

**Architecture Diagram:**
```
URL Input
    │
    ▼
[HTTP: Fetch Page HTML]
    │
    ▼
[Parse existing JSON-LD]
    │
    ▼
[GPT-4.1-mini: Audit schema issues]
    │
    ▼
[GPT-4.1-mini: Generate corrected JSON-LD]
    │
    ▼
[Validate properties]
    │
    ▼
[Gmail: Send audit report + code]
    │
    ▼
[Optional: Auto-push to CMS]
```

**Supported schema types:** Article, TechArticle, FAQPage, Product, Person, Organization, BreadcrumbList, SoftwareApplication, ItemList.

---

### 12. Search Google, Bing, Yandex & Extract Structured Results with Bright Data MCP & Google Gemini

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/4820-search-google-bing-yandex-and-extract-structured-results-with-bright-data-mcp-and-google-gemini/  
**Category:** Multi-Engine SERP Monitoring (Google + Yandex)  
**Complexity:** Medium  
**Estimated Setup Time:** 2–3 hours (Bright Data account required)  

**Target Use Case:** Companies operating in Russian-speaking markets (Yandex) AND global markets (Google/Bing) who need unified SERP intelligence without building separate scrapers. The ONLY workflow in this catalog with native Yandex SERP support.

**Step-by-Step Description:**

```
[1] Trigger: manual, webhook, or schedule
[2] Input: search query (keyword) + target search engines (Google / Bing / Yandex)
[3] Bright Data MCP Agent:
        - Simulates human-like browser session
        - Performs search query on each engine
        - Handles IP rotation + geolocation (CIS for Yandex)
        - Returns raw SERP HTML/structured data
[4] For each engine:
        ├── Extract organic results (title, URL, snippet)
        ├── Extract Featured Snippets / Yandex Quick Answers
        ├── Extract "People Also Ask" / Yandex "Чаще всего спрашивают"
        └── Extract ad placements (if needed)
[5] Google Gemini AI → analyze + summarize extracted data
        - Clean, structured JSON output
        - Identify ranking patterns
        - Surface content gaps vs competitors
[6] Output → webhook / Google Sheets / Notion / Slack
```

**Connected Tools:**
- Bright Data MCP (multi-engine search with IP rotation, Yandex-capable)
- Google Gemini AI (analysis + structuring)
- HTTP Request / Webhook node (output)
- Google Sheets / Notion (optional storage)

**Architecture Diagram:**
```
Keyword Query + Engine Selection
    │
    ▼
[Bright Data MCP Agent]
    ├── Google SERP
    ├── Bing SERP
    └── Yandex SERP ←── (only tool with Yandex support)
    │
    ▼ (parallel per engine)
[Extract: organic results, featured snippets, PAA / Yandex quick answers]
    │
    ▼
[Google Gemini: Analyze + Summarize]
    │
    ▼
[Google Sheets / Webhook / Slack]
```

**Yandex-specific notes:**
- Set geolocation to Russia (RU) in Bright Data settings for accurate Yandex results
- Yandex uses different ranking signals: Yandex Metrica data, .RU TLD preference, ICS-Y (intent classification)
- For Yandex Webmaster API access, use HTTP Request node with OAuth2 to `https://api.webmaster.yandex.net/v4/`

---

### 13. WordPress Blog Automation: AI SEO Content + Images + Scheduling + Email Alerts

**Platform:** n8n  
**Source URL:** https://n8n.io/workflows/11135-wordpress-blog-automation-ai-seo-content-images-scheduling-and-email-alerts/  
**Category:** Full WordPress Publishing Pipeline  
**Complexity:** High  
**Estimated Setup Time:** 3–5 hours  

**Target Use Case:** Marketing teams who want a complete "Google Sheets queue → published WordPress post" pipeline with image generation, scheduling (not immediate publish), and email confirmation.

**Step-by-Step Description:**

```
[1] Google Sheets → fetch pending blog row:
        columns: topic, keywords, author, scheduled_date, category
[2] AI node → generate SEO article (1500–2500 words):
        - Title (H1)
        - Introduction
        - Body (H2/H3 structured)
        - Conclusion + FAQ
        - Meta title + meta description
[3] AI node → generate image prompt from article context
[4] Image API (DALL-E / Stable Diffusion) → generate featured image
[5] WordPress: Upload image → get media ID
[6] WordPress: Create post as Draft with:
        - Full article body (HTML)
        - Featured image (media ID)
        - Category + tags
        - Yoast SEO meta fields
[7] WordPress: Schedule post for date from Google Sheets
[8] Gmail / SMTP → send email alert:
        - Post title
        - Scheduled publish time
        - Preview link
[9] Google Sheets → update row status: "Published" + post URL
```

**Connected Tools:**
- Google Sheets (content calendar)
- OpenAI / Claude (article + meta generation)
- DALL-E / Stable Diffusion (image generation)
- WordPress REST API (draft creation, scheduling)
- Yoast SEO plugin (meta fields via WP API)
- Gmail / SMTP (team notifications)

**Architecture Diagram:**
```
Google Sheets (content calendar)
    │
    ▼
[AI: Generate Article + Meta]
    │
    ▼
[AI: Generate Image Prompt] → [Image API: Generate Image]
    │
    ▼
[WordPress: Upload Image]
    │
    ▼
[WordPress: Create Scheduled Draft + SEO meta]
    │
    ▼
[Gmail: Alert Team] → [Google Sheets: Log Result]
```

---

### 14. Make.com Scenario: SEO Content Automation with Claude AI + Perplexity → WordPress

**Platform:** Make.com  
**Source URL:** https://arisen.in/how-to-automate-seo-optimized-content-creation-claude-ai-with-make-com/  
**Official Make integrations:** https://www.make.com/en/integrations/perplexity-ai/wordpress  
**Paid template:** https://automatewithbishal.gumroad.com/l/ai-content-automation  
**Category:** AI Content Generation + WordPress Publishing  
**Complexity:** Medium  
**Estimated Setup Time:** 2–4 hours  

**Target Use Case:** Non-technical marketers preferring Make.com's visual interface who need research-backed, SEO-optimized articles published automatically to WordPress.

**Step-by-Step Description:**

```
Module 1: Trigger
    - Google Sheets "Watch Rows" → new keyword/topic row triggers scenario

Module 2: Research Phase (Perplexity AI)
    - Perplexity AI module: "Perform a Completion" action
    - Prompt: "Research top content on [keyword]: key points, statistics, expert quotes"
    - Returns: factual research summary with citations

Module 3: Content Generation (Claude AI)
    - Claude AI module: send research + keyword + tone parameters
    - Output: full article structure:
        Title, Introduction, H2 sections, Conclusion, FAQ
    - Claude settings: brand voice, target word count, keyword density

Module 4: SEO Metadata Generation
    - Claude AI second call: generate meta title + meta description
    - Optional: Yoast-compatible fields

Module 5: WordPress Publishing
    - WordPress "Create a Post" module
    - URL format: https://your-site.com/wp-/ (Make Connector plugin)
    - Set: title, content, status (draft or publish), featured image

Module 6: Logging & Notification
    - Google Sheets: update row with post URL + status
    - Optional: Slack notification with post preview link
```

**Connected Tools:**
- Google Sheets (keyword queue trigger)
- Perplexity AI (factual research)
- Claude AI / Anthropic (article writing, metadata)
- WordPress + Make Connector plugin (publishing)
- Slack / Gmail (notifications)

**Architecture Diagram:**
```
Google Sheets (new keyword row)
    │
    ▼
[Perplexity AI: Research topic]
    │
    ▼
[Claude AI: Write article + meta]
    │
    ▼
[WordPress: Create post]
    │
    ▼
[Google Sheets: Log] + [Slack: Notify]
```

**Make.com-specific notes:**
- Use "Watch Rows" module in Google Sheets for trigger
- Perplexity module requires API key from perplexity.ai settings
- WordPress module requires Make Connector plugin installed on WordPress site
- Claude rate limits: 100k tokens/min on Sonnet, use batching for bulk runs

---

### 15. Make.com Scenario: PAA Keyword Research + People Also Ask Automation (GSC + Semrush)

**Platform:** Make.com  
**Source URL:** https://www.searchinfluence.com/blog/seo-automation/  
**GitHub repo (open-source blueprint):** https://github.com/willscott-v2/get-questions  
**Category:** Keyword Research + PAA Discovery  
**Complexity:** Medium  
**Estimated Setup Time:** 3–4 hours  

**Target Use Case:** SEO teams building FAQ sections, optimizing for AI Overviews, and targeting "People Also Ask" boxes in Google and Yandex. Especially valuable for B2B analytics content where question-answer format targets long-tail buyer queries.

**Step-by-Step Description:**

```
Module 1: Trigger
    - Schedule (weekly) or Google Sheets new URL row

Module 2: Data Source Decision (Router)
    - If URL has sufficient GSC data (>100 impressions):
        Branch A: GSC processing (focused on that URL)
    - If insufficient data:
        Branch B: Domain-wide context from GSC

Module 3a (Branch A): High-Traffic URL Processing
    - GSC API: fetch top queries for specific URL
    - Semrush API: get related keyword data (volume, difficulty)
    - AlsoAsked.com / SERP API: pull "People Also Ask" questions
    - AI scoring: rank questions by page objective alignment

Module 3b (Branch B): Domain Context
    - GSC API: fetch domain-wide query data
    - AI: expand context with topic clustering
    - AlsoAsked.com: pull broader PAA questions

Module 4: AI Question Discovery
    - AI module: find additional questions not in PAA box
    - Score questions by: search intent, GSC coverage, difficulty

Module 5: Content Recommendations
    - Output: prioritized question list + answer outlines
    - Format: FAQ schema markup ready

Module 6: Delivery
    - Google Sheets / Notion: write question list
    - Optional: auto-generate FAQ schema JSON-LD
    - Optional: feed questions into content brief workflow
```

**Connected Tools:**
- Google Search Console API
- Semrush API
- AlsoAsked.com or SerpAPI (PAA extraction)
- OpenAI / Claude (question scoring + discovery)
- Google Sheets / Notion (output)

**Architecture Diagram:**
```
URL or Schedule Trigger
    │
    ▼
[GSC API: Fetch queries]
    │
    ▼
[Router: Sufficient data?]
    ├── YES → [GSC: URL-specific] + [Semrush: related KWs]
    └── NO  → [GSC: domain-wide context]
    │
    ▼
[AlsoAsked / SerpAPI: PAA questions]
    │
    ▼
[AI: Score + discover additional questions]
    │
    ▼
[Output: FAQ list + schema JSON-LD]
    │
    ▼
[Google Sheets / Notion]
```

**Yandex PAA equivalent:** Yandex's "Люди также ищут" (People Also Search) and "Чаще всего спрашивают" (Frequently Asked Questions) can be extracted via the Bright Data MCP workflow (Workflow #12 above).

---

### 16. Make.com Scenario: DataForSEO Keyword Research (Data-Driven, by Nico AI Ranking)

**Platform:** Make.com  
**Source URL:** https://dataforseo.com/help-center/data-driven-keyword-research-automation-with-dataforseo-and-make-by-nico-ai-ranking  
**Official Make blog:** https://www.make.com/en/blog/automate-keyword-research-make-dataforseo  
**Category:** Keyword Research  
**Complexity:** Medium  
**Estimated Setup Time:** 2–3 hours  

**Target Use Case:** SEO specialists who prefer Make.com's interface over n8n and want DataForSEO's comprehensive keyword data (volume, CPC, difficulty, SERP features) flowing into Google Sheets or Airtable.

**Step-by-Step Description:**

```
Module 1: Trigger
    - Google Sheets "Watch Rows" — new seed keyword added

Module 2: DataForSEO — Keyword Ideas
    - HTTP module → DataForSEO Keywords Data → keyword suggestions
    - Input: seed keyword, location (country/city), language

Module 3: DataForSEO — Search Volume & CPC
    - HTTP module → DataForSEO Keywords Data → volume, CPC, competition

Module 4: DataForSEO — Keyword Difficulty
    - HTTP module → DataForSEO On-Page → difficulty score per keyword

Module 5: DataForSEO — SERP Analysis
    - HTTP module → DataForSEO SERP → top 10 ranking URLs per keyword
    - Extract: domain authority, page type, content length signals

Module 6: AI Classification (OpenAI / Claude)
    - Classify each keyword by intent: informational / navigational / transactional / commercial
    - Assign content type recommendation (blog / landing page / product page)

Module 7: Output Storage
    - Google Sheets or Airtable:
        keyword | volume | CPC | difficulty | intent | content_type | top_url
    - Optional: trigger n8n content brief workflow via webhook
```

**Connected Tools:**
- DataForSEO API (keywords, SERP, On-Page endpoints)
- OpenAI / Claude (intent classification)
- Google Sheets / Airtable (output)
- Webhook (optional: trigger n8n handoff)

**Architecture Diagram:**
```
Google Sheets (seed keyword)
    │
    ▼
[DataForSEO: Keyword Ideas]
    │
    ▼
[DataForSEO: Volume + CPC] + [DataForSEO: Difficulty]
    │
    ▼
[DataForSEO: SERP Analysis — top 10 URLs]
    │
    ▼
[AI: Intent classification + content type]
    │
    ▼
[Google Sheets / Airtable: Full keyword database]
    │
    ▼
[Optional: Webhook → n8n content brief pipeline]
```

---

## Additional Noteworthy Templates (Quick Reference)

| Name | URL | Notes |
|------|-----|-------|
| Generate SEO content audit reports (DataForSEO + GSC) | https://n8n.io/workflows/3809 | Combines GSC + DataForSEO for content audit |
| Track zero-click queries in GSC | https://n8n.io/workflows/7645 | Identifies keywords with impressions but zero clicks |
| Extract Google AI Overview citations to Sheets | https://n8n.io/workflows/7539 | Monitors which pages cited in AI Overviews |
| Categorize SEO keywords + content strategy (Airtable) | https://n8n.io/workflows/8721 | AI-driven keyword clustering to Airtable |
| Comprehensive SEO Audit (GPT-4 + PageSpeed + Slack) | https://n8n.io/workflows/6730 | Monitoring + alerting variant |
| Auto-generate SEO articles with Gemini AI + OpenAI images | https://n8n.io/workflows/6275 | Gemini-powered writing alternative |
| WordPress auto-blogging pro (deep research) | https://n8n.io/workflows/3041 | Deep research per chapter + internal links + images |
| SEO Blog Content with GPT-4o-mini + human approval (Google Docs) | https://n8n.io/workflows/11285 | Human-in-the-loop approval before publish |
| Content farming v4 (WordPress + GPT-5 + Gemini) | https://n8n.io/workflows/10079 | High-volume automated blog factory |
| Automated content marketing intelligence (OpenAI + Ahrefs) | https://n8n.io/workflows/5979 | Competitor content monitoring via Ahrefs |
| GitHub: n8n-keyword-research-automation (GSC-based) | https://github.com/bk7893/n8n-keyword-research-automation | Open-source, GSC + OpenAI |
| GitHub: seomachine (Claude Code workspace for SEO content) | https://github.com/TheCraigHewitt/seomachine | Claude-native long-form SEO writing system |
| Awesome n8n templates (280+ workflows) | https://github.com/enescingoz/awesome-n8n-templates | Largest open-source n8n collection |

---

## Architecture Pattern Summary

All workflows in this catalog follow one of four architectural patterns:

### Pattern A: Fetch → Generate → Publish (Content Factory)
```
Data Source (Sheets/DB) → AI Research → AI Write → CMS Publish → Log
```
Workflows: #1, #2, #3, #13, #14

### Pattern B: API Pull → Analyze → Report (Intelligence Pipeline)
```
SEO API (GSC/DataForSEO/Ahrefs) → Data Processing → AI Analysis → Report Delivery
```
Workflows: #4, #5, #9, #10, #15, #16

### Pattern C: Crawl → Audit → Remediate (Technical SEO)
```
URL/Sitemap → HTTP Fetch → AI Audit → Issue Classification → Report/Action
```
Workflows: #6, #7, #11

### Pattern D: Optimize → Update → Log (On-Page Enhancement)
```
CMS Export → AI Optimize → CMS Update → Audit Trail
```
Workflows: #8

---

## Tool Ecosystem Map

```
Data Sources                AI/LLM Layer              Output Channels
─────────────               ─────────────             ───────────────
Google Search Console  ──►  OpenAI GPT-4/5-nano  ──►  WordPress
Google Analytics 4     ──►  Claude (Anthropic)   ──►  Google Sheets
DataForSEO API         ──►  Google Gemini        ──►  Airtable / NocoDB
Ahrefs API             ──►  DeepSeek R1          ──►  Slack
Semrush API            ──►  OpenRouter           ──►  Gmail / SMTP
Bright Data MCP        ──►                       ──►  Notion
  (Google+Bing+Yandex)                           ──►  Supabase
Scrapeless             ──►                       ──►  Asana (tasks)
AlsoAsked.com          ──►
Perplexity AI          ──►
PageSpeed Insights     ──►
Yandex Webmaster API   ──►
  (HTTP custom node)
```

---

## Yandex-Specific Notes for B2B Analytics Context

Dedicated Yandex SEO automation is limited — most tools default to Google. The recommended stack for Yandex coverage:

1. **SERP monitoring:** Use Workflow #12 (Bright Data MCP) — supports Yandex search with geolocation set to Russia
2. **Webmaster data:** Custom HTTP Request node → Yandex Webmaster API v4 (`https://api.webmaster.yandex.net/v4/`) — no pre-built n8n node, requires manual OAuth2 setup
3. **Yandex Metrica analytics:** HTTP Request node → Yandex Metrica API — pull traffic and behavioral data analogous to GA4
4. **Content optimization for Yandex:** Yandex favors: longer content (2,000+ words), semantic richness (Russian morphology aware), behavioral signals (time on page, bounce from Yandex). Claude and GPT-5 support Russian-language content generation natively
5. **Community node:** `n8n-nodes-yc` (GitHub: nikolaymatrosov/n8n-nodes-yc) — Yandex Cloud services integration, can extend to Yandex APIs
6. **AllPositions.ru — DISCONTINUED (November 2, 2024).** The service shut down following the founder's death. Any workflows previously built on AllPositions.ru must be migrated. Topvisor (Workflow integration via HTTP Request node + Topvisor API) is the recommended replacement; it supports project import from AllPositions.

---

## Setup Cost & Requirements Summary

| Tool | Free Tier | Paid Required | Approx Cost |
|------|-----------|---------------|-------------|
| n8n (self-hosted) | Yes, unlimited | No | $0 (server costs only) |
| n8n Cloud | 5 workflows free | Yes for full use | From $20/mo |
| OpenAI GPT-4o-mini | No | Yes | ~$0.15/1M input tokens |
| OpenAI GPT-5-nano | No | Yes | ~$0.10/1M tokens |
| Claude Sonnet | No | Yes | ~$3/1M input tokens |
| DataForSEO | No | Yes | From $50/mo (pay-per-use) |
| Bright Data MCP | Trial | Yes | From $500/mo |
| Google Search Console API | Yes | No | Free |
| Google Analytics 4 API | Yes | No | Free |
| PageSpeed Insights API | Yes | No | Free |
| Ahrefs API | No | Yes | From $99/mo |
| Semrush API | Limited | Yes | From $119/mo |
| Scrapeless | Trial | Yes | From $30/mo |
| Perplexity AI API | No | Yes | $0.20/1M tokens |
| WordPress REST API | Yes | No | Free (self-hosted) |

---

## Recommended Stack for B2B Marketing Analytics Company

**Minimum viable SEO automation stack (start here):**
- n8n self-hosted + Google Search Console API (free) → Workflow #9 (weekly report)
- n8n + DataForSEO + OpenAI → Workflow #5 (keyword research)
- n8n + WordPress + Claude → Workflow #3 (content publishing)

**Full production stack:**
- Workflow #4 — keyword research + content brief (NocoDB as content ops hub)
- Workflow #1 or #2 — AI content generation with competitor analysis
- Workflow #11 — schema markup generation
- Workflow #6 — monthly full SEO audit
- Workflow #12 — Yandex + Google SERP monitoring
- Make.com Workflow #15 — PAA question discovery for FAQ/AEO

**Estimated total pipeline cost at 50 articles/month:**
- DataForSEO: ~$80/mo
- OpenAI/Claude API: ~$40/mo  
- Bright Data: ~$200/mo (Yandex SERP)
- n8n cloud or VPS: $20–40/mo
- **Total: ~$340–360/mo** vs. $500–800+/mo for equivalent SaaS tools

---

*Sources compiled from n8n.io workflow templates library, Make.com official guides, DataForSEO documentation, GitHub repositories, and specialist blogs (HYPESTUDIO, CXL, Search Influence, Scrapeless). All workflow URLs verified as of April 2026.*
