# Cold Email — Implementation 3: Hybrid Enterprise RU+Global (Architecture C)

**Score: 7.78 (highest overall) | Type: Hybrid SaaS + n8n Orchestration**  
**Recommended Phase: Month 3–9** (after Architecture A proves the channel)

## Overview

Architecture C runs two parallel email outreach pipelines — Russian and Global — unified through n8n orchestration and a shared Supabase analytics layer. This is the highest-scoring architecture for a B2B marketing analytics company targeting both Russian and international markets simultaneously.

### What This Builds

```
RUSSIAN PIPELINE (primary market)
  Trigga.ru → ZeroBounce verify → n8n AI writer (Claude RU prompt) → Coldy.ai send → AmoCRM

GLOBAL PIPELINE (secondary market)
  Apollo.io → Clay enrichment + Claygent research → n8n AI writer (Claude EN prompt) → Instantly.ai send → HubSpot

SHARED LAYER
  Supabase unified events table → Weekly automated bilingual report → Telegram alerts
  n8n orchestration → Signal-based overlay (HH.ru, LinkedIn posts, RSS)
```

### Why This Architecture

1. **Only architecture serving both markets simultaneously** — RU needs Coldy + Yandex 360; Global needs Instantly + Google Workspace. No compromise.
2. **Best deliverability (9/10)** — Coldy's native Yandex/Mail.ru warmup + Instantly's 4.2M inbox network.
3. **Modular upgrade path** — each pipeline upgrades independently.
4. **Unified analytics** — compare RU vs Global performance in one Supabase table.
5. **Claude AI is market-aware** — single shared AI layer with RU/EN prompt switching.

## Cost Breakdown

| Component | Cost/mo |
|-----------|---------|
| Trigga.ru Business | ~₽4,990 (~$55) |
| Coldy.ai Pro | ~₽5,900 (~$65) |
| Yandex 360 Business (6 mailboxes) | ₽900 (~$10) |
| AmoCRM Base | ₽4,000 (~$44) |
| ZeroBounce PAYG | ~$15 |
| Apollo.io Pro | $99 |
| Clay.com Launch | $185 |
| Instantly.ai Hypergrowth | $97 |
| HubSpot (Free→Starter) | $0–15 |
| GlockApps Starter | $79 |
| n8n self-hosted (Hetzner CX31) | €16 |
| Claude Sonnet API | ~$60 |
| Perplexity Sonar Pro | $20 |
| Supabase Pro | $25 |
| Domains (3× .ru + 2× .com) | ~$8 |
| **Total** | **~$800–950/mo** |

## Quick Start

```bash
# 1. Clone and install dependencies
cd impl-3
npm install

# 2. Copy environment template
cp .env.example .env
# Fill in all API keys in .env

# 3. Initialize database
psql $DATABASE_URL < sql/001-schema.sql
psql $DATABASE_URL < sql/002-supabase-events.sql

# 4. Start n8n (imports workflows automatically)
docker compose up -d n8n postgres redis

# 5. Import n8n workflows
./scripts/import-workflows.sh

# 6. Start application workers
npm run workers

# 7. Start API server
npm run api
```

## Directory Structure

```
impl-3/
├── README.md                          # This file
├── .env.example                       # All required environment variables
├── docker-compose.yml                 # n8n + PostgreSQL + Redis + Metabase
├── package.json                       # Node.js dependencies
├── tsconfig.json
│
├── sql/
│   ├── 001-schema.sql                 # Leads, sends, replies, suppression
│   ├── 002-supabase-events.sql        # Unified outreach_events table
│   └── 003-analytics-views.sql        # Campaign performance views
│
├── src/
│   ├── ru-pipeline/
│   │   ├── trigga-client.ts           # Trigga.ru API client
│   │   ├── coldy-client.ts            # Coldy.ai API client
│   │   ├── amocrm-client.ts           # AmoCRM REST API client
│   │   └── ru-writer.ts              # Claude RU prompt engine
│   │
│   ├── global-pipeline/
│   │   ├── apollo-client.ts           # Apollo.io People API
│   │   ├── clay-client.ts             # Clay.com webhook receiver
│   │   ├── instantly-client.ts        # Instantly.ai API client
│   │   ├── hubspot-client.ts          # HubSpot CRM client
│   │   └── global-writer.ts           # Claude EN prompt engine
│   │
│   ├── shared/
│   │   ├── anthropic-client.ts        # Claude API wrapper
│   │   ├── zerobounce-client.ts       # Email verification
│   │   ├── supabase-client.ts         # Unified events + analytics
│   │   ├── telegram-bot.ts            # Alerts + weekly reports
│   │   └── quality-gate.ts            # Email quality validation
│   │
│   ├── workers/
│   │   ├── ru-enrichment-worker.ts    # RU lead enrichment queue
│   │   ├── global-enrichment-worker.ts # Global lead enrichment queue
│   │   └── report-worker.ts           # Weekly automated report
│   │
│   └── api/
│       ├── server.ts                  # Hono HTTP server
│       ├── webhooks.ts                # Coldy + Instantly + Clay webhooks
│       └── analytics.ts              # Analytics endpoints
│
├── n8n-workflows/
│   ├── 01-ru-enrichment-writing.json  # RU: Trigga → Claude → Coldy
│   ├── 02-global-clay-pipeline.json   # Global: Clay → Claude → Instantly
│   ├── 03-reply-monitor.json          # Both: reply detection + routing
│   ├── 04-unified-analytics.json      # Weekly bilingual report
│   └── 05-signal-overlay.json         # HH.ru + LinkedIn + RSS signals
│
└── scripts/
    ├── setup.sh                       # Full environment setup
    ├── import-workflows.sh            # Import all n8n workflows via API
    ├── warmup-check.sh               # Check mailbox warmup status
    └── deliverability-test.sh        # Run GlockApps inbox test
```

## Phase 1: Russian Pipeline (Weeks 1–3)

### Week 1 — Infrastructure

1. **Trigga.ru** — Business plan (₽4,990/mo):
   - ICP filters: OKVED 73.11 (advertising) + 73.20 (market research) + 63.11 (data processing)
   - Geography: Moscow, SPb, Kazan, Novosibirsk
   - Revenue: ₽50M+, company age 3+ years
   - Pull first 200 contacts: name, email, INN, company, position

2. **Coldy.ai** — Pro plan:
   - Connect 6 Yandex 360 mailboxes (3 .ru domains, 2 mailboxes each)
   - Enable warmup: Coldy's RU inbox network (native Yandex/Mail.ru warmup)
   - Start warmup BEFORE importing leads (21 days to reach 30 sends/day)

3. **AmoCRM** — Base plan:
   - Pipeline: New Lead → Replied → Qualified → Demo → Proposal → Won/Lost
   - Custom fields: source (trigga/manual), market (ru/global), INN

4. **ZeroBounce** — PAYG setup:
   - Verify all Trigga exports before importing to Coldy

### Week 2 — AI Writing Layer

Run the n8n workflow `01-ru-enrichment-writing.json`:
```
Supabase leads (status=new, market=ru)
  → Контур.Компас data append (API or CSV merge)  
  → Claude Sonnet (RU prompt — see src/ru-pipeline/ru-writer.ts)
  → Quality gate (word count < 90, no banned words)
  → Save to Supabase: generated_ru_email
  → Export to Coldy.ai via API or CSV upload
```

### Week 3 — Soft Launch

- 30 emails/day max across 6 mailboxes (warmup still running)
- Deliverability check: mail-tester.com score ≥ 9/10 before scaling
- Monitor: Coldy dashboard (open rate, reply rate, bounce rate)

## Phase 2: Global Pipeline (Weeks 4–6)

### Week 4 — Global Infrastructure

1. **Apollo.io Pro** ($99/mo):
   - Target: CMO, VP Marketing, Head of Marketing Analytics, Director of Growth
   - Company: B2B SaaS/Tech, 50–500 employees, US/EU/UK
   - Pull 200 leads with email + LinkedIn URL

2. **Clay.com Launch** ($185/mo):
   - Import Apollo CSV → Clay table
   - Waterfall enrichment: Hunter → Findymail → Apollo verify → ZeroBounce
   - Claygent AI research: website → LinkedIn posts → news
   - Output: `icebreaker`, `company_pain`, `trigger_event`, `relevant_stat`

3. **Instantly.ai Hypergrowth** ($97/mo):
   - Connect 10 Google Workspace mailboxes
   - Enable built-in warmup (4.2M inbox network)

### Weeks 5–6 — Global AI Layer + Unified Analytics

- Clay webhook → n8n → Claude EN → Instantly API (see `02-global-clay-pipeline.json`)
- Supabase `outreach_events` table captures events from both pipelines
- Weekly automated report (Friday 17:00): bilingual summary via Telegram

## Phase 3: Signal-Based Overlay (Month 5+)

Enhance global pipeline with intent signals:
- **HH.ru scraper** — detect companies hiring "marketing analyst" / "growth analyst"
- **LinkedIn post monitor** (Apify) — watch for posts mentioning "attribution" / "ROAS"
- **RSS feeds** — vc.ru, Habr, TechCrunch for company mentions

See `05-signal-overlay.json` n8n workflow.

## Key Metrics

| Metric | Minimum | Target |
|--------|---------|--------|
| Reply rate | 3% | 8–12% |
| Positive reply rate (of replies) | 30% | 50% |
| Bounce rate | < 2% | < 0.5% |
| Inbox placement (Gmail) | > 80% | > 95% |
| Inbox placement (Yandex/Mail.ru) | > 75% | > 90% |
| Cost per qualified meeting | < $500 | < $150 |

## Architecture Principles

1. **Deliverability first** — no emails until SPF/DKIM/DMARC configured and warmup running
2. **30 emails/day/mailbox max** for RU market (conservative for Yandex)
3. **Verify before send** — ZeroBounce on every batch, 95%+ valid rate
4. **Under 80 words per email** — single CTA
5. **4-touch sequence** — Day 0, 3, 7, 14; stop on any reply
6. **Suppression list** — unsubscribes removed within 24h; 152-ФЗ compliant
7. **Quality gate on every generated email** — word count + spam filter + research fact present
