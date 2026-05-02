# Implementation 3 — Yandex-First + n8n Bridge

**Variant:** V5 — Yandex-First + n8n Bridge  
**Score:** 7.64 | Rank #3 in 09-PPC Search Ads channel  
**Type:** Russian-market-first PPC automation — Yandex native + n8n monitoring  
**Monthly Cost:** $55–110/mo  
**Setup Time:** 2–3 weeks (fastest of Top 3)

---

## What This Implements

Yandex.Direct is the primary PPC channel for Russian B2B audiences — 40% lower CPC and 25% higher conversion rates vs Google for Russian-language audiences. This implementation maximizes Yandex investment before expanding to Google.

5 automation phases:

1. **Yandex Foundation** — Auto-strategy with CPA target + amoCRM conversion goals
2. **n8n Monitoring** — Daily stats pull via tapi-yandex-direct → Telegram alerts
3. **Negative Keywords** — Weekly SQR → Claude classification → auto-add to Yandex.Direct
4. **CRM Feedback Loop** — amoCRM deal stages → Metrica goals → bidding improvement
5. **Ad Copy** — YandexGPT Smart Design + Claude-generated RSA assets

---

## Directory Structure

```
impl-3/
├── README.md
├── .env.example
├── docker-compose.yml
├── setup.sh
├── workflows/
│   ├── 01-daily-monitoring.json       # Daily stats + CPA alerts
│   ├── 02-negative-keywords.json      # Weekly SQR + Claude classification
│   ├── 03-crm-feedback-loop.json      # amoCRM → Metrica goal sync
│   ├── 04-ad-copy-generation.json     # Monthly RSA copy generation
│   └── 05-weekly-report.json          # Weekly PPC performance report
├── scripts/
│   ├── yandex_direct_client.py        # tapi-yandex-direct wrapper
│   ├── negative_keyword_manager.py    # SQR pull + Claude classification + API write
│   ├── campaign_monitor.py            # CPA/CTR/spend monitoring
│   ├── ad_copy_generator.py           # Claude RSA headlines + descriptions
│   ├── amocrm_sync.py                 # amoCRM → Yandex.Metrica goal sync
│   └── requirements.txt
├── prompts/
│   ├── negative_kw_classifier.txt     # System prompt for term classification
│   └── rsa_copy_generator.txt         # System prompt for RSA copy generation
└── schema/
    ├── init.sql                       # PostgreSQL audit + negative KW history
    └── google_sheets_template.md      # Dashboard layout for Google Sheets
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- Docker + Docker Compose
- Yandex.Direct account with API access enabled
- amoCRM or Bitrix24 account
- Telegram bot

### 1. Enable Yandex.Direct API Access

1. Go to Yandex.Direct → Settings → API
2. Enable API access
3. Create OAuth application at https://oauth.yandex.ru
4. Get OAuth token for your account

### 2. Configure

```bash
cp .env.example .env
# Fill in YANDEX_DIRECT_TOKEN, YANDEX_DIRECT_CLIENT_LOGIN, AMOCRM_*, ANTHROPIC_API_KEY
```

### 3. Start

```bash
docker-compose up -d
./setup.sh
```

### 4. Configure amoCRM Webhook

In amoCRM: Settings → Integrations → Webhooks
- Event: Deal stage changed
- URL: `{N8N_WEBHOOK_BASE_URL}/webhook/amocrm-deal-stage`

### 5. Import n8n Workflows

Import all 5 workflows from `workflows/` in n8n. Activate:
- `01-daily-monitoring` (runs daily 9am)
- `02-negative-keywords` (runs Monday 10am)
- `05-weekly-report` (runs Friday 6pm)

---

## Architecture Flow

```
Daily 9am (cron)
    │
    ▼
[01] Daily Campaign Monitoring
    tapi-yandex-direct → pull stats (yesterday)
    Check: CPA deviation > 20% → Telegram alert
    Check: Budget pacing → alert if overspending
    Check: CTR drop > 30% → alert
    → Google Sheets: append daily stats row
    │
Monday 10am (cron)
    │
    ▼
[02] Negative Keyword Management
    tapi-yandex-direct → pull Search Query Report (SQR)
    Filter: queries with 0 conversions, cost > 0.5 × target CPA
    Claude API → classify each term:
      "relevant" → keep (no action)
      "irrelevant" → add to campaign negatives via API
      "competitor" → flag in Sheets for review
    → PostgreSQL: log all changes (audit trail)
    │
amoCRM webhook (deal stage change)
    │
    ▼
[03] CRM Feedback Loop
    amoCRM deal status → map to conversion value
    Yandex.Metrica Goals API → register/update conversion goal
    Monthly: recalibrate CPA target based on actual CRM-reported CAC
    │
Monthly (first Monday)
    │
    ▼
[04] Ad Copy Generation
    Claude → generate 15 headlines × 3 B2B personas
    Claude → generate 4 descriptions × 3 personas
    Save as paused ads → Telegram review request
    Human approves → activate in Yandex.Direct
    │
Friday 6pm (cron)
    │
    ▼
[05] Weekly PPC Report
    tapi-yandex-direct → week stats by campaign
    Calculate: CPA, ROAS, conversion rate, spend
    → Telegram report with deltas vs previous week
```

---

## Yandex.Direct Auto-Strategy Setup

Set in Yandex.Direct UI (cannot be done via API — strategy requires manual initial setup):

```
Campaign → Strategy → Optimization for conversions
- Conversion type: Lead (form submission) or Call
- CPA target: Start with 150% of current avg CPA
  (reduce by 10% every 2 weeks as Smart Bidding learns)
- Weekly budget: Set budget you're comfortable burning
- Learning period: 4 weeks (don't touch during this period)
```

### Yandex.Metrica Goal Configuration

```
Metrica → Goals → Add Goal
- Type: JavaScript event
- Goal name: "Lead Form Submitted"
- Event condition: category = "Lead", action = "Submit"
- Value: 1000 (average lead value in rubles)
```

---

## Tool Stack & Costs

| Component | Tool | Monthly Cost |
|-----------|------|-------------|
| n8n self-hosted VPS | Orchestration + monitoring | $20 |
| Claude API (Sonnet) | Term classification + copy | $20–40 |
| amoCRM (Base) | Russian CRM | $15–50 |
| tapi-yandex-direct | Yandex API access | Free |
| Telegram Bot | Russian team alerts | Free |
| Google Sheets | Dashboard | Free |
| PostgreSQL (VPS) | Audit log | Included in VPS |
| **TOTAL** | | **$55–110/month** |

---

## Expected Outcomes (90 Days)

| Metric | Month 1 | Month 3 |
|--------|---------|---------|
| Negative keywords added | 100-200 | 400-600 |
| Irrelevant query spend eliminated | 15-20% | 25-35% |
| CPA improvement | -10% | -20-30% |
| Campaign automation level | 60% | 84% |
| Daily monitoring alerts responded | 95% | 95% |
| Human time/week | 2-3h | 1h |

---

## Escalation Path to V10 (Hybrid)

This is designed as Phase 1 of the full Hybrid Orchestrator (V10).
When ready to expand to Google Ads:

1. Apply for Google Ads API developer token (takes 2-4 weeks approval)
2. Add Adalysis for Google Ads health monitoring ($149/mo)
3. Add Optmyzr for Google rule-based automation ($249/mo)
4. Wire n8n to both platforms

Total evolution time: 3-4 weeks. V5 remains running unchanged.
