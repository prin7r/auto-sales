# Impl-3: Astro + PostgreSQL + Real Benchmark Data

**Rank 3 — Variant 5 (Score: 7.54)**  
**Type:** Data-driven programmatic SEO with genuine unique content — highest Google penalty resistance  
**Monthly Cost:** $106–175/month  
**Setup Time:** 4–8 weeks  
**Pages/Month:** 200–2,000  
**Automation Level:** 80%

## Why This Architecture

A B2B marketing analytics company has a natural competitive advantage: access to genuine industry
benchmark data (marketing ROI by industry, CAC, LTV/CAC ratios, channel performance). This unique
data, embedded in every pSEO page, creates content that Google **cannot** penalize as "Scaled
Content Abuse" because it is genuinely unique per page.

- **Astro v5** — zero-JS SSG output, optimal for both Yandex and Google
- **PostgreSQL** — stores real benchmark data per industry × metric
- **Claude API** — generates AI analysis commentary at **build time** (not per visit)
- **n8n** — weekly data enrichment (Firecrawl scraping + Statista) + monitoring
- **Vercel** — CDN hosting + IndexNow plugin for instant crawl submission

## Architecture

```
PostgreSQL (Neon)
    │
    ├── page_data table (industry × metric = unique page)
    │       200 industries × 50 metrics = up to 10,000 pages
    │
    └── Astro getStaticPaths() reads DB at build time
            │
            ├── Generates zero-JS HTML pages
            ├── Injects benchmark tables + charts
            ├── JSON-LD schema (BenchmarkStudy + Article + FAQ)
            └── Internal links via DB relations

n8n (weekly)
    ├── WF-1: Firecrawl → enrich PostgreSQL benchmark data
    ├── WF-2: GSC API → indexing rate check → alert if <70%
    └── WF-3: Yandex Webmaster API → Russian indexing monitoring

Claude API (at build time)
    └── For each DB row → generate 300-word analysis commentary
```

## Directory Structure

```
impl-3/
├── astro-site/                  # Astro v6 project
│   ├── src/
│   │   ├── pages/
│   │   │   ├── index.astro      # Homepage
│   │   │   └── [industry]/
│   │   │       └── [metric].astro  # Dynamic benchmark pages
│   │   ├── components/
│   │   │   ├── BenchmarkTable.astro
│   │   │   ├── RelatedPages.astro
│   │   │   └── SchemaMarkup.astro
│   │   ├── layouts/
│   │   │   └── BaseLayout.astro
│   │   └── styles/
│   │       └── global.css
│   ├── astro.config.mjs
│   └── package.json
├── n8n-workflows/
│   ├── wf-1-data-enrichment.json       # Firecrawl → PostgreSQL
│   ├── wf-2-gsc-monitoring.json        # GSC indexing rate check
│   └── wf-3-yandex-monitoring.json     # Yandex Webmaster monitoring
├── schemas/
│   └── database.sql                    # PostgreSQL schema + seed data
├── scripts/
│   ├── seed-data.ts                    # Seed 500 initial benchmark rows
│   ├── generate-commentary.ts          # Claude API → ai_commentary column
│   └── submit-indexnow.ts              # IndexNow batch submission
├── .env.example
├── docker-compose.yml
└── README.md
```

## Setup

### Prerequisites

- Node.js 20+ and npm
- Deno (for scripts) or Node.js with tsx
- PostgreSQL (Neon free tier recommended)
- Claude API key (Anthropic)
- Vercel account
- Google Search Console API access
- Yandex Webmaster API access
- Firecrawl API key (n8n data enrichment)

### Step 1: Database Setup

```bash
# Option A: Neon (recommended — free tier, serverless)
# 1. Create account at neon.tech
# 2. Create database "pseo_benchmarks"
# 3. Copy connection string to DATABASE_URL in .env

# Option B: Local PostgreSQL via Docker
docker-compose up -d postgres
```

Run the schema:
```bash
psql $DATABASE_URL -f schemas/database.sql
```

Seed initial benchmark data (500 rows = 50 industries × 10 metrics):
```bash
npx tsx scripts/seed-data.ts
```

### Step 2: Generate AI Commentary

```bash
# Generates 300-word Claude analysis for each DB row
# Takes ~20-30 minutes for 500 rows (batched, rate-limited)
npx tsx scripts/generate-commentary.ts
```

### Step 3: Astro Site Setup

```bash
cd astro-site
npm install
cp ../.env.example ../.env
# Fill in DATABASE_URL and other vars

# Test build locally
npm run dev

# Build static pages
npm run build
```

### Step 4: Deploy to Vercel

```bash
# Install Vercel CLI
npm install -g vercel

cd astro-site
vercel --prod
```

Configure environment variables in Vercel dashboard:
- `DATABASE_URL` — Neon PostgreSQL connection string
- `ANTHROPIC_API_KEY` — Claude API key

### Step 5: Configure n8n Workflows

```bash
# Deploy n8n (or use n8n Cloud)
docker-compose up -d n8n

# Import workflows via n8n UI
# Credentials to configure:
# - PostgreSQL connection
# - Firecrawl API key
# - GSC OAuth2 credentials
# - Yandex Webmaster OAuth2
# - Telegram Bot (for alerts)
```

### Step 6: Submit to IndexNow

```bash
# After initial deploy, submit all URLs
npx tsx scripts/submit-indexnow.ts
```

## Page Template

Each page covers one `industry × metric` combination:

```
URL: /retail/marketing-roi
URL: /saas/customer-acquisition-cost
URL: /manufacturing/ltv-cac-ratio
```

Page content includes:
1. **Benchmark headline** with actual data values (avg, P25, P75)
2. **Benchmark table** — visual comparison across sub-segments
3. **AI analysis** — 300-word Claude commentary (generated at build time)
4. **Methodology** — data sources, sample size, last updated
5. **Related pages** — 5 internal links from DB relations
6. **FAQ** — 3 structured questions for FAQ schema
7. **JSON-LD** — BenchmarkStudy + Article + FAQPage schemas

## Data Model

```sql
-- 200 industries × 50 metrics = 10,000 potential pages
-- Start: 50 industries × 10 metrics = 500 pages
page_data (
  industry VARCHAR(100),    -- "retail", "saas", "manufacturing"
  metric VARCHAR(100),      -- "marketing_roi", "cac", "ltv_cac_ratio"
  avg_value DECIMAL,        -- 3.2 (ratio), 245 (USD)
  percentile_25 DECIMAL,
  percentile_75 DECIMAL,
  sample_size INTEGER,      -- number of data points
  data_sources TEXT[],      -- ["G2 2025 Report", "Gartner Magic Quadrant"]
  last_updated DATE,
  ai_commentary TEXT        -- Claude-generated analysis
)
```

## Monitoring

| Metric | Target | Alert Threshold | Tool |
|--------|--------|-----------------|------|
| GSC indexing rate | >85% | <70% pause publishing | n8n WF-2 |
| Yandex indexing rate | >70% | <50% alert | n8n WF-3 |
| Build time | <90s | >120s investigate | Vercel |
| Data freshness | Weekly | >30 days stale | n8n WF-1 |

## Cost Breakdown

| Tool | Purpose | Monthly Cost |
|------|---------|-------------|
| Vercel Pro | Hosting + CDN + builds | $20 |
| Neon PostgreSQL | Database (serverless) | $0–19 |
| Claude API | AI commentary at build time | $50–100 |
| n8n Cloud | Data pipeline + monitoring | $20 |
| Firecrawl | Web data enrichment | $16 |
| **Total** | | **$106–175/month** |

## Scaling Path

| Stage | Pages | Action |
|-------|-------|--------|
| Launch | 500 | 50 industries × 10 metrics, public data only |
| Month 3 | 2,000 | Add 150 more industries; add 30 more metrics |
| Month 6 | 5,000 | Add proprietary internal analytics data |
| Month 12 | 10,000 | Full 200 industries × 50 metrics matrix |
