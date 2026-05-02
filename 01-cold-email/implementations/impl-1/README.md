# Implementation 1: n8n Full AI Research Pipeline

**Architecture:** Variant 5 — n8n Full AI Research Pipeline  
**Score:** 7.05 (Top recommendation for months 1–3)  
**Type:** n8n self-hosted + Supabase + AI APIs  
**Monthly cost:** ~$280–380/mo + infrastructure

---

## What This Implementation Does

A fully automated B2B cold email pipeline that:

1. **Ingests leads** from Apollo.io (global) and Контур.Компас (Russian market) into Supabase
2. **Enriches each lead** using Apify LinkedIn scraper + Perplexity Sonar real-time research + Jina.ai website reader
3. **Writes personalized emails** with Claude Sonnet (AI) referencing specific, freshly-researched facts about each prospect
4. **Sends in sequence** — 4-touch sequence (Day 0 → Day 3 → Day 7 → Day 14), with mailbox rotation (Yandex 360 for RU, Google Workspace for global)
5. **Monitors replies** every 15 minutes, classifies intent (interested / unsubscribe / question / OOO), fires Telegram alerts for hot leads, stops sequence for unsubscribers
6. **Tracks everything** in Supabase with a campaign analytics view

All orchestration runs in n8n (self-hosted via Docker). No proprietary black boxes.

---

## Architecture Overview

```
┌──────────────┐    ┌────────────────────────────────────────────────────────┐
│  Lead Import │    │                    n8n (self-hosted)                   │
│              │    │                                                         │
│  Apollo.io   │───▶│  Workflow 1: Research Pipeline                         │
│  Kontур      │    │  (Triggered per new lead in Supabase)                  │
│  CSV Upload  │    │                                                         │
└──────────────┘    │  new lead → Apify LinkedIn → Perplexity Sonar →        │
                    │  Jina.ai website → Claude Sonnet → Quality Gate →      │
                    │  save enrichment + generated emails to Supabase         │
                    │                                                         │
                    │  Workflow 2: Sending Pipeline                           │
                    │  (Schedule: Mon–Fri 8:30 AM)                           │
                    │                                                         │
                    │  query ready leads → ZeroBounce verify →               │
                    │  random delay → SMTP send (market-aware rotation) →    │
                    │  update stage + next_send_at                            │
                    │                                                         │
                    │  Workflow 3: Reply Monitor                              │
                    │  (Schedule: every 15 min)                               │
                    │                                                         │
                    │  IMAP check all 6 mailboxes → Claude classify →        │
                    │  Telegram alert (hot leads) → Supabase update          │
                    └──────────────┬─────────────────────────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │       Supabase (PostgreSQL)  │
                    │  leads, sends, suppression   │
                    └──────────────────────────────┘
```

---

## Prerequisites

### Required Accounts & API Keys

| Service | Purpose | Cost | Get it at |
|---------|---------|------|-----------|
| Anthropic API | Claude Sonnet email writing | ~$45/mo | console.anthropic.com |
| Apify | LinkedIn profile scraping | ~$49/mo | apify.com |
| Perplexity API | Real-time company research | $20/mo | perplexity.ai |
| Jina.ai Reader | Website reading | Free (moderate use) | jina.ai |
| ZeroBounce | Email verification | ~$8–15/mo PAYG | zerobounce.net |
| Apollo.io | Global lead sourcing | $49/mo Starter | apollo.io |
| Supabase | Database | Free tier (500MB) | supabase.com |
| Hetzner | VPS for n8n | €9/mo CX21 | hetzner.com |
| Yandex 360 Business | RU mailboxes (3x) | ₽450/mo | 360.yandex.ru |
| Google Workspace | Global mailboxes (3x) | $18/mo | workspace.google.com |
| Mailreach | Email warmup | $50–150/mo | mailreach.co |
| Telegram | Reply alerts | Free | telegram.org |

**Total: ~$280–380/mo**

### Domain Setup Required

Before running anything:
1. Register 3 domains: 1x `.ru` (Reg.ru) + 2x `.com` (Namecheap)
2. Point DNS to Cloudflare for all 3
3. Configure SPF/DKIM/DMARC (see `scripts/dns-checklist.sh`)
4. Provision mailboxes (3 Yandex 360 + 3 Google Workspace)
5. **Start email warmup immediately** via Mailreach — takes 21 days

---

## Directory Structure

```
impl-1/
├── README.md                         # This file
├── .env.example                      # All environment variables
├── docker-compose.yml                # n8n + Supabase local setup
├── sql/
│   ├── 001-schema.sql                # Complete Supabase schema
│   ├── 002-views.sql                 # Analytics views
│   └── 003-seed.sql                  # Sample test leads
├── n8n-workflows/
│   ├── workflow-1-research.json      # Lead enrichment + AI writing
│   ├── workflow-2-sending.json       # Email sending pipeline
│   └── workflow-3-reply-monitor.json # IMAP reply monitor
├── ai-scripts/
│   ├── prompts.ts                    # All Claude prompt templates (RU + Global)
│   ├── quality-gate.ts               # Email quality validator
│   └── reply-classifier.ts          # Reply intent classifier
└── scripts/
    ├── setup.sh                      # Full setup script
    ├── import-leads.sh               # CSV lead import to Supabase
    ├── dns-checklist.sh              # DNS configuration checker
    └── health-check.sh              # System health verification
```

---

## Setup Instructions

### Step 1: Clone & Configure

```bash
# Copy environment file
cp .env.example .env

# Edit .env with your actual API keys
nano .env
```

### Step 2: Start Infrastructure

```bash
# Start n8n + local Supabase (or use Supabase.com free tier)
./scripts/setup.sh

# OR manually:
docker compose up -d
```

### Step 3: Initialize Database

```bash
# If using Supabase.com: paste sql/001-schema.sql in the SQL editor
# If using local Docker:
docker exec -i postgres psql -U postgres -d cosdb < sql/001-schema.sql
docker exec -i postgres psql -U postgres -d cosdb < sql/002-views.sql
docker exec -i postgres psql -U postgres -d cosdb < sql/003-seed.sql
```

### Step 4: Import n8n Workflows

1. Open n8n at http://localhost:5678
2. Go to **Workflows → Import from file**
3. Import each file in `n8n-workflows/` in order:
   - `workflow-1-research.json`
   - `workflow-2-sending.json`
   - `workflow-3-reply-monitor.json`
4. Open each workflow, update credentials (Supabase URL, API keys)
5. Activate Workflow 2 (sending) and Workflow 3 (reply monitor) — they run on schedule

### Step 5: Verify DNS

```bash
./scripts/dns-checklist.sh yourdomain.ru yourdomain.com
```

### Step 6: Import First Leads

```bash
# Import CSV from Apollo or Kontур.Kompas
./scripts/import-leads.sh leads-apollo.csv global
./scripts/import-leads.sh leads-kontур.csv ru
```

### Step 7: Trigger Research Pipeline

In n8n, open Workflow 1 and click **Execute Workflow** — it will pick up all `status='new'` leads and start enriching them. Monitor the executions log.

---

## Email Sending Schedule

- **Sending window:** Mon–Fri, 8:30 AM (server time — set to Moscow time for RU, or UTC+3)
- **Daily limit:** 30 emails/mailbox × 6 mailboxes = 180 max/day
- **Touch sequence:**
  - Email 1 (Day 0)
  - Email 2 (Day 3)
  - Email 3 (Day 7)
  - Email 4 (Day 14)

---

## Mailbox Routing

| Market | Mailboxes | Provider |
|--------|----------|---------|
| `market='ru'` | outreach1@yourdomain.ru, outreach2@yourdomain.ru, outreach3@yourdomain.ru | Yandex 360 |
| `market='global'` | outreach1@yourcompany-growth.com, outreach2@yourcompany-growth.com, outreach3@yourcompany-growth.com | Google Workspace |

---

## Monitoring

- **Telegram bot:** Sends instant alert for `interested` replies and `question` replies with AI-generated draft
- **Supabase Studio:** View all leads, statuses, enrichment data at your Supabase project URL
- **n8n Executions:** All workflow runs logged in n8n UI with full node-by-node trace
- **Campaign analytics:** See `sql/002-views.sql` — run the view in Supabase SQL editor

---

## Troubleshooting

| Problem | Solution |
|---------|---------|
| Apify LinkedIn scraper blocked | Switch to batch mode: scrape profiles weekly in bulk, not per-lead; use Apify proxy settings |
| Perplexity returns no results for RU company | Fallback: use Google News RSS + Habr RSS (free, no API) — see `ai-scripts/prompts.ts` for fallback prompt |
| High bounce rate | Lower daily volume per mailbox to 15; extend warmup period to 30 days; check ZeroBounce threshold |
| n8n workflow errors | Check n8n Executions → Failed → error message; failed leads get `status='error'` in Supabase |
| Yandex SMTP auth fails | Yandex 360 requires app-specific password — generate in Yandex account security settings |
| Emails land in spam | Check mail-tester.com score (target 9+/10); verify SPF/DKIM via MXToolbox |
