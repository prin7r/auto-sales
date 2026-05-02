# Impl-2: Hybrid Budget Stack — n8n + WordPress + DataForSEO

**Channel:** 10 — Programmatic SEO  
**Type:** Balanced dual-market architecture with automated quality control and progressive scaling  
**Score:** 7.60 (TOP 2)

## What This Builds

A fully automated pSEO pipeline that publishes 300–3,000 pages/month targeting long-tail search traffic on both Yandex and Google. WordPress provides server-rendered HTML (optimal for Yandex). DataForSEO covers keyword discovery for both search engines. Claude generates page content. An automated quality gate blocks thin content before publishing. A progressive scaling mechanism automatically adjusts publishing volume based on indexing success rate — fast when healthy, slow when signals warn of problems.

This is the most practical dual-market architecture: 84% automation, quality-gated, self-regulating at $159–269/month.

## Stack

| Layer | Tool |
|-------|------|
| Orchestration | n8n (self-hosted via Docker) |
| CMS | WordPress + Rank Math SEO Pro |
| Keyword research | DataForSEO API (Yandex + Google volumes) |
| Content generation | Claude API (claude-sonnet-4-6) |
| Indexing | IndexNow API (Yandex + Bing/Google) |
| GSC monitoring | Google Search Console API |
| Yandex monitoring | Yandex Webmaster API |
| Rank tracking | DataForSEO Rank Tracker |
| Alerts | Slack + Telegram |
| Pages database | Google Sheets (status tracking) |

## Monthly Cost

| Item | Cost |
|------|------|
| n8n self-hosted (VPS) | $10 |
| WordPress hosting (VPS) | $30 |
| Rank Math Pro | $9 |
| Claude API (300 pages/month) | $60–120 |
| DataForSEO API | $50–100 |
| **Total** | **$159–269/mo** |

## Expected Results

- **Week 2–4:** First pages published and indexed
- **Month 1:** 200–300 pages indexed in Yandex + Google
- **Month 3:** 500–1,000 pages; first long-tail keyword positions
- **Month 6:** 1,500–3,000 pages; measurable organic traffic from pSEO pages

## Directory Layout

```
impl-2/
├── README.md                              # this file
├── .env.example                           # all required env variables
├── docker-compose.yml                     # n8n + postgres + wordpress stack
├── setup.sh                               # one-command setup
├── n8n-workflows/
│   ├── wf-1-keyword-discovery.json        # weekly keyword pull from DataForSEO
│   ├── wf-2-content-pipeline.json         # daily: keyword → Claude → quality gate → WP
│   ├── wf-3-indexing-monitor.json         # weekly GSC + Yandex indexing rate check
│   └── wf-4-rank-tracker.json             # weekly rank position report
├── scripts/
│   ├── keyword_discovery.py               # DataForSEO keyword research
│   ├── content_generator.py               # Claude pSEO page content generator + quality gate + WP publish
│   ├── progressive_scaling.py             # auto-adjust publish volume based on indexing rate
│   └── requirements.txt
├── schemas/
│   └── schema.sql                         # PostgreSQL schema (keyword_queue, published_pages, snapshots)
├── config/
│   └── keyword-filters.yaml              # KD, volume, pattern filters
└── wordpress/
    └── custom-post-type.php              # WP custom post type for pSEO pages
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
nano .env  # fill in all API keys

# 2. Run setup
chmod +x setup.sh
./setup.sh

# 3. Start services
docker compose up -d

# 4. Test DataForSEO connection
cd scripts && pip install -r requirements.txt
python keyword_discovery.py --test

# 5. Import n8n workflows
# Open http://localhost:5678
# Import all 4 workflows from n8n-workflows/

# 6. Run first keyword discovery manually
python keyword_discovery.py --limit=50 --dry-run

# 7. Test content pipeline end-to-end
python content_generator.py --keyword="marketing analytics ROI benchmarks" --dry-run
```

## Quality Gate Logic

```javascript
// Automated quality checks before WordPress publish (n8n Code Node)
const checks = {
  word_count:          content.split(' ').length >= 700,
  unique_data_points:  countUniqueStats(content) >= 3,
  title_unique:        !existingSlugs.includes(slug),
  meta_desc_length:    meta.length >= 120 && meta.length <= 155,
  no_placeholder_text: !content.includes("INSERT_"),
  has_headers:         (content.match(/<h[23]/g) || []).length >= 2,
  has_internal_links:  content.includes('href="'),
};
const pass = Object.values(checks).every(Boolean);
return pass ? "publish" : "review";
```

## Progressive Scaling Logic

```
Weekly GSC + Yandex Webmaster check:

IF indexed_rate < 70%  → PAUSE publishing + Slack alert
IF 70% ≤ rate < 85%   → maintain current batch size
IF rate ≥ 85%         → double batch size next week (max 50/day)
```

## Pipeline Flow

```
Monday 09:00 UTC — Keyword Discovery (WF-1)
        │
        ├─► DataForSEO: Google keyword clusters (volume ≥100, KD ≤40)
        ├─► DataForSEO: Yandex keyword clusters (same topic, Russian variants)
        ├─► Filter: "marketing + modifier" patterns, competitor gap
        └─► Write to pending_keywords table + Google Sheets queue

Daily 10:00 UTC — Content Pipeline (WF-2)
        │
        ├─► Read 10 pending keywords from queue
        ├─► Claude API: generate 700-1,500 word page per keyword
        │   (with stats, internal links, Article + FAQ JSON-LD)
        ├─► Quality Gate: 6 automated checks
        │   ├─► PASS: WordPress publish + IndexNow + Sheets status update
        │   └─► FAIL: move to "review" status + Slack alert
        └─► Update Google Sheets with published URL + date

Monday 11:00 UTC — Indexing Monitor (WF-3)
        │
        ├─► GSC API: count indexed pages vs. submitted
        ├─► Yandex Webmaster API: count indexed pages
        ├─► Progressive scaling: adjust daily batch size
        └─► Slack weekly report

Monday 12:00 UTC — Rank Tracker (WF-4)
        │
        ├─► DataForSEO Rank Tracker API: weekly positions for tracked keywords
        └─► Slack: top movers + new keyword entries
```
