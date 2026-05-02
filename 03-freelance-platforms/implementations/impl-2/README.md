# Implementation #2: SaaS Hybrid RU+Global

**Type:** SaaS / No-code Hybrid  
**Score:** 7.35/10 (TOP 2 by weighted criteria)  
**Time-to-Value:** 1–2 days  
**Monthly Cost:** ~$162–167/mo

## Overview

A dual-track lead generation system covering both Upwork (global) via Vollna auto-bidding and 6 Russian freelance platforms (FL.ru, Kwork, Freelance.ru, Profi.ru, etc.) via WorkSonar.ru AI matching. All leads funnel into HubSpot CRM with Telegram notifications.

```
GLOBAL TRACK (Upwork)                RUSSIAN TRACK
─────────────────────────            ────────────────
Upwork Job Feed                      Kwork / FL.ru / Freelance.ru
      │                                    │
      ▼                                    ▼
Vollna Filter (30+ params)         WorkSonar.ru AI Match (0–100%)
      │                                    │
      ▼                                    ▼
AI Cover Letter Generation         Telegram: Score + Draft
      │                                    │
Business Manager submits           [Human: Approve in 1 click]
      │                                    │
      ▼                                    ▼
Client Reply → Telegram Alert      Manual submission on RU platform
      │                                    │
      └──────────────┬──────────────────────┘
                     ▼
              HubSpot CRM
        Lead → Contacted → Won
```

## Stack

| Component | Tool | Cost/mo |
|-----------|------|---------|
| Upwork auto-bidding | Vollna.com Auto-bidding | $149 |
| RU monitoring | WorkSonar.ru | ~$8 |
| RU extended coverage | Flaks.pro | ~$5–10 |
| CRM | HubSpot Free | $0 |
| Notifications | Telegram Bot | $0 |
| n8n automation glue | n8n Cloud Starter | $20 |
| AI proposals (enhanced) | OpenRouter → claude-sonnet-4-6 | $10–20 |
| **Total** | | **~$192–207/mo** |

## Directory Structure

```
impl-2/
├── README.md                  # This file
├── .env.example               # All environment variables
├── docker-compose.yml         # n8n + auxiliary services
├── n8n/
│   ├── workflows/
│   │   ├── 01-vollna-hubspot-sync.json      # Vollna alerts → HubSpot leads
│   │   ├── 02-worksonar-hubspot-sync.json   # WorkSonar alerts → HubSpot leads
│   │   ├── 03-proposal-generator.json       # AI proposal generation workflow
│   │   └── 04-daily-digest.json             # Daily Telegram digest
│   └── credentials/
│       └── credentials-template.json
├── scripts/
│   ├── setup.sh               # One-command setup
│   ├── hubspot-pipeline-setup.py   # HubSpot CRM pipeline config
│   └── telegram-bot-setup.sh  # Telegram bot creation guide
├── config/
│   ├── vollna-filters.yaml    # Vollna job filter configuration
│   ├── worksonar-config.yaml  # WorkSonar category/keyword config
│   └── proposal-prompts/
│       ├── system-prompt.txt  # AI proposal system prompt
│       └── scoring-prompt.txt # Job scoring prompt
├── db/
│   └── schema.sql             # PostgreSQL schema (optional local tracking)
└── docs/
    ├── vollna-setup.md        # Step-by-step Vollna configuration
    ├── worksonar-setup.md     # Step-by-step WorkSonar configuration
    └── hubspot-setup.md       # HubSpot pipeline setup guide
```

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Telegram account (to create a bot)
- Upwork account (connected to Vollna)
- HubSpot account (free)
- WorkSonar.ru account
- OpenRouter API key (for enhanced proposals)

### 1. Clone and Configure

```bash
cd /path/to/impl-2
cp .env.example .env
# Edit .env with your credentials
```

### 2. Start n8n

```bash
docker compose up -d
# n8n UI: http://localhost:5678
```

### 3. Import n8n Workflows

In n8n UI → Settings → Import Workflow, import each JSON from `n8n/workflows/`.

### 4. Set Up Vollna

Follow `docs/vollna-setup.md`:
1. Register at vollna.com
2. Connect Upwork Business Manager
3. Apply filters from `config/vollna-filters.yaml`
4. Enable Webhook to n8n URL

### 5. Set Up WorkSonar

Follow `docs/worksonar-setup.md`:
1. Register at worksonar.ru
2. Apply config from `config/worksonar-config.yaml`
3. Enable Telegram notifications (connect your bot)

### 6. Configure HubSpot

```bash
python3 scripts/hubspot-pipeline-setup.py
```

### 7. Test

Send test signals through Vollna and WorkSonar — leads should appear in HubSpot and Telegram within minutes.

## Key Configuration: Vollna Filters

Located in `config/vollna-filters.yaml`. Key parameters for B2B marketing analytics:

- Minimum hourly rate: $25/hr
- Minimum fixed price: $500
- Client rating: 4.5+
- Client total spent: $1,000+
- Max proposals from competitors: 20
- Posted within: 2 hours
- Keywords: marketing analytics, BI dashboard, attribution model, etc.

## Key Configuration: WorkSonar

Located in `config/worksonar-config.yaml`:

- Categories: IT → Analytics/Big Data, Marketing → Analytics
- Keywords (RU): аналитика, маркетинг, данные, Python, BI, дашборд
- Negative keywords: дизайн, сайт, SEO-статьи, перевод
- Minimum budget: 5,000 RUB

## First 30 Days Strategy

**Days 1–7 (New Upwork profile):**
- Vollna: monitoring ONLY, no auto-bidding (new profile needs organic growth)
- Write proposals manually based on Vollna alerts
- WorkSonar: full auto-alerts, manual submission on RU platforms

**Days 8–30:**
- Enable Vollna auto-bidding after getting first 2–3 reviews
- Target metrics: 3–8 Upwork proposals/day, 5–15 RU alerts/day

**Target metrics at 30 days:**
- Vollna Profile View Rate (PVR): >35%
- Reply Rate: >10%
- HubSpot: 10+ leads in pipeline
