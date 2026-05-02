# Impl-1: Hiring Signal Tracker

**Channel:** 06 — Signal-Based Outreach  
**Type:** Proactive demand-trigger outreach  
**Score:** 8.15 (TOP 1)

## What This Builds

An automated pipeline that monitors HH.ru (Russia) and LinkedIn (global) for hiring signals — companies posting analytics/marketing-ops roles — then enriches contacts via Apollo.io and sends AI-personalized outreach via Instantly.ai.

When a company posts "Marketing Analytics Manager" or "Head of Marketing Operations" they are telling the market they need exactly what you sell. This system catches that signal and converts it into a personalized email sequence before competitors react.

## Stack

| Layer | Tool |
|-------|------|
| Job data (Russia) | HH.ru API (`hhpy`) — free |
| Job data (global) | Apify LinkedIn Job Scraper — $49/mo |
| Orchestration | n8n (self-hosted via Docker) |
| Contact enrichment | Apollo.io API |
| Email sequences | Instantly.ai API |
| AI personalization | Google Gemini 2.5 Flash API |
| Dedup / state | PostgreSQL |
| CRM | HubSpot CRM (free) |
| Notifications | Telegram Bot |

## Monthly Cost

| Item | Cost |
|------|------|
| Apify | $49 |
| Apollo.io Basic | $49 |
| Instantly.ai Growth | $37 |
| Gemini 2.5 Flash API | ~$15–40 |
| VPS for n8n + Postgres | $15 |
| **Total** | **$165–190/mo** |

## Expected Results (Month 1–3)

- 20–80 qualified companies/day identified
- 55–70% contact enrichment rate
- 35–50% email open rate
- 8–18% reply rate
- 5–15 qualified discovery calls/month

## Directory Layout

```
impl-1/
├── README.md                    # this file
├── .env.example                 # all required environment variables
├── docker-compose.yml           # n8n + PostgreSQL stack
├── setup.sh                     # one-command setup script
├── scripts/
│   ├── hh_scraper.py            # HH.ru API scraper (Python) — dedup logic inline
│   ├── apollo_enrichment.py     # Apollo.io enrichment
│   ├── ai_personalizer.py       # Gemini 2.5 Flash personalization
│   ├── instantly_sender.py      # Instantly.ai sequence publisher
│   └── telegram_notifier.py    # Telegram alerts for Tier 1 leads
├── n8n/
│   └── workflow.json            # n8n workflow (import this)
├── sql/
│   └── schema.sql               # PostgreSQL schema
└── keywords/
    ├── en_keywords.txt          # 15 English trigger phrases
    └── ru_keywords.txt          # 12 Russian trigger phrases
```

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env
nano .env  # fill in all API keys

# 2. Start stack
docker compose up -d

# 3. Initialize database
docker compose exec postgres psql -U hiring_tracker -d hiring_tracker -f /docker-entrypoint-initdb.d/schema.sql

# 4. Test HH.ru scraper manually
cd scripts && pip install -r requirements.txt
python hh_scraper.py --test

# 5. Import n8n workflow
# Open http://localhost:5678
# Settings → Import from file → n8n/workflow.json

# 6. Activate n8n workflow (cron: daily 06:00 UTC)
```

## Pipeline Flow

```
06:00 UTC daily cron (n8n)
        │
        ├─► HH.ru API scraper (Python) → Russia jobs
        ├─► Apify LinkedIn Actor → Global jobs
        │
        ▼
    Filter node (n8n)
    - company_size: 50–500
    - posted < 7 days
    - keyword tier match
        │
        ▼
    Dedup check (PostgreSQL)
    - skip if already in sequence
        │
        ▼
    ICP Scoring
    - score = size_weight × sector_match × keyword_tier
    - Tier 1: score ≥ 8 → Slack alert
        │
        ▼
    Apollo.io Enrichment
    - domain → CMO / Head of Marketing / VP Marketing
    - Fallback: Hunter.io
        │
        ▼
    AI Personalization (Gemini 2.5 Flash)
    - prompt anchored to job title + company + signal
        │
        ▼
    Instantly.ai — 3-touch sequence
    - Day 0: initial email
    - Day 4: follow-up
    - Day 9: breakup email
        │
        ▼
    HubSpot CRM — create/update deal
    Telegram alert for Tier 1
```
