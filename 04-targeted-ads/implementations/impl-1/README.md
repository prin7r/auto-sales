# Full Russian Stack — Targeted Ads Automation
## Implementation 1: Domain-Specific Integrated Stack (Score 3.75/5.00)

B2B ROMI-driven advertising automation across **Yandex Direct + VK Ads + Telegram Ads** with full attribution through Roistat, amoCRM, and Calltouch.

---

## Architecture

```
amoCRM + Roistat + Calltouch + Yandex.Metrika
        │
        ▼
Python FastAPI Backend (Celery scheduled tasks)
  /api/sync-audiences     → CRM → VK + Yandex Audiences (daily 03:00 UTC)
  /api/budget-rebalance   → ROMI engine → budget shifts (every 4h)
  /api/report             → ROMI report → Telegram (Mon–Fri 09:00 MSK)
  /api/creative-pause     → CTR/CPL monitor → pause underperformers (hourly)
        │
   ┌────┴──────────────┐
   ▼                   ▼                    ▼
Yandex.Direct       VK Ads Smart       Telegram Ads
(autostrategy)      (retargeting)      (eLama API)
        └──────────────────────────────────┘
                    │
              Roistat Dashboard
       (ROMI per channel, Smart Bidder)
```

---

## Stack

| Component | Tool | Cost |
|-----------|------|------|
| Backend | Python 3.12 + FastAPI + Celery | Free |
| Yandex API | tapi-yandex-direct + REST v5 | Free |
| VK Ads API | vk_api v11.10.0 | Free (need API access) |
| Telegram Ads | eLama API | 15% commission |
| Attribution | Roistat | from 3,990 ₽/mo |
| CRM | amoCRM | from 999 ₽/mo |
| Call Tracking | Calltouch | from 4,500 ₽/mo |
| Hosting | VPS 2 CPU (Docker) | 1,500–3,000 ₽/mo |
| **Total** | | **~12,000–20,000 ₽/mo** |

---

## Prerequisites

1. **Docker + Docker Compose** (v2.20+)
2. **API Access**
   - amoCRM: OAuth app in your account settings
   - Roistat: API key from Settings → API
   - Yandex Direct: OAuth token via https://oauth.yandex.ru
   - VK Ads: Email `ads_api@vk.team` to request API access (1–5 business days)
   - eLama: API token from https://api.elama.ru
   - Calltouch: API key from integration settings
   - Telegram Bot: Create via @BotFather, add to your reports channel

---

## Quick Start

```bash
git clone <repo>
cd 04-targeted-ads/implementations/impl-1

# Interactive setup (copies .env, builds images, migrates DB, starts all services)
./setup.sh
```

Or manual steps:

```bash
cp .env.example .env
# Edit .env with your API keys

docker compose up -d db redis
sleep 5
docker compose run --rm api alembic upgrade head
docker compose up -d
```

---

## Configuration (.env)

Key variables to fill in:

```bash
# amoCRM OAuth (create app at https://www.amocrm.ru/developers/content/oauth/oauth)
AMOCRM_BASE_URL=https://yourdomain.amocrm.ru
AMOCRM_ACCESS_TOKEN=...
AMOCRM_REFRESH_TOKEN=...

# Roistat (Settings > API)
ROISTAT_API_KEY=...
ROISTAT_PROJECT_ID=...

# Yandex Direct (https://oauth.yandex.ru)
YANDEX_DIRECT_TOKEN=...
YANDEX_DIRECT_CLIENT_LOGIN=your-login

# VK Ads (after API access approved)
VK_ADS_ACCESS_TOKEN=...
VK_ADS_ACCOUNT_ID=...

# eLama (https://api.elama.ru/docs)
ELAMA_API_TOKEN=...

# Telegram bot (reports channel)
TELEGRAM_BOT_TOKEN=...
TELEGRAM_REPORT_CHAT_ID=-100...

# Budget rules
TARGET_ROMI=300          # 300% = break even + 200% profit
MAX_BUDGET_SHIFT_PCT=20  # Max 20% budget shift per 4h cycle
```

---

## Services

| Service | Port | Purpose |
|---------|------|---------|
| `api` | 8000 | FastAPI: webhooks + manual triggers |
| `worker` | — | Celery worker (3 queues: default, sync, reports) |
| `beat` | — | Celery beat scheduler (RedBeat/Redis) |
| `flower` | 5555 | Celery task monitor UI |
| `db` | 5432 | PostgreSQL 16 |
| `redis` | 6379 | Queue + beat schedule |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| POST | `/webhooks/amocrm` | amoCRM webhook receiver |
| POST | `/api/sync-audiences` | Trigger CRM → audience sync |
| POST | `/api/budget-rebalance` | Trigger ROMI budget rebalance |
| POST | `/api/creative-pause` | Trigger creative monitor |
| POST | `/api/report` | Send Telegram report now |
| GET | `/docs` | Swagger UI (dev mode only) |

---

## Scheduled Tasks

| Task | Schedule | Queue |
|------|----------|-------|
| Audience sync (CRM → Yandex/VK) | Daily 03:00 UTC | sync |
| Budget rebalancing | Every 4h | default |
| Creative monitor | Every 1h | default |
| Daily ROMI report | Daily (weekdays) | reports |

---

## Database Schema

See `db/init.sql` for full schema. Key tables:

- `campaigns` — synced campaign metadata + KPIs (ROMI, CTR, CPL)
- `budget_events` — full audit log of every budget change
- `audience_segments` — CRM segment definitions + sync status
- `offline_conversions` — won deals uploaded to Yandex/VK
- `romi_snapshots` — daily channel ROMI for trending
- `task_log` — Celery task execution history

---

## VK Ads API Access

VK requires manual approval for API access. Apply on Day 1:

```
Email: ads_api@vk.team
Subject: API Access Request
Body:
  Company: [Your Company]
  Use case: Retargeting audience sync and budget management
  Account ID: [Your VK Ads Account ID]
```

While waiting (1–5 days), use manual CSV audience upload as fallback.

---

## Roistat Setup Checklist

1. Create project at https://roistat.com
2. Connect amoCRM integration (Settings → Integrations → amoCRM)
3. Install Roistat counter on your website
4. Set up UTM-tagging template for all ad campaigns:
   - `utm_source={{platform}}&utm_medium=cpc&utm_campaign={{campaign_name}}&utm_content={{ad_id}}&roistat={{roistat}}`
5. Connect Yandex Direct (auto-sync campaigns + costs)
6. Connect Calltouch (Settings → Integrations → Calltouch)
7. Enable Smart Bidder for Yandex campaigns

---

## Offline Conversion Upload to Yandex

When a deal is Won in amoCRM, the webhook at `/webhooks/amocrm` fires.
The `yclid` is read from the deal's custom field (set by Roistat) and uploaded
to Yandex to train autostrategy on actual revenue, not just clicks.

Configure amoCRM webhook:
1. Settings → Integrations → Webhooks
2. Add: `https://your-domain.com/webhooks/amocrm`
3. Events: `leads.status`

---

## Monitoring

```bash
# View all logs
docker compose logs -f

# Celery task status
open http://localhost:5555

# Check queue depth
docker compose exec redis redis-cli llen celery

# Manual trigger: budget rebalance
curl -X POST http://localhost:8000/api/budget-rebalance

# Manual trigger: send report now
curl -X POST http://localhost:8000/api/report
```

---

## Implementation Phases

| Phase | Timeline | Deliverable |
|-------|----------|-------------|
| 1: Foundation | Weeks 1–3 | Roistat + amoCRM + Calltouch connected |
| 2: Backend | Weeks 4–7 | FastAPI + Celery live, all 3 platforms integrated |
| 3: Attribution | Weeks 8–10 | Smart Bidder + offline conversions training |
| 4: Validation | Weeks 11–12 | Attribution validated, ROMI rebalancing confirmed |

---

## File Structure

```
impl-1/
├── README.md                    ← This file
├── .env.example                 ← Environment variables template
├── docker-compose.yml           ← All services
├── Dockerfile                   ← Python 3.12 image
├── requirements.txt             ← Python dependencies
├── setup.sh                     ← One-command setup script
├── alembic.ini                  ← DB migrations config
├── alembic/env.py               ← Alembic env setup
├── db/init.sql                  ← PostgreSQL schema
└── app/
    ├── main.py                  ← FastAPI app
    ├── celery_app.py            ← Celery + beat schedule
    ├── core/
    │   ├── config.py            ← Pydantic settings
    │   └── database.py          ← SQLAlchemy async engine
    ├── models/campaign.py       ← ORM models
    ├── api/routes.py            ← API endpoints + webhook receiver
    ├── services/
    │   ├── amocrm.py            ← amoCRM API client
    │   ├── yandex_direct.py     ← Yandex Direct API v5
    │   ├── vk_ads.py            ← VK Ads API (vk_api v11.10.0)
    │   ├── roistat.py           ← Roistat Analytics API
    │   ├── elama.py             ← eLama API (Telegram Ads)
    │   ├── budget_engine.py     ← ROMI budget rebalancer
    │   ├── audience_sync.py     ← CRM → platform audience sync
    │   ├── creative_monitor.py  ← CTR/CPL threshold monitor
    │   └── telegram_reporter.py ← Daily ROMI report via Telegram
    └── tasks/
        ├── sync_tasks.py        ← Celery: audience sync
        ├── budget_tasks.py      ← Celery: rebalance + monitor
        └── report_tasks.py      ← Celery: daily report
```
