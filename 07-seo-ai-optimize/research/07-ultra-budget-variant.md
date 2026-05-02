# Ultra-Budget SEO+AI Channel — $0–50/mo Variant

**Channel:** 07 — SEO + AI Content Optimization  
**Variant:** Ultra-Budget (V0)  
**Constraint:** $0–50/mo hard cap on paid tools  
**LLM constraint:** Western LLMs only — Claude, GPT-5-mini, Gemini 2.5 Flash  
**Date:** April 2026  
**Basis:** Research reports 01–06 (this file supersedes no prior variant — it adds V0 below V1)

---

## Why Ultra-Budget Is Viable for SEO

SEO is the one digital channel where the highest-value tools are genuinely free. Unlike ads (you must spend to run), unlike influencer (you must pay talent), SEO's core loops run on free APIs and open-source software:

- Google Search Console API — free, direct from Google
- Yandex Webmaster API — free, direct from Yandex
- Yandex Metrica — free web analytics with session recordings
- Google Keyword Planner — free with a Google Ads account (no spend required)
- Bing Webmaster Tools — free 1,000 SERP calls/month via API
- Ahrefs Webmaster Tools — free for site owners who verify their domain
- IndexNow — free indexing protocol (Google + Yandex + Bing simultaneously)
- Screaming Frog Free — 500 URL crawl limit but covers most sites at launch
- WordPress + Yoast Free + RankMath Free — zero cost CMS stack
- n8n self-hosted — zero cost orchestration (requires a VPS, ~$5/mo counted as infrastructure)
- Claude subscription — user's existing Anthropic subscription covers content generation

The only realistic paid item is a $5–10/mo VPS for n8n self-hosting. Everything else stays at $0.

---

## The $0–50/mo Stack — Master Table

| Layer | Tool | Cost/mo | Notes |
|-------|------|---------|-------|
| **Keyword research** | Google Keyword Planner | $0 | Requires Google Ads account (no spend required) |
| **Keyword research (Yandex)** | Yandex.Wordstat (web) | $0 | Manual use; API quota available free |
| **Keyword research supplement** | Ahrefs Webmaster Tools | $0 | Free for verified site owners; volume + KD for your own pages |
| **SERP data** | Bing Search API free tier | $0 | 1,000 calls/mo free; captures Bing SERP for keyword research |
| **SERP data (alt)** | SerpApi free tier | $0 | 100 calls/mo Google SERP; use for high-value keyword spot checks |
| **Content generation** | Claude (user subscription) | $0 | User's existing Claude subscription; Pro plan = ~unlimited for this volume |
| **Content generation (bulk)** | Gemini 2.5 Flash API | ~$2–5 | Extremely cheap per token; use for high-volume draft passes |
| **Image generation** | gpt-image-1 | ~$5–10 | 5–10 article hero images/mo at ~$0.04–0.08 per image |
| **Image generation (alt)** | Flux Pro 2 (fal.ai) | ~$0.05/img | Comparable quality; $3–5 for 50+ images |
| **Technical crawler** | Screaming Frog Free | $0 | 500 URL limit; sufficient for site <500 pages |
| **On-page SEO** | Yoast SEO Free | $0 | WordPress plugin; meta, schema basics |
| **On-page SEO (alt)** | RankMath Free | $0 | Better free tier than Yoast; schema, sitemap, redirects |
| **Internal linking** | Link Whisper (trial) | $0 | 14-day trial; use for initial link audit and suggestions |
| **Schema markup** | schema-dts (npm) | $0 | TypeScript JSON-LD generation; open source (Google) |
| **Indexing** | Google Indexing API | $0 | Direct indexing ping to Google (for eligible content types) |
| **Indexing** | IndexNow | $0 | Single API key submits to Google, Bing, Yandex simultaneously |
| **Indexing (Yandex)** | Yandex Webmaster API | $0 | URL add endpoint for explicit Yandex submission |
| **Analytics (Google)** | Google Search Console | $0 | Canonical Google search data |
| **Analytics (Yandex)** | Yandex Webmaster | $0 | Yandex search data + behavioral signals |
| **Analytics (behavioral)** | Yandex Metrica | $0 | Free; includes Webvisor session recordings |
| **Technical audit** | Lighthouse CI | $0 | Core Web Vitals; runs via GitHub Actions (free tier) |
| **Orchestration** | n8n self-hosted | $5–10 | VPS only; n8n itself is free open-source |
| **CMS** | WordPress (self-hosted) | $5–10 | Shared hosting; already counted in most setups |
| **TOTAL** | | **$17–35/mo** | Within $0–50 hard cap |

**Budget ceiling check:** $17–35/mo base + $5–15 on-demand (images, extra Gemini calls) = **$22–50/mo maximum**. Confirmed within constraint.

---

## What You Do NOT Get at This Budget

Being explicit about exclusions prevents false expectations:

| Excluded Tool | Cost If Purchased | Impact of Exclusion | Workaround |
|--------------|------------------|--------------------|-|
| DataForSEO API | $1/1k calls × many calls | No bulk SERP data | Use Bing Search API free 1k/mo + SerpApi 100/mo |
| Keys.so | $43/mo | No Runet competitive intelligence | Yandex.Wordstat + manual competitor inspection |
| Semrush | $139/mo | No keyword database, backlink data | Google Keyword Planner + Ahrefs Webmaster Tools |
| Ahrefs Standard | $249/mo | No site-wide backlink data | Ahrefs Webmaster Tools free (your own site only) |
| Screaming Frog Cloud | $14–40/mo | No cloud scheduling | Screaming Frog Free (manual crawl, 500 URL limit) |
| SE Ranking | $44/mo | No automated rank tracking | Manual GSC + Yandex Webmaster check weekly |
| Topvisor | $18–30/mo | No daily Yandex rank tracking | Yandex Webmaster position reports (weekly) |
| Surfer SEO | $79/mo | No NLP content scoring | Manual SERP analysis + prompt-based Claude brief |
| Firecrawl | $16/mo | No automated competitor crawling | Manual copy of top 3 competitor URLs into Claude |
| Airtable | $20/mo | No content calendar | Google Sheets (free) |
| n8n Cloud | $20–50/mo | No managed workflows | n8n self-hosted on $5–10 VPS |

**Bottom line:** At $0–50/mo you get 60–70% of the automation capability of V3/V7 at 10% of the cost. The quality ceiling is the same (Claude generates the content). The main cost is more manual coordination.

---

## Architecture: V0 Ultra-Budget Pipeline

### Architecture Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                    WEEKLY TRIGGER (n8n self-hosted, cron)             │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         KEYWORD INTELLIGENCE             │
              │                                          │
              │  Google Keyword Planner (export CSV)     │
              │  + Yandex.Wordstat (manual export)       │
              │  + Bing Search API (1k free calls/mo)    │
              │  + SerpApi (100 free Google calls/mo)    │
              │  + Ahrefs Webmaster Tools (your site)    │
              │                                          │
              │  → Google Sheets: keyword queue          │
              └────────────────────┬────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         CONTENT BRIEF GENERATION         │
              │                                          │
              │  n8n: pull top keyword from Sheets       │
              │  → Bing Search API: fetch SERP top 5     │
              │  → Claude (subscription): generate brief │
              │    - intent analysis                     │
              │    - H2 skeleton                         │
              │    - semantic terms                      │
              │    - GEO/AEO requirements                │
              │    - schema type                         │
              │  → Store brief in Google Sheets          │
              └────────────────────┬────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         AI CONTENT GENERATION            │
              │                                          │
              │  Claude (subscription):                  │
              │    - 2,000–3,000 word article            │
              │    - Answer-first intro (40–60 words)    │
              │    - FAQ section for AEO                 │
              │    - Internal link placeholders          │
              │    - JSON-LD schema snippet              │
              │                                          │
              │  Russian content:                        │
              │    - Claude with Russian system prompt   │
              │    - Gemini 2.5 Flash for volume passes  │
              │                                          │
              │  Images:                                 │
              │    - gpt-image-1 ($0.04–0.08/img) OR    │
              │    - Flux Pro 2 ($0.05/img via fal.ai)  │
              │    - Imagen 4 (via Google AI API)        │
              └────────────────────┬────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         QUALITY GATE (Human, 10 min)     │
              │                                          │
              │  Telegram bot: draft → human review      │
              │  APPROVE → proceed to publish            │
              │  REJECT → back to Claude with feedback   │
              └────────────────────┬────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         PUBLISHING + INDEXING            │
              │                                          │
              │  WordPress REST API → publish            │
              │  RankMath Free: meta + schema            │
              │  IndexNow → Google + Bing + Yandex       │
              │  Yandex Webmaster API: explicit URL add  │
              │  Google Search Console: URL inspection   │
              └────────────────────┬────────────────────┘
                                   │
              ┌────────────────────▼────────────────────┐
              │         ANALYTICS + REPORTING            │
              │                                          │
              │  Weekly n8n pull:                        │
              │    Google Search Console API             │
              │    Yandex Webmaster API                  │
              │    Yandex Metrica API                    │
              │  → Google Sheets: ranking matrix         │
              │  → Telegram: weekly ranking delta report │
              │                                          │
              │  Technical audit:                        │
              │    Screaming Frog Free (monthly crawl)   │
              │    Lighthouse CI (GitHub Actions free)   │
              └──────────────────────────────────────────┘
```

---

## Tool Setup Guides — Free Tier Activation

### 1. Google Keyword Planner (free)

**Requirement:** Active Google Ads account (no spend required — just activate, do not run campaigns).

**Setup:**
1. Create Google Ads account at ads.google.com
2. Choose "Expert mode" → select "Create campaign without guidance"
3. Scroll to bottom → "Switch to Expert Mode" → do not set budget → you now have Keyword Planner access
4. Navigate: Tools → Keyword Planner → Discover new keywords
5. Export: Download as CSV → import to Google Sheets keyword queue

**What you get:** Exact Google search volume buckets (10, 100, 1k, 10k, 100k, 1M), CPC ranges, competition level, trends. No spend required. Updated monthly.

**Limitation:** Volumes shown as ranges (1k–10k), not exact, unless you spend $1+/mo on ads.

---

### 2. Ahrefs Webmaster Tools (free)

**Requirement:** Verify ownership of your domain.

**Setup:**
1. Sign up at ahrefs.com/webmaster-tools
2. Add and verify your site (Google Search Console or DNS verification)
3. Access: Site Explorer for your site only (backlinks, organic keywords, traffic)
4. Key free reports: Top pages, Organic keywords, Backlinks, Internal pages

**What you get:**
- Organic keywords your site ranks for (with positions, volume, KD)
- Backlinks to your site (full index)
- Content gap: compare your pages vs. competitors for specific URLs
- Site audit: 100+ checks on crawl errors, meta issues, speed

**Limitation:** Competitor analysis is limited. You can only view full data for sites you own. For competitor keywords, you see 5–10 results max.

---

### 3. Bing Search API — Free 1,000 calls/month

**Requirement:** Microsoft Azure account (free tier).

**Setup:**
1. Go to portal.azure.com → Create Resource → Bing Search v7
2. Select Free tier (F1): 1,000 transactions/month
3. Copy API key from resource dashboard
4. Endpoint: `https://api.bing.microsoft.com/v7.0/search`

**Usage in n8n:**
```json
{
  "method": "GET",
  "url": "https://api.bing.microsoft.com/v7.0/search",
  "headers": {
    "Ocp-Apim-Subscription-Key": "{{ $env.BING_API_KEY }}"
  },
  "qs": {
    "q": "{{ $json.keyword }}",
    "count": 10,
    "mkt": "ru-RU"
  }
}
```

**What you get:** Top 10 Bing SERP results per query (URL, title, snippet). Use for: competitor URL extraction → Claude brief context.

**Budget allocation:** 1,000 calls/mo = ~33 keyword briefs/day. More than enough for 4–8 articles/month target.

---

### 4. SerpApi Free Tier — 100 Google SERP calls/month

**Requirement:** SerpApi account.

**Setup:**
1. Sign up at serpapi.com → Free plan (no credit card required)
2. 100 searches/month
3. API key from dashboard

**Usage in n8n:**
```json
{
  "method": "GET",
  "url": "https://serpapi.com/search",
  "qs": {
    "q": "{{ $json.keyword }}",
    "location": "Russia",
    "hl": "ru",
    "gl": "ru",
    "api_key": "{{ $env.SERPAPI_KEY }}",
    "num": 10
  }
}
```

**Budget allocation:** 100 calls/mo = 100 Google SERP spot checks. Use strategically: only for highest-priority keywords before brief generation.

**Alternative:** Use Bing API (1k free calls) as primary SERP source; reserve SerpApi 100 calls for Google verification on top 3 target keywords per week.

---

### 5. Yandex.Wordstat (free, manual + API)

**Wordstat web (free, manual):**
- wordstat.yandex.ru — manual keyword research tool
- Enter seed keyword → view related terms + volumes for Russia
- Export: no native CSV export; use browser extension (Yandex Wordstat Assistant) or manual copy

**Wordstat API (free with quotas):**
- API documentation: https://wordstat.yandex.ru/#!/info
- Auth: OAuth 2.0 via Yandex ID
- Free quota: ~50,000 requests/day (generous for this scale)

**n8n integration:**
```json
{
  "method": "GET",
  "url": "https://api.direct.yandex.com/api/v5/keywordstatistics",
  "headers": {
    "Authorization": "Bearer {{ $env.YANDEX_OAUTH_TOKEN }}"
  }
}
```

**What you get:** Yandex search volume for Russian keywords. Essential for Russian content prioritization.

---

### 6. Yandex Webmaster API (free)

**Endpoint:** `https://api.webmaster.yandex.net/v4/`

**Capabilities used at zero cost:**
- URL add (force Yandex to crawl new URLs)
- Query analytics (keyword positions in Yandex)
- Host information (indexing status)
- Sitemap management

**n8n node (URL submission):**
```json
{
  "method": "POST",
  "url": "https://api.webmaster.yandex.net/v4/user/{{ $env.YANDEX_USER_ID }}/hosts/{{ $env.HOST_ID }}/indexing/reindex",
  "headers": {
    "Authorization": "OAuth {{ $env.YANDEX_OAUTH_TOKEN }}",
    "Content-Type": "application/json"
  },
  "body": {
    "urls": ["{{ $json.published_url }}"]
  }
}
```

**What you get:** Direct Yandex indexing trigger (equivalent of Google Indexing API but for Yandex). Pages indexed in hours instead of days.

---

### 7. Google Indexing API (free)

**Requirement:** Google service account + site verified in Search Console.

**Eligible content types:** JobPosting, BroadcastEvent (livestream), as well as any page via the "URL Updated" action for IndexNow.

**Better approach for general pages:** Use **IndexNow** instead — single ping to IndexNow.org propagates to Google, Bing, and Yandex simultaneously.

**IndexNow setup:**
1. Generate random key → place at `https://yourdomain.com/{key}.txt`
2. Submit to indexnow.org (automatic registration)
3. Then submit URLs via API:
```
POST https://api.indexnow.org/indexnow
{
  "host": "yourdomain.com",
  "key": "your-key",
  "urlList": ["https://yourdomain.com/new-article/"]
}
```

**Cost:** $0. Supported by Google, Bing, Yandex, Naver, Seznam.

---

### 8. Screaming Frog Free (500 URL limit)

**When the limit is sufficient:**
- New sites (< 500 pages): always sufficient
- Established sites: run monthly crawl on top 100–200 priority pages

**Key free features:**
- Broken links detection (404s)
- Redirect chains
- Missing meta titles/descriptions
- Duplicate content flags
- Image alt text missing
- Page speed summary
- XML sitemap generation

**Manual workflow (replaces n8n automation in paid versions):**
1. Run monthly crawl → export CSV
2. Filter: missing meta, 404s, redirect chains
3. Feed issues to Claude → generate fixes
4. Apply via WordPress admin or WordPress REST API

**Limit workaround for larger sites:** Crawl subdirectory by subdirectory using Screaming Frog's "Include" filter (e.g., `/blog/` path only). You can cover a 2,000-page site by crawling 500 pages per session, targeting 4 sessions/month.

---

### 9. Lighthouse CI — Free via GitHub Actions

**Setup:**
1. Add `.github/workflows/lighthouse.yml` to site repository:

```yaml
name: Lighthouse CI
on:
  push:
    branches: [main]
  schedule:
    - cron: '0 6 * * 1'  # weekly Monday 6am

jobs:
  lighthouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run Lighthouse
        uses: treosh/lighthouse-ci-action@v12
        with:
          urls: |
            https://yourdomain.com/
            https://yourdomain.com/blog/
          uploadArtifacts: true
          temporaryPublicStorage: true
```

**What you get:** Weekly Core Web Vitals report for key pages. Detects regressions automatically. GitHub Actions free tier: 2,000 minutes/month (well within budget).

**Cost:** $0 (GitHub free account).

---

### 10. n8n Self-Hosted (free software, ~$5–10/mo VPS)

**Recommended VPS options:**
- Hetzner Cloud CX11: €3.79/mo (2 vCPU, 4 GB RAM) — plenty for n8n
- DigitalOcean Droplet $6/mo (basic) — n8n one-click app available
- Contabo VPS S: €5.99/mo — good for self-hosting multiple services

**n8n install (Docker):**
```bash
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -e N8N_BASIC_AUTH_ACTIVE=true \
  -e N8N_BASIC_AUTH_USER=admin \
  -e N8N_BASIC_AUTH_PASSWORD=yourpassword \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n
```

**What you get:** Full n8n workflow automation — unlimited executions, 400+ integrations, webhook support. The $5–10/mo VPS also hosts WordPress if you prefer a single-server setup.

---

### 11. Image Generation — Cost Breakdown

**gpt-image-1 (OpenAI):**
- Standard quality 1024×1024: ~$0.04/image
- High quality: ~$0.08/image
- 10 article hero images/mo: $0.40–$0.80
- Budget: $5/mo covers 60–125 images

**Flux Pro 2 (via fal.ai):**
- ~$0.05/image
- Better photorealism than gpt-image-1 for product/lifestyle shots
- API: `POST https://fal.run/fal-ai/flux-pro/v1.1`

**Imagen 4 (via Google AI API):**
- Free tier includes limited image generation
- Higher photorealism; best for professional B2B imagery

**Recommended allocation at budget:**
- Hero images (1 per article, 4–6 articles): 4–6 images × $0.05 = $0.20–$0.30
- Section illustrations (optional): 1–2 per article × $0.04 = $0.04–$0.12
- Total: $0.24–$0.42/mo for images at 4–6 articles pace

**This is essentially $0** for the image budget. The $5–10 allocation is safety buffer.

---

## Content Generation — Claude Subscription Workflow

The user's existing Claude subscription covers all content generation at this volume. No API costs needed for the primary content pipeline.

### Claude (Subscription) — Russian Content System Prompt

```
You are an expert B2B content writer specializing in marketing analytics for Russian-speaking businesses. 

Always write in Russian (ru-RU), using the formal business register appropriate for C-level and marketing director audiences.

For each article:
1. Start with a direct answer to the target keyword query in the first 40–60 words (GEO/AEO requirement)
2. Use H2 and H3 structure with keyword-rich headings
3. Include 1 statistic per 150–200 words with a cited source
4. Add an FAQ section with 4–6 questions (AEO signal)
5. Length: 1,500–2,500 words
6. Include trust signals: reference industry standards, name specific frameworks, mention case study types
7. End with a clear CTA relevant to B2B analytics buyers
8. Output a JSON-LD Article schema snippet at the end

Avoid:
- Generic marketing language
- Unsubstantiated claims without source citations
- Translation-sounding prose (write natively, not translated from English)
```

### Claude (Subscription) — English Content System Prompt

```
You are an expert B2B SEO content writer for a marketing analytics company.

For each article:
1. Answer the target keyword directly in the first 40–60 words (GEO citation signal)
2. Structure: H1 → answer paragraph → H2 sections → FAQ → CTA
3. Statistics: 1 per 150 words with specific source attribution
4. Word count: 1,500–2,500 words
5. Include: internal link placeholders [LINK: anchor text]
6. Output at the end: JSON-LD schema (Article + FAQPage where applicable)
7. Write for GEO: assume ChatGPT and Perplexity may cite this content — be quotable and authoritative
```

### Gemini 2.5 Flash API — Budget Volume Drafts

Use for: First draft passes when you need 8–12 articles/month and want to minimize Claude subscription usage.

```python
from google import genai

client = genai.Client(api_key=GOOGLE_AI_KEY)

def generate_seo_draft(keyword: str, brief: str, language: str = "ru") -> str:
    lang_instruction = (
        "Write in Russian (ru-RU), formal business register." 
        if language == "ru" 
        else "Write in English, professional B2B tone."
    )
    
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
{lang_instruction}

Target keyword: {keyword}

Content brief:
{brief}

Requirements:
- Answer the keyword directly in first 40-60 words
- 1,500-2,000 words total
- Include FAQ section (4-5 questions)
- Include statistics with source citations
- Output JSON-LD schema at the end

Write the full article now.
"""
    )
    return response.text
```

**Cost at Gemini 2.5 Flash pricing (April 2026):** approximately $0.002–$0.005 per article draft. For 10 articles/month: $0.02–$0.05. Negligible.

---

## n8n Workflow — Ultra-Budget SEO Pipeline

### Workflow: Keyword Queue → Brief → Draft → Telegram Gate → Publish

```
CRON TRIGGER (every Monday 9am)
  │
  ├─→ Google Sheets node: fetch next 2 keywords from queue (status = "pending")
  │
  ├─→ FOR EACH keyword:
  │     │
  │     ├─→ Bing Search API: GET top 10 results for keyword
  │     │     (HTTP node, free 1k calls/mo)
  │     │
  │     ├─→ Code node: extract titles + snippets from Bing results
  │     │
  │     ├─→ Claude API node (or Claude subscription via webhook):
  │     │     Generate content brief from:
  │     │       - Target keyword
  │     │       - Bing SERP titles + snippets
  │     │       - Word count target
  │     │       - Schema type
  │     │       - GEO requirements
  │     │
  │     ├─→ Google Sheets: save brief (status = "brief-ready")
  │     │
  │     ├─→ Gemini 2.5 Flash API: generate first draft from brief
  │     │     (HTTP node → Google AI API)
  │     │
  │     ├─→ Google Sheets: save draft (status = "draft-ready")
  │     │
  │     ├─→ Telegram Bot: send draft preview to human reviewer
  │     │     Message: "Article ready for review: [keyword]
  │     │              Brief: [link to Sheets row]
  │     │              Draft: [first 500 chars preview]
  │     │              APPROVE ✅ or REJECT ❌"
  │     │
  │     └─→ WAIT for Telegram response (webhook or polling)
  │           │
  │           ├─→ APPROVED:
  │           │     ├─→ gpt-image-1 API: generate hero image for article
  │           │     ├─→ WordPress REST API: create post (draft)
  │           │     │     - title, content, meta description, slug
  │           │     │     - featured image upload
  │           │     │     - JSON-LD schema in post meta
  │           │     ├─→ WordPress REST API: publish post
  │           │     ├─→ IndexNow API: submit URL
  │           │     ├─→ Yandex Webmaster API: submit URL
  │           │     ├─→ Google Sheets: update status = "published"
  │           │     └─→ Telegram: "Published: [URL]"
  │           │
  │           └─→ REJECTED:
  │                 ├─→ Claude: revise draft with rejection notes
  │                 └─→ Telegram: send revised draft for re-review
  │
  └─→ Weekly analytics pull (separate sub-workflow, same cron):
        ├─→ Google Search Console API: fetch impressions, clicks, positions
        ├─→ Yandex Webmaster API: fetch query stats
        ├─→ Google Sheets: update ranking matrix
        └─→ Telegram: send weekly delta report
```

### n8n Nodes Required

| Node | Purpose | Cost |
|------|---------|------|
| Cron Trigger | Schedule weekly run | Free |
| Google Sheets | Keyword queue + draft storage | Free |
| HTTP Request (Bing API) | SERP data | Free (1k calls/mo) |
| HTTP Request (Claude API) | Brief + draft generation | Free (subscription) |
| HTTP Request (Gemini API) | Draft generation at volume | ~$0.005/article |
| HTTP Request (gpt-image-1) | Hero images | ~$0.05/image |
| Telegram Bot | Human review gate + reporting | Free |
| HTTP Request (WordPress) | Publishing | Free |
| HTTP Request (IndexNow) | Indexing | Free |
| HTTP Request (Yandex WM) | Yandex indexing | Free |
| HTTP Request (GSC API) | Analytics pull | Free |
| HTTP Request (Yandex WM API) | Yandex analytics | Free |

**Total n8n node cost:** $0 (software). Infrastructure: $5–10/mo VPS.

---

## Monthly Output Estimates at $0–50/mo

| Metric | Estimate |
|--------|----------|
| Articles per month | 4–6 (human approval rate at 10 min/article) |
| Languages covered | Russian + English (same pipeline, branched by language) |
| Images per month | 4–6 hero + 8–12 section images |
| Indexing lag (Google) | < 24h via IndexNow |
| Indexing lag (Yandex) | < 48h via Yandex Webmaster API |
| Time investment (human) | 2–3 hours/week |
| Keyword research | 20–40 keywords/mo via Keyword Planner + Wordstat |
| Technical audit | Monthly Screaming Frog crawl (500 URLs free) |
| Analytics review | Automated weekly report via Telegram |

**Expected organic growth (Month 1–6):**
- Articles published (cumulative): 5 → 15 → 30
- Indexed pages: 10 → 25 → 50
- Organic sessions/month: 50–200 → 200–800 → 500–2,000
- Keywords in top 50: 2–5 → 10–25 → 30–60

This is slower than V3/V7 but fully compounding. Month 6+ trajectory matches paid-tool setups from months 2–3 (the lag is 1–2 months, not structural).

---

## Schema Markup — Zero-Cost Automation with schema-dts

```typescript
import { Article, FAQPage, WithContext } from "schema-dts";

function generateArticleSchema(article: {
  headline: string;
  author: string;
  datePublished: string;
  description: string;
  url: string;
  imageUrl: string;
  faqItems: Array<{ question: string; answer: string }>;
}): string {
  
  const articleSchema: WithContext<Article> = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: article.headline,
    author: { "@type": "Person", name: article.author },
    datePublished: article.datePublished,
    description: article.description,
    url: article.url,
    image: { "@type": "ImageObject", url: article.imageUrl }
  };

  const faqSchema: WithContext<FAQPage> = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    mainEntity: article.faqItems.map(item => ({
      "@type": "Question",
      name: item.question,
      acceptedAnswer: { "@type": "Answer", text: item.answer }
    }))
  };

  return JSON.stringify([articleSchema, faqSchema]);
}
```

**Deploy via:** WordPress REST API → update post meta → Yoast/RankMath injects into `<head>`.

**Cost:** $0 (schema-dts is open source from Google).

---

## WordPress Stack — Zero Cost

### Required Plugins (all free)

| Plugin | Purpose | Paid Alternative |
|--------|---------|----------------|
| RankMath Free | Meta titles, schema, sitemap, redirects, 404 monitor | RankMath Pro $59/yr |
| Yoast SEO Free | Backup meta management; breadcrumbs | Yoast Premium $99/yr |
| WP REST API | Built into WordPress core | — |
| W3 Total Cache | Page caching → Core Web Vitals | — |
| Smush Free | Image optimization → LCP improvement | — |
| IndexNow for WordPress | Auto-submits all new/updated posts to IndexNow | — |

### WordPress REST API — Publishing via n8n

```json
POST https://yourdomain.com/wp-json/wp/v2/posts
Authorization: Basic base64(username:application_password)
Content-Type: application/json

{
  "title": "{{ $json.article_title }}",
  "content": "{{ $json.article_content }}",
  "status": "publish",
  "slug": "{{ $json.article_slug }}",
  "meta": {
    "_yoast_wpseo_title": "{{ $json.meta_title }}",
    "_yoast_wpseo_metadesc": "{{ $json.meta_description }}",
    "rank_math_focus_keyword": "{{ $json.target_keyword }}"
  },
  "categories": [{{ $json.category_id }}]
}
```

**Authentication:** WordPress Application Passwords (built-in since WP 5.6). No plugin needed.

---

## Keyword Research Workflow — Free Tools Only

### Step 1: Seed Keywords

Build seed list manually (20–30 seeds) from:
- Your product/service categories
- Top competitor blog headings (manual inspection of 3 competitors)
- Google's "People Also Ask" boxes (manual, for top 5 seeds)
- Yandex suggestions (yandex.ru search autocomplete, manual)

### Step 2: Google Keyword Planner Expansion

For each seed:
1. Enter in Keyword Planner → "Get search volume and forecasts"
2. Filter: Country = Russia OR Global, Language = Russian OR English
3. Sort by: Avg. monthly searches (descending)
4. Export CSV
5. Import to Google Sheets keyword queue

### Step 3: Yandex.Wordstat Validation

For top 20 Russian keywords from Keyword Planner:
1. Enter each in wordstat.yandex.ru
2. Check "By region" → Russia
3. Note monthly volume + related queries
4. Copy top related queries into the keyword queue

### Step 4: Ahrefs Webmaster Tools — Opportunity Finder

For your existing site pages:
1. Site Explorer → your domain → Organic keywords
2. Filter: Position 5–15 (high CTR improvement potential)
3. Export: keywords where you rank but not in top 3
4. Add to "optimization queue" (meta rewrite + content update)

### Step 5: Bing Search API — SERP Pre-Brief Analysis

Before generating each brief:
1. n8n HTTP node → Bing API call for target keyword
2. Extract: top 5 URL titles + meta descriptions + snippets
3. Pass to Claude: "Given these top-ranking results, what gaps can this article fill?"
4. Output: brief enriched with competitive angle

**Total keyword research cost: $0.**

---

## Technical SEO — Lite Automation Stack

### Monthly Screaming Frog Crawl (Free)

**Process:**
1. Run Screaming Frog Free → crawl entire site (≤500 URLs)
2. Export: "Response Codes" → filter 404s → fix via WordPress Redirection plugin
3. Export: "Page Titles" → filter missing/duplicate → feed to Claude for suggestions
4. Export: "Meta Description" → filter missing/too short → Claude generates
5. Export: "H1" → filter missing → add to each page manually or via WordPress bulk edit

**Time:** 30 minutes/month.

### Lighthouse CI via GitHub Actions (Free)

**Weekly automated Core Web Vitals tracking:**
- LCP (Largest Contentful Paint): target < 2.5s
- FID/INP (Interaction): target < 100ms
- CLS (Cumulative Layout Shift): target < 0.1

**Alert trigger:** If any metric regresses > 20% → GitHub Actions sends Telegram notification (via curl POST to Telegram Bot API, free).

### robots.txt — AI Bot Governance (One-Time Setup)

```
User-agent: GPTBot
Disallow: /private/
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Anthropic-ai
Allow: /

User-agent: *
Allow: /

Sitemap: https://yourdomain.com/sitemap.xml
```

**Rationale:** Allow retrieval bots (OAI-SearchBot, PerplexityBot) for GEO citations. Block GPTBot training if desired. Allow Google-Extended for AI Overviews.

---

## GEO/AEO Layer — Free Tactics

Generative Engine Optimization (GEO) at zero cost is entirely a content structure discipline. No tools required.

### GEO Formula (Applied in Claude System Prompt)

```
1. DIRECT ANSWER — first 40–60 words answer the target query completely
   (ChatGPT, Perplexity, and Google AI Overviews extract this for citation)

2. FACT DENSITY — 1 statistic with source citation per 150–200 words
   (AI models prefer content with verifiable data points)

3. AUTHORITATIVE TONE — use specific frameworks, named methodologies
   (Builds "safe to cite" authority signal)

4. FAQ SECTION — 4–6 Q&A pairs near the bottom
   (Directly maps to "People Also Ask" and AI Overview Q&A extraction)

5. SCHEMA MARKUP — Article + FAQPage JSON-LD
   (Helps LLMs understand content structure; confirmed by Bing Copilot March 2025)

6. ENTITY CLARITY — define your company, product, or topic as a named entity
   (spaCy entity extraction; ChatGPT uses Google's index — entity clarity helps)
```

### Yandex Alice GEO — Free Structure Rules

For Russian content targeting Yandex Alice answers:
- Lead with a 1–2 sentence direct answer (Alice reads the first answer candidate)
- Use tables for comparison content (Alice renders tables as featured answers)
- Use numbered lists for procedural content (Alice reads lists as step sequences)
- Mini-FAQ blocks: `## Вопросы и ответы` section near the bottom
- Schema.org markup: Yandex Alice uses Schema.org for rich snippets

---

## Cost Comparison: V0 Ultra-Budget vs V3 Full Stack

| Dimension | V0 Ultra-Budget | V3 Full n8n Factory |
|-----------|----------------|---------------------|
| Monthly cost | $17–35 | $576–676 |
| Articles/month | 4–6 | 8–12 |
| Automation level | 55% | 75% |
| Keyword data depth | Low (Keyword Planner ranges) | High (DataForSEO exact) |
| SERP analysis | Bing API + SerpApi 100/mo | DataForSEO unlimited |
| Rank tracking | Manual (GSC + Yandex WM) | SE Ranking automated |
| Russian content | Claude/Gemini multilingual | Claude/Gemini multilingual |
| Content quality ceiling | Same (Claude) | Same (Claude) |
| Time investment | 2–3h/week | 1h/week (more automated) |
| Time to first traffic | Month 2–3 (same) | Month 2–3 |
| Month 6 organic sessions | 500–2,000 | 800–3,000 |
| Viable stage | Pre-revenue, bootstrapped | Seed-stage, $500+/mo budget |

**Key insight:** The content quality ceiling is identical (both use Claude). V0 lags V3 by ~1 month in traffic due to slightly lower volume and less automated keyword research. The $540/mo cost difference at early stage often exceeds the SEO ROI from the extra 2–4 articles/month.

---

## Upgrade Path: V0 → V3

When to upgrade: when monthly organic revenue exceeds $500–700 (i.e., SEO ROI covers the tool cost).

| Upgrade | Cost Added | Capability Unlocked |
|---------|------------|---------------------|
| Add SE Ranking ($44/mo) | $44 | Automated daily rank tracking |
| Add DataForSEO ($50/mo) | $50 | Exact SERP data for all keywords |
| Add Topvisor ($18/mo) | $18 | Dedicated Yandex rank tracking |
| Add n8n Cloud ($20/mo) | $20 | Remove self-hosting maintenance |
| Add Screaming Frog Cloud ($14/mo) | $14 | Automated daily crawl |
| **Total V3 delta** | **$146/mo** | Full V3 capability |

Upgrade sequence: SE Ranking first (track ROI), then DataForSEO (scale content research), then Cloud services (reduce ops burden).

---

## Risks and Mitigations

| Risk | Severity | Mitigation |
|------|----------|------------|
| Bing SERP data (1k calls/mo) exhausted early | Low | Prioritize: only top 2 keywords get Bing SERP per week; use SerpApi 100 for Google validation |
| Keyword Planner shows ranges not exact volumes | Low | Acceptable at early stage; combine with Yandex Wordstat for RU market confirmation |
| Screaming Frog 500 URL limit reached | Medium | Crawl by subdirectory; upgrade to paid ($20/yr) when site exceeds 500 pages |
| Claude subscription volume limits | Low | Claude Pro has high limits; for very high volume, add Gemini 2.5 Flash API as overflow |
| No automated rank tracking (manual only) | Medium | Weekly GSC API pull via n8n covers most of this automatically; accept that daily rank tracking is a paid feature |
| VPS downtime affects n8n | Low | Hetzner/DigitalOcean have 99.9%+ uptime; weekly cron has low uptime sensitivity |
| Russian content quality vs. native LLM | Medium | Mandatory 10-min human review catches quality issues; Claude produces adequate Russian with proper prompting |
| Image generation costs exceed budget | Very Low | 5–10 images/mo at $0.04–0.08 each = $0.40–$0.80; negligible even at 3× scale |

---

## Launch Checklist — Week 1

**Day 1:**
- [ ] Activate Google Ads account → access Keyword Planner
- [ ] Sign up at ahrefs.com/webmaster-tools → verify domain
- [ ] Sign up at serpapi.com → get free API key
- [ ] Create Azure account → activate Bing Search API free tier
- [ ] Deploy n8n on VPS (Docker)

**Day 2:**
- [ ] Connect Yandex Webmaster → verify site
- [ ] Set up Yandex Metrica → install tracking code
- [ ] Connect Google Search Console → verify site
- [ ] Set up IndexNow → place key file on server
- [ ] Configure Yandex OAuth for Webmaster API

**Day 3:**
- [ ] Install RankMath Free on WordPress
- [ ] Install W3 Total Cache + Smush Free
- [ ] Add robots.txt AI bot governance section
- [ ] Generate XML sitemap via RankMath → submit to GSC + Yandex WM

**Day 4–5:**
- [ ] Build n8n keyword pipeline workflow
- [ ] Test Bing API call → Google Sheets storage
- [ ] Test Claude brief generation node
- [ ] Test Gemini 2.5 Flash draft generation node
- [ ] Test Telegram bot approval gate

**Day 6–7:**
- [ ] Build n8n publishing workflow
- [ ] Test WordPress REST API post creation
- [ ] Test IndexNow submission
- [ ] Test Yandex Webmaster URL add
- [ ] Run first end-to-end test: keyword → brief → draft → review → publish → index

**Week 2:**
- [ ] Populate keyword queue (30–50 keywords from Keyword Planner + Wordstat)
- [ ] Set up GitHub Actions Lighthouse CI workflow
- [ ] Run first Screaming Frog crawl → fix P0/P1 issues
- [ ] Publish first 2 articles
- [ ] Set up weekly GSC + Yandex Webmaster analytics pull → Telegram report

---

## Summary

**Total monthly cost: $17–35/mo base, $22–50/mo peak.**

This variant achieves 55–65% of the automation capability of V3 at 5–6% of the cost. The content quality ceiling is identical (Claude). The gap is in data richness (keyword volume accuracy, rank tracking frequency) and time-to-automation-maturity (2 more weeks of manual coordination vs. V3).

**Recommended for:** Pre-revenue stage, bootstrapped teams, proof-of-concept before committing to $500+/mo tools, or any context where cash preservation outweighs marginal automation gains.

**Not recommended when:** Monthly organic revenue exceeds $500, team is >2 people, or publishing target is >8 articles/month (at that point V3 tools pay for themselves in saved time).

---

*Research basis: Reports 01–06 (tools, libraries, templates, guides, architecture, comparison). All referenced tools verified as offering genuine free tiers as of April 2026.*
