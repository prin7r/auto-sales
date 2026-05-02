# Implementation #2: Meta + Google Dual System (n8n)

**Type:** Cross-Platform Western-Market Orchestration  
**Score:** 3.40/5.00 (Selection #2 — Global market coverage)  
**Market:** Secondary (Global) — Meta Ads + Google Ads  
**Implementation Time:** 10 weeks  
**Monthly Platform Cost:** $80–880/mo (excl. ad budgets)

## Architecture Overview

```
HubSpot CRM → GCLID → Google Enhanced Conversions
HubSpot CRM → CAPI  → Meta Conversions API
           │
           ▼
   Google Ads (PMax + Search)     Meta Ads (Advantage+)
   Smart Bidding: Target CPA      ROAS optimization (CAPI)
   google-ads-python v30.0.0      facebook-python-sdk v22.0
           │                              │
           └─────────────┬───────────────┘
                         ▼
              n8n Orchestrator (daily 09:00 + every 6h)
              ┌─────────────────────────────────────┐
              │  Collect metrics → Google Sheets      │
              │  Cross-platform ROAS compare          │
              │  IF Google ROAS > 4.0 & Meta < 1.5:  │
              │    → shift 20% budget Google → Meta   │
              │  Weekly: HubSpot SQL → Customer Match │
              │  Daily: Looker Studio report          │
              └─────────────────────────────────────┘
                         │
              Looker Studio (unified dashboard)
              GA4 data-driven attribution
```

## Stack

| Component | Tool | Version | Cost/mo |
|-----------|------|---------|---------|
| Orchestration | n8n (self-hosted) | 1.85.4 | $20–50 |
| Google Ads SDK | google-ads-python | 30.0.0 | Free |
| Meta Ads SDK | facebook-business | 22.0.0 | Free |
| CRM | HubSpot | Starter+ | $50–800 |
| Attribution | GA4 data-driven | Free | $0 |
| Dashboards | Looker Studio | Free | $0 |
| AI analysis | gemini-2.5-flash | API | $10–30 |
| Database | PostgreSQL 16 | — | $0 |
| **Total platform** | | | **$80–880** |

## Directory Structure

```
impl-2/
├── README.md                     # This file
├── .env.example                  # All environment variables
├── docker-compose.yml            # n8n + PostgreSQL + Python workers
├── n8n/
│   └── workflows/
│       ├── 01-metrics-collector.json        # Pull metrics from both platforms every 6h
│       ├── 02-budget-rebalancer.json        # ROAS-based cross-platform budget shifts
│       ├── 03-customer-match-sync.json      # Weekly HubSpot → Customer Match upload
│       ├── 04-daily-report.json             # Daily Looker Studio + Telegram report
│       └── 05-offline-conversions.json      # HubSpot deals → conversion upload
├── python/
│   ├── requirements.txt
│   ├── google_ads/
│   │   ├── client.py                        # Google Ads API client
│   │   ├── budget_manager.py                # Budget update operations
│   │   ├── customer_match.py                # Customer Match list upload
│   │   ├── offline_conversions.py           # Enhanced Conversions upload
│   │   └── metrics_collector.py             # Campaign metrics fetcher
│   ├── meta_ads/
│   │   ├── client.py                        # Meta Marketing API client
│   │   ├── budget_manager.py                # Ad set budget operations
│   │   ├── custom_audiences.py              # Custom Audience upload
│   │   ├── capi.py                          # Conversions API events sender
│   │   └── metrics_collector.py             # Campaign metrics fetcher
│   ├── attribution/
│   │   ├── ga4_client.py                    # GA4 Data API client
│   │   └── cross_platform.py               # Unified attribution model
│   └── api/
│       ├── app.py                           # FastAPI app (n8n calls this)
│       └── routes/
│           ├── metrics.py
│           ├── budget.py
│           ├── audiences.py
│           └── conversions.py
├── db/
│   └── schema.sql                           # Campaign metrics + budget history
├── scripts/
│   ├── setup.sh                             # One-command setup
│   ├── ga4-setup.py                         # GA4 property configuration
│   └── verify-connections.py               # Test all API connections
├── config/
│   ├── campaign-structure.yaml             # Recommended campaign setup
│   ├── budget-rules.yaml                   # ROAS-based rebalancing rules
│   └── looker-studio-template.md           # Dashboard setup guide
└── docs/
    ├── google-ads-setup.md
    ├── meta-ads-setup.md
    ├── ga4-attribution-setup.md
    ├── capi-setup.md
    └── budget-rebalancing-logic.md
```

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.12+
- Google Ads Developer Token (apply at ads.google.com/home/tools/manager-accounts/)
- Meta App with Marketing API access
- HubSpot account with Private App token
- GA4 property set up

### 1. Clone and Configure

```bash
cd /path/to/impl-2
cp .env.example .env
# Edit .env with all API credentials
```

### 2. Start Services

```bash
docker compose up -d
```

### 3. Install Python Dependencies

```bash
cd python
pip install -r requirements.txt
```

### 4. Verify API Connections

```bash
python3 scripts/verify-connections.py
```

### 5. Import n8n Workflows

In n8n UI (http://localhost:5678) → Settings → Import Workflow.

### 6. Set Up Attribution Infrastructure

**Phase 1 (Days 1–14): Tracking setup**
```bash
# Configure GA4
python3 scripts/ga4-setup.py

# Test Meta CAPI
python3 -c "from python.meta_ads.capi import test_connection; test_connection()"

# Test Google Enhanced Conversions
python3 -c "from python.google_ads.offline_conversions import test_upload; test_upload()"
```

## Implementation Phases

### Phase 1: Tracking Infrastructure (Weeks 1–2)

1. **Meta CAPI**: Set up server-side tracking via HubSpot integration
2. **GCLID tracking**: Enable in HubSpot CRM for Google Enhanced Conversions
3. **GA4**: Configure data-driven attribution (needs 30 days to accumulate)

### Phase 2: Campaign Architecture (Weeks 3–4)

**Google Ads:**
- Performance Max (broad discovery)
- Search (brand + competitor keywords)
- Smart Bidding: Maximize Conversions → Target CPA after 30 conversions

**Meta Ads:**
- Advantage+ Leads campaign
- Minimum 15 creatives uploaded
- CAPI-powered ROAS optimization

### Phase 3: n8n Automation (Weeks 5–7)

- Daily metrics collection (Google + Meta APIs → Google Sheets)
- ROAS comparison + budget shift rules (every 6h)
- Weekly HubSpot → Customer Match sync
- Looker Studio connector → automated daily report

### Phase 4: Optimization Loop (Weeks 8–10)

- Offline conversion upload: HubSpot deals → both platforms
- AI analysis (gemini-2.5-flash) for weekly insight summaries
- A/B creative testing with 3 hypotheses per 2-week cycle

## Budget Rebalancing Logic

The n8n orchestrator checks ROAS every 6 hours:

```
IF Google ROAS > 4.0 AND Meta ROAS < 1.5:
  → Shift 20% of Meta budget to Google (cap: ±20% per cycle)
  
IF Meta ROAS > 4.0 AND Google ROAS < 1.5:
  → Shift 20% of Google budget to Meta

IF both platforms ROAS > 2.5:
  → Maintain current allocation, scale total budget +10%
  
IF shift > 30% required:
  → Pause auto-shift, send Telegram alert for human review
```

See `config/budget-rules.yaml` for full configuration.

## Key Metrics to Track

| Metric | Target | Source |
|--------|--------|--------|
| Google ROAS | >3.0 | Google Ads API |
| Meta ROAS | >2.0 | Meta API |
| Cross-platform CPA | <$200 | GA4 attribution |
| MQL rate | >15% | HubSpot |
| SQL rate | >5% | HubSpot |
| Customer Match match rate | >30% | Google/Meta |

## Costs (Ad Budgets)

Minimum viable ad budgets:
- Google Ads: $1,000/mo
- Meta Ads: $1,000/mo

Recommended:
- Google Ads: $5,000–15,000/mo
- Meta Ads: $3,000–10,000/mo
