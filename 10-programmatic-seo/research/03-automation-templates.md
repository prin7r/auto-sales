# Programmatic SEO: Complete Automation Templates & Workflow Research

**Date:** April 2026
**Context:** B2B marketing analytics company — mass automated page generation
**Scope:** n8n workflows, Make.com scenarios, Zapier templates, open-source repos, indexing pipelines

---

## Table of Contents

1. [n8n: Google Sheets → WordPress SEO Factory](#workflow-1)
2. [n8n: WordPress Auto-Blogging Pro with Deep Research](#workflow-2)
3. [n8n: Multi-Level WordPress Blog Generator (PerplexityAI + OpenAI)](#workflow-3)
4. [n8n: Generate & Publish SEO Articles — Claude AI + Webflow](#workflow-4)
5. [n8n: Automated SEO Content Engine — Claude + Scrapeless + Competitor Analysis](#workflow-5)
6. [n8n: Multi-Agent SEO Blog System with Internal Hyperlinks (E-commerce)](#workflow-6)
7. [n8n: Programmatic SEO — Google Sheets + Dorik CMS](#workflow-7)
8. [n8n: Automate Shopify SEO — GPT-4o + Claude Multi-Agent](#workflow-8)
9. [n8n: Yoast/Rank Math Bulk Meta-Tag Updater for WordPress](#workflow-9)
10. [n8n: Sitemap → Google Indexing API + Bing IndexNow Submission](#workflow-10)
11. [n8n: Automated SEO Indexing — Sitemap to GSC + Indexing API](#workflow-11)
12. [n8n: IndexNow XML Sitemap Submission](#workflow-12)
13. [n8n: SEO Keyword Rank Tracker — SERP + Google Sheets](#workflow-13)
14. [n8n: DataForSEO Keyword Research + SERP Analysis → Google Sheets](#workflow-14)
15. [n8n: Competitor Keyword Gap Finder → Notion (DataForSEO)](#workflow-15)
16. [n8n: Technical SEO Audit — GPT-4o-mini + PageSpeed + GSC](#workflow-16)
17. [n8n: Content SEO Audit — DataForSEO + Google Search Console](#workflow-17)
18. [n8n: Sitemap Generator & Visual Tree — Firecrawl + Google Sheets](#workflow-18)
19. [n8n: Internal Link Extractor from Webpage](#workflow-19)
20. [Make.com: Google Sheets → WordPress Blog Posts (ChatGPT)](#workflow-20)
21. [Make.com: Airtable + OpenAI → CMS Content Pipeline](#workflow-21)
22. [Make.com: SEO Question Discovery System (AI-Powered)](#workflow-22)
23. [GitHub: Marvomatic n8n SEO Templates Collection](#workflow-23)
24. [GitHub: Awesome n8n Templates (280+) — SEO Section](#workflow-24)
25. [Architecture Patterns Summary](#architecture-patterns)
26. [Stack Recommendations for B2B Marketing Analytics pSEO](#stack-recommendations)
27. [Master Template Index Table](#master-index)

---

## WORKFLOW 1 {#workflow-1}

### n8n: Google Sheets → AI Content → WordPress SEO Factory

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/3085-automate-seo-optimized-wordpress-posts-with-ai-and-google-sheets/
**Category:** Mass page generation / Sheets-to-CMS pipeline
**Complexity:** Medium (3/5)
**Setup Time:** 2–4 hours

#### Description

The canonical "pSEO factory" workflow on n8n. Reads a list of keywords/topics from a Google Sheet (one row = one page), runs each through an AI content generation step, assembles the full post (title, slug, body, meta description, featured image), and publishes directly to WordPress via the REST API. Status is written back to the Sheet ("Published" / "Failed").

#### Step-by-Step Flow

```
[Schedule Trigger / Manual]
       ↓
[Google Sheets — Read rows with status = "pending"]
       ↓
[Split In Batches — process N rows at once]
       ↓
[OpenAI / Claude — generate H1, meta, body (HTML)]
       ↓
[AI Image node — generate featured image via DALL-E]
       ↓
[WordPress — Create Post (status: publish)]
       ↓
[Google Sheets — Update row status to "published"]
       ↓
[Gmail / Slack — Notify team]
```

#### Architecture Diagram

```
Google Sheets (keyword database)
        │
        ▼
   n8n Scheduler
        │
        ▼
  AI Content Engine ──── OpenAI GPT / Claude
        │                     │
        │              Perplexity Research
        ▼
  Image Generator ──── DALL-E 3 / Stability AI
        │
        ▼
  WordPress REST API ──► Published Page
        │
        ▼
  Status Update → Google Sheets
        │
        ▼
  Notification → Slack / Gmail
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Sheets | Keyword/topic database + status tracking |
| OpenAI GPT-4o | Content generation |
| DALL-E 3 | Featured image generation |
| WordPress REST API | Page publishing |
| Gmail / Slack | Team notifications |

#### Notes for B2B Marketing Analytics

- Replace "topics" sheet column with your keyword matrix: "marketing analytics for [industry]", "ROI calculator [segment]"
- Add a DataForSEO node between Sheets and content gen to pull live search volume before generating content
- Scales to ~200–500 pages/day on a free-tier n8n cloud instance

---

## WORKFLOW 2 {#workflow-2}

### n8n: WordPress Auto-Blogging Pro with Deep Research

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/3041-wordpress-auto-blogging-pro-with-deep-research-content-automation-machine/
**Category:** AI content fill / mass page generation
**Complexity:** High (4/5)
**Setup Time:** 4–8 hours

#### Description

A "content automation machine" — the most feature-rich single-workflow template in the n8n marketplace as of 2026. Conducts genuine multi-step internet research via Perplexity AI before writing, generates images per chapter, inserts internal links from a live sitemap crawl, and handles batch processing of topic lists from Google Sheets or Airtable.

#### Step-by-Step Flow

```
[Schedule Trigger — e.g., every 2 hours]
       ↓
[Google Sheets / Airtable — fetch next N "pending" topics]
       ↓
[Perplexity API — research topic, extract facts + sources]
       ↓
[OpenAI — generate outline (H2/H3 structure)]
       ↓
[Loop: For each H2 section]
       │  ↓
       │  [OpenAI — write section body]
       │  ↓
       │  [DALL-E / Midjourney — generate section image]
       │  ↓
       │  [Sitemap crawler — fetch internal links, inject top 3-5]
       ↓
[Assemble HTML: title + meta + body + images]
       ↓
[WordPress API — create post (scheduled or immediate)]
       ↓
[Airtable / Sheets — mark "published" + log post URL]
       ↓
[Google Indexing API — submit new URL for crawl]
```

#### Architecture Diagram

```
┌─────────────────────────────────────────────────┐
│              INPUT LAYER                         │
│  Google Sheets / Airtable (topic queue)          │
└───────────────────┬─────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────┐
│            RESEARCH LAYER                        │
│  Perplexity Sonar API — live web research        │
│  (facts, stats, sources, PAA questions)          │
└───────────────────┬─────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────┐
│            WRITING LAYER                         │
│  OpenAI GPT-4o — structured outline             │
│  Chapter-by-chapter generation loop             │
│  Internal link injection (sitemap crawl)        │
│  DALL-E 3 — images per chapter                  │
└───────────────────┬─────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────┐
│           PUBLISHING LAYER                       │
│  WordPress REST API → published / scheduled      │
│  Google Indexing API → submit URL                │
│  Sheets/Airtable → status update                 │
└─────────────────────────────────────────────────┘
```

#### Connected Tools

| Tool | Role |
|------|------|
| Perplexity Sonar API | Real-time research per topic |
| OpenAI GPT-4o | Outline + chapter writing |
| DALL-E 3 | Per-chapter images |
| WordPress REST API | Publishing |
| Airtable | Content queue management |
| Google Indexing API | Immediate indexing |
| Sitemap parser (HTTP) | Internal link source |

#### Notes for B2B Marketing Analytics

- Best for high-content-depth pages (e.g., "Marketing Attribution Guide for SaaS Companies")
- Set Perplexity model to `sonar-deep-research` for authoritative B2B content
- Limit to 50 internal links per article; the workflow has a default cap of 20
- Schedule for off-peak hours to stay within WordPress API rate limits

---

## WORKFLOW 3 {#workflow-3}

### n8n: Multi-Level WordPress Blog Generator (PerplexityAI + OpenAI)

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/3852-multi-level-wordpress-blog-generator-with-perplexityai-research-and-openai-content/
**Category:** AI content fill / deep-research mass generation
**Complexity:** High (5/5)
**Setup Time:** 6–12 hours

#### Description

The "v2 evolution" of the Auto-Blogging Pro above. Introduces recursive sub-topic breakdown: each topic → subtopics → sub-subtopics, each researched independently via PerplexityAI. Can generate e-book-length content (5,000–15,000 words) per page. Supports batch processing via Google Sheets trigger for multi-topic queues. Uses OpenAI's `gpt-image-1` for images.

#### Step-by-Step Flow

```
[Google Sheets trigger OR n8n Form (single topic)]
       ↓
[Perplexity — research top-level topic]
       ↓
[OpenAI — generate list of N subtopics]
       ↓
[Loop: for each subtopic]
       │  ↓
       │  [Perplexity — research subtopic]
       │  ↓
       │  [OpenAI — generate list of sub-subtopics (optional)]
       │     ↓
       │     [Loop: research + write each sub-subtopic]
       │  ↓
       │  [Assemble subtopic section with images]
       ↓
[Combine all sections into final HTML]
       ↓
[WordPress — publish, set categories/tags]
       ↓
[Sheets — log URL + word count + publish date]
```

#### Connected Tools

| Tool | Role |
|------|------|
| PerplexityAI Sonar | Multi-level research |
| OpenAI GPT-4o | Outline generation + writing |
| OpenAI gpt-image-1 | Image generation |
| WordPress REST API | Publishing with full metadata |
| Google Sheets | Batch topic queue |

#### Notes for B2B Marketing Analytics

- Ideal for "pillar page" generation: "Complete Guide to Marketing Analytics" with 20+ subtopics
- Caution: each page takes 3–8 minutes of API calls; budget accordingly
- Set categories per row in Sheets for automatic WordPress taxonomy mapping

---

## WORKFLOW 4 {#workflow-4}

### n8n: Generate & Publish SEO Articles — Claude AI + Webflow + Image Generation

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/5374-generate-and-publish-seo-articles-with-claude-ai-webflow-and-image-generation/
**Category:** AI content fill + CMS publishing (Webflow)
**Complexity:** Medium (3/5)
**Setup Time:** 3–5 hours

#### Description

The primary workflow for Webflow-based pSEO. Uses Anthropic Claude (not OpenAI) for higher-quality, more nuanced B2B content. Performs SEO validation checks (keyword coverage, readability score, schema markup), auto-generates relevant images, uploads to Webflow CMS library, publishes CMS items, and notifies the team via Slack.

#### Step-by-Step Flow

```
[Webhook trigger OR Schedule]
       ↓
[Google Sheets — read keyword + template data]
       ↓
[Claude AI — generate SEO-optimized article draft]
       ↓
[SEO Validation — keyword coverage check, readability]
       ↓
[Image Generator (HTTP → DALL-E / Stability) — generate featured image]
       ↓
[Webflow API — upload image to CMS media library]
       ↓
[Webflow CMS API — create CMS item with all fields]
       ↓
[Webflow API — publish item]
       ↓
[Slack — notify team of new page]
```

#### Architecture Diagram

```
Google Sheets
(keyword + template fields)
        │
        ▼
  Claude claude-sonnet-4-6 ──── anthropic.com API
        │
        ▼
  SEO Validator node (JS)
  - keyword density check
  - title tag length check
  - meta description check
        │
        ▼
  Image Generator ──── HTTP → DALL-E / Stability AI
        │
        ▼
  Webflow CMS API
  ├── Upload image
  ├── Create CMS item (slug, title, body, meta)
  └── Publish item
        │
        ▼
  Slack notification
```

#### Connected Tools

| Tool | Role |
|------|------|
| Anthropic Claude | Article generation |
| Google Sheets | Input data source |
| DALL-E / Stability AI | Image generation |
| Webflow CMS API | Page creation + publishing |
| Slack | Team notifications |

#### Notes for B2B Marketing Analytics

- Webflow supports up to 10,000 CMS items per collection — sufficient for most pSEO campaigns
- Claude produces better B2B-style prose than GPT-4o for analytical topics
- Add a custom JS node for reading score (Flesch-Kincaid) before publishing

---

## WORKFLOW 5 {#workflow-5}

### n8n: Automated SEO Content Engine — Claude AI + Scrapeless + Competitor Analysis

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/5985-automated-seo-content-engine-with-claude-ai-scrapeless-and-competitor-analysis/
**Category:** Competitor-driven content generation
**Complexity:** High (4/5)
**Setup Time:** 5–8 hours

#### Description

A sophisticated content engine that reads top-10 SERP results for a keyword before writing — mimicking what an SEO writer would do manually. Uses Scrapeless (or Apify) to scrape competitor pages, extracts their H2 structure and key claims, feeds all of this as context to Claude AI which then writes a superior, differentiated page. Stores articles in Supabase for review before publishing.

**Alternate version:** https://n8n.io/workflows/8946-generate-seo-content-with-claude-ai-and-competitor-analysis-using-apify/

#### Step-by-Step Flow

```
[Webhook / Schedule trigger]
       ↓
[Google Sheets — fetch target keyword]
       ↓
[Scrapeless / Apify — fetch top-10 SERP results for keyword]
       ↓
[HTTP Request — scrape each competitor URL (HTML)]
       ↓
[Code node — extract headings, key facts, word counts]
       ↓
[Claude AI — "write a better article than these competitors" prompt]
       │  (receives: keyword, competitor outlines, word count targets)
       ↓
[Supabase — store draft article + metadata]
       ↓
[Optional: Human review gate via approval webhook]
       ↓
[WordPress / Webflow API — publish approved article]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Scrapeless / Apify | SERP scraping + competitor content extraction |
| Anthropic Claude | Content writing (competitor-aware) |
| Google Sheets | Keyword input |
| Supabase | Draft storage + review queue |
| WordPress / Webflow | Publishing |

#### Notes for B2B Marketing Analytics

- Critical for competitive niches: "marketing analytics software comparison", "attribution tool reviews"
- Scrapeless handles JavaScript-rendered pages; Apify is cheaper for simpler HTML
- Add a "content uniqueness" check via Copyscape API before publishing

---

## WORKFLOW 6 {#workflow-6}

### n8n: Multi-Agent SEO Blog System with Internal Hyperlinks (E-commerce)

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/8654-multi-agent-seo-optimized-blog-writing-system-with-hyperlinks-for-e-commmerce/
**Category:** Multi-agent content generation + internal linking automation
**Complexity:** Very High (5/5)
**Setup Time:** 8–16 hours

#### Description

The most architecturally sophisticated n8n SEO workflow available. Deploys 4 specialized AI sub-agents: Researcher, Outliner, Writer, Editor. Each agent has specific system prompts and tools. A fifth agent handles internal linking: it crawls your sitemap, builds a URL→topic map, then automatically injects the top 3–5 most relevant internal links into each article section. Uses Airtable as the content management hub.

#### Step-by-Step Flow

```
[Airtable — new record triggers workflow]
       ↓
[Agent 1: RESEARCHER]
  - Perplexity: research topic
  - Extract: stats, quotes, PAA questions
       ↓
[Agent 2: OUTLINER]
  - Generate H2/H3 structure
  - Map keyword intent to each section
       ↓
[Agent 3: WRITER — loop per section]
  - OpenAI: write section body
  - Inject facts from Researcher
       ↓
[Agent 4: INTERNAL LINK AGENT]
  - Crawl sitemap (XML parser)
  - Vector-match each section to existing pages
  - Inject top-5 anchor text links
       ↓
[Agent 5: EDITOR]
  - Final quality pass
  - SEO checklist verification
       ↓
[WordPress API — publish]
       ↓
[Airtable — update status + URL]
```

#### Architecture Diagram

```
Airtable (content hub)
        │
        ▼
┌───────────────────────────────────────┐
│         MULTI-AGENT PIPELINE          │
│                                       │
│  [Researcher Agent] → Perplexity      │
│          ↓                            │
│  [Outliner Agent] → OpenAI            │
│          ↓                            │
│  [Writer Agent Loop] → OpenAI         │
│          ↓                            │
│  [Internal Link Agent]                │
│    ├── Sitemap XML crawler            │
│    ├── Semantic URL matcher           │
│    └── Anchor injection               │
│          ↓                            │
│  [Editor Agent] → OpenAI             │
└───────────────────┬───────────────────┘
                    │
                    ▼
          WordPress REST API
          (publish + metadata)
                    │
                    ▼
          Airtable status update
```

#### Connected Tools

| Tool | Role |
|------|------|
| Airtable | Content queue + CMS management |
| Perplexity Sonar | Research agent |
| OpenAI GPT-4o | Outliner + Writer + Editor agents |
| Sitemap XML parser | Internal link source |
| WordPress REST API | Publishing |

#### Notes for B2B Marketing Analytics

- Internal link agent is the key differentiator — prevents "orphan page" syndrome
- Default cap: 20 internal links per article (configurable)
- Pre-populate Airtable with 500+ keyword rows for bulk launch
- Recommend starting with 5-article batch to tune agent prompts before scaling

---

## WORKFLOW 7 {#workflow-7}

### n8n: Programmatic SEO — Google Sheets + Dorik CMS

**Platform:** n8n
**Source URL:** https://community.n8n.io/t/programmatic-seo-using-n8n-google-sheets-dorik-cms/145439
**Category:** Sheets-to-CMS pipeline (no-code CMS)
**Complexity:** Low-Medium (2/5)
**Setup Time:** 2–4 hours

#### Description

A community-contributed workflow that uses Dorik (a no-code website builder with CMS API support) as the publishing target. Particularly useful for non-WordPress setups. Reads rows from Google Sheets, applies a template, and creates pages via Dorik's API. Good for businesses that want a simpler CMS than WordPress/Webflow.

#### Step-by-Step Flow

```
[Schedule Trigger — daily]
       ↓
[Google Sheets — read all rows with status != "published"]
       ↓
[OpenAI / Claude — generate body content per row]
       ↓
[HTTP Request → Dorik CMS API — create page]
       ↓
[Google Sheets — update row status to "published"]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Sheets | Data source (keyword + template fields) |
| OpenAI / Claude | Content generation |
| Dorik CMS API | Page creation |

#### Notes for B2B Marketing Analytics

- Dorik's free plan limits to 3 websites; Pro plan ($15/mo) allows unlimited pages
- Simpler alternative to Webflow; less design flexibility but faster setup
- Good proof-of-concept workflow before committing to a full stack

---

## WORKFLOW 8 {#workflow-8}

### n8n: Automate Shopify/E-commerce SEO — GPT-4o + Claude Multi-Agent System

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/7511-automate-shopify-seo-content-creation-with-gpt-4o-and-claude-multi-agent-system/
**Category:** Product page bulk generation (e-commerce, adaptable to B2B)
**Complexity:** Very High (5/5)
**Setup Time:** 8–16 hours

#### Description

Enterprise-grade multi-agent workflow for bulk product/service page SEO. Uses a Central Orchestrator agent that delegates to: Description Agent (GPT-4o), Metafield Agent (Claude Sonnet), SEO Agent (Claude Haiku). Integrates Haloscan API for real-time keyword research and cannibalization prevention. Updates pages via Shopify GraphQL mutations. Adaptable to WordPress or any CMS with API access.

#### Step-by-Step Flow

```
[Webhook trigger → product IDs list]
       ↓
[Shopify API — fetch product details]
       ↓
[Haloscan API — keyword research per product]
       ↓
[SERP overlap check — prevent keyword cannibalization]
       ↓
[Central Orchestrator Agent — assign tasks]
       │
       ├─→ [Description Agent (GPT-4o): 150-300 word description]
       │
       ├─→ [Metafield Agent (Claude): 6 custom fields with HTML]
       │
       └─→ [SEO Agent (Claude): title tag + meta description]
       ↓
[Shopify GraphQL API — update product]
       ↓
[Google Sheets — log changes + metrics]
```

#### Connected Tools

| Tool | Role |
|------|------|
| OpenAI GPT-4o | Product description generation |
| Anthropic Claude Sonnet | Metafield + SEO metadata |
| Haloscan API | Keyword research + cannibalization check |
| Shopify GraphQL API | Product updates |
| Google Sheets | Audit log |

#### Notes for B2B Marketing Analytics

- Adaptable: replace Shopify with WordPress + WooCommerce or any CMS API
- Cannibalization prevention is critical when generating 1,000+ pages on similar topics
- The metafield/structured data approach maps well to B2B service/tool comparison pages

---

## WORKFLOW 9 {#workflow-9}

### n8n: Yoast/Rank Math Bulk Meta-Tag Updater for WordPress

**Platform:** n8n
**Source URLs:**
- Yoast version: https://n8n.io/workflows/7180-automate-seo-title-and-description-updates-for-wordpress-with-yoast-seo-api/
- Rank Math version: https://n8n.io/workflows/4646-rank-math-bulk-title-and-description-optimizer-for-wordpress/
- WooCommerce + AI: https://n8n.io/workflows/2963-automate-woocommerce-seo-with-yoast-and-ai-powered-meta-tag-generation-for-free/
- GPT-5 nano + Yoast: https://n8n.io/workflows/8423-automate-wordpress-seo-optimization-with-gpt-5-nano-yoast-seo/
**Category:** Bulk SEO metadata update for existing pages
**Complexity:** Low-Medium (2/5)
**Setup Time:** 1–3 hours

#### Description

Addresses a critical pSEO need: after bulk-generating thousands of pages, you need AI-written meta titles and descriptions for each. This workflow reads all WordPress posts via REST API (or a Google Sheet with post IDs), generates optimized meta tags using AI, and updates Yoast or Rank Math SEO metadata via their respective API endpoints. Essential complement to any page generation workflow.

#### Step-by-Step Flow

```
[Schedule Trigger / Manual]
       ↓
[Google Sheets — list of post_ids + target keywords]
       OR
[WordPress REST API — fetch all posts with empty Yoast data]
       ↓
[Loop — for each post]
       │  ↓
       │  [OpenAI / GPT-5 nano — generate title tag (55–60 chars)]
       │  ↓
       │  [OpenAI — generate meta description (140–160 chars)]
       │  ↓
       │  [HTTP POST → /wp-json/yoast-api/v1/update-meta]
       ↓
[Google Sheets — log success/failure per post]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Sheets | Post ID + keyword input |
| OpenAI GPT-5 nano / OpenRouter | Meta tag generation |
| WordPress Yoast SEO API | Metadata update endpoint |
| Rank Math REST API | Alternative metadata target |

#### Notes for B2B Marketing Analytics

- Run this AFTER bulk page generation as a post-processing step
- GPT-5 nano is extremely cheap — suitable for updating 10,000+ pages affordably
- Yoast SEO API Manager plugin required (free companion plugin)
- Rank Math version works with standard WordPress REST API — no extra plugin needed

---

## WORKFLOW 10 {#workflow-10}

### n8n: Sitemap → Google Indexing API + Bing IndexNow (Dual Submission)

**Platform:** n8n
**Source URLs:**
- Main template: https://n8n.io/workflows/8778-workflow-for-submitting-changed-sitemap-urls-using-google-indexing-api-and-bing-indexnow/
- Oncrawl version: https://n8n.io/workflows/11948-submit-sitemap-urls-from-oncrawl-to-google-indexing-api-and-indexnow/
- Simple Google-only: https://n8n.io/workflows/2123-simple-google-indexing-workflow-in-n8n/
- Auto-index: https://n8n.io/workflows/2210-get-your-website-indexed-by-google-automatically/
**Category:** Indexing submission
**Complexity:** Medium (3/5)
**Setup Time:** 2–4 hours

#### Description

The definitive indexing automation for programmatic SEO. After generating hundreds of pages, this workflow parses your sitemap.xml, filters URLs modified within the last N days (configurable, default 7), checks GSC to see which are already indexed, and submits all non-indexed URLs to both Google Indexing API and Bing IndexNow simultaneously. Runs on a daily schedule.

#### Step-by-Step Flow

```
[Schedule Trigger — daily at 6am]
       ↓
[HTTP Request — fetch sitemap.xml]
       ↓
[XML Parser — extract all URLs + lastmod dates]
       ↓
[Filter — URLs modified within last 7 days]
       ↓
[Google Search Console API — check indexing status per URL]
       ↓
[Filter — keep only "not indexed" URLs]
       ↓
[Split: Google + Bing paths]
│
├─→ [HTTP POST → Google Indexing API (URL_UPDATED)]
│      (batch: 100 URLs per request)
│
└─→ [HTTP POST → IndexNow API]
       (submit to: Bing, Yandex, Seznam simultaneously)
       ↓
[Google Sheets — log submitted URLs + timestamp]
       ↓
[Slack — daily indexing report]
```

#### Architecture Diagram

```
sitemap.xml
     │
     ▼
n8n XML Parser
     │
     ▼
Date filter (last 7 days)
     │
     ▼
GSC Indexing Status Check
     │
     ▼
Non-indexed URLs
     │
     ├──────────────────────────────┐
     ▼                              ▼
Google Indexing API           IndexNow Protocol
(job-posting format)     (Bing + Yandex + Seznam)
     │                              │
     └──────────────┬───────────────┘
                    ▼
            Google Sheets log
                    │
                    ▼
            Slack daily report
```

#### Connected Tools

| Tool | Role |
|------|------|
| sitemap.xml (HTTP) | URL source |
| Google Search Console API | Check current indexing status |
| Google Indexing API | Submit to Google |
| IndexNow API | Submit to Bing/Yandex/Seznam |
| Google Sheets | Submission log |
| Slack | Reporting |

#### Notes for B2B Marketing Analytics

- Google Indexing API officially only supports Job Postings and Live Streaming schemas, but works for all URLs in practice
- Yandex supports IndexNow — critical for the Russian market B2B audience
- Rate limit: 200 URLs/day for Google Indexing API on free quota; 100,000/day for IndexNow
- Run immediately after bulk page publishing for fastest indexing

---

## WORKFLOW 11 {#workflow-11}

### n8n: Automated SEO Indexing — Sitemap to GSC + Indexing API (Full Pipeline)

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/11979-automated-seo-indexing-sitemap-to-gsc-and-indexing-api/
**Category:** Indexing automation (comprehensive)
**Complexity:** High (4/5)
**Setup Time:** 3–5 hours

#### Description

The most complete indexing automation: fetches XML sitemap, filters for recent content, checks current indexing status via GSC API, automatically submits non-indexed URLs to Google Indexing API. Includes error handling for rate limits and a retry mechanism for failed submissions. Designed specifically for large-scale pSEO deployments.

#### Step-by-Step Flow

```
[Schedule Trigger — configurable interval]
       ↓
[HTTP Request — fetch XML sitemap(s)]
       ↓
[XML → JSON parser — extract URL + lastmod pairs]
       ↓
[Date filter — only URLs newer than threshold]
       ↓
[GSC API batch check — get indexing status for each URL]
       ↓
[Filter — NOT_INDEXED or CRAWLED_BUT_NOT_INDEXED]
       ↓
[Batch submit → Google Indexing API]
       ↓
[Error handler — log failures + retry logic]
       ↓
[Sheets — update indexing status per URL]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Search Console API | Indexing status verification |
| Google Indexing API | URL submission |
| sitemap.xml | URL discovery |
| Google Sheets | Status tracking |

---

## WORKFLOW 12 {#workflow-12}

### n8n: IndexNow XML Sitemap Auto-Submission

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/13775-index-your-website-using-indexnow-and-your-xml-sitemap/
**Category:** Indexing / IndexNow protocol
**Complexity:** Low (1/5)
**Setup Time:** 30–60 minutes

#### Description

The simplest indexing automation. Parses XML sitemap, filters by `lastmod` date, and submits all recent URLs to IndexNow in a single batch API call. IndexNow notifies Bing, Yandex, Seznam, and other participating search engines simultaneously. Perfect starting point before setting up the more complex Google Indexing API workflow.

#### Step-by-Step Flow

```
[Schedule Trigger — daily]
       ↓
[HTTP Request — fetch sitemap.xml]
       ↓
[XML → JSON — extract URLs + lastmod]
       ↓
[Filter — lastmod within last 24 hours]
       ↓
[HTTP POST → api.indexnow.org/indexnow]
  Body: { key, urlList: [...] }
       ↓
[Log → Google Sheets]
```

#### Connected Tools

| Tool | Role |
|------|------|
| sitemap.xml | URL source |
| IndexNow API | Multi-engine submission (Bing, Yandex, Seznam) |
| Google Sheets | Submission log |

#### Notes for B2B Marketing Analytics

- Yandex supports IndexNow — fastest path to Yandex indexing for Russian market
- Free, no API key cost
- Use alongside Google Search Console manual indexing for Google

---

## WORKFLOW 13 {#workflow-13}

### n8n: SEO Keyword Rank Tracker — SERP API + Google Sheets

**Platform:** n8n
**Source URLs:**
- SerpAPI + Sheets: https://n8n.io/workflows/3792-track-seo-keyword-position-in-google-serp-google-sheets-serpapi-integration/
- LLaMA + Apify SERP: https://n8n.io/workflows/4301-monitor-seo-keyword-rankings-with-llama-ai-and-apify-google-serp-scraping/
- Bright Data + Sheets: https://n8n.io/workflows/4310-track-google-search-rankings-with-bright-data-google-sheets-and-gmail/
- GSC-based: https://n8n.io/workflows/5303-google-search-console-and-analytics-analysis-with-ai-optimizations/
**Category:** Rank monitoring for generated pages
**Complexity:** Medium (3/5)
**Setup Time:** 2–4 hours

#### Description

Monitors search rankings for all programmatically generated pages. Reads keyword→URL pairs from Google Sheets, queries SerpAPI (or Apify, or Bright Data) for current position, logs new rankings to Sheets, compares to previous week, and sends alerts (Slack/Email/WhatsApp) when significant movements occur. Essential for measuring pSEO campaign results.

#### Step-by-Step Flow

```
[Schedule Trigger — weekly / daily]
       ↓
[Google Sheets — read keyword + target URL pairs]
       ↓
[SerpAPI / Apify — query Google SERP for each keyword]
       ↓
[Code node — extract position for target URL]
       ↓
[Google Sheets — append: keyword, date, position, delta]
       ↓
[Compare — current vs previous week position]
       ↓
[Filter — significant moves (>3 positions)]
       ↓
[Slack / Gmail / WhatsApp — send rank change alert]
```

#### Architecture Diagram

```
Google Sheets
(keyword → URL pairs)
        │
        ▼
  n8n Scheduler (weekly)
        │
        ▼
  SerpAPI / Apify
  (Google SERP results)
        │
        ▼
  Position Extractor (JS)
        │
        ▼
  Google Sheets
  (historical rank log)
        │
        ▼
  Delta Calculator
        │
        ▼
  Alert: Slack / Email
  (on significant movement)
```

#### Connected Tools

| Tool | Role |
|------|------|
| SerpAPI / Apify / Bright Data | SERP position data |
| Google Sheets | Keyword list + historical rank log |
| LLaMA / OpenAI | AI-powered ranking analysis (optional) |
| Slack / Gmail | Rank movement alerts |

#### Notes for B2B Marketing Analytics

- SerpAPI: $50/mo for 5,000 searches — sufficient for monitoring 500 pages weekly
- Use GSC-based workflow for free option (30,000 URL rows/month limit)
- Add city/device filtering for local or mobile rank tracking
- PostgreSQL option available for storing large rank history datasets

---

## WORKFLOW 14 {#workflow-14}

### n8n: DataForSEO Keyword Research + SERP Analysis → Google Sheets

**Platform:** n8n
**Source URLs:**
- Keyword research: https://n8n.io/workflows/7640-automate-real-time-seo-keyword-research-with-dataforseo-and-google-sheets/
- SERP analysis: https://n8n.io/workflows/10137-automate-seo-keyword-and-serp-analysis-with-dataforseo-and-google-sheets/
- OpenAI + DataForSEO: https://n8n.io/workflows/3908-comprehensive-seo-keyword-research-with-openai-and-dataforseo-analytics-to-nocodb/
- Semrush version: https://n8n.io/workflows/7635-automated-seo-keyword-tracking-and-research-via-semrush-api-in-google-sheets/
**Category:** Keyword research + data enrichment for page content
**Complexity:** Medium (3/5)
**Setup Time:** 2–4 hours

#### Description

Pre-generation keyword intelligence: before generating pages, this workflow enriches your keyword list with search volume, CPC, keyword difficulty, SERP features (featured snippets, PAA), and top-10 competitor data from DataForSEO (or Semrush). Outputs to Google Sheets for review, then feeds into content generation workflows. Critical for prioritizing which pages to generate first.

#### Step-by-Step Flow

```
[Manual trigger / Webhook]
       ↓
[Google Sheets — read seed keywords]
       ↓
[DataForSEO API — keyword data: volume, CPC, difficulty]
       ↓
[DataForSEO SERP API — top-10 results per keyword]
       ↓
[OpenAI — cluster keywords by intent + topic]
       ↓
[Google Sheets — write enriched keyword matrix]
       ↓
[Filter — high volume + low difficulty → priority queue]
       ↓
[Feed into content generation workflow via webhook]
```

#### Connected Tools

| Tool | Role |
|------|------|
| DataForSEO API | Volume, difficulty, SERP data |
| Semrush API (alternative) | Keyword metrics |
| OpenAI | Keyword clustering by intent |
| Google Sheets | Input + enriched output |
| NocoDB | Alternative storage for large datasets |

#### Notes for B2B Marketing Analytics

- DataForSEO costs ~$0.001 per keyword lookup — extremely cheap at scale
- Cluster by intent first: "marketing analytics [city]" vs "marketing analytics [industry]" → different templates
- Run this workflow first to build your pSEO keyword matrix before generating any content

---

## WORKFLOW 15 {#workflow-15}

### n8n: Competitor Keyword Gap Finder → Notion (DataForSEO)

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/13508-find-competitor-keyword-gaps-and-log-opportunities-to-notion-with-dataforseo/
**Category:** Data enrichment / competitive keyword discovery
**Complexity:** Medium (3/5)
**Setup Time:** 2–3 hours

#### Description

Identifies pSEO opportunities by finding keywords competitors rank for that you don't. Uses DataForSEO's domain comparison API to compare top 100 organic keywords between your domain and a competitor. Filters for high-value gaps (volume > N, difficulty < N), logs them to Notion as page creation tasks, triggering your content generation pipeline.

#### Step-by-Step Flow

```
[Manual trigger OR Schedule — weekly]
       ↓
[DataForSEO — fetch top 100 keywords for competitor domain]
       ↓
[DataForSEO — fetch top 100 keywords for your domain]
       ↓
[Code node — compute set difference (competitor_kws - your_kws)]
       ↓
[Filter — volume > 100, difficulty < 50]
       ↓
[Notion API — create page per keyword gap]
       (fields: keyword, volume, difficulty, competitor URL)
       ↓
[Slack — notify "N new pSEO opportunities found"]
```

#### Connected Tools

| Tool | Role |
|------|------|
| DataForSEO | Domain keyword comparison |
| Notion | Opportunity tracking + task creation |
| Slack | Opportunity notification |

---

## WORKFLOW 16 {#workflow-16}

### n8n: Technical SEO Audit — GPT-4o-mini + PageSpeed + GSC

**Platform:** n8n
**Source URLs:**
- Technical audit: https://n8n.io/workflows/9296-technical-seo-audits-with-gpt-4o-mini-and-multi-format-reporting-sheetsemail/
- Comprehensive audit: https://n8n.io/workflows/6540-comprehensive-seo-audit-with-gpt-4-specialists-using-analytics-search-console-and-pagespeed/
- Monitor + Slack: https://n8n.io/workflows/6730-audit-and-monitor-seo-performance-with-gpt-4-advisor-pagespeed-insights-and-slack-alerts/
- On-site audit: https://n8n.io/workflows/5106-seo-on-site-audit/
**Category:** Duplicate content check + technical SEO quality control
**Complexity:** High (4/5)
**Setup Time:** 4–6 hours

#### Description

Essential quality control for generated pages. Reads the sitemap, analyzes each generated URL for: meta tags completeness, title uniqueness (duplicate content detection), heading structure, internal links count, mobile responsiveness (PageSpeed API), Core Web Vitals, and GSC performance. Uses GPT-4o-mini to generate human-readable issue reports. Outputs to Google Sheets and sends email/Slack alerts.

#### Step-by-Step Flow

```
[Schedule Trigger — weekly]
       ↓
[Sitemap parser — get all generated page URLs]
       ↓
[Loop — for each URL]
       │  ↓
       │  [HTTP Request — fetch page HTML]
       │  ↓
       │  [Code node — extract: title, meta desc, H1, word count]
       │  ↓
       │  [PageSpeed API — Core Web Vitals per URL]
       │  ↓
       │  [GSC API — impressions + clicks + position for URL]
       ↓
[Duplicate detector — find identical titles/descriptions]
       ↓
[GPT-4o-mini — generate issue summary + recommendations]
       ↓
[Google Sheets — write full audit matrix]
       ↓
[Email / Slack — send audit report]
```

#### Connected Tools

| Tool | Role |
|------|------|
| sitemap.xml | URL discovery |
| PageSpeed Insights API | Core Web Vitals + performance |
| Google Search Console API | Real traffic performance data |
| OpenAI GPT-4o-mini | Issue analysis + recommendations |
| Google Sheets | Audit output |
| Gmail / Slack | Report delivery |

#### Notes for B2B Marketing Analytics

- Duplicate title/description detection is critical when generating 1,000+ pages with templates
- Run monthly after initial launch to catch canonicalization issues
- PageSpeed API is free (1,000 queries/day)

---

## WORKFLOW 17 {#workflow-17}

### n8n: Content SEO Audit — DataForSEO + Google Search Console

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/3809-generate-seo-content-audit-reports-with-dataforseo-and-google-search-console/
**Category:** Content quality audit for generated pages
**Complexity:** High (4/5)
**Setup Time:** 4–6 hours

#### Description

Crawls the site via DataForSEO's Crawler API, enriches each URL with GSC performance data (clicks, impressions, CTR, position), analyzes content for 5 categories: status issues, content quality, metadata SEO, internal linking, and performance. Generates a formatted HTML report suitable for client delivery.

#### Step-by-Step Flow

```
[Schedule Trigger — monthly]
       ↓
[DataForSEO Crawler API — crawl site, return all URLs + issues]
       ↓
[GSC API — match each URL to performance metrics]
       ↓
[Code node — join DataForSEO issues + GSC metrics]
       ↓
[GPT-4 — generate strategic recommendations]
       ↓
[HTML report generator — format as client-ready report]
       ↓
[Gmail — send HTML report to stakeholders]
```

#### Connected Tools

| Tool | Role |
|------|------|
| DataForSEO Crawler API | Site crawl + issue detection |
| Google Search Console | Performance data overlay |
| OpenAI GPT-4 | Strategic analysis |
| Gmail | Report delivery |

---

## WORKFLOW 18 {#workflow-18}

### n8n: Sitemap Generator & Visual Tree — Firecrawl + Google Sheets

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/7379-generate-website-sitemaps-and-visual-trees-with-firecrawl-and-google-sheets/
**Category:** Sitemap generation automation
**Complexity:** Low-Medium (2/5)
**Setup Time:** 1–2 hours

#### Description

Crawls a website via Firecrawl to discover all pages (including dynamically generated ones), builds a hierarchical URL tree, and exports the complete sitemap structure to Google Sheets. Also generates a visual tree diagram. Used to verify that all programmatically generated pages are discoverable and properly linked in the site hierarchy.

#### Step-by-Step Flow

```
[Manual Trigger / Webhook]
       ↓
[Firecrawl API — crawl site, follow all internal links]
       ↓
[Code node — parse URL hierarchy (depth 1/2/3)]
       ↓
[Google Sheets — write URL tree with parent/child relationships]
       ↓
[Mermaid diagram generator — create visual sitemap]
       ↓
[Slack / Email — share diagram]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Firecrawl API | Site crawler |
| Google Sheets | Sitemap data storage |
| Mermaid.js | Visual tree diagram |

---

## WORKFLOW 19 {#workflow-19}

### n8n: Internal Link Extractor from Webpage

**Platform:** n8n
**Source URL:** https://n8n.io/workflows/3167-extract-internal-links-from-a-webpage/
**Category:** Internal linking automation (helper workflow)
**Complexity:** Low (1/5)
**Setup Time:** 30–60 minutes

#### Description

A foundational utility workflow used as a sub-workflow by more complex systems. Given a URL, extracts all internal links (href attributes matching the site domain), deduplicates, and returns a structured list. Used by content generation workflows to build their internal linking index.

#### Step-by-Step Flow

```
[Webhook trigger — receives { url }]
       ↓
[HTTP Request — fetch URL HTML]
       ↓
[HTML parser — extract all <a href="..."> links]
       ↓
[Filter — only links matching domain]
       ↓
[Deduplicate]
       ↓
[Return JSON array of internal links]
```

#### Connected Tools

| Tool | Role |
|------|------|
| HTTP Request node | Page fetching |
| HTML Extract node | Link parsing |

---

## WORKFLOW 20 {#workflow-20}

### Make.com: Google Sheets → WordPress Blog Posts (ChatGPT)

**Platform:** Make.com
**Source URL:** https://www.make.com/en/templates/13682-generate-blog-posts-in-wordpress-using-data-from-google-sheets-and-chatgpt-completions
**Category:** Sheets-to-CMS pipeline
**Complexity:** Low-Medium (2/5)
**Setup Time:** 1–3 hours

#### Description

Make.com's canonical programmatic content template. Monitors a Google Sheet for new rows (each row = one page to generate), sends the keyword/topic to ChatGPT, gets back a full blog post (title + body + meta), and creates a WordPress post via the REST connector. Status column updated on completion.

#### Step-by-Step Flow

```
[Make Scheduler — every hour]
       ↓
[Google Sheets — Watch Rows (new rows only)]
       ↓
[OpenAI ChatGPT — generate blog post content]
       ↓
[WordPress — Create Post]
       ↓
[Google Sheets — Update Row (status: "published")]
```

#### Architecture Diagram

```
Google Sheets → Make.com Scheduler
                      │
                      ▼
              OpenAI ChatGPT API
                      │
                      ▼
              WordPress REST API
                      │
                      ▼
              Sheets status update
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Sheets | Keyword queue |
| OpenAI ChatGPT | Content generation |
| WordPress | Publishing |

#### Notes for B2B Marketing Analytics

- Make free tier: 1,000 operations/month; Pro ($9/mo): 10,000 ops
- Make has better error handling UI than n8n for non-technical users
- Can swap ChatGPT for Claude or Gemini via the OpenRouter module

---

## WORKFLOW 21 {#workflow-21}

### Make.com: Airtable + OpenAI → CMS Content Pipeline

**Platform:** Make.com
**Source URL:** https://medium.com/@billy-howell/airtable-make-com-for-programmatic-seo-75d6fe26dd88
**Reference:** https://www.schoolofcontent.net/blog/how-to-automate-content-creation-with-airtable-make-com-and-openais-api/
**Category:** Airtable-to-CMS pipeline / programmatic SEO
**Complexity:** Medium (3/5)
**Setup Time:** 3–5 hours

#### Description

The "Airtable-first" approach to pSEO with Make.com. Uses Airtable as the primary content database (better structured than Sheets for complex templates). An Airtable automation triggers Make when a record's status changes to "ready to generate". Make fetches the full record data, generates content with OpenAI, and publishes to WordPress/Webflow/Dorik. Airtable views serve as editorial queues.

#### Step-by-Step Flow

```
[Airtable Automation — record status → "ready to generate"]
       ↓
[Airtable Webhook → Make.com scenario trigger]
       ↓
[Make: Airtable — get record (all template fields)]
       ↓
[Make: OpenAI — generate content using field values]
       ↓
[Make: WordPress / Webflow API — create page]
       ↓
[Make: Airtable — update record status to "published" + URL]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Airtable | Content database + editorial queue |
| OpenAI | Content generation |
| WordPress / Webflow | Publishing |
| Make.com | Automation orchestration |

#### Notes for B2B Marketing Analytics

- Airtable's linked records let you build rich relational templates (e.g., industry → sub-industry → city → service)
- Best for teams that want a visual CMS-like interface for managing 500–5,000 pages
- Airtable free: 1,000 records/base; Pro ($20/user/mo): 50,000 records

---

## WORKFLOW 22 {#workflow-22}

### Make.com: SEO Question Discovery System (AI-Powered)

**Platform:** Make.com
**Source URL:** https://www.searchinfluence.com/blog/seo-automation/
**Category:** Keyword discovery / "People Also Ask" expansion for pSEO
**Complexity:** Medium (3/5)
**Setup Time:** 2–4 hours

#### Description

Automates discovery of long-tail keyword opportunities for pSEO page generation. Reads seed keywords from a spreadsheet, queries Google's "People Also Ask" via SERP API, clusters similar questions with AI, identifies high-volume patterns suitable for template-based page generation, and outputs a prioritized content plan.

#### Step-by-Step Flow

```
[Make Scheduler — weekly]
       ↓
[Google Sheets — read seed keyword list]
       ↓
[SERP API — fetch PAA questions per keyword]
       ↓
[OpenAI — cluster questions into topic groups]
       ↓
[Filter — groups with 10+ related questions → template candidates]
       ↓
[Google Sheets — write prioritized pSEO content plan]
       ↓
[Slack — notify content team]
```

#### Connected Tools

| Tool | Role |
|------|------|
| Google Sheets | Seed keywords + output |
| SERP API (SerpAPI / DataForSEO) | PAA question extraction |
| OpenAI | Question clustering + intent analysis |
| Slack | Team notification |

---

## WORKFLOW 23 {#workflow-23}

### GitHub: Marvomatic n8n SEO Templates Collection

**Platform:** n8n (GitHub open-source collection)
**Source URL:** https://github.com/Marvomatic/n8n-templates
**Category:** Collection / Repository
**Complexity:** Various
**Setup Time:** Varies per template

#### Description

An open-source collection of free and premium n8n templates specifically focused on SEO automation and content optimization. Includes HTML report generators, SEO analysis workflows, rank tracking templates, and content automation pipelines. The creator (Marvomatic) also sells a premium "n8n SEO Toolkit" that bundles 15+ pre-configured workflows.

#### Key Templates in Collection

| Template | Description |
|----------|-------------|
| Keyword rank tracker | Scheduled GSC polling + Sheets logging |
| Content gap finder | DataForSEO domain comparison |
| Technical SEO monitor | PageSpeed + meta tag checker |
| Backlink monitor | Ahrefs API → alert on lost links |
| SEO report generator | GA4 + GSC → client-ready HTML |

#### Connected Tools

- n8n, Google Search Console, DataForSEO, Ahrefs API, Google Analytics 4, Google Sheets, Slack

#### Purchase Options

- Free templates on GitHub
- Premium SEO Toolkit: https://marvomatic.com/products/n8n-seo-toolkit/ (~$97 one-time)

---

## WORKFLOW 24 {#workflow-24}

### GitHub: Awesome n8n Templates Collection (SEO Section)

**Platform:** n8n (community GitHub repo)
**Source URL:** https://github.com/enescingoz/awesome-n8n-templates
**Category:** Curated collection
**Complexity:** Various
**Setup Time:** Varies

#### Description

Community-maintained collection of 280+ n8n templates. The SEO and content automation sections include 30+ relevant workflows covering content generation, keyword research, rank tracking, and publishing automation. All available as importable JSON files.

#### Key SEO Templates

- SEO blog publishing for Jekyll + GPT-4 + GitHub: https://n8n.io/workflows/5598
- AI-powered product research + SEO content automation: https://n8n.io/workflows/5195
- Automated content strategy with Google Trends + Firecrawl + Claude: https://n8n.io/workflows/7372
- Weekly SEO competitor analysis + GPT-4 + Bright Data: https://n8n.io/workflows/5945
- Categorize SEO keywords + content strategy + Airtable: https://n8n.io/workflows/8721

---

## ARCHITECTURE PATTERNS {#architecture-patterns}

### Pattern A: Simple Batch Factory (Beginner)

```
Google Sheets (topics)
        │
   n8n Scheduler
        │
     OpenAI
        │
  WordPress API
        │
  Sheets status update
```
**Best for:** Getting started, < 500 pages, single template type
**Workflows:** #1, #20

---

### Pattern B: Research-First Pipeline (Intermediate)

```
Sheets/Airtable (keywords)
        │
   Perplexity Research
        │
   OpenAI / Claude Writing
        │
   Image Generation
        │
   WordPress / Webflow
        │
   Google Indexing API
        │
   Rank Tracking (SerpAPI)
```
**Best for:** 500–5,000 pages, B2B content depth required
**Workflows:** #2, #3, #4, #10, #13

---

### Pattern C: Competitor-Aware Engine (Advanced)

```
DataForSEO Keyword Gap Analysis
        │
   SERP Scraping (Scrapeless/Apify)
        │
   Competitor Content Extraction
        │
   Claude / GPT-4o (differentiated writing)
        │
   Supabase (review queue)
        │
   CMS Publishing
        │
   GSC + Indexing API
        │
   Rank Monitoring + Alerts
```
**Best for:** Competitive niches, 1,000+ pages, quality > quantity
**Workflows:** #5, #11, #14, #15, #16

---

### Pattern D: Multi-Agent Factory (Enterprise)

```
Airtable (content hub)
        │
   ┌────┴────┐
Research  Outline
 Agent    Agent
   └────┬────┘
        │
   Writer Agent (loop)
        │
   Internal Link Agent
   (sitemap vector match)
        │
   Editor Agent
        │
   CMS Publish
        │
   Yoast/Rank Math Bulk Update
        │
   Dual Indexing (Google + IndexNow)
        │
   Rank Tracker (weekly)
        │
   Duplicate Content Audit (monthly)
```
**Best for:** 5,000+ pages, teams, full automation
**Workflows:** #6, #8, #9, #10, #11, #13, #16

---

## STACK RECOMMENDATIONS {#stack-recommendations}

### For B2B Marketing Analytics Company

#### Recommended Stack: Pattern B → Pattern C evolution

**Phase 1 (Month 1–2): Validate with 100 pages**
- Data: Google Sheets (keyword matrix by industry/segment)
- Content: n8n Workflow #1 (Sheets → GPT-4o → WordPress)
- Indexing: n8n Workflow #12 (IndexNow, 30 min setup)
- Tracking: Google Search Console manual review

**Phase 2 (Month 2–4): Scale to 1,000 pages**
- Data: Migrate to Airtable (relational: industry × city × service type)
- Keywords: n8n Workflow #14 (DataForSEO enrichment)
- Content: n8n Workflow #2 (Perplexity research + internal links)
- Indexing: n8n Workflow #10 (Google Indexing API + IndexNow)
- Meta tags: n8n Workflow #9 (Yoast bulk updater)
- Tracking: n8n Workflow #13 (SerpAPI rank tracker)

**Phase 3 (Month 4+): Full automation at 5,000+ pages**
- Content: n8n Workflow #6 (multi-agent with internal linking)
- Competitor intel: n8n Workflow #5 + #15
- Quality control: n8n Workflow #16 (monthly audit)
- Duplicate detection: n8n Workflow #16 + #17

#### Keyword Templates for B2B Marketing Analytics

| Template Pattern | Example Pages | Est. Volume |
|-----------------|---------------|-------------|
| Marketing analytics for [industry] | marketing analytics for SaaS, for retail, for healthcare | 500 |
| [City] marketing analytics agency | Moscow marketing analytics, Saint Petersburg analytics | 200 |
| [Tool] vs [Tool] comparison | Google Analytics vs Amplitude, Mixpanel vs Heap | 150 |
| Marketing ROI calculator [segment] | marketing ROI calculator for B2B, for e-commerce | 100 |
| [Channel] attribution for [industry] | email attribution for SaaS, paid search attribution for retail | 400 |
| **Total** | | **~1,350 pages** |

---

## MASTER TEMPLATE INDEX {#master-index}

| # | Name | Platform | URL | Category | Complexity | Setup Time |
|---|------|----------|-----|----------|------------|------------|
| 1 | Google Sheets → WordPress SEO Factory | n8n | [Link](https://n8n.io/workflows/3085) | Mass generation | Medium | 2–4h |
| 2 | WordPress Auto-Blogging Pro + Deep Research | n8n | [Link](https://n8n.io/workflows/3041) | AI content fill | High | 4–8h |
| 3 | Multi-Level WP Blog Generator (Perplexity+OpenAI) | n8n | [Link](https://n8n.io/workflows/3852) | AI content | Very High | 6–12h |
| 4 | Generate & Publish SEO Articles — Claude + Webflow | n8n | [Link](https://n8n.io/workflows/5374) | CMS pipeline | Medium | 3–5h |
| 5 | SEO Content Engine — Claude + Scrapeless + Competitor | n8n | [Link](https://n8n.io/workflows/5985) | Competitor-driven | High | 5–8h |
| 6 | Multi-Agent SEO Blog + Internal Links (E-com) | n8n | [Link](https://n8n.io/workflows/8654) | Multi-agent | Very High | 8–16h |
| 7 | pSEO — Google Sheets + Dorik CMS | n8n | [Community](https://community.n8n.io/t/programmatic-seo-using-n8n-google-sheets-dorik-cms/145439) | Sheets-to-CMS | Low-Medium | 2–4h |
| 8 | Shopify SEO — GPT-4o + Claude Multi-Agent | n8n | [Link](https://n8n.io/workflows/7511) | Product pages | Very High | 8–16h |
| 9 | Yoast/Rank Math Bulk Meta-Tag Updater | n8n | [Yoast](https://n8n.io/workflows/7180) / [RankMath](https://n8n.io/workflows/4646) | SEO metadata | Low-Medium | 1–3h |
| 10 | Sitemap → Google Indexing API + IndexNow | n8n | [Link](https://n8n.io/workflows/8778) | Indexing | Medium | 2–4h |
| 11 | Automated SEO Indexing — Sitemap to GSC + API | n8n | [Link](https://n8n.io/workflows/11979) | Indexing | High | 3–5h |
| 12 | IndexNow XML Sitemap Auto-Submission | n8n | [Link](https://n8n.io/workflows/13775) | Indexing (quick) | Low | 30–60min |
| 13 | Keyword Rank Tracker — SERP + Sheets | n8n | [SerpAPI](https://n8n.io/workflows/3792) / [Apify](https://n8n.io/workflows/4301) | Rank monitoring | Medium | 2–4h |
| 14 | DataForSEO Keyword Research + SERP → Sheets | n8n | [Link](https://n8n.io/workflows/7640) | Data enrichment | Medium | 2–4h |
| 15 | Competitor Keyword Gap → Notion (DataForSEO) | n8n | [Link](https://n8n.io/workflows/13508) | Competitive intel | Medium | 2–3h |
| 16 | Technical SEO Audit — GPT-4o-mini + PageSpeed | n8n | [Link](https://n8n.io/workflows/9296) | Duplicate/quality check | High | 4–6h |
| 17 | Content SEO Audit — DataForSEO + GSC | n8n | [Link](https://n8n.io/workflows/3809) | Content audit | High | 4–6h |
| 18 | Sitemap Generator — Firecrawl + Sheets | n8n | [Link](https://n8n.io/workflows/7379) | Sitemap generation | Low-Medium | 1–2h |
| 19 | Internal Link Extractor | n8n | [Link](https://n8n.io/workflows/3167) | Internal linking | Low | 30–60min |
| 20 | Google Sheets → WordPress (ChatGPT) | Make.com | [Link](https://www.make.com/en/templates/13682) | Sheets-to-CMS | Low-Medium | 1–3h |
| 21 | Airtable + OpenAI → CMS Pipeline | Make.com | [Article](https://medium.com/@billy-howell/airtable-make-com-for-programmatic-seo-75d6fe26dd88) | Airtable pipeline | Medium | 3–5h |
| 22 | SEO Question Discovery System | Make.com | [Article](https://www.searchinfluence.com/blog/seo-automation/) | Keyword discovery | Medium | 2–4h |
| 23 | Marvomatic n8n SEO Templates Collection | n8n/GitHub | [GitHub](https://github.com/Marvomatic/n8n-templates) | Collection | Various | Varies |
| 24 | Awesome n8n Templates (280+) — SEO Section | n8n/GitHub | [GitHub](https://github.com/enescingoz/awesome-n8n-templates) | Collection | Various | Varies |

---

## ADDITIONAL RESOURCES

### Related n8n Templates (Not Profiled Above)

- **SEO Blog for Jekyll + GPT-4 + GitHub:** https://n8n.io/workflows/5598 — static site generation pipeline
- **Perplexity → HTML content pipeline:** https://n8n.io/workflows/2682 — lightweight research-to-content
- **Auto GSC weekly report:** https://n8n.io/workflows/3712 — automated client reporting
- **Semrush competitor analysis:** https://n8n.io/workflows/7463 — competitive data logging
- **Google Trends + Firecrawl + Claude strategy:** https://n8n.io/workflows/7372 — trend-driven content planning
- **AI keyword categorizer + Airtable:** https://n8n.io/workflows/8721 — pSEO keyword clustering
- **Ghost CMS + GPT-4 + Claude publisher:** https://n8n.io/workflows/7920 — Ghost CMS variant
- **Multi-agent AI creator + OpenRouter + DALL-E:** https://n8n.io/workflows/10293 — provider-agnostic multi-agent
- **SEO blueprint report generator:** https://n8n.io/workflows/3583 — service page planning
- **WooCommerce + Yoast AI meta tags (free):** https://n8n.io/workflows/2963 — e-commerce variant

### Key Community Discussions

- n8n Community: Automating SEO Internal Linking — https://community.n8n.io/t/automating-seo-internal-linking/50703
- Make Community: WordPress automation from Airtable — https://community.make.com/t/automating-wordpress-websites-from-airtable/1341
- DEV.to: How 2,800+ SEO pages generated for n8n workflows using Next.js — https://dev.to/iloven8n/how-i-generated-2800-seo-pages-for-n8n-workflows-using-nextjs-2p5k

### GitHub Workflow Collections

- **All n8n workflows (4,343 JSONs):** https://github.com/Zie619/n8n-workflows
- **n8n workflows catalog:** https://github.com/nusquama/n8nworkflows.xyz
- **Marvomatic SEO templates:** https://github.com/Marvomatic/n8n-templates
- **Awesome n8n templates (280+):** https://github.com/enescingoz/awesome-n8n-templates

---

*Research compiled April 2026. All n8n workflow IDs are stable links. Make.com template IDs may change — verify via make.com/en/templates search.*
