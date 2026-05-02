# Champion/Job-Change Tracker (Implementation #2)

**Architecture:** Variant 4 — Champion/Job-Change Tracker  
**Score:** 8.15/10 — Tied #1  
**Type:** Relationship-leverage warm reactivation  

## Overview

Monitors LinkedIn job changes of past customers, lost deals, and engaged prospects. When a champion moves to a new ICP-fit company, automatically generates a warm, relationship-leveraged outreach message via email and Telegram. Built with Python, n8n orchestration, LeadIQ for monitoring, Apollo.io for enrichment, and claude-4.5-haiku for personalized message generation.

## Why This Architecture

- Champions convert at **3× the rate** of cold outreach (25–40% reply rate vs 3–5% cold)
- 114% higher win rates, 12% shorter sales cycles, 54% larger deal sizes from champion reactivation
- Monetizes an existing asset (past relationships) at the lowest possible cost ($104–124/mo)
- Runs 24/7 with zero rep involvement until a signal fires
- Complements Hiring Signal Tracker (impl-1): as new prospects are added, champion pipeline grows automatically

## Architecture

```
CRM EXPORT                  MONITORING                PROCESSING
┌────────────────┐         ┌───────────────┐         ┌──────────────────────┐
│ HubSpot/Kommo  │────────▶│  LeadIQ Pro   │────────▶│  n8n Webhook Handler │
│ Past customers │         │  Job change   │         │                      │
│ Lost deals     │         │  detection    │         │  1. Parse signal     │
│ Engaged leads  │         │               │         │  2. ICP score check  │
│ Demo attendees │         │  LinkedIn     │         │  3. Tier routing     │
└────────────────┘         │  monitoring   │         │  4. Apollo enrich    │
                           └───────────────┘         │  5. AI message gen   │
                                                     │  6. Send outreach    │
                                                     │  7. CRM deal create  │
                                                     └──────────────────────┘
                                                              │
                                          ┌───────────────────┼──────────────────┐
                                          │                   │                  │
                                   ┌──────▼──────┐    ┌───────▼──────┐  ┌───────▼───────┐
                                   │  Email via  │    │  Telegram DM │  │  CRM Deal     │
                                   │  Gmail API  │    │  (if @handle)│  │  HubSpot/Kommo│
                                   └─────────────┘    └──────────────┘  └───────────────┘
```

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| Job change monitoring | LeadIQ Pro (2 users) | $30/mo |
| Orchestration | n8n (self-hosted) | $15/mo |
| Contact enrichment | Apollo.io | $49/mo |
| AI message generation | claude-4.5-haiku API | $10–30/mo |
| CRM | HubSpot CRM (free tier) | $0 |
| Email delivery | Gmail API (OAuth) | $0 |
| Telegram alerts | Bot API | $0 |
| Database | PostgreSQL (Docker) | $0 |
| **TOTAL** | | **$104–124/mo** |

## Project Structure

```
impl-2/
├── README.md                    # This file
├── .env.example                 # All environment variables
├── docker-compose.yml           # Full stack deployment
├── requirements.txt             # Python dependencies
├── setup.sh                     # One-command setup
├── src/
│   ├── main.py                  # Entry point (FastAPI webhook server)
│   ├── config.py                # Configuration loader
│   ├── signals/
│   │   ├── __init__.py
│   │   ├── leadiq_handler.py    # LeadIQ webhook event handler
│   │   └── models.py            # JobChangeSignal dataclass
│   ├── enrichment/
│   │   ├── __init__.py
│   │   └── apollo.py            # Apollo.io enrichment client
│   ├── messaging/
│   │   ├── __init__.py
│   │   ├── generator.py         # AI message generation (claude-4.5-haiku)
│   │   ├── gmail.py             # Gmail API email sender
│   │   └── telegram.py         # Telegram DM sender
│   └── crm/
│       ├── __init__.py
│       ├── hubspot.py           # HubSpot deal creation
│       └── kommo.py             # Kommo deal creation
├── migrations/
│   └── 001_initial.sql          # PostgreSQL schema
├── n8n/
│   ├── workflow_champion_tracker.json  # n8n workflow (importable)
│   └── README.md                       # n8n setup guide
├── prompts/
│   ├── champion_ru.txt          # Russian outreach prompt
│   └── champion_en.txt          # English outreach prompt
└── scripts/
    ├── crm_export.py            # Export and tag contacts from CRM
    ├── seed_contacts.py         # Load initial contact list
    └── test_signal.py           # Test signal processing locally
```

## Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 2. Setup and start
chmod +x setup.sh && ./setup.sh

# 3. Import n8n workflow
# Open n8n UI at http://localhost:5678
# Import n8n/workflow_champion_tracker.json

# 4. Export your CRM contacts
python scripts/crm_export.py --crm=hubspot --output=contacts.csv

# 5. Load contacts into monitoring
python scripts/seed_contacts.py --file=contacts.csv

# 6. Test a simulated job change
python scripts/test_signal.py --contact="John Smith" --new-company="Acme Corp"
```

## Key Features

### Relationship Tier Routing

| Tier | Contact Type | Action | Speed |
|------|-------------|--------|-------|
| URGENT | Past customer | Assign to ex-AE directly | < 1 hour |
| HIGH | Lost deal (< 12 months) | Priority queue + rep alert | < 4 hours |
| MEDIUM | Engaged prospect | AI email + Telegram | < 24 hours |
| LOW | Cold contact (1 email open) | AI email sequence only | < 48 hours |

### AI Message Generation

- claude-4.5-haiku generates warm, personalized outreach anchored to:
  - Contact's previous interaction with the company
  - Their new company's ICP fit
  - Their new role
- Russian/English routing by phone prefix or previous conversation language
- Tone: warm and personal, not sequence-style template

### ICP Scoring (Apollo)

New company checked against ICP criteria:
- Company size: 50–3,000 employees
- Industry: e-commerce, SaaS, fintech, manufacturing, marketing/advertising
- Has marketing team (checked via LinkedIn employee count in marketing)

If new company is NOT ICP fit — signal is logged but no outreach is sent.

## Timeline

| Milestone | Target |
|-----------|--------|
| CRM export cleaned + tagged | Day 2 |
| LeadIQ connected + monitoring active | Day 4 |
| n8n webhook + routing logic built | Day 6 |
| First job change alerts received | Day 7–10 |
| First outreach messages sent | Day 10–12 |
| First replies from past contacts | Day 14–21 |
