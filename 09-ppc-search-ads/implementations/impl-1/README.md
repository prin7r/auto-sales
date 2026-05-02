# V10: Hybrid Multi-Platform Orchestrator — PPC Search Ads Implementation

**Channel:** 09 — PPC Search Ads  
**Variant:** V10 Hybrid Multi-Platform Orchestrator (Score: 7.82, Rank 1)  
**Monthly tool cost:** $548/month  
**Setup time:** 6 weeks to full production  
**Automation level:** 87%

---

## What This Builds

A fully automated PPC management system covering **Google Ads + Yandex.Direct** simultaneously:

1. **Daily monitoring** — Campaign health dashboard via Adalysis (Google) + tapi-yandex-direct (Yandex), alerts to Slack (EN team) + Telegram (RU team)
2. **Weekly negative keyword automation** — Search Query Report pull → Claude AI classification → automatic negative addition to both platforms
3. **Dual CRM feedback loop** — HubSpot "Closed Won" → Google Ads offline conversions + amoCRM deal stages → Yandex.Metrica goals (feeds Smart Bidding)
4. **Monthly RSA copy generation** — Claude generates 15 headlines × 3 B2B personas → uploaded as paused ads for human approval
5. **Unified Looker Studio dashboard** — Cross-platform attribution (Google + Yandex + CRM)

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│  MONITORING LAYER (daily)                                            │
│  Adalysis → Google Ads health score + alerts                        │
│  tapi-yandex-direct → Yandex.Direct stats pull + CPA deviation     │
│  → Slack alert (EN) + Telegram alert (RU) within 24h               │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  ATTRIBUTION LAYER (weekly CRM sync)                                 │
│  HubSpot "Closed Won" webhook → n8n → Google Ads offline conversion │
│  amoCRM deal stage webhook → n8n → Yandex.Metrica goal              │
│  → Smart Bidding algorithms receive quality CRM signals             │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  NEGATIVE KEYWORD LAYER (weekly automated)                           │
│  SQR pull (both platforms) → Claude classifies terms:               │
│    - relevant (keep)                                                 │
│    - irrelevant → auto-add to negative list via API                 │
│    - competitor → flag in audit log, notify team                    │
│  PostgreSQL audit trail for all changes                             │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  COPY GENERATION LAYER (monthly)                                     │
│  Claude generates 15 headlines × 4 descriptions × 3 personas        │
│  → Upload as paused RSA ads to Google Ads + Yandex.Direct           │
│  → Slack approval workflow → human enables best performers          │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│  REPORTING LAYER (weekly)                                            │
│  Looker Studio: Google Ads + Yandex + HubSpot + amoCRM unified     │
│  Weekly n8n report → Slack: CPA, ROAS, impression share, waste %   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
impl-1/
├── README.md                              # This file
├── .env.example                           # All required environment variables
├── docker-compose.yml                     # n8n + PostgreSQL
├── schemas/
│   └── ppc_pipeline.sql                   # PostgreSQL schema (campaigns, negatives, conversions, audit)
├── n8n-workflows/
│   ├── daily-health-check.json            # Adalysis + Yandex stats → Slack/Telegram
│   ├── crm-attribution-hubspot.json       # HubSpot Closed Won → Google Ads offline conversion
│   ├── crm-attribution-amocrm.json        # amoCRM deal stage → Yandex.Metrica goal
│   ├── negative-keyword-pipeline.json     # Weekly SQR → Claude → API write
│   └── copy-generation-monthly.json       # Monthly RSA copy generation + upload
├── scripts/
│   ├── google_ads_client.py               # Google Ads API wrapper (campaigns, SQR, negatives, offline conv)
│   ├── yandex_direct_client.py            # tapi-yandex-direct wrapper (stats, SQR, negatives)
│   ├── negative_keyword_classifier.py     # Claude-powered search term classification
│   ├── copy_generator.py                  # RSA headline/description generation via Claude
│   ├── hubspot_sync.py                    # HubSpot → Google Ads offline conversion upload
│   ├── amocrm_sync.py                     # amoCRM → Yandex.Metrica goal webhook
│   └── campaign_monitor.py                # Daily health check orchestrator
└── setup/
    ├── install.sh                         # One-command setup
    └── validate.sh                        # Validate all API connections
```

---

## Prerequisites

### API Access Required

| Platform | Where to Get | Notes |
|----------|-------------|-------|
| Google Ads API | [developers.google.com/google-ads](https://developers.google.com/google-ads) | Apply for developer token on Day 1 (2–4 weeks approval) |
| Yandex.Direct API | [direct.yandex.com/api](https://direct.yandex.com/api) | OAuth via Yandex ID |
| Adalysis | [adalysis.com](https://adalysis.com) | $149/month — connect Google Ads account |
| Optmyzr | [optmyzr.com](https://optmyzr.com) | $249/month — connect Google Ads account |
| HubSpot | HubSpot portal | Starter plan minimum |
| amoCRM | Your amoCRM account | Russian market CRM |
| Claude API | [anthropic.com](https://anthropic.com) | For search term classification + copy |

---

## Quick Start

### 1. Configure environment

```bash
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

### 4. Test individual components

```bash
# Test Yandex.Direct connection
python3 scripts/yandex_direct_client.py --test

# Test Google Ads connection
python3 scripts/google_ads_client.py --test

# Test negative keyword classifier
python3 scripts/negative_keyword_classifier.py \
  --terms "marketing analytics software,buy shoes,SEO agency" \
  --context "B2B marketing analytics platform"

# Test RSA copy generation
python3 scripts/copy_generator.py \
  --product "B2B marketing analytics platform" \
  --personas "CMO,Head of Marketing,Marketing Director"
```

### 5. Import n8n workflows

```bash
./setup/install.sh
```

### 6. Validate all connections

```bash
./setup/validate.sh
```

---

## Deployment Timeline

| Phase | Week | Action |
|-------|------|--------|
| Phase 1: Foundation | 1–2 | Google Ads API token (apply Day 1), n8n setup, Yandex OAuth |
| Phase 2: Monitoring | 2–3 | Adalysis connected, daily health check workflow live, Slack/Telegram alerts |
| Phase 3: Attribution | 3–4 | HubSpot → Google Ads offline conversion, amoCRM → Yandex.Metrica goals |
| Phase 4: Negatives | 4–6 | Weekly SQR → Claude classification → API write (both platforms) |
| Phase 5: Copy Gen | Month 2 | Monthly Claude RSA generation → paused upload → approval workflow |

**First value:** Alerts live in Week 2 (before Google API approved, use Adalysis directly)  
**Full automation:** Week 6

---

## Tool Stack

| Tool | Purpose | Cost/Month |
|------|---------|-----------|
| n8n (Docker self-hosted) | Orchestration hub | $0 |
| Adalysis | Google Ads health monitoring | $149 |
| Optmyzr | Google Ads rule-based automation | $249 |
| tapi-yandex-direct (Python) | Yandex.Direct API | Free |
| Claude claude-sonnet-4-6 API | NL classification + RSA copy | $50 |
| HubSpot Starter | Global CRM feedback loop | $50 |
| amoCRM | Russian market CRM | $30 |
| Looker Studio | Cross-platform dashboard | Free |
| **Total** | | **$528/month** |

---

## Expected Outcomes (90-day)

| Metric | Baseline | 90-day Target |
|--------|---------|---------------|
| CPA (CRM-reported) | Manual baseline | -15% to -30% |
| Negative keyword waste | ~57% of irrelevant clicks | <20% irrelevant |
| Offline conversion coverage | 0% | 80%+ of closed deals attributed |
| Time on PPC management | 8-10h/week | 2-3h/week |
| Cross-platform reporting time | 4h/week | 30min/week |
