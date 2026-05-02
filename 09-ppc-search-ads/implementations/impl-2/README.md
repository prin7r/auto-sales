# V6: Custom Python Microservice — PPC Search Ads Implementation

**Channel:** 09 — PPC Search Ads  
**Variant:** V6 Custom Python Microservice (Score: 7.98, Rank 2 by implementation realism)  
**Monthly tool cost:** $125–175/month  
**Setup time:** 4–8 weeks (phased delivery)  
**Automation level:** 93%

---

## What This Builds

A fully custom Python microservice managing **Google Ads + Yandex.Direct simultaneously** with complete API ownership:

1. **Campaign monitoring** — Hourly CPA deviation alerts via Slack for both platforms
2. **Negative keyword automation** — Daily SQR pull → Claude AI classification → API write (both platforms), 90% automation rate
3. **CRM feedback loop** — HubSpot → Google Ads offline conversions + amoCRM → Yandex.Metrica goals
4. **RSA copy generation** — Claude generates 15 headlines × 3 B2B personas → uploaded as paused ads
5. **Full audit trail** — PostgreSQL logs every automated action; weekly human review of Claude decisions
6. **APScheduler** — all jobs run on cron schedule without any external dependencies

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│  MONITORING MODULE (hourly via APScheduler)                          │
│  campaign_monitor.py:                                                 │
│    Google Ads API → campaign stats → CPA deviation → Slack alert    │
│    Yandex.Direct API → stats pull → CPA deviation → Slack alert     │
│    Budget pacing check → alert if >80% budget spent by midday       │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  CRM FEEDBACK MODULE (daily via APScheduler)                         │
│  hubspot_sync.py:                                                     │
│    HubSpot "Closed Won" → deal value → Google Ads offline conversion │
│    Tracks yclid/gclid from UTM parameters stored in HubSpot         │
│  amocrm_sync.py:                                                     │
│    amoCRM deal stage change → Yandex.Metrica offline conversion     │
│    yclid stored in custom amoCRM field on lead creation              │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  NEGATIVE KEYWORD MODULE (daily via APScheduler)                     │
│  negative_kw.py:                                                      │
│    SQR pull (both platforms, last 7 days, min 1 click)              │
│    Claude classifies each term: relevant / irrelevant / competitor   │
│    Confidence >85%: auto-add irrelevant to negative list            │
│    Confidence <85%: flag for human review in Slack                  │
│    All decisions logged to PostgreSQL with confidence scores         │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  COPY GENERATION MODULE (weekly Monday trigger)                      │
│  copy_generator.py:                                                   │
│    Claude generates 15 headlines × 4 descriptions × 3 personas      │
│    rsa_uploader.py: uploads as PAUSED ads to both platforms         │
│    Slack notification with ad preview → human enables best ones     │
└──────────────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
impl-2/
├── README.md                      # This file
├── .env.example                   # All required environment variables
├── docker-compose.yml             # PostgreSQL + microservice container
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Python microservice image
├── schemas/
│   └── ppc_pipeline.sql          # PostgreSQL schema (all tables)
├── scripts/
│   ├── google_ads_client.py       # Google Ads API wrapper
│   ├── yandex_direct_client.py    # Yandex.Direct API wrapper (tapi-yandex-direct)
│   ├── negative_kw.py             # Negative keyword pipeline (SQR → Claude → API)
│   ├── copy_generator.py          # RSA copy generation via Claude
│   ├── rsa_uploader.py            # Upload paused RSAs to both platforms
│   ├── hubspot_sync.py            # HubSpot → Google Ads offline conversions
│   ├── amocrm_sync.py             # amoCRM → Yandex.Metrica goals
│   ├── campaign_monitor.py        # Hourly health check + Slack alerts
│   ├── weekly_report.py           # Weekly cross-platform performance report
│   └── scheduler.py               # APScheduler — all job definitions + main entrypoint
├── n8n-workflows/
│   ├── daily-sqr-negatives.json   # n8n alternative for negative keyword pipeline
│   ├── crm-attribution.json       # n8n CRM webhook trigger
│   └── copy-generation-weekly.json # n8n weekly copy gen trigger
├── setup/
│   ├── install.sh                 # One-command setup
│   └── validate.sh                # Validate all API connections
└── schemas/
    └── ppc_pipeline.sql           # Full PostgreSQL schema
```

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- Python 3.12+
- Google Ads API developer token (apply Day 1 — takes 2–4 weeks)
- Yandex.Direct OAuth token
- All API keys in `.env`

### 1. Configure environment

```bash
cd /path/to/impl-2
cp .env.example .env
# Fill in all API keys
```

### 2. Start infrastructure

```bash
docker compose up -d
```

### 3. Initialize database

```bash
docker compose exec postgres psql -U ppc -d ppc_pipeline -f /schemas/ppc_pipeline.sql
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Test individual modules

```bash
# Test Google Ads connection (use test account while waiting for developer token)
python3 scripts/google_ads_client.py --test

# Test Yandex.Direct connection
python3 scripts/yandex_direct_client.py --test

# Test negative keyword classifier
python3 scripts/negative_kw.py \
  --terms "marketing analytics software,buy shoes,SEO agency prices,competitor brand name" \
  --context "B2B marketing analytics platform for enterprise companies"

# Test RSA copy generation
python3 scripts/copy_generator.py \
  --product "B2B marketing analytics platform" \
  --personas "CMO,Head of Marketing,Marketing Director" \
  --platform google
```

### 6. Validate all API connections

```bash
./setup/validate.sh
```

### 7. Start the scheduler (production)

```bash
python3 scripts/scheduler.py
# Or via Docker:
docker compose up microservice -d
```

---

## Phased Deployment (8 weeks)

| Phase | Weeks | Module | Value |
|-------|-------|--------|-------|
| Phase 1 | 1–2 | Infrastructure: VPS, Docker, PostgreSQL, Google Ads API token application, Yandex OAuth | Foundation |
| Phase 2 | 2–4 | `campaign_monitor.py` — hourly alerts both platforms → Slack | CPA deviation alerts within 24h |
| Phase 3 | 3–5 | `hubspot_sync.py` + `amocrm_sync.py` — closed deals → offline conversions | Smart Bidding gets CRM signal |
| Phase 4 | 5–7 | `negative_kw.py` — daily SQR → Claude → auto-add negatives | 15–25% waste reduction |
| Phase 5 | 7–8 | `copy_generator.py` + `rsa_uploader.py` — weekly RSA generation | Ad quality improvement |

**Phase 1–3 alone covers 80% of the value.** Phases 4–5 are incremental improvements.

---

## Tool Stack

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| Hetzner CX21 VPS | Hosting + Docker | $10 |
| PostgreSQL (Docker) | Audit trail + data | $0 (self-hosted) |
| Claude claude-sonnet-4-6 API | Classification + copy | $50–100 |
| HubSpot Starter | Global CRM | $50 |
| amoCRM Base | Russian market CRM | $15–50 |
| Google Ads API | Campaign data | Free |
| Yandex.Direct API | Campaign data | Free |
| Slack | Alerts | Free tier |
| **Total** | | **$125–210/month** |

---

## Negative Keyword Automation — How It Works

```
Daily SQR Pull (both platforms, last 7 days)
    ↓
Filter: min 1 click, not already in negative list
    ↓
Claude classification (batch, 50 terms per call):
  - RELEVANT: keep (supports B2B analytics search intent)
  - IRRELEVANT: confidence >85% → auto-add to negative list
  - COMPETITOR: flag in Slack for human decision
  - UNCERTAIN: confidence <85% → flag for human review
    ↓
Auto-add irrelevant → Google Ads API / Yandex.Direct API
    ↓
Log all decisions to PostgreSQL (term, classification, confidence, action)
    ↓
Weekly Slack summary: X auto-added, Y flagged for review
```

**Human weekly task (15 min):** Review flagged terms in Slack. Approve or override Claude's decisions.

---

## CRM Attribution Setup

### HubSpot → Google Ads Offline Conversions

1. HubSpot Contact creation: capture `gclid` from UTM parameter → store in custom contact property
2. Deal "Closed Won" trigger: HubSpot workflow → webhook → `hubspot_sync.py`
3. `hubspot_sync.py` → Google Ads API `ConversionUploadService` → sends deal value + gclid
4. Google Ads attributes the conversion to the exact keyword/ad that generated it

### amoCRM → Yandex.Metrica Offline Conversions

1. Lead creation in amoCRM: store `yclid` from Yandex click tracking URL → custom field
2. Deal stage change trigger: amoCRM webhook → `amocrm_sync.py`
3. `amocrm_sync.py` → Yandex.Metrica Offline Conversions API → sends conversion with deal value
4. Yandex.Direct Smart Strategy optimizes toward CRM-reported conversions

---

## Expected Outcomes (90-day)

| Metric | Baseline | 90-day Target |
|--------|---------|---------------|
| CPA (CRM-reported) | Manual baseline | -15% to -30% |
| Negative keyword waste | ~57% of irrelevant clicks | <20% irrelevant |
| Offline conversion coverage | 0% | 80%+ of closed deals attributed |
| Time on PPC management | 8–10h/week | 2–3h/week |
| Cross-platform reporting | Manual | Automated weekly Slack report |
