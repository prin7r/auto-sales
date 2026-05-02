# Implementation 3 — Full n8n SEO Content Factory

**Variant:** V3 — Full n8n SEO Content Factory  
**Score:** 7.10 | Rank #3 in 07-SEO+AI channel  
**Type:** High-volume automated content production pipeline (8–12 articles/month)  
**Monthly Cost:** $576–676/mo  

---

## What This Implements

A 6-phase automated SEO content pipeline orchestrated by n8n:

1. **Keyword Discovery** — DataForSEO + Semrush → AI clustering → priority queue
2. **Content Brief** — SERP analysis + Firecrawl competitor extraction → structured brief
3. **AI Content Generation** — Claude Sonnet → 2,000–3,000 word draft with GEO/AEO signals
4. **Quality Gate** — Telegram approval workflow (human 10-min review)
5. **Publishing** — WordPress REST API + IndexNow + Yandex Webmaster submission
6. **Analytics** — GA4 + Yandex Metrica + weekly ranking report via Telegram

---

## Directory Structure

```
impl-3/
├── README.md                     # This file
├── .env.example                  # All required environment variables
├── docker-compose.yml            # n8n + PostgreSQL stack
├── setup.sh                      # One-command setup script
├── workflows/
│   ├── 01-keyword-discovery.json    # n8n workflow: keyword research
│   ├── 02-content-brief.json        # n8n workflow: brief generation
│   ├── 03-content-generation.json   # n8n workflow: Claude draft
│   ├── 04-telegram-gate.json        # n8n workflow: approval gate
│   ├── 05-publishing.json           # n8n workflow: publish + index
│   └── 06-weekly-report.json        # n8n workflow: analytics report
├── scripts/
│   ├── keyword_cluster.py           # AI keyword clustering (DataForSEO → clusters)
│   ├── serp_analyzer.py             # SERP gap analysis
│   ├── content_generator.py         # Claude content generation with schema
│   ├── wordpress_publisher.py       # WordPress REST API publisher
│   ├── indexnow_ping.py             # IndexNow multi-engine submission
│   └── yandex_webmaster.py          # Yandex Webmaster API URL submission
├── prompts/
│   ├── brief_system.txt             # System prompt for brief generation
│   ├── content_system.txt           # System prompt for content generation
│   └── telegram_review_template.txt # Telegram review message template
└── schema/
    └── airtable_schema.json         # Content queue Airtable schema
```

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.11+
- n8n account (cloud or self-hosted)
- API keys (see `.env.example`)

### 1. Clone and Configure

```bash
cd /path/to/impl-3
cp .env.example .env
# Fill in all API keys in .env
```

### 2. Start Infrastructure

```bash
docker-compose up -d
./setup.sh
```

### 3. Import n8n Workflows

1. Open n8n at `http://localhost:5678`
2. Go to Settings → Import Workflow
3. Import each file from `workflows/` in order (01 → 06)
4. Configure credentials for each workflow (Claude, DataForSEO, WordPress, Telegram)

### 4. Configure Airtable

Create a base using `schema/airtable_schema.json` as reference, or use the provided Airtable template link in setup.sh output.

### 5. Activate

- Enable workflow `01-keyword-discovery` (runs Monday 9am)
- Enable workflow `06-weekly-report` (runs Friday 5pm)
- All other workflows trigger from webhooks automatically

---

## Architecture Flow

```
Monday 9am (cron)
    │
    ▼
[01] Keyword Discovery
    DataForSEO API → keyword list
    Semrush API → volume/difficulty enrichment
    Yandex.Wordstat → Russian volume validation
    keyword_cluster.py → AI clustering
    → Airtable: new rows (status: "queued")
    │
    ▼ (webhook on each new Airtable row)
[02] Content Brief
    SERP analysis via DataForSEO
    Competitor extraction via Firecrawl
    Claude → structured brief (intent, H2 skeleton, semantic terms)
    → Airtable: brief stored (status: "brief_ready")
    │
    ▼ (webhook on "brief_ready")
[03] Content Generation
    Claude Sonnet (2,000–3,000 words):
    - Answer-first intro (40–60 words GEO)
    - Q&A sections for AEO
    - Internal links from URL map
    - JSON-LD: Article + FAQPage schema
    → Airtable: draft stored (status: "pending_review")
    │
    ▼ (webhook on "pending_review")
[04] Telegram Gate
    Bot sends draft preview to editor
    APPROVE → status "approved" → triggers [05]
    REJECT → status "rejected" → back to [03] with feedback
    │
    ▼ (webhook on "approved")
[05] Publishing
    WordPress REST API → publish article
    IndexNow → ping Google + Bing + Yandex
    Yandex Webmaster API → explicit URL add
    Google Search Console → URL inspection trigger
    → Airtable: status "published"
    │
    ▼
Friday 5pm (cron)
[06] Weekly Report
    Search Console API → ranking positions
    Yandex Webmaster API → Yandex positions
    GA4 API → sessions by article
    → Telegram report: new rankings + traffic deltas
```

---

## Tool Stack & Costs

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| Orchestration | n8n Cloud Pro | $50 |
| Keyword data | DataForSEO API | $100 |
| SEO platform | Semrush Guru (API) | $250 |
| Yandex keywords | Yandex.Wordstat API | $0 |
| AI generation | Claude Sonnet API | $100–200 |
| Image generation | GPT-image-1 | $30 |
| Content calendar | Airtable | $20 |
| CMS | WordPress + Yoast | $10 |
| Competitor research | Firecrawl | $16 |
| Indexing | IndexNow | $0 |
| Analytics | GA4 + Yandex Metrica | $0 |
| **TOTAL** | | **$576–676/mo** |

---

## Expected Output

- 8–12 articles/month (sustainable with Telegram review gate)
- 10 minutes human attention per article
- First top-50 keyword positions: Month 2–3 (long-tail)
- First top-20 positions: Month 3–4
- Organic sessions by Month 6: 800–3,000 (Yandex + Google combined)
